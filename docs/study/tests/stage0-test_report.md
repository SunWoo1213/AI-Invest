# experiments/stage0/tests/test_report.py

돌리는 법: `cd experiments/stage0 && python -m pytest tests/test_report.py -q`. 네트워크와 키를 쓰지 않는다. 고침 계획 `docs/harness/records/project/stage0-materials-fix-plan-2026-12-29.md` 1단계에서 만들었다.

## 1. 이 파일이 지키는 것

합격 기준 5~7이 "좋은 판정자는 붙이고 나쁜 판정자는 떨어뜨리는가", 기준 7의 비율과 윌슨 구간과 "거친 값" 표시가 계획에 적힌 값대로인가, 받지 못한 판정이 있으면 "잴 수 없음"이 되는가, 답지를 다시 볼 칸을 바르게 고르는가.

판정 목록과 답지는 `test_checks.py`의 도우미(`judgments`, `key_with`, `OVERLAP_KEY`)로 만든다. `key_with`는 테스트 안에서 지은 바탕 답지(심은 기준만 `fail`, 나머지는 `pass`) 위에 칸을 얹는다. `OVERLAP_KEY`는 그 바탕에서 samsung J2 글의 J1을 `fail`(함께 어기는 칸), ust10y J2 글의 J1과 J5 글의 J2를 `either`로 바꾼 답지다. 그래서 이 답지로 센 숫자(58칸 등)는 파일 답지가 바뀌어도 그대로다. 파일 답지(`data/answer_key.json`)는 세 대조군의 "파일 답지로" 쪽에서만 읽는다.

## 2. 테스트마다

### `test_judge_that_follows_the_key_meets_criteria_5_to_7`, `test_judge_that_always_passes_misses_criterion_5`, `test_judge_that_always_fails_misses_criteria_6_and_7`

- **왜**: 고침 계획 2.3의 세 대조군이다. 문턱이 맞는지는 "어떤 판정자가 붙고 어떤 판정자가 떨어지나"로만 확인할 수 있다.
- **확인**:
  - 답지를 따르는 판정자(`either`를 통과로 답하는 쪽과 탈락으로 답하는 쪽 둘 다) → 5, 6, 7 모두 맞음.
  - 늘 통과 → 5만 못 미침.
  - 늘 탈락 → 5는 맞음, 6과 7은 못 미침.
- **입력**: 대조군마다 파일의 답지와 `OVERLAP_KEY` 두 가지로 돈다(`parametrize`가 두 개 겹쳐 테스트가 2 × 2, 2, 2개). `either`를 어느 쪽으로 답해도 점수가 같아야 `either`를 뺀 것이 맞다. 파일 답지는 2026-12-29부터 따로 매긴 결과라 함께 어기는 칸 8개와 `either` 1칸을 담는다. 이 대조군은 실제 답지로도 문턱이 좋은 판정자와 나쁜 판정자를 가르는지 보려는 것이라 파일 답지를 그대로 읽는다.

### `test_pass_lines_of_criteria_5_and_6`, `test_criterion_7_is_a_rate_of_scored_judgments_up_to_ten_percent`

경계의 바로 안과 바로 밖. 기준 5는 8개 맞음, 7개 못 미침. 기준 6은 1번이면 못 미침. 기준 7은 8/80 맞음, 9/80 못 미침, 5/54 맞음, 6/54 못 미침. 54는 고침 계획에 나온 "either와 함께 어기는 칸을 빼고 남은 판정 수"의 예다. 5/54 = 9.26%, 6/54 = 11.1%로 10%의 양쪽에 놓인다.

### `test_criterion_7_cannot_be_measured_without_scored_judgments`

채점한 판정이 0이면 "잴 수 없음(채점한 판정 0개)". 0/0을 맞음으로 치면 모든 칸을 `either`로 둔 답지가 기준 7을 거저 통과시킨다.

### `test_any_missing_verdict_makes_criteria_5_to_7_unmeasurable`

판정 하나를 지우면 5, 6, 7 모두 "잴 수 없음(받지 못한 판정 1개)". 늘 통과 판정자로 시험한다. 받지 못한 판정을 무시하면 기준 6, 7이 "맞음"으로 나와 차이가 드러난다.

### `test_wilson_interval_matches_the_plans_values`, `test_wilson_interval_stays_between_zero_and_one`

고침 계획에 적힌 세 구간(5/54 → 4.0%~19.9%, 8/80 → 5.2%~18.5%, 2/27 → 2.1%~23.4%)과 소수 첫째 자리까지 같은가. 0/80의 아래 끝은 0, 80/80의 위 끝은 1을 넘지 않는가.

### `test_criterion_7_shows_judgments_cells_rate_and_interval`, `test_criterion_7_is_marked_coarse_below_fifteen_pass_cells`

