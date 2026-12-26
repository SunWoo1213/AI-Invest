import asyncio
import sqlite3
import tomllib

import pytest
import pytest_asyncio
from fastapi import Depends, FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError
from sqlalchemy import event, select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app import main
from app.api import community
from app.core.cache import market_cache
from app.core.clock import utcnow
from app.models import Asset, AssetCategory, Base, User
from app.services import market_service
from app.services.asset_catalog import CATALOG, CATALOG_PATH, get_or_create_asset, load_catalog

GROUPS = """
[[groups]]
key = "kr"
label = "한국"
"""


def asset_toml(ticker, *, kind="STOCK_KR", group="kr", aliases=(), listed=True, home=0):
    alias_list = ", ".join(f'"{alias}"' for alias in aliases)
    return f"""
[[assets]]
ticker = "{ticker}"
label = "{ticker} label"
name = "{ticker} 이름"
kind = "{kind}"
price_category = "STOCK_KR"
group = "{group}"
listed = {"true" if listed else "false"}
home = {home}
aliases = [{alias_list}]
"""


def write_catalog(tmp_path, body):
    path = tmp_path / "assets.toml"
    path.write_text(GROUPS + body, encoding="utf-8")
    return path


def test_shipped_catalogue_loads_with_every_current_asset():
    with CATALOG_PATH.open("rb") as file:
        raw = tomllib.load(file)

    assert len(CATALOG.assets) == len(raw["assets"]) == 21
    assert [group.key for group in CATALOG.groups] == ["macro", "kr_top10", "bonds", "commodities", "cryptos"]
    assert [asset.ticker for asset in CATALOG.assets if not asset.listed] == ["XAU"]
    assert len(CATALOG.provided) == 20
    assert [group.key for group in CATALOG.provided_groups()] == ["macro", "kr_top10", "bonds", "cryptos"]


RETIRED = ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "BRK-B", "LLY", "AVGO", "TSLA", "^GSPC", "^IXIC", "XAG"]


def test_retired_and_hidden_tickers_are_not_found_by_ticker_or_label():
    for ticker in [*RETIRED, "XAU"]:
        assert CATALOG.get(ticker) is None
        assert CATALOG.find(ticker) is None
    assert CATALOG.find("Gold") is None
    assert {asset.ticker for asset in CATALOG.assets}.isdisjoint(RETIRED)


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (asset_toml("005930.KS") + asset_toml("005930.KS"), "duplicate ticker"),
        (asset_toml("005930.KS", aliases=["삼성"]) + asset_toml("000660.KS", aliases=["삼성"]), "duplicate alias"),
        (asset_toml("005930.KS", aliases=["Samsung"]) + asset_toml("000660.KS", aliases=["samsung "]), "duplicate alias"),
        (asset_toml("005930.KS", group="nowhere"), "unknown group"),
        (asset_toml("005930.KS", home=1) + asset_toml("000660.KS", home=1), "duplicate home position"),
    ],
    ids=["ticker", "alias", "alias-case-and-space", "group", "home"],
)
def test_loader_rejects_inconsistent_catalogue(tmp_path, body, message):
    with pytest.raises(ValidationError, match=message):
        load_catalog(write_catalog(tmp_path, body))


def test_loader_rejects_unknown_kind_and_unknown_field(tmp_path):
    with pytest.raises(ValidationError, match="kind"):
        load_catalog(write_catalog(tmp_path, asset_toml("005930.KS", kind="FX")))

    with pytest.raises(ValidationError, match="colour"):
        load_catalog(write_catalog(tmp_path, asset_toml("005930.KS") + 'colour = "red"\n'))


@pytest_asyncio.fixture
async def sessionmaker_on_file(tmp_path):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'assets.db'}")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine, async_sessionmaker(engine, expire_on_commit=False)
    await engine.dispose()


async def asset_rows(Session):
    async with Session() as db:
        result = await db.execute(select(Asset.ticker, Asset.name, Asset.category).order_by(Asset.id))
        return [tuple(row) for row in result]


@pytest.mark.asyncio
async def test_row_is_created_only_for_a_catalogue_ticker_with_catalogue_name_and_kind(sessionmaker_on_file):
    _, Session = sessionmaker_on_file
    async with Session() as db:
        assert await get_or_create_asset(db, "ZZZZ") is None
        created = await get_or_create_asset(db, "005930.KS")
        again = await get_or_create_asset(db, "005930.KS")
        await db.commit()

    assert again is created
    assert await asset_rows(Session) == [("005930.KS", "Samsung Electronics", AssetCategory.STOCK_KR)]


@pytest.mark.asyncio
async def test_existing_row_is_returned_unchanged(sessionmaker_on_file):
    _, Session = sessionmaker_on_file
    async with Session() as db:
        db.add(Asset(ticker="000660.KS", name="old name", category=AssetCategory.STOCK_KR))
        await db.commit()

    async with Session() as db:
        asset = await get_or_create_asset(db, "000660.KS")
        await db.commit()

    assert asset.name == "old name"
    assert await asset_rows(Session) == [("000660.KS", "old name", AssetCategory.STOCK_KR)]


@pytest.mark.asyncio
@pytest.mark.parametrize("ticker", ["NVDA", "XAU"])
async def test_no_row_is_created_for_a_retired_or_hidden_ticker(sessionmaker_on_file, ticker):
    _, Session = sessionmaker_on_file
    async with Session() as db:
        assert await get_or_create_asset(db, ticker) is None
        await db.commit()

    assert await asset_rows(Session) == []


