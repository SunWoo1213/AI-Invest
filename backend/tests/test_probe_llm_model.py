"""호환 확인 스크립트. 실제 API 대신 OpenAI처럼 답하는 로컬 서버로 스크립트 전체를 돌린다.

이 테스트는 스크립트의 배선(요청을 만들고, 사용량을 모으고, 실패를 기록하고, 키를 가리는 것)을
증명한다. 실제 모델이 이 요청을 받아들이는지는 증명하지 않는다. 가짜 서버의 규칙은 문서를 읽고 정했다.
"""
import json
import os

import pytest
from fake_openai_server import FakeOpenAI, has_tool_result, tool_call

from app.core.config import settings
from scripts import probe_llm_model as probe

GOOD_KEY = "sk-test-GOODKEY1234567890abcdWXYZ"
BAD_KEY = "sk-test-BADKEY0987654321dcbaQRST"
# 모듈의 상수에서 읽지 않고 이름을 적는다. 상수에서 하나가 빠지면 테스트가 실패해야 한다.
REDIRECTING = ("OPENAI_API_BASE", "OPENAI_PROXY", "LANGSMITH_GATEWAY")


def _misbehaving_models(body: dict) -> dict | None:
    """앱이 기대하지 않는 행동을 하는 가짜 모델들. 이름으로 고른다. 그 밖의 모델은 서버의 기본 응답을 받는다."""
    model, tools, answered = body["model"], body.get("tools"), has_tool_result(body)
    if model == "gpt-calls-a-missing-tool" and tools and not answered:
        return {"tool_calls": [tool_call("no_such_tool", {})]}
    if model == "gpt-ignores-tools":
        return {"content": "도구 없이 답합니다."}
    if model == "gpt-searches" and tools and not answered:
        return {"tool_calls": [tool_call("search_tool", {"query": "NVDA"})]}
    if model == "gpt-empty-final-answer" and answered:
        return {"content": ""}
    return None


@pytest.fixture
def fake_openai(monkeypatch):
    server = FakeOpenAI(GOOD_KEY, reply=_misbehaving_models).start()
    # 스크립트가 환경과 설정을 바꾼다. 먼저 monkeypatch로 건드려 두면 테스트가 끝날 때 원래 값으로 돌아온다.
    for name in ("AI_INVEST_SKIP_DOTENV", "DATABASE_URL", "PROJECT_NAME", "API_V1_STR", "SECRET_KEY",
                 "ENABLE_AI_REPORT_GENERATION", "ENABLE_LLM_CHATBOT"):
        monkeypatch.setenv(name, "set-by-test")
    # 개발자 셸의 값이 테스트 요청을 실제 주소로 보내지 않게 한다.
    for name in (*REDIRECTING, "LANGSMITH_TRACING", "LANGCHAIN_TRACING_V2",
                 "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("LANGSMITH_TRACING", "set-by-test")
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "set-by-test")
    monkeypatch.setenv("OPENAI_BASE_URL", server.base_url)
    monkeypatch.setenv("OPENAI_API_KEY", GOOD_KEY)
    monkeypatch.setattr(settings, "OPENAI_API_KEY", None)
    yield server
    server.stop()


