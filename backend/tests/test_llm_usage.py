"""토큰 사용량 → 비용. 정답은 손으로 검산할 수 있는 숫자다."""
import pytest

from app.services.llm_usage import cost_usd


def _usage(input_tokens=0, output_tokens=0, cache_read=None, cache_creation=None, reasoning=None, **extra_input):
    input_details = {**extra_input}
    if cache_read is not None:
        input_details["cache_read"] = cache_read
    if cache_creation is not None:
        input_details["cache_creation"] = cache_creation
    output_details = {} if reasoning is None else {"reasoning": reasoning}
    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "input_token_details": input_details,
        "output_token_details": output_details,
    }


def test_plain_input_and_output():
    # 1,000,000 × $0.15 + 1,000,000 × $0.60
    result = cost_usd({"gpt-4o-mini": _usage(input_tokens=1_000_000, output_tokens=1_000_000)})

    assert result.usd == pytest.approx(0.75)
    assert result.unpriced == ()


def test_cached_tokens_are_taken_out_of_plain_input():
    # 프롬프트 캐싱 안내서 예제의 토큰 수(입력 12,000 = 일반 1,000 + 캐시 읽기 4,000 + 캐시 쓰기 7,000)에
    # gpt-6-luna 단가를 넣었다. 안내서는 쓰기를 30분과 12시간으로 나누지만 여기서는 모두 30분으로 본다.
    # (1,000 × 0.10 + 4,000 × 0.01 + 7,000 × 0.125) / 1,000,000
    result = cost_usd({"gpt-6-luna": _usage(input_tokens=12_000, cache_read=4_000, cache_creation=7_000)})

    assert result.usd == pytest.approx(0.001015)


def test_older_models_pay_the_input_price_for_cache_writes():
    # 안내서의 다른 예제 토큰 수: 입력 2,400 = 일반 400 + 캐시 읽기 1,600 + 캐시 쓰기 400
    # (400 × 0.15 + 1,600 × 0.075 + 400 × 0.15) / 1,000,000
    result = cost_usd({"gpt-4o-mini": _usage(input_tokens=2_400, cache_read=1_600, cache_creation=400)})

    assert result.usd == pytest.approx(0.00024)


def test_reasoning_tokens_are_already_inside_output_tokens():
    with_reasoning = cost_usd({"gpt-6-luna": _usage(output_tokens=1_000, reasoning=600)})
    without = cost_usd({"gpt-6-luna": _usage(output_tokens=1_000)})

    assert with_reasoning.usd == pytest.approx(0.0005)
    assert with_reasoning.usd == without.usd


def test_dated_response_name_is_priced_like_the_alias():
    dated = cost_usd({"gpt-4o-mini-2024-07-18": _usage(input_tokens=1_000, output_tokens=1_000)})
    alias = cost_usd({"gpt-4o-mini": _usage(input_tokens=1_000, output_tokens=1_000)})

    assert dated.usd == alias.usd


def test_several_models_are_added_up():
    result = cost_usd(
        {
            "gpt-4o-mini": _usage(input_tokens=1_000_000),
            "gpt-6-luna": _usage(input_tokens=1_000_000),
        }
    )

    assert result.usd == pytest.approx(0.25)


def test_missing_detail_dicts_count_as_no_cache():
    result = cost_usd({"gpt-6-luna": {"input_tokens": 1_000_000, "output_tokens": 0}})

    assert result.usd == pytest.approx(0.10)


def test_unknown_model_has_no_price_instead_of_zero():
    result = cost_usd(
        {
            "gpt-4o-mini": _usage(input_tokens=1_000),
            "gpt-7-nova": _usage(input_tokens=1_000),
        }
    )

    assert result.usd is None
    assert any("gpt-7-nova" in reason for reason in result.unpriced)


def test_empty_usage_has_no_price_instead_of_zero():
    assert cost_usd({}).usd is None


def test_priority_tier_tokens_are_not_priced_at_the_standard_rate():
    result = cost_usd({"gpt-6-luna": _usage(input_tokens=1_000, priority_cache_read=500, priority=1_000)})

    assert result.usd is None
    assert "priority" in result.unpriced[0]


def test_more_cache_tokens_than_input_is_not_priced():
    # input_tokens가 캐시 토큰을 포함하지 않는 응답이 오면 식의 전제가 깨진다.
    result = cost_usd({"gpt-6-luna": _usage(input_tokens=1_000, cache_creation=7_000)})

    assert result.usd is None


def test_zero_valued_unknown_details_do_not_block_pricing():
    result = cost_usd({"gpt-6-luna": _usage(input_tokens=1_000_000, audio=0)})

    assert result.usd == pytest.approx(0.10)
