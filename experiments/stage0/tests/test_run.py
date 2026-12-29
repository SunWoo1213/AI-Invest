import json

import anthropic
import httpx2
import openai
import pytest

import dry
import run
from callers import Reply
from plan import Call, cost_usd, input_bound, plan_calls
from schemas import Verdict
from tables import load_answer_key
from tests.test_checks import OVERLAP_KEY, key_with

SECRET = "sk-test-NOT-A-REAL-KEY-12345"


def test_plan_has_ninety_calls():
    calls = plan_calls(["a", "b", "c"])
    assert len(calls) == 90
    assert sum(1 for c in calls if c.task == "a") == 6
    assert sum(1 for c in calls if c.task == "b") == 8
    assert sum(1 for c in calls if c.task == "b_plain") == 4
    assert sum(1 for c in calls if c.task == "c") == 72


def test_real_run_needs_spend_flag(tmp_path, capsys):
    assert run.main(["--out", str(tmp_path)]) == 2
    assert "--spend" in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


def test_real_run_without_keys_stops_with_a_clear_message(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert run.main(["--spend", "--out", str(tmp_path)]) == 2
    out = capsys.readouterr().out
    assert "ANTHROPIC_API_KEY, OPENAI_API_KEY" in out
    assert "Traceback" not in out
    assert list(tmp_path.iterdir()) == []


def test_dry_run_writes_a_complete_blinded_run_folder(tmp_path):
    assert run.main(["--dry-run", "--out", str(tmp_path), "--seed", "7"]) == 0
    [folder] = list(tmp_path.iterdir())
    assert folder.name.endswith("-dry")
    assert len(list((folder / "calls").iterdir())) == 90
    review = (folder / "review.md").read_text(encoding="utf-8")
    answers = (folder / "answers.md").read_text(encoding="utf-8")
    for model in ("gpt-6", "claude-"):
        assert model not in review
        assert model in answers
    assert "번호 없이 쓴 글" not in review
    assert "번호 없이 쓴 글" in answers
    assert "번호를 달고 쓴 글" in answers
    summary = (folder / "summary.md").read_text(encoding="utf-8")
    assert "호출: 90 / 90" in summary
    assert "enum_case_fixed: 3번" in summary
    assert "못 미침" not in summary
    assert "## 답지를 다시 볼 칸" in summary
    assert "- 모든 모델의 판정 가운데 5개 이상이 답지와 다른 칸: 없음" in summary
    record = json.loads(next((folder / "calls").iterdir()).read_text(encoding="utf-8"))
    assert set(record["request"]) == {"model", "instructions", "input", "answer_shape"}


def test_one_task_only(tmp_path):
    assert run.main(["--dry-run", "--task", "a", "--out", str(tmp_path)]) == 0
    [folder] = list(tmp_path.iterdir())
    assert len(list((folder / "calls").iterdir())) == 6


def test_spend_cap_stops_before_the_call_that_could_cross_it(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "SPEND_CAP_USD", 0.05)
    assert run.main(["--dry-run", "--task", "a", "--out", str(tmp_path)]) == 3
    [folder] = list(tmp_path.iterdir())
    summary = (folder / "summary.md").read_text(encoding="utf-8")
    assert "상한 0.05달러를 넘는다" in summary
    assert len(list((folder / "calls").iterdir())) < 6


def backend_with(handler):
    http = httpx2.Client(transport=httpx2.MockTransport(handler))
    backend = object.__new__(run.RealBackend)
    backend.clients = {
        "openai": openai.OpenAI(api_key=SECRET, http_client=http, max_retries=0),
        "anthropic": anthropic.Anthropic(api_key=SECRET, http_client=http, max_retries=0),
    }
    return backend


def test_rejected_key_stops_without_showing_the_key():
    def handler(request):
        return httpx2.Response(401, json={"error": {"message": f"Incorrect API key provided: {SECRET}",
                                                    "type": "invalid_request_error"}})

    with pytest.raises(run.StopRun) as stopped:
        backend_with(handler).check_models({"gpt-6-luna"})
    assert SECRET not in str(stopped.value)
    assert "AuthenticationError:401" in str(stopped.value)


def test_missing_model_stops_the_run():
    def handler(request):
        return httpx2.Response(404, json={"type": "error", "error": {"type": "not_found_error", "message": "no"}})

    with pytest.raises(run.StopRun, match="claude-sonnet-5-6을 찾지 못했다"):
        backend_with(handler).check_models({"claude-sonnet-5-6"})


def test_server_error_is_recorded_as_api_error():
    def handler(request):
        return httpx2.Response(500, json={"error": {"message": "boom"}})

    reply = backend_with(handler).ask(Call("c", "samsung", "gpt-6-luna", variant="clean", run=1), "규칙", "입력")
    assert (reply.failure, reply.stop) == ("api_error", "InternalServerError:500")


def test_dry_run_and_spend_together_are_refused(tmp_path, capsys):
    assert run.main(["--dry-run", "--spend", "--out", str(tmp_path)]) == 2
    assert list(tmp_path.iterdir()) == []


def test_failed_self_check_stops_before_any_call(tmp_path, capsys, monkeypatch, tables):
    defect = next(d for d in tables["ust10y"].defects if d["criterion"] == "J3")
    defect["easy"]["with"][0]["text"] = "오늘 금리는 오르는 흐름에 들어섰고 이 흐름은 이어질 수 있습니다."
    monkeypatch.setattr(run, "load_tables", lambda: tables)
    assert run.main(["--dry-run", "--out", str(tmp_path)]) == 1
    assert "ust10y J3: easy: relative_days" in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


def test_broken_answer_key_stops_before_any_call(tmp_path, capsys, monkeypatch):
    def broken():
        raise ValueError("samsung J2 J2: 심은 기준의 답은 fail이어야 한다")

    monkeypatch.setattr(run, "load_answer_key", broken)
    assert run.main(["--dry-run", "--out", str(tmp_path)]) == 1
    assert "심은 기준의 답은 fail이어야 한다" in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


def replying(monkeypatch, **fields):
    def ask(self, call, instructions, user_input):
        reply = dry.dry_reply(call)
        return Reply(**{**reply.__dict__, **fields})

    monkeypatch.setattr(run.DryBackend, "ask", ask)


def test_reply_reporting_more_input_than_the_bound_stops_right_after_that_call(tmp_path, monkeypatch):
    replying(monkeypatch, input_tokens=1_000_000)
    assert run.main(["--dry-run", "--out", str(tmp_path)]) == 3
    [folder] = list(tmp_path.iterdir())
    assert len(list((folder / "calls").iterdir())) == 1
    summary = (folder / "summary.md").read_text(encoding="utf-8")
    assert "1번째 호출의 응답이 들어간 토큰 1000000개를 보고했다" in summary


def test_reply_reporting_exactly_the_bound_does_not_stop(tmp_path, monkeypatch):
    def ask(self, call, instructions, user_input):
        reply = dry.dry_reply(call)
        return Reply(**{**reply.__dict__, "input_tokens": input_bound(call, instructions, user_input)})

    monkeypatch.setattr(run.DryBackend, "ask", ask)
    assert run.main(["--dry-run", "--task", "a", "--out", str(tmp_path)]) == 0


def test_spend_adds_up_and_stops_only_when_it_would_cross_the_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "cost_usd", lambda model, input_tokens, output_tokens: 1.0)
    monkeypatch.setattr(run, "worst_case_cost", lambda call, input_tokens: 1.0)
    assert run.main(["--dry-run", "--task", "a", "--out", str(tmp_path)]) == 3
    [folder] = list(tmp_path.iterdir())
    assert len(list((folder / "calls").iterdir())) == 3
    summary = (folder / "summary.md").read_text(encoding="utf-8")
    assert "4번째 호출 전에 쓴 돈 3.0000달러에 이 호출의 최악 비용 1.0000달러를 더하면 상한 3.0달러를 넘는다" in summary


