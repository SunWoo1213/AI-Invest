import json

import anthropic
import httpx2
import openai
import pytest

import run
from plan import Call, plan_calls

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
    summary = (folder / "summary.md").read_text(encoding="utf-8")
    assert "호출: 90 / 90" in summary
    assert "enum_case_fixed: 3번" in summary
    assert "못 미침" not in summary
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
