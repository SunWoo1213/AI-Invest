import os

import pytest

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