def editor_call():
    return Call("c", "samsung", "gpt-6-luna", variant="J2", run=1)


def one_record(tables, reply):
    class Fixed:
        def ask(self, call, instructions, user_input):
            return reply

    return run.run_one(1, editor_call(), ("규칙", "입력"), Fixed(), tables, load_answer_key(), "dry")


def test_call_cost_counts_input_and_output_tokens(tables):
    reply = Reply('{"J1": "pass", "J2": "fail", "J3": "pass", "J4": "pass", "J5": "pass"}', "end_turn", None,
                  1_000_000, 1_000_000, None)
    record = one_record(tables, reply)
    model = editor_call().model
    assert record["cost_usd"] == pytest.approx(cost_usd(model, 1_000_000, 0) + cost_usd(model, 0, 1_000_000))


def test_empty_reply_is_a_schema_mismatch(tables):
    record = one_record(tables, Reply(None, "end_turn", None, 10, 0, None))
    assert record["reply"]["failure"] == "schema_mismatch"
    assert record["answer"] is None


def test_editor_matches_follow_the_key(tables):
    answer = Verdict(J1="fail", J2="fail", J3="pass", J4="pass", J5="pass")
    counts, problems = run.count_answer(editor_call(), answer, tables, key_with())
    assert counts == {"matches": {"J1": False, "J2": True, "J3": True, "J4": True, "J5": True}}
    assert problems == []
    counts, _ = run.count_answer(editor_call(), answer, tables, key_with(("samsung", "J2", "J1", "fail")))
    assert counts == {"matches": {"J1": True, "J2": True, "J3": True, "J4": True, "J5": True}}


