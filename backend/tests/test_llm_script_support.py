"""측정 스크립트들의 공용 준비 단계. 스크립트 전체를 돌리는 확인은 각 스크립트의 테스트에 있다."""
import pytest

from scripts import llm_script_support as support

GOOD_KEY = "sk-test-GOODKEY1234567890abcdWXYZ"
BAD_KEY = "sk-test-BADKEY0987654321dcbaQRST"
# 모듈의 상수에서 읽지 않고 이름을 적는다. 상수에서 하나가 빠지면 테스트가 실패해야 한다.
REDIRECTING = ["OPENAI_API_BASE", "OPENAI_PROXY", "LANGSMITH_GATEWAY"]


def test_sanitize_removes_whole_and_partly_masked_keys():
    text = f"Incorrect API key provided: sk-test-B****QRST. full={BAD_KEY}"

    cleaned = support.sanitize(text, BAD_KEY)

    assert "QRST" not in cleaned
    assert "sk-test" not in cleaned


def test_sanitize_removes_a_key_that_does_not_look_like_an_openai_key():
    # 호환 서버나 프록시의 키는 sk-로 시작하지 않을 수 있다. 모양이 아니라 받은 키 자체로도 지운다.
    key = "proxy-key-7f3a9c2e5b1d4068"

    cleaned = support.sanitize(f"Connection to http://127.0.0.1:9 refused (key={key}) {key}", key)

    assert key not in cleaned
    assert "7f3a9c2e5b1d4068" not in cleaned


def test_authentication_errors_never_show_the_server_message():
    class Unauthorized(Exception):
        status_code = 401
        code = "invalid_api_key"
        param = None
        message = "Incorrect API key provided: sk-test-B****QRST."

    info = support.describe_error(Unauthorized(), BAD_KEY)

    assert info["status"] == 401
    assert info["message"] == "인증 실패: API 키를 확인한다"


def test_error_messages_are_kept_only_where_they_answer_the_question():
    class ApiError(Exception):
        code = param = None
        message = "server text"

        def __init__(self, status_code):
            self.status_code = status_code

    assert support.describe_error(ApiError(400), GOOD_KEY)["message"] == "server text"
    assert support.describe_error(ApiError(429), GOOD_KEY)["message"] == ""
    assert "boom" in support.describe_error(ValueError("boom"), GOOD_KEY)["message"]


def test_missing_packages_names_only_what_this_python_lacks():
    assert support.missing_packages(("json", "a_package_that_is_not_installed")) == [
        "a_package_that_is_not_installed"
    ]


@pytest.mark.parametrize("base_url", [None, ""])
def test_requests_go_to_openai_unless_a_base_url_is_given(monkeypatch, base_url):
    for name in REDIRECTING:
        monkeypatch.delenv(name, raising=False)
    if base_url is None:
        monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    else:
        monkeypatch.setenv("OPENAI_BASE_URL", base_url)
    monkeypatch.setenv("OPENAI_API_KEY", GOOD_KEY)

    assert support.read_environment() == (GOOD_KEY, support.OPENAI_DEFAULT_BASE_URL, [])


def test_every_redirecting_variable_is_reported(monkeypatch):
    for name in REDIRECTING:
        monkeypatch.setenv(name, "http://127.0.0.1:9")

    assert support.read_environment()[2] == REDIRECTING


@pytest.mark.parametrize(("typed", "expected"), [(f"  {GOOD_KEY}\n", GOOD_KEY), ("   ", None)])
def test_a_typed_key_is_trimmed_and_a_blank_one_is_refused(monkeypatch, capsys, typed, expected):
    monkeypatch.setattr("sys.stdin.isatty", lambda: True)
    monkeypatch.setattr("getpass.getpass", lambda *_args: typed)

    assert support.ask_for_api_key() == expected
    assert ("키를 입력하지 않았다" in capsys.readouterr().err) is (expected is None)
