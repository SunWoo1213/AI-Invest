# experiments/stage0/tests/test_plan.py

돌리는 법: `cd experiments/stage0 && python -m pytest tests/test_plan.py -q`. 고침 계획 `docs/harness/records/project/stage0-materials-fix-plan-2026-12-29.md` 1단계에서 만들었다.

## 1. 이 파일이 지키는 것

돈에 대한 숫자: 상한이 승인된 3달러인가, 일마다 설계대로의 모델을 부르는가, 가정한 비용이 설계 3.7의 어림과 같은가, 비용이 입력과 출력을 모두 세는가, 최악의 입력과 최악의 비용이 고침 계획 2.5의 식대로인가.

## 2. 테스트마다

### `test_spend_cap_is_the_approved_three_dollars`

- **왜**: 상한을 30달러로 바꿔도 다른 테스트는 지났다(고침 계획 2.6의 42번). 돈의 상한은 사용자가 승인한 값이라 숫자 그대로 지킨다.

### `test_each_task_uses_the_designed_models`

일 A, B, 견줄 짝, C마다 부르는 모델의 집합이 설계 3.6과 같은가. 편집장(C)의 Sonnet을 terra로 바꿔도 호출 수는 같아서 다른 테스트가 지났다(49번).

### `test_assumed_cost_matches_the_designs_estimate`

90번을 일로 나눠 가정 비용을 소수 둘째 자리까지 본다. A 0.02달러, B와 견줄 짝 0.02달러, C 0.73달러. 설계 3.7의 어림이다. 값(43, 44번)이나 Claude 토큰 배수(45번)를 바꾸면 C의 값이 바뀐다.

### `test_claude_calls_assume_more_tokens_than_openai_calls`

같은 일이면 Claude 쪽의 가정 토큰이 입력, 출력 모두 크다. `CLAUDE_TOKEN_FACTOR`를 1.0으로 바꾸면 떨어진다.

### `test_cost_counts_input_and_output_tokens`

네 모델 모두 입력만, 출력만 넣어도 비용이 0보다 크고, 둘을 함께 넣으면 따로 낸 값의 합이다.

### `test_short_request_assumes_twice_the_assumed_input`, `test_long_request_assumes_its_bytes_plus_hidden_tokens`, `test_request_bytes_count_utf8_and_the_schema`

- 빈 요청이면 최악의 입력은 가정한 입력의 두 배다(46번: 두 배를 지우면 떨어진다).
- "가" 20,000자의 요청이면 바이트 수(60,000 넘음) + 2,000이다. 숨은 토큰 2,000을 0으로 바꾸거나 스키마를 빼면 떨어진다.
- "가" 하나와 "a" 하나를 더하면 4바이트가 는다(3 + 1). 글자 수(2)를 세면 떨어진다.

### `test_worst_case_spends_the_whole_output_limit`

최악의 비용은 받은 입력과 출력 한도 16,000으로 계산한다(47번: 가정한 크기로 계산하면 떨어진다).

## 3. 망가뜨려 본 결과

2026-12-29 변이 다시 돌리기에서 이 파일이 잡은 것:

| 변이 | 잡은 테스트 |
|---|---|
| 42 상한 3 → 30 | `test_spend_cap_is_the_approved_three_dollars` (`test_run.py`의 상한 합산 테스트도) |
| 43 terra 출력 값 5.00 → 0.50, 44 Sonnet 입력 값 2.00 → 0.20 | `test_assumed_cost_matches_the_designs_estimate` |
| 45 Claude 토큰 배수 1.3 → 1.0 | `test_assumed_cost_matches_the_designs_estimate`, `test_claude_calls_assume_more_tokens_than_openai_calls` |
| 46 최악의 입력에서 두 배를 지움 | `test_short_request_assumes_twice_the_assumed_input` |
| 47 최악의 비용을 가정한 크기로 | `test_worst_case_spends_the_whole_output_limit` |
| 48 출력을 입력 값으로 계산 | `test_assumed_cost_matches_the_designs_estimate` |
| 49 편집장 Sonnet → terra | `test_each_task_uses_the_designed_models`, `test_assumed_cost_matches_the_designs_estimate` |
| 새 줄: 숨은 토큰 2,000 → 0 | `test_long_request_assumes_its_bytes_plus_hidden_tokens` |
| 새 줄: 바이트 수에서 스키마를 뺌, 바이트 대신 글자 수 | `test_long_request_assumes_its_bytes_plus_hidden_tokens`, `test_request_bytes_count_utf8_and_the_schema` |

## 4. 배운 것

- 상수는 "다른 값과 맞물려 있겠지"라고 믿으면 지켜지지 않는다. 상한 3달러를 30달러로 바꿔도 연습 실행은 똑같이 돈다. 승인된 값은 값 그대로 테스트에 적는다.
- 어림(0.02, 0.02, 0.73달러)을 테스트에 적어 두면 값이 바뀔 때 설계 문서의 어림도 다시 봐야 한다는 것을 알 수 있다.

## 5. 빈틈과 다음에 할 일

- 모델의 값이 공식 값 페이지와 같은지는 시험할 수 없다. 실제로 돌리기 전에 사람이 확인한다.
- "토큰 수 ≤ 바이트 수"라는 가정 자체는 시험하지 않는다. `run.py`의 입력 토큰 지킴이가 실행 중에 막는다.
