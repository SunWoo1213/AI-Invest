import json
from typing import get_args

import anthropic
import httpx2
import openai
import pytest

from callers import call_anthropic, call_openai, fix_enum_case, parse_reply
from schemas import ENUM_VALUES, Claim, ClaimList, Section, Verdict

FAKE_KEY = "fake-key-for-tests-only"
VERDICT = json.dumps({"J1": "pass", "J2": "fail", "J3": "pass", "J4": "pass", "J5": "pass"})


def openai_body(status="completed", reason=None, content=None):
    return {
        "id": "resp_1", "object": "response", "created_at": 0, "model": "gpt-6-luna",
        "status": status, "incomplete_details": {"reason": reason} if reason else None,
        "output": [{"type": "message", "id": "m1", "role": "assistant", "status": status,
                    "content": content if content is not None else [
                        {"type": "output_text", "text": VERDICT, "annotations": []}]}],
        "parallel_tool_calls": False, "tool_choice": "auto", "tools": [],
        "usage": {"input_tokens": 100, "output_tokens": 30, "total_tokens": 130,
                  "input_tokens_details": {"cached_tokens": 0},
                  "output_tokens_details": {"reasoning_tokens": 20}},
    }


def anthropic_body(stop_reason="end_turn", text=VERDICT):
    return {
        "id": "msg_1", "type": "message", "role": "assistant", "model": "claude-haiku-5-5",
        "content": [{"type": "text", "text": text}] if text is not None else [],
        "stop_reason": stop_reason, "stop_sequence": None,
        "usage": {"input_tokens": 100, "output_tokens": 30, "output_tokens_details": {"thinking_tokens": 20}},
    }


def fake_client(vendor, body, sent):
    def handler(request):
        sent.append(json.loads(request.content) if request.content else None)
        return httpx2.Response(200, json=body)

    http = httpx2.Client(transport=httpx2.MockTransport(handler))
    if vendor == "openai":
        return openai.OpenAI(api_key=FAKE_KEY, http_client=http, max_retries=0)
    return anthropic.Anthropic(api_key=FAKE_KEY, http_client=http, max_retries=0)


def test_openai_request_has_the_designed_fields():
    sent = []
    reply = call_openai(fake_client("openai", openai_body(), sent), "gpt-6-luna", "규칙", "입력", "Verdict",
                        Verdict.model_json_schema())
    body = sent[0]
    assert body["text"]["format"]["type"] == "json_schema"
    assert body["text"]["format"]["strict"] is True
    assert body["reasoning"] == {"effort": "medium"}
    assert body["store"] is False
    assert body["max_output_tokens"] == 16000
    assert body["instructions"] == "규칙"
    assert (reply.failure, reply.text, reply.thinking_tokens) == (None, VERDICT, 20)
    assert (reply.input_tokens, reply.output_tokens) == (100, 30)


@pytest.mark.parametrize("body, failure", [
    (openai_body("incomplete", "max_output_tokens"), "truncated_by_limit"),
    (openai_body("incomplete", "content_filter"), "refusal"),
    (openai_body("incomplete", "max_messages"), "unexpected_stop"),
    (openai_body(content=[{"type": "refusal", "refusal": "거부"}]), "refusal"),
])
def test_openai_stops_are_named_before_validation(body, failure):
    reply = call_openai(fake_client("openai", body, []), "gpt-6-luna", "규칙", "입력", "Verdict",
                        Verdict.model_json_schema())
    assert reply.failure == failure


def test_anthropic_request_has_the_designed_fields():
    sent = []
    reply = call_anthropic(fake_client("anthropic", anthropic_body(), sent), "claude-haiku-5-5", "규칙", "입력",
                           Verdict.model_json_schema())
    body = sent[0]
    assert body["max_tokens"] == 16000
    assert body["output_config"]["effort"] == "medium"
    assert body["output_config"]["format"]["type"] == "json_schema"
    assert body["system"] == "규칙"
    assert "temperature" not in body
    assert (reply.failure, reply.text, reply.thinking_tokens) == (None, VERDICT, 20)
    assert (reply.input_tokens, reply.output_tokens) == (100, 30)


@pytest.mark.parametrize("stop_reason, failure", [
    ("max_tokens", "truncated_by_limit"),
    ("refusal", "refusal"),
    ("schema_enforcement_failed", "schema_mismatch"),
    ("pause_turn", "unexpected_stop"),
])
def test_anthropic_stops_are_named_before_validation(stop_reason, failure):
    reply = call_anthropic(fake_client("anthropic", anthropic_body(stop_reason, '{"J1": "pa'), []),
                           "claude-haiku-5-5", "규칙", "입력", Verdict.model_json_schema())
    assert reply.failure == failure


def test_enum_case_is_fixed_and_counted():
    data = {"claims": [{"id": "C1", "text": "t", "evidence": ["F1"], "kind": "Fact", "certainty": "CONFIRMED",
                        "weight": "core", "direction": "neutral"}]}
    assert fix_enum_case(data) == 2
    assert data["claims"][0]["kind"] == "fact"


def test_parse_reply_separates_fixed_case_from_schema_mismatch():
    good = json.dumps({"J1": "Pass", "J2": "pass", "J3": "pass", "J4": "pass", "J5": "pass"})
    answer, failure, fixes = parse_reply(good, Verdict)
    assert (failure, fixes, answer.J1) == (None, 1, "pass")
    assert parse_reply('{"J1": "pass"}', Verdict)[1] == "schema_mismatch"
    assert parse_reply("not json", Verdict)[1] == "schema_mismatch"
    assert parse_reply('{"claims": [{"id": "C1"}]}', ClaimList)[1] == "schema_mismatch"


def test_enum_values_match_the_schema():
    from_schema = {}
    for model in (Claim, Section, Verdict):
        for name, field in model.model_fields.items():
            values = get_args(field.annotation)
            if values and all(isinstance(value, str) for value in values):
                from_schema[name] = set(values)
    assert from_schema == ENUM_VALUES
