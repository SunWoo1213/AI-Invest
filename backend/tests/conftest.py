import os

# app을 import하기 전에 둔다. 테스트는 저장소 루트 .env를 읽지 않고, 필수 설정이 없으면 아래 더미 값으로 돈다.
os.environ["AI_INVEST_SKIP_DOTENV"] = "1"
for _name, _value in {
    "DATABASE_URL": "sqlite+aiosqlite:///./ci.db",
    "PROJECT_NAME": "ci",
    "API_V1_STR": "/api/v1",
    "SECRET_KEY": "ci-only-not-a-real-secret-0123456789abcdef",
}.items():
    os.environ.setdefault(_name, _value)

import pytest  # noqa: E402

# 셸에 남아 있는 값이 Settings 기본값 테스트로 새지 않게 한다.
LEAKY_ENV_VARS = ("ENVIRONMENT", "ENABLE_AI_REPORT_GENERATION")


@pytest.fixture(autouse=True)
def _isolate_settings_env(monkeypatch):
    for name in LEAKY_ENV_VARS:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def postgres_url() -> str:
    url = os.environ.get("TEST_POSTGRES_URL")
    if url:
        return url
    if os.environ.get("CI"):
        pytest.fail("TEST_POSTGRES_URL is not set in CI; the postgres tests would be silently skipped.")
    pytest.skip("TEST_POSTGRES_URL is not set")
