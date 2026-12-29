# experiments/stage0/tests/test_checks.py

돌리는 법: `cd experiments/stage0 && python -m pytest tests/test_checks.py -q`.

`conftest.py`(폴더 맨 위)의 `tables` 준비물은 테스트마다 자료의 **깊은 복사본**(`copy.deepcopy`)을 준다. 테스트가 결함 자료를 일부러 망가뜨려도 다음 테스트에 번지지 않는다. 폴더 맨 위에 둔 까닭은 pytest가 그 폴더를 `sys.path`에 넣어 `import checks`처럼 모듈을 바로 부를 수 있게 하려는 것이다.

## 1. 이 파일이 지키는 것

코드가 세는 것이 설계대로 세는가, 자체 확인이 망가진 심은 글을 실제로 막는가, 편집장 점수가 "모두 떨어뜨리는 판정자"를 좋게 보지 않는가, 답지가 `either`와 함께 어기는 칸을 담아도 점수가 바르게 나뉘는가, 답지가 규칙에 어긋나면 읽기에서 막히는가.

이 파일의 도우미 `baseline_key()`(심은 기준만 `fail`이고 나머지는 모두 `pass`인 답지를 테스트 안에서 지음), `judgments(mark_for, key=None, model="m")`(판정 목록 만들기, 답지를 주지 않으면 `baseline_key()`), `key_with(*cells)`(`baseline_key()`의 칸 몇 개를 바꾼 답지), `OVERLAP_KEY`(함께 어기는 칸 하나와 `either` 칸 둘)는 `test_report.py`와 `test_run.py`도 가져다 쓴다.

점수 로직의 테스트는 파일 답지(`data/answer_key.json`)를 읽지 않는다. 파일 답지는 따로 매긴 결과(`data/key_labels.json`)에서 오고, 그 값은 다시 매기면 바뀐다. 2026-12-29에 파일 답지를 따로 매긴 결과로 바꾸자(심은 기준 말고 `fail`인 칸 8개, `either` 1칸) 파일 답지를 바탕으로 하던 테스트 7개가 떨어졌다. 코드는 맞았고 테스트가 "심은 기준만 `fail`"이라는 예전 답지를 숨은 전제로 두고 있었다. 그래서 바탕 답지를 테스트 안에서 짓고, 함께 어기는 칸과 `either` 칸은 그 위에 `key_with`로 얹는다. 파일 답지를 쓰는 테스트는 파일 답지 자체를 지키는 것(`test_answer_key_is_what_the_two_labellers_decided`)과 `test_report.py`의 "파일 답지로" 대조군뿐이다.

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

점수의 세 극단: 모두 탈락(잡은 것 10이지만 잘못된 탈락 20과 80), 답지와 같음(완벽), 첫 번째만 맞고 두 번째는 모두 통과(잡은 것 0, 두 번이 다른 것 10). 답지는 `baseline_key()`라 숫자가 파일 답지와 상관없이 정해진다(`fail` 칸이 심은 10칸뿐이므로 두 번이 다른 것도 10).

### `test_either_cells_are_left_out_of_scoring_but_runs_still_compare`, `test_overlap_fail_cell_is_reported_apart_from_the_planted_count`

`OVERLAP_KEY`로 답지를 바꾸고 답지를 따르는 판정자를 넣는다. `either` 두 칸은 `either_cells`로만 세지고 다른 칸의 판정 수가 줄며(74판정, 37칸), `runs_compared`는 60 그대로다. `fail`인 다른 칸은 `overlap_caught`/`overlap_cells`로 따로 세지고 `caught`/`planted`는 10/10 그대로다. 고침 계획 2.2의 1, 2번.

### `test_answer_key_is_what_the_two_labellers_decided`

파일 답지가 따로 매긴 결과와 칸마다 같은가. `key_labels.json`의 칸마다 두 사람(A, B)의 답이 같으면 그 값, 갈리면 `either`여야 하고, 두 파일의 사실표와 글 목록도 같아야 한다. 답지를 손으로 고치거나 매긴 결과만 바꾸고 답지를 두면 떨어진다. 점수 테스트가 파일 답지를 읽지 않게 바꾼 대신 파일 답지의 값은 이 테스트 하나가 지킨다.

