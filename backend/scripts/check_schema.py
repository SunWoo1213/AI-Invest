"""DATABASE_URL이 가리키는 DB에 앱이 요구하는 테이블·컬럼이 모두 있는지 확인한다.

앱 시작 때 쓰는 `app.main.get_schema_gaps()`를 그대로 부른다. 격차가 있으면 종료 코드 1.
DB를 바꾸지 않는다(읽기만 한다).

실행 (backend 디렉터리에서):
    DATABASE_URL=postgresql+asyncpg://... python -m scripts.check_schema
"""

from __future__ import annotations

import asyncio
import sys

from app.db.session import engine
from app.main import get_schema_gaps


async def find_gaps() -> list[str]:
    try:
        async with engine.connect() as conn:
            return await conn.run_sync(get_schema_gaps)
    finally:
        await engine.dispose()


def main() -> int:
    gaps = asyncio.run(find_gaps())
    if gaps:
        print("schema gaps:")
        for gap in gaps:
            print(f"  - {gap}")
        return 1
    print("schema ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
