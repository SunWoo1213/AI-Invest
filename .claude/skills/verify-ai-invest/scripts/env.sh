# Sourced by every helper. Defines paths and the hermetic environment for one verification instance.
# Never put real secrets here. Every external credential is forced empty so a repo-root .env cannot leak in.

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_ROOT="$(cd "$SKILL_DIR/../../.." && pwd)"

: "${VERIFY_ROOT:?Set VERIFY_ROOT to <your session scratchpad>/verify before running verify-ai-invest helpers}"
RUN_DIR="$VERIFY_ROOT/run"
STATE_FILE="$RUN_DIR/state.env"
EVIDENCE_ROOT="$VERIFY_ROOT/evidence"
TOOLS_VENV="$VERIFY_ROOT/.tools-venv"
TOOLS_PY="$TOOLS_VENV/bin/python"

if [ -z "${VERIFY_PY:-}" ]; then
  if [ -x "$REPO_ROOT/backend/.venv/bin/python" ]; then
    VERIFY_PY="$REPO_ROOT/backend/.venv/bin/python"
  else
    VERIFY_PY="$(command -v python3)"
  fi
fi

[ -f "$STATE_FILE" ] && . "$STATE_FILE"

if [ -n "${RUN_ID:-}" ]; then
  export ENVIRONMENT=development
  export PROJECT_NAME="VerifyAIInvest-$RUN_ID"
  export API_V1_STR=/api
  export DATABASE_URL="sqlite+aiosqlite:///$RUN_DIR/app.db"
  export SECRET_KEY="$(cat "$RUN_DIR/secret_key")"
  export ENABLE_DB_SCHEMA_BOOTSTRAP=true

  export ENABLE_SCHEDULER=false ENABLE_NOTIFICATION_SCHEDULER=false ENABLE_BILLING_SCHEDULER=false
  export ENABLE_AI_REPORT_GENERATION=false ENABLE_REPORT_EVALUATOR=false
  export ENABLE_LLM_REPORT_CRITICS=false ENABLE_LLM_CHATBOT=false
  # Warm-up fills the price/news cache the UI reads. With no live tickers it uses demo data only, no network.
  export ENABLE_MARKET_WARMUP=true ENABLE_STOOQ_FALLBACK=false
  export MARKET_LIVE_TICKERS=VERIFY_NONE
  export LANGCHAIN_TRACING_V2=false LANGSMITH_TRACING=false

  export OPENAI_API_KEY= OPENAI_BASE_URL=http://127.0.0.1:9
  export ALPHA_VANTAGE_API_KEY= FRED_API_KEY= ECOS_API_KEY= FMP_API_KEY= FINNHUB_API_KEY=
  export COINGECKO_DEMO_API_KEY= DATA_GO_KR_API_KEY= STOOQ_API_KEY= GOOGLE_CLIENT_ID=
  export TELEGRAM_BOT_TOKEN= TELEGRAM_WEBHOOK_SECRET=
  export EMAIL_PROVIDER= EMAIL_FROM_ADDRESS= GMAIL_CLIENT_ID= GMAIL_CLIENT_SECRET= GMAIL_REFRESH_TOKEN=
  export PAYMENT_PROVIDER=mock TOSS_CLIENT_KEY= TOSS_SECRET_KEY= PAYMENT_WEBHOOK_SECRET=
  export PAYMENT_PLUS_PLAN_ID= PAYMENT_PRO_PLAN_ID=
  export POSTGRES_URL= POSTGRES_URL_NON_POOLING=

  export BACKEND_CORS_ORIGINS= BACKEND_CORS_ORIGIN_REGEX=
  export LOCAL_CORS_ORIGINS="http://127.0.0.1:$FRONTEND_PORT,http://localhost:$FRONTEND_PORT"
  export FRONTEND_BASE_URL="http://127.0.0.1:$FRONTEND_PORT"
  export BACKEND_URL="http://127.0.0.1:$BACKEND_PORT"
  export FRONTEND_URL="http://127.0.0.1:$FRONTEND_PORT"
  export FAKE_DELIVERY_LOG="$RUN_DIR/fake_deliveries.jsonl"
fi
