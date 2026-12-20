"""Start the FastAPI backend for verification.

Refuses to start unless every LLM, scheduler and external-delivery setting is off,
and replaces Telegram/Gmail delivery with fakes that append to $FAKE_DELIVERY_LOG.
Run through launch.sh, which sources env.sh first.
"""
import json
import os
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.core.config import settings  # noqa: E402

MUST_BE_FALSE = [
    "ENABLE_SCHEDULER", "ENABLE_NOTIFICATION_SCHEDULER", "ENABLE_BILLING_SCHEDULER",
    "ENABLE_AI_REPORT_GENERATION", "ENABLE_REPORT_EVALUATOR", "ENABLE_LLM_REPORT_CRITICS",
    "ENABLE_LLM_CHATBOT", "ENABLE_STOOQ_FALLBACK",
]
MUST_BE_EMPTY = [
    "OPENAI_API_KEY", "TELEGRAM_BOT_TOKEN", "EMAIL_PROVIDER", "GMAIL_CLIENT_ID",
    "GMAIL_CLIENT_SECRET", "GMAIL_REFRESH_TOKEN", "TOSS_CLIENT_KEY", "TOSS_SECRET_KEY",
    "FMP_API_KEY", "FRED_API_KEY", "FINNHUB_API_KEY", "ALPHA_VANTAGE_API_KEY",
    "ECOS_API_KEY", "COINGECKO_DEMO_API_KEY", "DATA_GO_KR_API_KEY", "STOOQ_API_KEY",
]

violations = [name for name in MUST_BE_FALSE if getattr(settings, name)]
violations += [name for name in MUST_BE_EMPTY if getattr(settings, name)]
if settings.MARKET_LIVE_TICKERS != "VERIFY_NONE":
    violations.append("MARKET_LIVE_TICKERS")
if settings.ENVIRONMENT != "development":
    violations.append("ENVIRONMENT")
if (settings.PAYMENT_PROVIDER or "").lower() != "mock":
    violations.append("PAYMENT_PROVIDER")
if not settings.DATABASE_URL.startswith("sqlite+aiosqlite:///"):
    violations.append("DATABASE_URL")
if not os.environ.get("OPENAI_BASE_URL", "").startswith("http://127.0.0.1:9"):
    violations.append("OPENAI_BASE_URL")
if violations:
    print(f"[verify] refusing to start, not hermetic: {', '.join(violations)}", flush=True)
    sys.exit(2)

from app.services import notification_service as ns  # noqa: E402

LOG = Path(os.environ["FAKE_DELIVERY_LOG"])


def _record(entry: dict) -> None:
    with LOG.open("a") as handle:
        handle.write(json.dumps({"t": time.time(), **entry}, ensure_ascii=False) + "\n")


async def fake_telegram(chat_id, text):
    _record({"channel": "telegram", "to": chat_id, "text": text})
    return ns.DeliveryResult(success=True)


async def fake_gmail(destination, subject, body):
    _record({"channel": "email", "to": destination, "subject": subject, "text": body})
    return ns.DeliveryResult(success=True)


ns._send_telegram_text = fake_telegram
ns._send_gmail_message = fake_gmail

import uvicorn  # noqa: E402

from app.main import app  # noqa: E402

print(f"[verify] hermetic backend {settings.PROJECT_NAME} on port {os.environ['BACKEND_PORT']}", flush=True)
uvicorn.run(app, host="127.0.0.1", port=int(os.environ["BACKEND_PORT"]), log_level="info")