### `test_verdicts_not_received_include_calls_never_made`

판정 목록에서 네 개를 지우면 `missing_verdicts`가 4다. 지운 것은 "호출을 하지 못한" 경우와 같다. 받은 것만 세던 첫 구현이면 0이 된다.

### `test_answer_key_accepts_either_and_rejects_other_values`, `test_answer_key_keeps_planted_cells_fail_and_clean_cells_pass`, `test_answer_key_must_cover_every_text_and_criterion`, `test_load_answer_key_refuses_a_broken_file`

`tables.answer_key_problems`가 `either`는 받고 `maybe`는 거절하는가, 멀쩡한 글의 `fail`과 심은 칸의 `pass`를 잡는가, 빠진 글과 기준을 잡는가, `load_answer_key`가 망가진 파일을 `ValueError`로 거절하는가.

### `test_each_forbidden_word_is_caught`, `test_each_slang_word_is_a_problem`, `test_each_relative_day_is_a_problem`

낱말마다 따로 넣어 본다(`@pytest.mark.parametrize`로 낱말 하나에 테스트 하나). 첫 묶음은 "매수", "오늘"처럼 낱말 하나씩만 넣어 봐서, 목록에서 다른 낱말을 지워도 아무 테스트도 떨어지지 않았다(고침 계획 2.6의 2, 3, 5, 6번). 은어 쪽은 `text_problems`가 은어를 문제로 치는지도 함께 본다(15번).

### `test_missing_caution_claim_is_caught_even_when_it_is_a_detail`

`weight`가 `detail`이고 `direction`이 `caution`인 주장 C3의 번호를 글에서 지운다. "핵심이거나 조심할 이유"라는 규칙의 둘째 갈래를 따로 본다(16번).

### `test_claim_count_upper_end_is_ten`, `test_easy_placeholder_upper_end_is_five`

경계의 바로 안쪽과 바로 바깥(주장 10개와 11개, 쉬운 글의 번호 5개와 6개). 아래쪽 끝만 보던 첫 묶음은 위쪽 끝을 바꿔도 지났다(7, 9번).

### `test_value_followed_by_an_unknown_particle_is_counted_as_odd`

`{F3}만큼`은 짝 목록에 없는 조사라 1로 센다(14번).

### `test_added_and_removed_sentences_count_as_changed_places`

문장을 하나 더하거나 지운 것도 "바뀐 곳" 하나로 센다. `replace`만 세면 문장을 끼워 넣은 결함이 자체 확인을 지난다(18번).

### `test_self_check_fails_when_planted_claim_replaces_an_unknown_claim`

결함의 주장 바꾸기가 없는 주장 `C99`를 가리키면 자체 확인이 "바꿀 주장 C99이 멀쩡한 목록에 없다"로 멈춘다(65번).

## 3. 망가뜨려 본 결과

| 고친 것 | 떨어진 테스트(이 파일) |
|---|---|
| 허용 문구 목록을 비움 | 허용 문구, 기준 자료, 자체 확인 넷 모두. `test_run.py`의 넷도 떨어졌다(자체 확인에서 멈추므로) |
| 심은 자리 비교를 끔 | `test_self_check_fails_when_variant_changes_two_places` |
| 방향 낱말 세기를 끔 | `test_text_counters_catch_each_problem` |
| 한 번만 탈락해도 잡은 것으로 셈 | `test_planted_defect_counts_as_caught_only_when_both_runs_fail` |

2026-12-29 고침 계획 1단계에서 같은 변이 73개를 새 코드에 다시 적용하고, 새 줄에 변이 33개를 더해 돌렸다(도구는 세션의 임시 폴더, 결과 106개 가운데 103개가 잡혔다. 살아남은 셋은 아무것도 바꾸지 않은 대조와 계획이 뺀 38, 57번). 이 파일의 테스트가 잡은 것:

