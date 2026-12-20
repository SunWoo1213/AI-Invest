"""Start the FastAPI backend for verification.

Refuses to start unless every setting matches its rule in hermetic.py (LLM, schedulers and
external delivery off, credentials empty, everything else at its default),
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

from hermetic import violations as rule_violations  # noqa: E402

violations = rule_violations(settings, type(settings).model_fields)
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
