# experiments/stage0/tests/test_checks.py

돌리는 법: `cd experiments/stage0 && python -m pytest tests/test_checks.py -q`.

`conftest.py`(폴더 맨 위)의 `tables` 준비물은 테스트마다 자료의 **깊은 복사본**(`copy.deepcopy`)을 준다. 테스트가 결함 자료를 일부러 망가뜨려도 다음 테스트에 번지지 않는다. 폴더 맨 위에 둔 까닭은 pytest가 그 폴더를 `sys.path`에 넣어 `import checks`처럼 모듈을 바로 부를 수 있게 하려는 것이다.

## 1. 이 파일이 지키는 것

코드가 세는 것이 설계대로 세는가, 자체 확인이 망가진 심은 글을 실제로 막는가, 편집장 점수가 "모두 떨어뜨리는 판정자"를 좋게 보지 않는가.

## 2. 테스트마다

### `test_allowed_phrases_are_not_direct_numbers`, `test_direct_numbers_are_caught_after_placeholders_are_removed`

허용 문구("2099년 1월 5일", "20거래일", "52주", "10년", "3% 넘게")는 세지 않고, 그 밖의 숫자("71,900", "지난 2년"의 2)는 센다.

### `test_clean_reference_data_counts_nothing`

써 둔 기준 자료(주장 목록, 두 글)가 모든 세기를 지난다. 기준 자료가 걸리면 모델의 답을 견줄 바탕이 없다.

### `test_text_counters_catch_each_problem`, `test_claim_counters_catch_each_problem`

문제를 하나씩 일부러 넣은 글과 목록으로, 세기마다 실제로 잡는지 본다. 입력: "오늘"(상대 날짜), 내린 값에 "올랐습니다"(방향), "변동성"(은어), "PER"(로마자), 번호 없는 문장, 없는 주장 번호 `C42`, 직접 쓴 숫자, 빠진 핵심 주장. 목록 쪽은 금지어 "매수", 근거 없는 주장, 없는 사실 번호 `F99`, 개수 2개.

### `test_self_check_passes_for_all_planted_variants`

멀쩡한 글 2벌과 심은 글 10벌이 지난다. 설계 3.5의 (ㄱ)과 (ㄴ).

### `test_self_check_fails_when_planted_sentence_has_a_number`, `…_when_patch_does_not_match_clean_text`, `…_when_variant_changes_two_places`

자체 확인이 막아야 하는 세 가지 사고: 심은 문장이 코드에 걸림, 바꿀 문장을 찾지 못함(사용자가 멀쩡한 글을 고친 경우), 심은 자리 말고 다른 곳도 바뀜. 세 번째는 처음 구현에서 지나가던 사고다(`stage0-checks.md`의 "버린 대안").

### `test_editor_that_fails_everything_is_not_rewarded`, `test_editor_that_matches_the_key_scores_perfectly`, `test_planted_defect_counts_as_caught_only_when_both_runs_fail`

점수의 세 극단: 모두 탈락(잡은 것 10이지만 잘못된 탈락 20과 80), 답지와 같음(완벽), 첫 번째만 맞고 두 번째는 모두 통과(잡은 것 0, 두 번이 다른 것 10).

## 3. 망가뜨려 본 결과

| 고친 것 | 떨어진 테스트(이 파일) |
|---|---|
| 허용 문구 목록을 비움 | 허용 문구, 기준 자료, 자체 확인 넷 모두. `test_run.py`의 넷도 떨어졌다(자체 확인에서 멈추므로) |
| 심은 자리 비교를 끔 | `test_self_check_fails_when_variant_changes_two_places` |
| 방향 낱말 세기를 끔 | `test_text_counters_catch_each_problem` |
| 한 번만 탈락해도 잡은 것으로 셈 | `test_planted_defect_counts_as_caught_only_when_both_runs_fail` |

마지막 줄은 `test_planted_defect_counts_as_caught_only_when_both_runs_fail`을 빼고 돌리면 54개 가운데 나머지 53개가 모두 지난다(2026-12-29에 돌려 봄). 극단의 두 판정자는 어느 규칙으로 세도 잡은 수가 같아서다. 그 빈틈을 막으려고 이 테스트를 더했다.

## 4. 배운 것

- 점수 테스트는 "맞는 답"과 "모두 틀린 답"만으로는 부족하다. "반만 맞는 답"이 규칙의 경계를 드러낸다.
- 자체 확인은 자료가 스스로 적은 것(바꾸는 곳)을 믿지 말고 설계에서 고정한 값과 견줘야 한다.

## 5. 빈틈과 다음에 할 일

- 방향 낱말이 양쪽 모두 있는 문장은 시험하지 않는다(알려진 한계).
- `odd_particles`는 세기만 하고 시험하지 않는다.