| 변이 | 잡은 테스트 |
|---|---|
| 2, 3 금지어 "보장", "목표가"를 목록에서 지움 | `test_each_forbidden_word_is_caught` |
| 5 "어제"를 지움 | `test_each_relative_day_is_a_problem` |
| 6 "수급"을 지움, 15 `text_problems`가 은어를 문제로 치지 않음 | `test_each_slang_word_is_a_problem` |
| 7 주장 수의 위쪽 끝 10 → 11 | `test_claim_count_upper_end_is_ten` |
| 9 쉬운 글 번호 수의 위쪽 끝 5 → 6 | `test_easy_placeholder_upper_end_is_five` |
| 14 `odd_particles`가 늘 0 | `test_value_followed_by_an_unknown_particle_is_counted_as_odd` |
| 16 빠진 주장에서 `caution` 갈래를 지움 | `test_missing_caution_claim_is_caught_even_when_it_is_a_detail` |
| 18 `changed_blocks`가 `replace`만 셈 | `test_added_and_removed_sentences_count_as_changed_places` |
| 65 없는 주장을 바꾸려 해도 지남 | `test_self_check_fails_when_planted_claim_replaces_an_unknown_claim` |
| 새 줄: `either`를 pass 칸으로 셈, `fail` 다른 칸을 pass 칸으로 셈 | `test_either_cells_are_left_out_of_scoring_but_runs_still_compare` |
| 새 줄: 심은 칸을 답지의 `fail`로 정함, 함께 어기는 칸의 잡은 수를 세지 않음 | `test_overlap_fail_cell_is_reported_apart_from_the_planted_count` |
| 새 줄: 받지 못한 판정을 세지 않음 | `test_verdicts_not_received_include_calls_never_made` |
| 새 줄: 답지 값 확인, 멀쩡한 글 pass 확인, 심은 칸 fail 확인을 하나씩 지움, `either`를 허용 값에서 뺌 | `test_answer_key_accepts_either_and_rejects_other_values`, `test_answer_key_keeps_planted_cells_fail_and_clean_cells_pass` |

파일 답지를 따로 매긴 결과로 바꾸고 테스트를 `baseline_key()`로 옮긴 뒤(2026-12-29) 같은 106개를 다시 돌렸다. 103개가 잡혔고 살아남은 것은 앞과 같은 30(대조), 38, 57번이다. 앞에서 잡힌 변이 가운데 살아남은 것은 없다.

`score_editor`의 "두 번 모두" 규칙(변이 19)에 대해: 첫 구현 때 `test_planted_defect_counts_as_caught_only_when_both_runs_fail`을 빼고 돌리면 54개 가운데 나머지 53개가 모두 지났다(2026-12-29에 돌려 봄). 극단의 두 판정자는 어느 규칙으로 세도 잡은 수가 같아서다. 그 빈틈을 막으려고 이 테스트를 더했다.

## 4. 배운 것

- 점수 테스트는 "맞는 답"과 "모두 틀린 답"만으로는 부족하다. "반만 맞는 답"이 규칙의 경계를 드러낸다.
- 자체 확인은 자료가 스스로 적은 것(바꾸는 곳)을 믿지 말고 설계에서 고정한 값과 견줘야 한다.
- 목록을 지키는 테스트는 목록의 원소마다 하나씩 있어야 한다. 하나만 넣어 보면 나머지 원소는 지켜지지 않는다.
- 범위를 지키는 테스트는 양쪽 끝을 모두, 끝의 바로 안과 바로 밖으로 본다.
- 로직을 시험하는 테스트가 바뀔 수 있는 자료 파일을 바탕으로 삼으면, 자료가 바뀔 때 코드가 맞아도 떨어진다. 바탕은 테스트 안에서 짓고, 자료 파일은 그 파일을 지키는 테스트가 따로 본다.

## 5. 빈틈과 다음에 할 일

- 방향 낱말이 양쪽 모두 있는 문장은 시험하지 않는다(알려진 한계).
- 방향 낱말 목록(`UP_WORDS`, `DOWN_WORDS`)은 낱말마다 시험하지 않는다. 기준 자료가 쓰는 낱말만 자체 확인으로 간접 확인된다.
