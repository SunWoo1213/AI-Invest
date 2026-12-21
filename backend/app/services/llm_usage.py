"""토큰 사용량을 달러로 바꾼다.

입력은 langchain의 `get_usage_metadata_callback()`이 모으는 모양이다:
    {응답의 모델 이름: {"input_tokens": ..., "output_tokens": ...,
                        "input_token_details": {"cache_read": ..., "cache_creation": ...},
                        "output_token_details": {"reasoning": ...}}}

`input_tokens`는 캐시 읽기와 캐시 쓰기를 포함한 전체 입력이다. 추론 토큰은
`output_tokens`에 들어 있다.

계산하지 않는 것:
- 27만 2천 토큰을 넘는 요청의 할증. 요청 단위라 모델별 합계로는 알 수 없다.
- Batch, Flex, Priority 등급. 그런 사용량이 오면 값을 매기지 않는다.
- 12시간 캐시 쓰기. Responses API 전용이고 이 앱은 Chat Completions만 쓴다.

단가 출처 (Standard 등급, 100만 토큰당 USD):
- https://developers.openai.com/api/docs/pricing
- https://developers.openai.com/api/docs/guides/prompt-caching
  GPT-5.6 이후 모델은 30분 캐시 쓰기가 입력 단가의 1.25배다.
  그 전 모델은 "No additional cache-write charge"라서 입력 단가와 같다.
"""

from collections.abc import Mapping
from dataclasses import dataclass

PRICES_CHECKED_ON = "2026-12-21"

TOKENS_PER_PRICE_UNIT = 1_000_000


@dataclass(frozen=True)
class ModelPrice:
    input: float
    cached_input: float
    cache_write: float
    output: float


@dataclass(frozen=True)
class CostResult:
    """`usd`가 None이면 값을 매기지 못했다는 뜻이고, 이유가 `unpriced`에 있다."""

    usd: float | None
    unpriced: tuple[str, ...] = ()


_GPT_4O_MINI = ModelPrice(input=0.15, cached_input=0.075, cache_write=0.15, output=0.60)
_GPT_5_4_MINI = ModelPrice(input=0.75, cached_input=0.075, cache_write=0.75, output=4.50)

# 응답의 모델 이름으로 찾는다. 이름을 가공하지 않는다. 날짜가 붙은 이름은 따로 적는다.
# 모르는 이름은 값을 매기지 않고 드러낸다.
PRICES: dict[str, ModelPrice] = {
    "gpt-4o-mini": _GPT_4O_MINI,
    "gpt-4o-mini-2024-07-18": _GPT_4O_MINI,
    "gpt-5.4-mini": _GPT_5_4_MINI,
    "gpt-5.4-mini-2026-03-17": _GPT_5_4_MINI,
    "gpt-5.6-luna": ModelPrice(input=0.20, cached_input=0.02, cache_write=0.25, output=1.20),
    "gpt-6-luna": ModelPrice(input=0.10, cached_input=0.01, cache_write=0.125, output=0.50),
}

# 이 식이 값을 매길 줄 아는 세부 항목. 그 밖의 항목(priority, flex, audio 등)에
# 토큰이 있으면 단가가 달라지므로 값을 매기지 않는다.
_PRICED_INPUT_DETAILS = frozenset({"cache_read", "cache_creation"})
_PRICED_OUTPUT_DETAILS = frozenset({"reasoning"})


def _unpriced_details(details: Mapping[str, int] | None, priced: frozenset[str]) -> list[str]:
    return [name for name, tokens in (details or {}).items() if name not in priced and tokens]


def cost_usd(usage_by_model: Mapping[str, Mapping]) -> CostResult:
    if not usage_by_model:
        return CostResult(usd=None, unpriced=("사용량이 비어 있다",))

    total = 0.0
    unpriced: list[str] = []
    for model_name, usage in usage_by_model.items():
        price = PRICES.get(model_name)
        if price is None:
            unpriced.append(f"{model_name}: 단가표에 없다")
            continue
        input_details = usage.get("input_token_details")
        strange = _unpriced_details(input_details, _PRICED_INPUT_DETAILS) + _unpriced_details(
            usage.get("output_token_details"), _PRICED_OUTPUT_DETAILS
        )
        if strange:
            unpriced.append(f"{model_name}: 값을 매길 줄 모르는 사용량 항목 {sorted(strange)}")
            continue

        cache_read = (input_details or {}).get("cache_read") or 0
        cache_write = (input_details or {}).get("cache_creation") or 0
        plain_input = (usage.get("input_tokens") or 0) - cache_read - cache_write
        if plain_input < 0:
            # input_tokens가 캐시 토큰을 포함한다는 전제가 깨졌다. 식이 맞지 않으니 값을 매기지 않는다.
            unpriced.append(f"{model_name}: 캐시 토큰이 전체 입력보다 많다")
            continue
        total += (
            plain_input * price.input
            + cache_read * price.cached_input
            + cache_write * price.cache_write
            + (usage.get("output_tokens") or 0) * price.output
        ) / TOKENS_PER_PRICE_UNIT

    if unpriced:
        return CostResult(usd=None, unpriced=tuple(unpriced))
    return CostResult(usd=total)