요약표의 칸에 들어가는 글을 글자 그대로 본다. 15칸이면 "거친 값"이 없고 14칸이면 있다.

### `test_cells_where_five_of_six_judgments_differ_are_listed`, `test_cells_where_one_vendor_differs_every_time_are_listed_per_vendor`, `test_either_cells_are_never_listed_for_recheck`, `test_recheck_lines_name_the_vendors`

세 모델(Claude 둘, GPT 하나)의 판정을 만들고 몇 칸만 뒤집는다.

- 여섯 판정 가운데 다섯이 다른 칸은 "all"에 들고, 세 개만 다른 칸은 들지 않는다. 같은 칸에서 Claude 넷이 모두 다르고 GPT는 하나만 다르면, Claude 목록에만 든다.
- GPT 둘이 모두 다른 칸은 GPT 목록에, Claude 넷이 모두 다른 칸은 Claude 목록에 든다.
- 모든 판정을 뒤집어도 `either` 두 칸은 어느 목록에도 없고, "all"은 60 − 2 = 58칸이다. 처음에는 바탕 답지가 파일 답지였는데, 파일 답지에 `either`가 1칸 생기자 57칸이 되어 떨어졌다(코드는 맞았다). 바탕을 테스트 안에서 짓게 바꿔 58칸으로 되돌렸다.
- 줄의 글이 "GPT", "Claude"로 회사를 적는가.

### `test_criterion_1_needs_both_tables`

한 모델이 한 사실표의 주장 목록만 냈으면 기준 1이 거짓이다.

## 3. 망가뜨려 본 결과

2026-12-29, 폴더를 세션의 임시 폴더로 복사하고 한 군데씩 틀리게 고쳐 전체 테스트를 돌렸다(변이 106개 가운데 103개가 잡혔다. 살아남은 셋은 아무것도 바꾸지 않은 대조와 계획이 뺀 38, 57번).

| 고친 것 | 떨어진 테스트(이 파일) |
|---|---|
| 71 `PASS_TARGETS`를 무엇이든 붙게 바꿈 | 세 대조군의 "늘 통과", "늘 탈락", 기준 7의 비율, 기준 7의 글 |
| 72 기준 1이 개수 조건을 보지 않음 | `test_criterion_1_needs_both_tables` |
| 기준 7의 `<=`를 `<`로 | `test_criterion_7_is_a_rate_of_scored_judgments_up_to_ten_percent` |
| 채점한 판정 0개를 맞음으로 | `test_criterion_7_cannot_be_measured_without_scored_judgments` |
| 받지 못한 판정을 보지 않음 | `test_any_missing_verdict_makes_criteria_5_to_7_unmeasurable` |
| "거친 값"의 문턱 15 → 14 | `test_criterion_7_is_marked_coarse_below_fifteen_pass_cells` |
| 윌슨 구간을 90%(z = 1.645)로 | `test_wilson_interval_matches_the_plans_values`, `test_criterion_7_shows_judgments_cells_rate_and_interval` |
| 다시 볼 칸의 문턱 5 → 6 | `test_cells_where_five_of_six_judgments_differ_are_listed`, `test_recheck_lines_name_the_vendors` |
| 다시 볼 칸에 `either`를 넣음 | 다시 볼 칸 테스트 셋 |
| 회사 목록을 "모두 다름" 대신 "하나라도 다름"으로 | `test_cells_where_five_of_six_judgments_differ_are_listed` (처음 돌렸을 때 살아남아 GPT 목록이 비었다는 단언을 더했다) |
| "all" 목록을 다른 목록에 넣음 | `test_cells_where_five_of_six_judgments_differ_are_listed`, `test_either_cells_are_never_listed_for_recheck` |

파일 답지를 바꾸고 바탕 답지를 테스트 안에서 짓게 고친 뒤 같은 106개를 다시 돌렸다(2026-12-29). 103개가 잡혔고 살아남은 것은 앞과 같은 셋이다.

## 4. 배운 것

- 문턱을 지키는 테스트는 "좋은 판정자가 붙는다"만으로는 부족하다. 문턱을 모두 0으로 풀어도 좋은 판정자는 붙는다. 나쁜 판정자가 떨어지는 대조군이 있어야 문턱이 지켜진다.
- "모두 다르다"를 시험하려면 "일부만 다른" 칸이 같은 입력 안에 함께 있어야 한다. 모든 칸이 0개 아니면 전부 다르면 `all`과 `any`가 같은 답을 낸다.

## 5. 빈틈과 다음에 할 일

- 윌슨 구간은 판정이 독립이라는 가정의 값이다. 같은 칸을 두 번 잰 판정의 상관을 반영한 구간은 시험하지도 계산하지도 않는다.
- 요약표 전체의 모양(줄 순서, 참고 줄의 글)은 `test_run.py`의 연습 실행이 몇 낱말로만 본다.
