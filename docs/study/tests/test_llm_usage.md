# `backend/tests/test_llm_usage.py`

- 작성일: 2026-12-21
- 대상 코드: [`../code/services-llm_usage.md`](../code/services-llm_usage.md)

## 1. 이 파일이 지키는 것

사용량이 주어지면 비용이 식대로 나온다. 값을 매길 수 없으면 0이 아니라 "모른다"가 나온다.

## 2. 방법: 손으로 검산할 수 있는 숫자

정답을 코드의 식으로 만들지 않았다. 100만 토큰처럼 단가가 그대로 답이 되는 숫자를 쓰거나, 주석에 풀이를 적었다.

처음 설계에서는 "리포트 한 건 비용에서 거꾸로 계산한 토큰 수"로 테스트를 만들려 했다. 독립 검토가 순환이라고 지적했다. 그 토큰 수는 같은 식으로 만든 것이라, 식이 틀려도 테스트가 통과한다.

캐시 테스트의 토큰 수(12,000 = 1,000 + 4,000 + 7,000)는 OpenAI 프롬프트 캐싱 안내서의 예제에서 가져왔다. 답은 안내서의 답이 아니다. 안내서는 다른 단가와 12시간 쓰기를 섞어 쓴다. 이 테스트는 `gpt-6-luna` 단가로 다시 계산했다(주석에 식이 있다).

## 3. 테스트마다

| 테스트 | 왜 있나 |
|---|---|
| `test_plain_input_and_output` | 가장 단순한 경우. 입력과 출력 단가가 바뀌어 들어가면 잡는다 |
| `test_cached_tokens_are_taken_out_of_plain_input` | 캐시 토큰을 전체 입력에서 빼는지. 세 단가가 모두 다른 모델을 써서 어느 하나가 틀려도 답이 달라진다 |
| `test_older_models_pay_the_input_price_for_cache_writes` | 캐시 쓰기 추가 요금이 없는 모델 |
| `test_reasoning_tokens_are_already_inside_output_tokens` | 추론 토큰을 두 번 세지 않는다 |
| `test_dated_response_name_is_priced_like_the_alias` | 실제 응답은 날짜 붙은 이름으로 온다 |
| `test_several_models_are_added_up` | 여러 모델의 합 |
| `test_missing_detail_dicts_count_as_no_cache` | 세부 항목이 없는 응답에서도 죽지 않는다 |
| `test_unknown_model_has_no_price_instead_of_zero` | 아는 모델과 모르는 모델이 섞이면 부분 합계가 아니라 "모른다" |
| `test_empty_usage_has_no_price_instead_of_zero` | langchain이 사용량을 버린 경우 |
| `test_priority_tier_tokens_are_not_priced_at_the_standard_rate` | 다른 요금 등급을 일반 단가로 계산하지 않는다 |
| `test_more_cache_tokens_than_input_is_not_priced` | 전제(전체 입력이 캐시 토큰을 포함한다)가 깨진 응답. diff 검토 뒤에 더했다 |
| `test_zero_valued_unknown_details_do_not_block_pricing` | 값이 0인 낯선 항목 때문에 멈추지 않는다 |

## 4. 망가뜨려 본 결과 (2026-12-21)

코드를 11군데 틀리게 고치고 이 파일을 돌렸다. 모두 잡혔다.

| 틀리게 고친 것 | 실패한 테스트 |
|---|---|
| 캐시 읽기를 일반 입력에서 빼지 않음 | `..._taken_out_of_plain_input` |
| 캐시 쓰기를 일반 입력에서 빼지 않음 | 같음 |
| 캐시 쓰기에 입력 단가 | 같음 |
| 캐시 읽기에 입력 단가 | 같음 |
| 모르는 모델을 건너뜀(0원) | `test_unknown_model_...` |
| 빈 사용량에 0원 | `test_empty_usage_...` |
| 낯선 세부 항목 검사 제거 | `test_priority_tier_...` |
| 값이 0인 낯선 항목도 막음 | `test_zero_valued_...` |
| 날짜 붙은 이름을 표에서 삭제 | `test_dated_response_name_...` |
| 추론 토큰을 출력에 한 번 더 더함 | `test_reasoning_tokens_...` |
| 출력에 입력 단가 | `test_plain_input_and_output` |

## 5. 배운 것

1. 캐시 테스트 하나가 네 가지 실수를 잡는다. 세 단가(0.10, 0.01, 0.125)가 모두 다르고 세 토큰 수도 모두 달라서다. 같은 숫자가 섞인 예제(입력 단가와 캐시 쓰기 단가가 같은 옛 모델)로는 "쓰기에 입력 단가를 매긴 실수"를 잡지 못한다. 테스트 숫자는 서로 달라야 한다.
2. "모른다"를 돌려주는 경우마다 테스트가 따로 있어야 한다. 한 경우를 지워도 다른 경우의 테스트는 통과한다.

## 6. 빈틈

- 단가표의 숫자 자체가 맞는지는 테스트하지 않는다. 테스트에 같은 숫자를 다시 적는 것이라 의미가 없다. 출처와 대조하는 것은 사람이 한다.
- 실제 응답의 사용량 모양이 이 테스트의 dict와 같은지는 확인 스크립트를 실제로 돌려야 안다.
