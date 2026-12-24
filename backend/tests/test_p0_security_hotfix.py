"""P0 보안 수정 회귀 테스트 (docs/harness/records/project/p0-security-hotfix-plan-2026-12-18.md)."""

import httpx
import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from app import main
from app.core.cache import market_cache
from app.core.config import Settings
from app.core.log_sanitizer import error_label
from app.services import external_api_service, market_service
from app.services.graph import tools as graph_tools

FAKE_KEY = "FAKEKEY1234567890"


def _settings(**overrides) -> Settings:
    values = {
        "_env_file": None,
        "PROJECT_NAME": "t",
        "API_V1_STR": "/api/v1",
        "DATABASE_URL": "sqlite+aiosqlite:///./t.db",
    }
    values.update(overrides)
    return Settings(**values)


def _http_error(status_code: int) -> httpx.HTTPStatusError:
    request = httpx.Request("GET", f"https://provider.example/x?apikey={FAKE_KEY}")
    response = httpx.Response(status_code, request=request)
    return httpx.HTTPStatusError(f"failed for url '{request.url}'", request=request, response=response)


# M-01 ------------------------------------------------------------------------

def test_error_label_never_contains_request_url():
    assert error_label(_http_error(402)) == "HTTP 402"
    assert error_label(httpx.ReadTimeout("timed out")) == "timeout"
    assert FAKE_KEY not in error_label(_http_error(500))


@pytest.mark.asyncio
async def test_provider_failure_reason_does_not_carry_api_key(monkeypatch):
    monkeypatch.setattr(external_api_service, "FMP_API_KEY", FAKE_KEY)

    class FailingClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return False

        async def get(self, url, **kwargs):
            raise _http_error(402)

    monkeypatch.setattr(external_api_service.httpx, "AsyncClient", FailingClient)

    payload = await external_api_service.fetch_fmp_financials_structured("NVDA")

    assert payload["status"] == "failed"
    assert FAKE_KEY not in str(payload)
    assert "HTTP 402" in payload["limitations"][0]


# M-03, M-10 ------------------------------------------------------------------

@pytest.mark.asyncio
async def test_mock_latest_context_is_not_cached(monkeypatch):
    monkeypatch.setattr(market_service, "is_live_market_ticker", lambda ticker: False)
    bucket = market_cache.setdefault("latest_context", {})
    before = len(bucket)

    for index in range(5):
        await market_service.fetch_latest_asset_context(f"RANDOM{index}")

    assert len(bucket) == before


@pytest.mark.asyncio
async def test_latest_context_failure_status_hides_exception_text(monkeypatch):
    monkeypatch.setattr(market_service, "is_live_market_ticker", lambda ticker: True)

    async def failing_fetch(symbol):
        raise _http_error(429)

    monkeypatch.setattr(market_service, "fetch_latest_provider_context", failing_fetch)
    market_cache.setdefault("latest_context", {}).pop("NVDA", None)

    payload = await market_service.fetch_latest_asset_context("NVDA")

    assert payload["source_status"] == "failed: HTTP 429"
    market_cache["latest_context"].pop("NVDA", None)


@pytest.mark.asyncio
async def test_latest_context_route_rejects_a_ticker_outside_the_catalogue():
    async with AsyncClient(transport=ASGITransport(app=main.app), base_url="http://test") as client:
        too_long = await client.get("/api/market/latest-context/" + "A" * 21)
        bad_chars = await client.get("/api/market/latest-context/a%20b")

    assert too_long.status_code == 404
    assert bad_chars.status_code == 404


# R-04 ------------------------------------------------------------------------

@pytest.mark.parametrize(
    "expression, expected",
    [("150 * 1.2", "180.0"), ("(2 + 3) * -4", "-20"), ("10 / 4", "2.5")],
)
def test_calculator_handles_arithmetic(expression, expected):
    assert graph_tools.calculator_tool.invoke(expression) == expected


@pytest.mark.parametrize(
    "expression",
    ["9**9**9", "__import__('os')", "2 ** 10", "1/0", "A" * 201],
)
def test_calculator_refuses_unsafe_or_invalid_input(expression):
    assert graph_tools.calculator_tool.invoke(expression).startswith("Error")


# C-01, C-16 ------------------------------------------------------------------

def test_environment_defaults_to_production_and_requires_secret_key():
    with pytest.raises(ValidationError, match="SECRET_KEY is required"):
        _settings(SECRET_KEY="")


def test_development_mode_must_be_explicit():
    settings = _settings(ENVIRONMENT="development", SECRET_KEY="")

    assert settings.SECRET_KEY
    assert "http://localhost:5173" in settings.cors_origins()


def test_local_cors_origins_are_excluded_outside_development():
    settings = _settings(SECRET_KEY="x" * 40, BACKEND_CORS_ORIGINS="https://app.example")

    assert settings.cors_origins() == ["https://app.example"]


# C-06 ------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_db_check_does_not_expose_database_target():
    class FakeResult:
        def scalar(self):
            return 1

    class FakeSession:
        async def execute(self, statement):
            return FakeResult()

    response = await main.db_check(db=FakeSession())

    assert response == {"status": "db_connected"}
