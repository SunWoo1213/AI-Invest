"""OpenAI를 직접 부르는 측정 스크립트들이 함께 쓰는 준비 단계.

환경을 읽고, 요청이 다른 곳으로 새지 않는지 보고, 키를 받고, 앱 설정을 운영 값에서 떼어 내고,
오류 문장에서 키를 지운다. 한 스크립트에서 고친 것이 다른 스크립트에도 걸리도록 한 곳에 둔다.

이 모듈이 스크립트에서 환경변수를 읽고 쓰는 유일한 곳이다.
"""

from __future__ import annotations

import getpass
import importlib.util
import os
import re
import sys
from typing import Any

from app.core.log_sanitizer import redact_secrets

OPENAI_DEFAULT_BASE_URL = "https://api.openai.com/v1"
# 요청을 출력한 주소가 아닌 곳으로 보내는 환경변수. 하나라도 있으면 실행하지 않는다.
# langchain이 읽는다: LANGSMITH_GATEWAY는 키를 그대로 실어 게이트웨이로 보낸다.
REDIRECTING_ENV_NAMES = ("OPENAI_API_BASE", "OPENAI_PROXY", "LANGSMITH_GATEWAY")

_KEY_SHAPED = re.compile(r"sk-[\w*.\-]+")


def missing_packages(required: tuple[str, ...]) -> list[str]:
    """이 Python에 없는 패키지. 키를 묻기 전에 확인한다."""
    return [name for name in required if importlib.util.find_spec(name) is None]


def print_install_hint(missing: list[str], script_module: str) -> None:
    print(f"이 Python에 {', '.join(missing)} 패키지가 없다. backend의 가상환경으로 실행한다:", file=sys.stderr)
    print("  uv venv --python 3.12 .venv", file=sys.stderr)
    print("  uv pip install --python .venv/bin/python -r requirements.txt -r requirements-dev.txt", file=sys.stderr)
    print(f"  .venv/bin/python -m {script_module}", file=sys.stderr)


def read_environment() -> tuple[str | None, str, list[str]]:
    """(API 키, 요청을 보내는 주소, 주소를 바꾸는 다른 변수들)"""
    environ = os.environ
    redirecting = [name for name in REDIRECTING_ENV_NAMES if environ.get(name)]
    return environ.get("OPENAI_API_KEY"), environ.get("OPENAI_BASE_URL") or OPENAI_DEFAULT_BASE_URL, redirecting


def print_redirect_refusal(redirecting: list[str]) -> None:
    names = ", ".join(redirecting)
    print(f"환경변수 {names}가 설정돼 있다. 요청과 키가 다른 곳으로 갈 수 있어 실행하지 않는다.", file=sys.stderr)
    print("주소를 바꾸려면 OPENAI_BASE_URL만 쓴다.", file=sys.stderr)


def ask_for_api_key() -> str | None:
    """터미널에서 키를 받는다. 입력이 화면과 셸 기록에 남지 않는다. 받지 못하면 이유를 찍고 None."""
    if not sys.stdin.isatty():
        print("OPENAI_API_KEY가 없다. 환경변수로 주거나 터미널에서 실행해 입력한다.", file=sys.stderr)
        return None
    api_key = getpass.getpass("OPENAI_API_KEY (입력은 보이지 않는다): ").strip()
    if not api_key:
        print("키를 입력하지 않았다.", file=sys.stderr)
        return None
    return api_key


def isolate_app_settings() -> None:
    """앱 설정이 운영 값을 읽지 않게 한다. 앱 모듈을 import하기 전에 부른다.

    셸에 실제 값이 있어도 덮어쓴다. 이 프로세스의 DB 주소는 늘 아래 더미 값이다.
    모델은 스크립트가 정하므로 모델 설정과 기능 스위치는 쓰지 않는다. 꺼 두면 셸에 남은
    REPORT_LLM_MODEL 같은 값이 설정 검증에 걸려 import가 실패하는 일이 없다.
    """
    os.environ.update(
        {
            "AI_INVEST_SKIP_DOTENV": "1",
            "DATABASE_URL": "sqlite+aiosqlite:///./llm-script-not-used.db",
            "PROJECT_NAME": "llm-script",
            "API_V1_STR": "/api/v1",
            "SECRET_KEY": "llm-script-only-not-a-real-secret-0123456789abcdef",
            "ENABLE_AI_REPORT_GENERATION": "false",
            "ENABLE_LLM_CHATBOT": "false",
            # 셸에 추적이 켜져 있으면 프롬프트가 LangSmith로 나간다.
            "LANGSMITH_TRACING": "false",
            "LANGCHAIN_TRACING_V2": "false",
        }
    )


def sanitize(text: object, api_key: str) -> str:
    """오류 문장에서 키를 지운다. 일부만 가려진 키(sk-ab***yz)도 지운다."""
    return _KEY_SHAPED.sub("sk-***", redact_secrets(text, [api_key]))


def describe_error(exc: BaseException, api_key: str) -> dict[str, Any]:
    status = getattr(exc, "status_code", None)
    info: dict[str, Any] = {
        "type": type(exc).__name__,
        "status": status,
        "code": getattr(exc, "code", None),
        "param": getattr(exc, "param", None),
    }
    if status == 401:
        # 인증 실패 문장에는 키의 일부가 섞일 수 있다. 원문을 쓰지 않는다.
        info["message"] = "인증 실패: API 키를 확인한다"
    elif status in (None, 400):
        # 400은 "무엇을 받아들이지 않는가"가 측정의 답이다. HTTP가 아닌 실패(파싱 등)도 문장이 있어야 읽힌다.
        info["message"] = sanitize(getattr(exc, "message", None) or exc, api_key)[:300]
    else:
        info["message"] = ""
    return info
