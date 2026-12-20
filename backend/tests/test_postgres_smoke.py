import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine


@pytest.mark.postgres
@pytest.mark.asyncio
async def test_postgres_is_reachable_and_is_version_15_or_newer(postgres_url):
    engine = create_async_engine(postgres_url)
    try:
        async with engine.connect() as conn:
            assert (await conn.execute(text("SELECT 1"))).scalar() == 1
            version_num = int((await conn.execute(text("SHOW server_version_num"))).scalar())
    finally:
        await engine.dispose()

    assert version_num >= 150000
