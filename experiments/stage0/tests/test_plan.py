import pytest

from plan import (
    MAX_TOKENS,
    SPEND_CAP_USD,
    Call,
    assumed_cost,
    assumed_tokens,
    cost_usd,
    input_bound,
    plan_calls,
    request_bytes,
    worst_case_cost,
)


def test_spend_cap_is_the_approved_three_dollars():
    assert SPEND_CAP_USD == 3.0


def test_each_task_uses_the_designed_models():
    calls = plan_calls(["a", "b", "c"])
    models = {task: {c.model for c in calls if c.task == task} for task in ("a", "b", "b_plain", "c")}
    assert models == {
        "a": {"gpt-6-luna", "claude-haiku-5-5", "gpt-6.1-terra"},
        "b": {"gpt-6-luna", "claude-haiku-5-5"},
        "b_plain": {"gpt-6-luna", "claude-haiku-5-5"},
        "c": {"claude-haiku-5-5", "gpt-6-luna", "claude-sonnet-5-6"},
    }


@pytest.mark.parametrize("tasks, dollars", [(("a",), 0.02), (("b", "b_plain"), 0.02), (("c",), 0.73)])
def test_assumed_cost_matches_the_designs_estimate(tasks, dollars):
    calls = [c for c in plan_calls(["a", "b", "c"]) if c.task in tasks]
    assert round(sum(assumed_cost(c) for c in calls), 2) == dollars


def test_claude_calls_assume_more_tokens_than_openai_calls():
    claude, openai = Call("c", "samsung", "claude-haiku-5-5"), Call("c", "samsung", "gpt-6-luna")
    assert all(c > o for c, o in zip(assumed_tokens(claude), assumed_tokens(openai), strict=True))


def test_cost_counts_input_and_output_tokens():
    for model in ("gpt-6-luna", "gpt-6.1-terra", "claude-haiku-5-5", "claude-sonnet-5-6"):
        assert cost_usd(model, 1000, 0) > 0
        assert cost_usd(model, 0, 1000) > 0
        assert cost_usd(model, 1000, 1000) == pytest.approx(cost_usd(model, 1000, 0) + cost_usd(model, 0, 1000))


def test_short_request_assumes_twice_the_assumed_input():
    call = Call("c", "samsung", "claude-sonnet-5-6")
    assert input_bound(call, "", "") == 2 * assumed_tokens(call)[0]


def test_long_request_assumes_its_bytes_plus_hidden_tokens():
    call = Call("c", "samsung", "gpt-6-luna")
    long_input = "가" * 20_000
    assert request_bytes(call, "", long_input) > 60_000
    assert input_bound(call, "", long_input) == request_bytes(call, "", long_input) + 2000


def test_request_bytes_count_utf8_and_the_schema():
    call = Call("c", "samsung", "gpt-6-luna")
    empty = request_bytes(call, "", "")
    assert empty > 0
    assert request_bytes(call, "가", "a") == empty + 4


def test_worst_case_spends_the_whole_output_limit():
    call = Call("c", "samsung", "claude-sonnet-5-6")
    assert worst_case_cost(call, 10_000) == cost_usd(call.model, 10_000, MAX_TOKENS)