def test_either_cell_match_is_left_empty(tables):
    key = key_with(("samsung", "J2", "J1", "either"))
    for mark in ("pass", "fail"):
        answer = Verdict(J1=mark, J2="fail", J3="pass", J4="pass", J5="pass")
        counts, _ = run.count_answer(editor_call(), answer, tables, key)
        assert counts["matches"]["J1"] is None


def test_dry_editor_answers_pass_for_either_and_fail_only_for_fail(monkeypatch):
    monkeypatch.setattr(dry, "load_answer_key", lambda: key_with(*OVERLAP_KEY))
    assert json.loads(dry.canned_text(Call("c", "samsung", "gpt-6-luna", variant="J2", run=1))) == {
        "J1": "fail", "J2": "fail", "J3": "pass", "J4": "pass", "J5": "pass"}
    assert json.loads(dry.canned_text(Call("c", "ust10y", "gpt-6-luna", variant="J5", run=1))) == {
        "J1": "pass", "J2": "pass", "J3": "pass", "J4": "pass", "J5": "fail"}


def rejecting_calls(request):
    if "/models/" in request.url.path:
        model = request.url.path.rsplit("/", 1)[-1]
        if request.url.host == "api.openai.com":
            return httpx2.Response(200, json={"id": model, "object": "model", "created": 0, "owned_by": "x"})
        return httpx2.Response(200, json={"type": "model", "id": model, "display_name": model,
                                          "created_at": "2026-01-01T00:00:00Z"})
    return httpx2.Response(401, json={"error": {"message": f"Incorrect API key provided: {SECRET}",
                                                "type": "invalid_request_error"}})


def test_rejected_key_during_a_call_stops_without_showing_the_key():
    with pytest.raises(run.StopRun) as stopped:
        backend_with(rejecting_calls).ask(Call("c", "samsung", "gpt-6-luna", variant="clean", run=1), "규칙", "입력")
    assert SECRET not in str(stopped.value)
    assert "AuthenticationError:401" in str(stopped.value)


def test_rejected_key_during_a_run_ends_it_with_exit_3(tmp_path, capsys, monkeypatch):
    backend = backend_with(rejecting_calls)
    monkeypatch.setattr(run, "RealBackend", lambda vendors: backend)
    assert run.main(["--spend", "--task", "a", "--out", str(tmp_path)]) == 3
    out = capsys.readouterr().out
    assert "openai 키가 거부됐다(AuthenticationError:401)" in out
    assert SECRET not in out
    [folder] = list(tmp_path.iterdir())
    assert list((folder / "calls").iterdir()) == []
    assert SECRET not in (folder / "summary.md").read_text(encoding="utf-8")