def _rows(path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_cases_for_a_non_reasoning_model():
    cases = probe.cases_for("gpt-4o-mini")

    assert [(case.name, case.expected, case.reasoning_effort) for case in cases] == [
        ("앱 조합", probe.EXPECT_SUCCESS, None),
        ("캐시", probe.OBSERVE, None),
    ]
    assert all(case.through_factory for case in cases)


def test_cases_for_reasoning_models_expect_failure_only_where_the_docs_say_so():
    luna = {case.name: case for case in probe.cases_for("gpt-6-luna")}
    mini = {case.name: case for case in probe.cases_for("gpt-5.4-mini")}

    assert luna["앱 조합"].reasoning_effort == "none"
    assert luna["강도 생략 + temperature"].expected == probe.OBSERVE
    assert luna["medium + 도구"].expected == probe.EXPECT_FAILURE
    assert luna["medium + 도구"].send_temperature is False
    assert mini["medium + 도구"].expected == probe.OBSERVE


def test_app_cases_cover_every_call_the_app_makes():
    app_case = probe.cases_for("gpt-6-luna")[0]

    assert app_case.calls == ("plain", "structured_facts", "structured_evaluation", "agent", "chatbot")


def test_models_built_outside_the_factory_stay_on_chat_completions():
    case = next(case for case in probe.cases_for("gpt-6-luna") if not case.through_factory)

    model = probe.build_probe_model("gpt-6-luna", case, 0.2, GOOD_KEY)

    assert model.use_responses_api is False
    assert (model.request_timeout, model.max_retries) == (probe.CALL_TIMEOUT_SECONDS, 0)


def test_exit_code_follows_only_the_calls_that_must_succeed():
    def row(expected, ok):
        return probe.ProbeResult("m", "c", "plain", expected, ok, "", 0.0)

    assert probe.exit_code_for([row(probe.EXPECT_SUCCESS, True), row(probe.OBSERVE, False)]) == probe.EXIT_OK
    assert probe.exit_code_for([row(probe.EXPECT_SUCCESS, True), row(probe.EXPECT_SUCCESS, False)]) == 1
    assert probe.exit_code_for([]) == 1
    assert probe.exit_code_for([row(probe.EXPECT_SUCCESS, True)], skipped_models=("gpt-6-luna",)) == 1


def test_an_expected_failure_counts_only_when_the_request_was_rejected():
    def row(ok, status=None):
        error = None if ok else {"status": status}
        return probe.ProbeResult("m", "c", "agent", probe.EXPECT_FAILURE, ok, "", 0.0, error=error)

    assert probe.surprising(row(False, 400)) is False
    assert probe.surprising(row(False, 429)) is True
    assert probe.surprising(row(False, None)) is True
    assert probe.surprising(row(True)) is True


def test_full_run_against_a_local_server(fake_openai, tmp_path, capsys):
    out = tmp_path / "probe.jsonl"

    code = probe.main(["gpt-4o-mini", "gpt-6-luna", "--jsonl", str(out)])

    rows = _rows(out)
    by_call = {(row["model"], row["case"], row["call"]): row for row in rows}
    assert code == probe.EXIT_OK
    assert len(rows) == 7 + 9
    assert all(row["usage"] for row in rows if row["ok"])
    assert by_call[("gpt-6-luna", "앱 조합", "agent")]["note"] == "도구 왕복 확인"
    assert by_call[("gpt-4o-mini", "앱 조합", "plain")]["response_models"] == ["gpt-4o-mini-2024-07-18"]
    assert by_call[("gpt-4o-mini", "앱 조합", "plain")]["cost_usd"] is not None
    assert by_call[("gpt-6-luna", "앱 조합", "plain")]["system_fingerprints"] == ["fp_fake"]

    rejected = by_call[("gpt-6-luna", "medium + 도구", "agent")]
    assert rejected["ok"] is False
    assert (rejected["error"]["status"], rejected["error"]["param"]) == (400, "reasoning_effort")

    first = by_call[("gpt-6-luna", "캐시", "cache_first")]["usage"]["gpt-6-luna"]
    second = by_call[("gpt-6-luna", "캐시", "cache_second")]["usage"]["gpt-6-luna"]
    assert first["input_token_details"]["cache_creation"] > 0
    assert second["input_token_details"]["cache_read"] > 0
    assert first["input_tokens"] == second["input_tokens"]

    assert {request.path for request in fake_openai.chat_requests} == {"/v1/chat/completions"}
    assert os.environ["AI_INVEST_SKIP_DOTENV"] == "1"
    assert os.environ["DATABASE_URL"].startswith("sqlite")
    assert os.environ["ENABLE_AI_REPORT_GENERATION"] == "false"
    assert os.environ["LANGSMITH_TRACING"] == "false"
    assert os.environ["LANGCHAIN_TRACING_V2"] == "false"

    captured = capsys.readouterr()
    assert "요청을 보내는 주소: http://127.0.0.1" in captured.out
    assert GOOD_KEY not in captured.out + captured.err + out.read_text(encoding="utf-8")


def test_requests_have_the_shapes_the_plan_needs_checked(fake_openai, tmp_path):
    probe.main(["gpt-6-luna", "--jsonl", str(tmp_path / "probe.jsonl")])

    bodies = [request.body for request in fake_openai.chat_requests]
    app_requests = [body for body in bodies if body.get("reasoning_effort") == "none"]
    forced = [body for body in app_requests if isinstance(body.get("tool_choice"), dict)]
    strict = [body for body in app_requests if body.get("response_format", {}).get("type") == "json_schema"]
    assert {body["tool_choice"]["function"]["name"] for body in forced} == {"StructuredFacts", "EvaluationResult"}
    assert all(body["parallel_tool_calls"] is False for body in forced)
    assert strict and all(body["response_format"]["json_schema"]["strict"] is True for body in strict)
    assert any({tool["function"]["name"] for tool in body.get("tools", [])} == {"search_tool", "calculator_tool"}
               for body in app_requests)


def test_a_model_that_ignores_tools_and_schemas_counts_as_failed(fake_openai, tmp_path):
    out = tmp_path / "probe.jsonl"

    code = probe.main(["gpt-ignores-tools", "--jsonl", str(out)])

    app_rows = {row["call"]: row for row in _rows(out) if row["case"] == "앱 조합"}
    assert code == probe.EXIT_FAILED
    assert app_rows["plain"]["ok"] is True
    assert app_rows["agent"]["ok"] is False
    assert app_rows["structured_facts"]["ok"] is False
    assert app_rows["structured_evaluation"]["ok"] is False


def test_a_tool_call_that_ends_in_an_error_is_not_a_round_trip(fake_openai, tmp_path):
    out = tmp_path / "probe.jsonl"

    code = probe.main(["gpt-calls-a-missing-tool", "--jsonl", str(out)])

    agent_row = next(row for row in _rows(out) if row["case"] == "앱 조합" and row["call"] == "agent")
    assert code == probe.EXIT_FAILED
    assert agent_row["ok"] is False


def test_a_tool_round_trip_without_a_final_answer_is_not_a_success(fake_openai, tmp_path):
    out = tmp_path / "probe.jsonl"

    probe.main(["gpt-empty-final-answer", "--jsonl", str(out)])

    agent_row = next(row for row in _rows(out) if row["case"] == "앱 조합" and row["call"] == "agent")
    assert agent_row["ok"] is False
    assert "최종 답" in agent_row["note"]


@pytest.mark.parametrize("name", REDIRECTING)
def test_nothing_is_sent_when_requests_would_go_somewhere_else(fake_openai, monkeypatch, name):
    monkeypatch.setenv(name, "http://127.0.0.1:9")

    assert probe.main(["gpt-4o-mini"]) == probe.EXIT_USAGE
    assert fake_openai.chat_requests == []


def test_a_requested_model_that_was_skipped_fails_the_run(fake_openai, capsys):
    code = probe.main(["gpt-4o-mini", "gpt-no-access"])

    assert code == probe.EXIT_FAILED
    assert "확인하지 못한 모델: gpt-no-access" in capsys.readouterr().out


def test_the_search_tool_never_reaches_the_real_search(fake_openai, monkeypatch):
    from app.services.graph import tools as graph_tools

    class RealSearch:
        def invoke(self, _query):
            raise AssertionError("실제 검색을 불렀다")

    monkeypatch.setattr(graph_tools, "_ddg_search", RealSearch())

    probe.main(["gpt-searches"])

    tool_results = [message["content"] for request in fake_openai.chat_requests for message in request.body["messages"]
                    if message.get("role") == "tool"]
    assert tool_results and all("probe run" in content for content in tool_results)


def test_model_without_access_is_skipped_and_the_run_fails(fake_openai, capsys):
    code = probe.main(["gpt-no-access"])

    assert code == probe.EXIT_FAILED
    assert "접근 불가: HTTP 404 code=model_not_found" in capsys.readouterr().out
    assert fake_openai.chat_requests == []


def test_wrong_key_stops_the_run_without_printing_any_part_of_the_key(fake_openai, monkeypatch, capsys):
    monkeypatch.setenv("OPENAI_API_KEY", BAD_KEY)

    code = probe.main(["gpt-6-luna"])

    captured = capsys.readouterr()
    assert code == probe.EXIT_FAILED
    assert "인증 실패" in captured.err
    assert "BADKEY" not in captured.out + captured.err
    assert "QRST" not in captured.out + captured.err


def test_without_a_key_and_without_a_terminal_nothing_is_sent(fake_openai, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY")
    monkeypatch.setattr("sys.stdin.isatty", lambda: False)

    assert probe.main(["gpt-6-luna"]) == probe.EXIT_USAGE
    assert fake_openai.chat_requests == []


def test_a_python_without_the_packages_is_reported_before_the_key_is_asked_for(fake_openai, monkeypatch, capsys):
    # 2026-12-21 첫 실제 실행: 패키지가 없는 Python에서 키를 입력한 뒤에야 ModuleNotFoundError가 났다.
    monkeypatch.delenv("OPENAI_API_KEY")
    monkeypatch.setattr(probe, "REQUIRED_PACKAGES", ("openai", "a_package_that_is_not_installed"))
    monkeypatch.setattr("getpass.getpass", lambda *_args: pytest.fail("키를 물었다"))
    monkeypatch.setattr("sys.stdin.isatty", lambda: True)

    assert probe.main(["gpt-6-luna"]) == probe.EXIT_USAGE
    assert "a_package_that_is_not_installed" in capsys.readouterr().err
    assert fake_openai.chat_requests == []


def test_settings_and_search_tool_are_put_back_after_a_run(fake_openai):
    from app.services.graph import tools as graph_tools

    search_before = graph_tools._ddg_search
    probe.main(["gpt-4o-mini"])

    assert settings.OPENAI_API_KEY is None
    assert graph_tools._ddg_search is search_before
