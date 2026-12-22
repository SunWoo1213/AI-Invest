import asyncio, sys
from sqlalchemy import event, select, text, inspect
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
sys.path.insert(0, ".")
from app.models import Base, Asset, AssetCategory, AIReport, Comment, CommentLike, User, UserFavoriteAsset, AssetNotificationSnapshot, NotificationEvent, NotificationRule

async def fresh(fk_on=True):
    eng = create_async_engine("sqlite+aiosqlite:///./fk.db")
    if fk_on:
        @event.listens_for(eng.sync_engine, "connect")
        def _fk(dbapi, rec):
            dbapi.execute("PRAGMA foreign_keys=ON")
    async with eng.begin() as c:
        await c.run_sync(Base.metadata.drop_all); await c.run_sync(Base.metadata.create_all)
    S = async_sessionmaker(eng, expire_on_commit=False)
    async with S() as s:
        u = User(email="a@x", nickname="n"); s.add(u)
        a = Asset(ticker="NVDA", name="NVIDIA", category=AssetCategory.STOCK_US); s.add(a); await s.flush()
        r = AIReport(asset_id=a.id, final_content="x"); s.add(r); await s.flush()
        c = Comment(user_id=u.id, asset_id=a.id, content="c"); s.add(c); await s.flush()
        s.add(CommentLike(user_id=u.id, comment_id=c.id))
        s.add(UserFavoriteAsset(user_id=u.id, asset_id=a.id, ticker="NVDA", display_name="NVIDIA"))
        s.add(UserFavoriteAsset(user_id=u.id, asset_id=None, ticker="AAPL", display_name="Apple"))
        s.add(AssetNotificationSnapshot(ticker="NVDA", last_report_id=r.id))
        s.add(NotificationRule(user_id=u.id, ticker="NVDA", event_type="price_change"))
        s.add(NotificationEvent(user_id=u.id, ticker="NVDA", event_type="report", title="t", body="b", dedupe_key="k"))
        await s.commit()
    return eng, S

async def counts(s):
    out = {}
    for t in ["assets","ai_reports","comments","comment_likes","user_favorite_assets","asset_notification_snapshots","notification_rules","notification_events"]:
        out[t] = (await s.execute(text(f"select count(*) from {t}"))).scalar()
    out["fav_asset_ids"] = (await s.execute(text("select ticker, asset_id from user_favorite_assets"))).all()
    return out

async def main():
    eng, S = await fresh()
    async with eng.connect() as c:
        def fks(sc):
            i = inspect(sc)
            return {t: [(f["constrained_columns"], f["referred_table"], f.get("options")) for f in i.get_foreign_keys(t)] for t in i.get_table_names()}
        print("FKS", {k: v for k, v in (await c.run_sync(fks)).items() if v})
    # 1) raw SQL delete with FK enforcement
    async with S() as s:
        try:
            await s.execute(text("delete from assets where ticker='NVDA'")); await s.commit(); print("RAW delete: ok")
        except Exception as e:
            await s.rollback(); print("RAW delete:", type(e).__name__, str(e.orig) if hasattr(e,'orig') else e)
    # 2) ORM delete
    async with S() as s:
        a = (await s.execute(select(Asset).where(Asset.ticker=="NVDA"))).scalar_one()
        try:
            await s.delete(a); await s.commit(); print("ORM delete: ok")
        except Exception as e:
            await s.rollback(); print("ORM delete:", type(e).__name__, str(getattr(e,'orig',e)))
        print("after ORM attempt", await counts(s))
    # 3) ORM delete after clearing snapshot FK
    async with S() as s:
        await s.execute(text("update asset_notification_snapshots set last_report_id=null")); await s.commit()
        a = (await s.execute(select(Asset).where(Asset.ticker=="NVDA"))).scalar_one()
        await s.delete(a); await s.commit()
        print("ORM delete after snapshot cleared:", await counts(s))
    await eng.dispose()
asyncio.run(main())
