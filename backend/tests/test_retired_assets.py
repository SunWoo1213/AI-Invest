from types import SimpleNamespace

import pytest
import pytest_asyncio
from billing_test_utils import create_test_sessionmaker
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select

from app import main
from app.api import deps
from app.core.cache import market_cache
from app.core.clock import utcnow
from app.models import (
    AIReport,
    Asset,
    AssetCategory,
    Comment,
    NotificationChannelConnection,
    NotificationEvent,
    User,
    UserFavoriteAsset,
)
from app.schemas import SubscriptionStatus, SubscriptionTier
from app.services import market_service, notification_service
from app.services.notification_service import create_scheduled_digest_notifications

REPORT_BODY = "STORED-REPORT-BODY of an asset the service no longer provides"

NOT_PROVIDED = [
    pytest.param("NVDA", AssetCategory.STOCK_US, id="retired-NVDA"),
    pytest.param("^GSPC", AssetCategory.INDEX, id="retired-GSPC"),
    pytest.param("XAG", AssetCategory.COMMODITY, id="retired-XAG"),
    pytest.param("XAU", AssetCategory.COMMODITY, id="hidden-XAU"),
]


async def seed_rows(Session, ticker, category):
    async with Session() as db:
        user = User(email="pro@example.com", nickname="pro", nickname_confirmed_at=utcnow())
        db.add(user)
        asset = Asset(ticker=ticker, name=ticker, category=category)
        db.add(asset)
        await db.flush()
        report = AIReport(asset_id=asset.id, final_content=REPORT_BODY, bull_summary=REPORT_BODY, quality_status="pass")
        comment = Comment(user_id=user.id, asset_id=asset.id, content="old comment")
        favorite = UserFavoriteAsset(user_id=user.id, asset_id=asset.id, ticker=ticker, display_name=ticker)
        db.add_all([report, comment, favorite])
        await db.commit()
        return user.id, asset.id, report.id, comment.id


async def row_counts(Session, ticker):
    async with Session() as db:
        asset_id = (await db.execute(select(Asset.id).where(Asset.ticker == ticker))).scalar_one()
        reports = (await db.execute(select(func.count()).select_from(AIReport).where(AIReport.asset_id == asset_id))).scalar_one()
        comments = (await db.execute(select(func.count()).select_from(Comment).where(Comment.asset_id == asset_id))).scalar_one()
        return {"asset": 1, "reports": reports, "comments": comments}


@pytest_asyncio.fixture
async def client_on_seeded_db(monkeypatch):
    engine, Session = await create_test_sessionmaker()

    async def override_db():
        async with Session() as db:
            yield db

    async def paid(user, db):
        _ = (user, db)
        return SimpleNamespace(
            tier=SubscriptionTier.PRO,
            status=SubscriptionStatus.ACTIVE,
            can_view_reports=True,
            can_use_chatbot=True,
            can_use_notifications=True,
        )

    async def current_user():
        async with Session() as db:
            return (await db.execute(select(User))).scalars().first()

    monkeypatch.setattr(deps, "get_user_entitlements", paid)
    monkeypatch.setattr(main.settings, "MARKET_LIVE_TICKERS", "NONE_LIVE")
    monkeypatch.setattr(main.settings, "ENABLE_LLM_CHATBOT", False)
    main.app.dependency_overrides[main.get_db] = override_db
    main.app.dependency_overrides[deps.get_current_user] = current_user
    saved_cache = {key: market_cache.get(key) for key in ("prices", "news", "latest_context")}
    market_cache["latest_context"] = {}
    try:
        async with AsyncClient(transport=ASGITransport(app=main.app), base_url="http://test") as client:
            yield client, Session
    finally:
        main.app.dependency_overrides.clear()
        market_cache.update(saved_cache)
        await engine.dispose()


