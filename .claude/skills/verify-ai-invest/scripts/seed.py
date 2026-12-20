"""Seed the verification DB through the app's own models and mint JWTs with create_access_token.

Writes $RUN_DIR/tokens.json ({persona: token}) and $RUN_DIR/seed.json (persona -> user id, email, nickname).
Run through launch.sh after the backend has created the schema.
"""
import asyncio
import json
import os
import sys
from datetime import timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.core.clock import utcnow  # noqa: E402
from app.core.security import create_access_token  # noqa: E402
from app.db.session import AsyncSessionLocal  # noqa: E402
from app.models import AIReport, Asset, AssetCategory, Subscription, User  # noqa: E402

# persona -> (tier, nickname confirmed). tier None means no subscription row (FREE).
PERSONAS = {
    "free": (None, True),
    "plus": ("PLUS", True),
    "pro": ("PRO", True),
    "buyer": (None, True),
    "nonick": (None, False),
}

REPORT_BODY = (
    "## 요약\nVERIFY-SEED NVDA stored report body.\n\n"
    "## 리스크\n- seeded risk line for verification"
)


async def main() -> None:
    run_dir = Path(os.environ["RUN_DIR"])
    now = utcnow()
    tokens: dict[str, str] = {}
    users: dict[str, dict] = {}
    async with AsyncSessionLocal() as db:
        for persona, (tier, confirmed) in PERSONAS.items():
            user = User(
                email=f"{persona}@verify-ai-invest.dev",
                nickname=f"verify_{persona}",
                nickname_confirmed_at=now if confirmed else None,
            )
            db.add(user)
            await db.flush()
            if tier:
                db.add(Subscription(
                    user_id=user.id, tier=tier, status="ACTIVE", provider="seed",
                    current_period_start=now - timedelta(days=1),
                    current_period_end=now + timedelta(days=30),
                    cancel_at_period_end=False,
                ))
            tokens[persona] = create_access_token({"sub": str(user.id)})
            users[persona] = {"id": user.id, "email": user.email, "nickname": user.nickname, "tier": tier or "FREE"}

        nvda = Asset(ticker="NVDA", name="NVIDIA", category=AssetCategory.STOCK_US)
        xau = Asset(ticker="XAU", name="Gold", category=AssetCategory.COMMODITY)
        db.add_all([nvda, xau])
        await db.flush()
        db.add(AIReport(
            asset_id=nvda.id,
            bull_summary="VERIFY-SEED bull summary",
            bear_summary="VERIFY-SEED bear summary",
            final_content=REPORT_BODY,
            quality_status="pass",
            metadata_json={"quality_status": "pass", "is_pass": True},
        ))
        await db.commit()

    (run_dir / "tokens.json").write_text(json.dumps(tokens))
    os.chmod(run_dir / "tokens.json", 0o600)
    (run_dir / "seed.json").write_text(json.dumps({"users": users, "assets": ["NVDA", "XAU"], "reports": ["NVDA"]}, indent=2))
    print(f"[verify] seeded personas: {', '.join(users)}; assets NVDA, XAU; stored report NVDA")


asyncio.run(main())