@pytest.mark.asyncio
async def test_creator_that_loses_the_race_reads_the_winners_row(sessionmaker_on_file, tmp_path):
    engine, Session = sessionmaker_on_file
    raced = []

    def competitor_inserts_first(conn, cursor, statement, parameters, context, executemany):
        if statement.startswith("INSERT INTO assets") and not raced:
            raced.append(True)
            other = sqlite3.connect(tmp_path / "assets.db")
            other.execute("INSERT INTO assets (category, ticker, name) VALUES ('STOCK_KR', '005930.KS', 'winner')")
            other.commit()
            other.close()

    event.listen(engine.sync_engine, "before_cursor_execute", competitor_inserts_first)
    try:
        async with Session() as db:
            asset = await get_or_create_asset(db, "005930.KS")
            await db.commit()
    finally:
        event.remove(engine.sync_engine, "before_cursor_execute", competitor_inserts_first)

    assert raced == [True]
    assert asset.name == "winner"
    assert await asset_rows(Session) == [("005930.KS", "winner", AssetCategory.STOCK_KR)]


@pytest.mark.postgres
@pytest.mark.asyncio
async def test_concurrent_creators_on_postgres_leave_one_row_and_keep_their_other_writes(postgres_url):
    engine = create_async_engine(postgres_url)
    cleanup = [
        text("DELETE FROM assets WHERE ticker = 'ETH-USD'"),
        text("DELETE FROM users WHERE email LIKE 'catalog-race-%@example.com'"),
    ]
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        for statement in cleanup:
            await conn.execute(statement)
    Session = async_sessionmaker(engine, expire_on_commit=False)
    everyone_ready = asyncio.Barrier(8)

    async def create(index):
        async with Session() as db:
            db.add(User(email=f"catalog-race-{index}@example.com", nickname=f"catalog-race-{index}"))
            await db.flush()
            await everyone_ready.wait()
            asset = await get_or_create_asset(db, "ETH-USD")
            await db.commit()
            return asset.id

    try:
        ids = await asyncio.gather(*(create(index) for index in range(8)))
        async with Session() as db:
            rows = (await db.execute(select(Asset.id).where(Asset.ticker == "ETH-USD"))).scalars().all()
            users = (await db.execute(select(User.id).where(User.email.like("catalog-race-%")))).scalars().all()
    finally:
        async with engine.begin() as conn:
            for statement in cleanup:
                await conn.execute(statement)
        await engine.dispose()

    assert len(rows) == 1
    assert set(ids) == set(rows)
    assert len(users) == 8


@pytest.mark.asyncio
async def test_comment_on_label_or_ticker_uses_one_catalogue_row_and_unknown_is_404(sessionmaker_on_file):
    _, Session = sessionmaker_on_file
    async with Session() as db:
        db.add(User(email="c@example.com", nickname="c", nickname_confirmed_at=utcnow()))
        await db.commit()

    async def override_db():
        async with Session() as db:
            yield db

    async def override_user(db=Depends(community.get_db)):
        return (await db.execute(select(User))).scalar_one()

    app = FastAPI()
    app.include_router(community.router)
    app.dependency_overrides[community.get_db] = override_db
    app.dependency_overrides[community.get_current_user] = override_user

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        assert (await client.post("/api/community/005930.KS/comments", json={"content": "a"})).status_code == 200
        assert (await client.post("/api/community/Samsung Electronics/comments", json={"content": "b"})).status_code == 200
        assert (await client.post("/api/community/ZZZZ/comments", json={"content": "c"})).status_code == 404

    assert await asset_rows(Session) == [("005930.KS", "Samsung Electronics", AssetCategory.STOCK_KR)]


@pytest.mark.asyncio
async def test_catalog_endpoint_returns_groups_and_listed_assets_without_login():
    async with AsyncClient(transport=ASGITransport(app=main.app), base_url="http://test") as client:
        response = await client.get("/api/market/catalog")

    assert response.status_code == 200
    body = response.json()
    assert [group["key"] for group in body["groups"]] == [group.key for group in CATALOG.provided_groups()]
    assert {asset["ticker"] for asset in body["assets"]} == {asset.ticker for asset in CATALOG.provided}
    samsung = next(asset for asset in body["assets"] if asset["ticker"] == "005930.KS")
    assert samsung == {
        "ticker": "005930.KS",
        "name": "삼성전자",
        "label": "Samsung Electronics",
        "group": "kr_top10",
        "order": 1,
        "home": 0,
    }
    home = sorted((asset for asset in body["assets"] if asset["home"]), key=lambda asset: asset["home"])
    assert [asset["ticker"] for asset in home] == ["^KS11", "^KQ11", "KRW=X", "KTB_10Y"]


@pytest.mark.asyncio
async def test_catalog_endpoint_leaves_out_unlisted_assets(tmp_path, monkeypatch):
    path = write_catalog(tmp_path, asset_toml("005930.KS") + asset_toml("000660.KS", listed=False))
    monkeypatch.setattr(main, "CATALOG", load_catalog(path))

    async with AsyncClient(transport=ASGITransport(app=main.app), base_url="http://test") as client:
        body = (await client.get("/api/market/catalog")).json()

    assert [asset["ticker"] for asset in body["assets"]] == ["005930.KS"]


@pytest.mark.asyncio
async def test_price_response_covers_exactly_the_catalogue(monkeypatch):
    monkeypatch.setattr(market_service.settings, "MARKET_LIVE_TICKERS", "VERIFY_NONE")
    monkeypatch.setitem(market_cache, "prices", {})
    monkeypatch.setitem(market_cache, "last_updated", {})

    await market_service.update_prices_task()

    prices = market_cache["prices"]
    assert list(prices) == [group.key for group in CATALOG.provided_groups()]
    served = [(group, label, payload["symbol"]) for group, items in prices.items() for label, payload in items.items()]
    assert sorted(served) == sorted((asset.group, asset.label, asset.ticker) for asset in CATALOG.provided)