@pytest.mark.asyncio
@pytest.mark.parametrize(("ticker", "category"), NOT_PROVIDED)
async def test_an_asset_that_is_not_provided_is_unreachable_through_every_route_and_its_rows_stay(
    client_on_seeded_db, ticker, category
):
    client, Session = client_on_seeded_db
    _, asset_id, _, comment_id = await seed_rows(Session, ticker, category)
    before = await row_counts(Session, ticker)
    path_ticker = ticker.replace("^", "%5E")

    for method, path in [
        ("GET", f"/api/reports/{path_ticker}"),
        ("GET", f"/api/market/latest-context/{path_ticker}"),
        ("GET", f"/api/market/history/{path_ticker}"),
        ("GET", f"/api/community/{path_ticker}/comments"),
        ("GET", f"/api/community/{asset_id}/comments"),
        ("PUT", f"/api/community/{path_ticker}/comments/{comment_id}"),
        ("DELETE", f"/api/community/{path_ticker}/comments/{comment_id}"),
        ("POST", f"/api/community/{path_ticker}/comments"),
        ("POST", f"/api/community/comments/{comment_id}/like"),
        ("POST", f"/api/community/comments/{comment_id}/report"),
    ]:
        response = await client.request(method, path, json={"content": "new"} if method in {"PUT", "POST"} else None)
        assert response.status_code == 404, (method, path, response.status_code, response.text)
        assert REPORT_BODY not in response.text

    response = await client.post("/api/favorites", json={"symbol": ticker, "name": ticker})
    assert response.status_code == 400

    response = await client.get("/api/favorites")
    assert response.status_code == 200
    assert [(item["symbol"], item["provided"]) for item in response.json()] == [(ticker, False)]

    response = await client.post("/api/favorites/import-local", json={"favorites": [{"symbol": ticker}, {"symbol": "005930.KS"}]})
    assert response.status_code == 200
    assert {(item["symbol"], item["provided"]) for item in response.json()} == {(ticker, False), ("005930.KS", True)}

    response = await client.delete(f"/api/favorites/{path_ticker}")
    assert response.status_code == 204

    for message, current_path in [
        ("리포트 요약해줘", f"/detail/{path_ticker}"),
        (f"{ticker} 리포트 요약해줘", "/"),
        ("시장 요약 뉴스 알려줘", f"/detail/{path_ticker}"),
        ("댓글 쓰고 싶어", f"/detail/{path_ticker}"),
        ("즐겨찾기 어떻게 해", f"/detail/{path_ticker}"),
        ("현재 화면 설명해줘", f"/market/{path_ticker}"),
    ]:
        response = await client.post("/api/chat/message", json={"message": message, "current_path": current_path})
        assert response.status_code == 200
        body = response.text
        assert REPORT_BODY not in body
        assert f"/detail/{path_ticker}" not in body
        assert f"{ticker} demo market update" not in body

    await market_service.update_prices_task()
    await market_service.update_news_task()
    for path in ["/api/market/prices", "/api/market/news", "/api/market/catalog"]:
        response = await client.get(path)
        assert response.status_code == 200
        assert f'"{ticker}"' not in response.text, path

    assert await row_counts(Session, ticker) == before


@pytest.mark.asyncio
async def test_a_provided_asset_still_reaches_its_report_comments_and_context(client_on_seeded_db):
    client, Session = client_on_seeded_db
    _, _, _, comment_id = await seed_rows(Session, "005930.KS", AssetCategory.STOCK_KR)

    response = await client.get("/api/reports/005930.KS")
    assert response.status_code == 200
    assert response.json()["final_content"] == REPORT_BODY

    response = await client.get("/api/community/005930.KS/comments")
    assert [item["id"] for item in response.json()] == [comment_id]

    response = await client.post(f"/api/community/comments/{comment_id}/like")
    assert response.status_code == 200

    response = await client.get("/api/market/latest-context/005930.KS")
    assert response.status_code == 200

    response = await client.get("/api/market/history/KTB_10Y")
    assert response.status_code == 200

    response = await client.get("/api/favorites")
    assert [(item["symbol"], item["provided"]) for item in response.json()] == [("005930.KS", True)]


@pytest.mark.asyncio
async def test_latest_context_accepts_a_bond_ticker_with_an_underscore(client_on_seeded_db):
    client, _ = client_on_seeded_db

    response = await client.get("/api/market/latest-context/KTB_10Y")

    assert response.status_code == 200
    assert response.json()["ticker"] == "KTB_10Y"


