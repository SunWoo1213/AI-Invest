"""What every Settings field must be in a verification instance.

Every field of app.core.config.Settings has exactly one rule here. A field with no rule fails
backend/tests/test_verify_skill_contract.py, so a new setting cannot reach the instance unreviewed.
serve_backend.py checks the rules against the live settings before it starts the app.
This file imports nothing from the app, so the test can load it by path.
"""

EMPTY = "empty"      # env.sh exports it empty: a credential or an external endpoint
PER_RUN = "per-run"  # env.sh computes it for this instance
DEFAULT = "default"  # nothing may set it: it must equal the default in config.py


def equals(value):
    return ("equals", value)


RULES = {
    "PROJECT_NAME": PER_RUN,
    "API_V1_STR": equals("/api"),
    "DATABASE_URL": PER_RUN,
    "POSTGRES_URL": EMPTY,
    "POSTGRES_URL_NON_POOLING": EMPTY,
    "OPENAI_API_KEY": EMPTY,
    "FRED_API_KEY": EMPTY,
    "ECOS_API_KEY": EMPTY,
    "FMP_API_KEY": EMPTY,
    "FINNHUB_API_KEY": EMPTY,
    "COINGECKO_DEMO_API_KEY": EMPTY,
    "DATA_GO_KR_API_KEY": EMPTY,
    "GOOGLE_CLIENT_ID": EMPTY,
    "ENVIRONMENT": equals("development"),
    "BACKEND_CORS_ORIGINS": EMPTY,
    "BACKEND_CORS_ORIGIN_REGEX": EMPTY,
    "LOCAL_CORS_ORIGINS": PER_RUN,
    "ENABLE_DB_SCHEMA_BOOTSTRAP": equals(True),
    "SQLALCHEMY_ECHO": DEFAULT,
    "DB_POOL_PRE_PING": DEFAULT,
    "DB_PREPARED_STATEMENT_CACHE_SIZE": DEFAULT,
    "SECRET_KEY": PER_RUN,
    "ALGORITHM": DEFAULT,
    "ACCESS_TOKEN_EXPIRE_MINUTES": DEFAULT,
    # Warm-up fills the price/news cache the UI reads. With no live tickers it uses demo data only.
    "ENABLE_MARKET_WARMUP": equals(True),
    "ENABLE_SCHEDULER": equals(False),
    "MARKET_PRICES_REFRESH_MINUTES": DEFAULT,
    "MARKET_NEWS_REFRESH_MINUTES": DEFAULT,
    "MARKET_LATEST_CONTEXT_TTL_MINUTES": DEFAULT,
    "MARKET_LIVE_TICKERS": equals("VERIFY_NONE"),
    "MARKET_PRICE_FETCH_TIMEOUT_SECONDS": DEFAULT,
    "MARKET_NEWS_FETCH_TIMEOUT_SECONDS": DEFAULT,
    "DATA_GO_KR_FETCH_TIMEOUT_SECONDS": DEFAULT,
    "DATA_GO_KR_MAX_CONCURRENCY": DEFAULT,
    "FMP_FETCH_TIMEOUT_SECONDS": DEFAULT,
    "FMP_DAILY_CALL_BUDGET": DEFAULT,
    "ENABLE_AI_REPORT_GENERATION": equals(False),
    "REPORT_SCHEDULER_INTERVAL_HOURS": DEFAULT,
    "REPORT_SCHEDULER_STARTUP_DELAY_SECONDS": DEFAULT,
    "REPORT_SCHEDULER_MAX_REPORTS_PER_RUN": DEFAULT,
    "REPORT_SCHEDULER_ASSET_COOLDOWN_HOURS": DEFAULT,
    "REPORT_SCHEDULER_TARGET_TICKERS": DEFAULT,
    "ENABLE_REPORT_EVALUATOR": equals(False),
    "REPORT_MAX_REVISIONS": DEFAULT,
    "REPORT_LLM_MODEL": DEFAULT,
    "REPORT_LLM_REASONING_EFFORT": DEFAULT,
    "ENABLE_LLM_CHATBOT": equals(False),
    "CHATBOT_LLM_MODEL": DEFAULT,
    "CHATBOT_LLM_REASONING_EFFORT": DEFAULT,
    "CHATBOT_HISTORY_MAX_TURNS": DEFAULT,
    "CHATBOT_LLM_TIMEOUT_SECONDS": DEFAULT,
    "CHATBOT_GROUNDING_GUARD": DEFAULT,
    "PAYMENT_PROVIDER": equals("mock"),
    "PAYMENT_WEBHOOK_SECRET": EMPTY,
    "PAYMENT_PLUS_PLAN_ID": EMPTY,
    "PAYMENT_PRO_PLAN_ID": EMPTY,
    "TOSS_API_BASE_URL": DEFAULT,
    "TOSS_CLIENT_KEY": EMPTY,
    "TOSS_SECRET_KEY": EMPTY,
    "TOSS_PLUS_AMOUNT_KRW": DEFAULT,
    "TOSS_PRO_AMOUNT_KRW": DEFAULT,
    "TOSS_BILLING_SUCCESS_URL": DEFAULT,
    "TOSS_BILLING_FAIL_URL": DEFAULT,
    "ENABLE_NOTIFICATION_SCHEDULER": equals(False),
    "NOTIFICATION_EVALUATION_INTERVAL_MINUTES": DEFAULT,
    "NOTIFICATION_DELIVERY_INTERVAL_MINUTES": DEFAULT,
    "NOTIFICATION_DIGEST_SEND_TIMES": DEFAULT,
    "NOTIFICATION_TIMEZONE": DEFAULT,
    "NOTIFICATION_DIGEST_MAX_ASSETS": DEFAULT,
    "NOTIFICATION_DEFAULT_PRICE_THRESHOLD_PERCENT": DEFAULT,
    "NOTIFICATION_DEFAULT_COOLDOWN_MINUTES": DEFAULT,
    "FRONTEND_BASE_URL": PER_RUN,
    "TELEGRAM_BOT_TOKEN": EMPTY,
    "TELEGRAM_WEBHOOK_SECRET": EMPTY,
    "EMAIL_PROVIDER": EMPTY,
    "EMAIL_FROM_ADDRESS": EMPTY,
    "GMAIL_CLIENT_ID": EMPTY,
    "GMAIL_CLIENT_SECRET": EMPTY,
    "GMAIL_REFRESH_TOKEN": EMPTY,
}

# env.sh exports these too. They are not Settings fields: the app or a library reads them from the environment.
NON_SETTINGS_EXPORTS = {
    "AI_INVEST_SKIP_DOTENV",   # config.py: do not read the repo-root .env
    "OPENAI_BASE_URL",         # openai SDK: a closed local port, so a stray call cannot leave the machine
    "LANGCHAIN_TRACING_V2",    # langchain: no trace upload
    "LANGSMITH_TRACING",       # langsmith: no trace upload
    "BACKEND_URL",             # helpers
    "FRONTEND_URL",            # helpers
    "FAKE_DELIVERY_LOG",       # serve_backend.py
}


def violations(settings, model_fields) -> list[str]:
    """Names of the settings that break their rule. Names only: a value may be a secret."""
    bad = [name for name in model_fields if name not in RULES]
    for name, rule in RULES.items():
        if name not in model_fields:
            bad.append(name)
            continue
        value = getattr(settings, name)
        if rule == EMPTY:
            ok = not value
        elif rule == DEFAULT:
            ok = value == model_fields[name].default
        elif rule == PER_RUN:
            ok = bool(value)
        else:
            ok = value == rule[1]
        if not ok:
            bad.append(name)
    return bad