@pytest.mark.asyncio
async def test_a_provided_asset_with_no_comments_yet_returns_an_empty_list(client_on_seeded_db):
    client, _ = client_on_seeded_db

    response = await client.get("/api/community/000660.KS/comments")

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_digest_neither_counts_nor_lists_an_asset_that_is_not_provided(monkeypatch):
    engine, Session = await create_test_sessionmaker()
    saved_prices = market_cache.get("prices")
    monkeypatch.setattr(notification_service.settings, "FRONTEND_BASE_URL", "https://finance.example.com")
    market_cache["prices"] = {"cryptos": {"Bitcoin": {"symbol": "BTC-USD", "currentPrice": 65000.25}}}
    try:
        async with Session() as db:
            user = User(email="digest@example.com", nickname="digest")
            db.add(user)
            await db.flush()
            await notification_service.update_preferences(db, user.id, {"email_enabled": True})
            monkeypatch.setattr(notification_service, "_active_channels", _email_only)
            db.add(NotificationChannelConnection(
                user_id=user.id, channel="email", destination="digest@example.com",
                verified=True, verification_status="verified",
            ))
            db.add_all([
                UserFavoriteAsset(user_id=user.id, ticker="NVDA", display_name="NVIDIA", category_key="us_top10"),
                UserFavoriteAsset(user_id=user.id, ticker="XAU", display_name="Gold", category_key="commodities"),
                UserFavoriteAsset(user_id=user.id, ticker="BTC-USD", display_name="Bitcoin", category_key="cryptos"),
                UserFavoriteAsset(user_id=user.id, ticker="000660.KS", display_name="SK하이닉스", category_key="kr_top10"),
            ])
            await db.commit()

        async with Session() as db:
            created = await create_scheduled_digest_notifications(db, schedule_label="09:00")
            event = (await db.execute(select(NotificationEvent))).scalars().one()

        assert created == 1
        assert "Bitcoin(BTC-USD): $65,000.25" in event.body
        assert "SK하이닉스(000660.KS): 확인 중" in event.body
        assert "NVDA" not in event.body
        assert "XAU" not in event.body
        assert "외 " not in event.body
        assert event.payload_json["asset_count"] == 2
        assert sorted(asset["ticker"] for asset in event.payload_json["assets"]) == ["000660.KS", "BTC-USD"]
    finally:
        market_cache["prices"] = saved_prices
        await engine.dispose()


@pytest.mark.asyncio
async def test_digest_is_not_sent_when_every_favourite_is_no_longer_provided(monkeypatch):
    engine, Session = await create_test_sessionmaker()
    monkeypatch.setattr(notification_service, "_active_channels", _email_only)
    try:
        async with Session() as db:
            user = User(email="digest@example.com", nickname="digest")
            db.add(user)
            await db.flush()
            db.add(UserFavoriteAsset(user_id=user.id, ticker="TSLA", display_name="Tesla", category_key="us_top10"))
            await db.commit()

        async with Session() as db:
            created = await create_scheduled_digest_notifications(db, schedule_label="09:00")

        assert created == 0
    finally:
        await engine.dispose()


async def _email_only(db, user_id, preference):
    _ = (db, user_id, preference)
    return ["email"]


@pytest.mark.asyncio
@pytest.mark.parametrize("ticker", ["NVDA", "XAU"])
async def test_report_generation_stops_before_reading_anything_for_an_asset_that_is_not_provided(monkeypatch, ticker):
    from app.services import ai_service

    touched = []

    async def record_context(*args, **kwargs):
        touched.append(("context", args))
        return {}

    async def record_cache_fill(*args, **kwargs):
        touched.append(("cache", args))

    monkeypatch.setattr(ai_service.settings, "ENABLE_AI_REPORT_GENERATION", True)
    monkeypatch.setattr(ai_service, "fetch_latest_asset_context", record_context)
    monkeypatch.setattr(ai_service, "ensure_price_cache_for_ticker", record_cache_fill)
    saved_prices = market_cache.get("prices")
    market_cache["prices"] = {"any": {ticker: {"symbol": ticker, "currentPrice": 1.0}}}
    try:
        with pytest.raises(ValueError, match="catalogue"):
            await ai_service.generate_report_for_ticker(ticker, db=None)
    finally:
        market_cache["prices"] = saved_prices

    assert touched == []
