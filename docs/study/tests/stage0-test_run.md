# experiments/stage0/tests/test_run.py

돌리는 법: `cd experiments/stage0 && python -m pytest tests/test_run.py -q`. 결과 폴더는 pytest가 주는 임시 폴더(`tmp_path`)에 생기고 저장소에는 남지 않는다.

## 1. 이 파일이 지키는 것

스크립트를 처음부터 끝까지: 돈이 드는 모드는 `--spend` 없이 돌지 않는다, 키가 없으면 분명한 말로 멈춘다, 연습 모드는 완전한 결과 폴더를 만든다, 판정지는 가려져 있다, 돈의 상한은 넘기 전에 멈춘다, 응답이 최악의 가정보다 큰 입력을 보고하면 바로 멈춘다, 자체 확인이나 답지 확인에서 떨어지면 한 번도 부르지 않는다, 키는 어디에도 새지 않는다.

## 2. 테스트마다

### `test_plan_has_ninety_calls`

A 6, B 8, 견줄 짝 4, C 72. 설계 3.6의 수.

### `test_real_run_needs_spend_flag`

`run.main(["--out", …])`(아무 모드도 없음)이 2를 돌려주고 폴더를 만들지 않는다.

### `test_real_run_without_keys_stops_with_a_clear_message`

`monkeypatch.delenv`로 두 환경변수를 지운 채 `--spend`로 부른다. 종료 코드 2, 출력에 비어 있는 변수의 이름, 추적 정보(`Traceback`) 없음. `monkeypatch`는 테스트가 끝나면 환경을 되돌려 준다.

### `test_dry_run_writes_a_complete_blinded_run_folder`

연습 모드로 90번을 돌리고 확인: `calls/` 90개, `review.md`에 모델 이름(`gpt-6`, `claude-`)과 "번호 없이 쓴 글"이 없음, `answers.md`에는 "번호 없이 쓴 글"과 "번호를 달고 쓴 글"이 모두 있음(어느 쪽이 번호를 단 글인지 답이 실제로 적혀 있어야 한다), `summary.md`에 "호출: 90 / 90", `enum_case_fixed: 3번`, "못 미침" 없음, "답지를 다시 볼 칸" 절이 있고 연습 모드에서는 "없음", 호출 기록의 `request`에 정해진 네 항목만 있음(키나 머리가 들어갈 자리가 없다).

### `test_one_task_only`

`--task a`면 6번.

### `test_spend_cap_stops_before_the_call_that_could_cross_it`

`monkeypatch.setattr(run, "SPEND_CAP_USD", 0.05)`로 상한을 낮춘다. terra 한 번의 최악이 0.05달러를 넘으므로 A의 6번을 다 돌기 전에 멈추고 종료 코드 3, `summary.md`에 까닭이 적힌다.

- **함정**: `run.py`가 `from plan import SPEND_CAP_USD`로 값을 가져왔으므로 `plan.SPEND_CAP_USD`를 바꾸면 효과가 없다. 쓰는 쪽 모듈(`run`)의 이름을 바꿔야 한다.

### `test_rejected_key_stops_without_showing_the_key`, `test_missing_model_stops_the_run`, `test_server_error_is_recorded_as_api_error`

`RealBackend`에 가짜 HTTP를 물린다. 401 응답의 글에 키를 넣어 두고, 멈춤의 말에 그 키가 없는지 본다. 404는 "찾지 못했다", 500은 `api_error`와 `InternalServerError:500`.

### `test_dry_run_and_spend_together_are_refused`

두 옵션을 함께 주면 종료 코드 2이고 결과 폴더를 만들지 않는다(변이 60).

### `test_failed_self_check_stops_before_any_call`

`run.load_tables`를 바꿔 ust10y J3의 심은 문장에 "오늘"을 넣는다. 종료 코드 1, 자체 확인의 말, 결과 폴더 없음. 자체 확인을 건너뛰거나(62) 떨어져도 0을 돌려주면(61) 떨어진다.

### `test_broken_answer_key_stops_before_any_call`

`run.load_answer_key`가 `ValueError`를 내게 바꾼다. 종료 코드 1, "답지가 규칙에 맞지 않아", 결과 폴더 없음.

### `test_reply_reporting_more_input_than_the_bound_stops_right_after_that_call`, `test_reply_reporting_exactly_the_bound_does_not_stop`

`DryBackend.ask`를 바꿔 응답이 입력 토큰 1,000,000개를 보고하게 한다. 첫 호출 뒤에 멈추고(호출 파일 1개), 종료 코드 3, `summary.md`에 "최악의 입력"이 적힌다. 1,000,000은 어느 요청의 최악의 입력(최대 21,580)보다도 크다. 보고가 최악의 입력과 **같으면** 멈추지 않는다(`>`와 `>=`를 가른다).

### `test_spend_adds_up_and_stops_only_when_it_would_cross_the_cap`

`run.cost_usd`와 `run.worst_case_cost`를 늘 1.0달러를 돌려주게 바꾼다. 상한 3달러에서 세 번 부르고(1+1+1 = 3, 넘지 않음), 네 번째 전에 "4번째 호출 전에 쓴 돈 3.0000달러"로 멈춘다. 한 줄로 셋을 가른다: 쓴 돈을 더하지 않으면 끝까지 돌고(52), 쓴 돈을 보지 않으면 끝까지 돌고(51), `>=`로 견주면 세 번째 전에 멈춘다(53). 값이 정수라 소수점 오차가 끼지 않는다.

### `test_call_cost_counts_input_and_output_tokens`, `test_empty_reply_is_a_schema_mismatch`

`run_one`을 바로 부른다. 기록의 비용이 입력과 출력을 모두 넣은 값인가(64), 글이 비어 있는 응답이 `schema_mismatch`인가(58).

### `test_editor_matches_follow_the_key`, `test_either_cell_match_is_left_empty`, `test_dry_editor_answers_pass_for_either_and_fail_only_for_fail`

`count_answer`의 `matches`가 답지와 같은 판정이면 참, 다르면 거짓(59), `either` 칸이면 `None`. 연습 모드의 가짜 판정은 `fail`만 `fail`이고 `pass`와 `either`는 `pass`.

답지는 `test_checks.py`의 `key_with`로 테스트 안에서 짓는다(심은 기준만 `fail`, 나머지 `pass`). 처음에는 파일 답지를 읽었는데, 2026-12-29에 파일 답지가 따로 매긴 결과로 바뀌어 samsung J2 글의 J1이 `fail`(함께 어기는 칸)이 되자 "J1 탈락 판정은 거짓"이라는 단언이 떨어졌다. 코드는 맞았고 테스트의 전제가 낡았다. 지금은 같은 판정을 두 답지로 본다. 바탕 답지에서는 J1이 거짓, J1을 `fail`로 얹은 답지에서는 참이다. 함께 어기는 칸에서도 `matches`가 답지를 따른다는 것을 이 둘째 단언이 보인다.

### `test_rejected_key_during_a_call_stops_without_showing_the_key`, `test_rejected_key_during_a_run_ends_it_with_exit_3`

모델 확인(`/models/`)은 지나고 생성 호출에서 401을 받는 가짜 HTTP. 오류 글에 `SECRET`을 넣어 둔다. `ask`는 `StopRun`을 내고 그 말에 `SECRET`이 없다(55, 56). `main`은 종료 코드 3, "openai 키가 거부됐다(AuthenticationError:401)", 출력과 결과 폴더 어디에도 `SECRET`이 없고 호출 파일은 0개다.

## 3. 망가뜨려 본 결과

| 고친 것 | 떨어진 테스트 |
|---|---|
| 상한을 최악 비용 없이 확인(`spent > SPEND_CAP_USD`) | `test_spend_cap_stops_before_the_call_that_could_cross_it` |
| 오류 글을 그대로 씀(`return str(error)`) | `test_rejected_key_stops_without_showing_the_key`, `test_server_error_is_recorded_as_api_error` |
| `--spend` 없이 실제 모드 허용 | `test_real_run_needs_spend_flag` |
| 판정지에 모델 이름을 적음 | `test_dry_run_writes_a_complete_blinded_run_folder` |

2026-12-29 고침 계획 1단계의 변이 다시 돌리기에서 이 파일이 잡은 것(번호는 고침 계획 2.6의 번호):

| 변이 | 잡은 테스트 |
|---|---|
| 50 상한이 최악 비용을 보지 않음 | `test_spend_cap_stops_before_the_call_that_could_cross_it`, `test_spend_adds_up_and_stops_only_when_it_would_cross_the_cap` |
| 51 쓴 돈을 보지 않음, 52 쓴 돈을 더하지 않음, 53 `>` → `>=` | `test_spend_adds_up_and_stops_only_when_it_would_cross_the_cap` |
| 54 멈춤의 종료 코드 3 → 0 | 상한, 입력 지킴이, 키 거부 테스트 넷 |
| 55 키 거부의 말에 공급자의 오류 글을 넣음, 56 401이 멈추지 않음 | `test_rejected_key_during_a_call_stops_without_showing_the_key`, `test_rejected_key_during_a_run_ends_it_with_exit_3` |
| 58 빈 글이 `schema_mismatch`가 아님 | `test_empty_reply_is_a_schema_mismatch` |
| 59 `matches`를 뒤집음 | `test_editor_matches_follow_the_key` |
| 60 두 옵션을 함께 허용 | `test_dry_run_and_spend_together_are_refused` |
| 61 자체 확인 실패의 종료 코드 1 → 0, 62 자체 확인을 건너뜀 | `test_failed_self_check_stops_before_any_call` |
| 64 기록의 비용이 출력을 빼고 계산 | `test_call_cost_counts_input_and_output_tokens` |
| 73 `answers.md`가 번호를 단 글을 숨김 | `test_dry_run_writes_a_complete_blinded_run_folder` |
| 새 줄: `either`의 `matches`를 거짓으로 | `test_either_cell_match_is_left_empty` |
| 새 줄: 가짜 판정이 `either`를 `fail`로 | `test_dry_editor_answers_pass_for_either_and_fail_only_for_fail` |
| 새 줄: 입력 지킴이를 지움 | `test_reply_reporting_more_input_than_the_bound_stops_right_after_that_call` |
| 새 줄: 입력 지킴이 `>` → `>=` | `test_reply_reporting_exactly_the_bound_does_not_stop` (처음 돌렸을 때 살아남아 더한 테스트) |
| 새 줄: 답지 확인 실패의 종료 코드 1 → 0 | `test_broken_answer_key_stops_before_any_call` |
| 새 줄: 요약에서 "답지를 다시 볼 칸" 줄을 뺌 | `test_dry_run_writes_a_complete_blinded_run_folder` (처음 돌렸을 때 살아남아 단언을 더했다) |

파일 답지를 바꾸고 바탕 답지를 테스트 안에서 짓게 고친 뒤(2026-12-29) 같은 106개를 다시 돌렸다. 103개가 잡혔고 살아남은 것은 앞과 같다.

살아남은 것: 57번(`check_models`의 `from None`을 지움). 계획이 뺀 번호다. `from None`은 예외의 사슬을 숨겨 추적 정보에 앞 예외의 글이 찍히지 않게 하는데, 테스트는 `main`의 출력만 보고 `main`은 추적을 찍지 않으므로 이 차이를 볼 길이 없다.

## 4. 배운 것

- 비밀이 새지 않는다는 것은 "비밀을 넣은 가짜 오류를 주고 출력에서 찾아본다"로 시험할 수 있다.
- 돈의 상한처럼 실제로 돈을 써야 닿는 규칙도, 상한 값을 낮추면 연습 모드로 시험할 수 있다.
- 경계(`>`와 `>=`)를 가르려면 경계에 정확히 닿는 입력이 있어야 한다. 비용을 1.0달러로 고정하면 "세 번째에서 정확히 3달러"를 만들 수 있다. 실제 값의 비용으로는 3달러에 정확히 닿지 않는다.
- 변이를 여럿 함께 돌릴 때, 테스트가 저장소 안의 고정된 경로를 쓰면 한 변이가 만든 폴더가 다른 변이의 결과를 흐린다. 경로에 실행마다 새로 만든 임의의 이름을 넣어 겹치지 않게 했다(`test_labelpack.py`). pytest의 임시 폴더 이름(`tmp_path.name`)은 테스트 이름에서 나와 프로세스가 달라도 같으므로 이 목적에 쓸 수 없었다.

## 5. 빈틈과 다음에 할 일

- 실제 모드의 끝에서 끝까지(키 있음, 실제 응답)는 시험하지 않는다. 사용자가 `--task a`로 먼저 돌려 보는 것이 첫 확인이다.
- 키가 거부되어 도중에 멈춘 경우는 종료 코드, 말, 비밀이 없음, 호출 파일 0개까지 본다. `summary.md`의 나머지 모양은 보지 않는다.
- 입력 지킴이는 응답이 보고한 토큰을 믿는다. 보고가 실제보다 작은 경우는 시험할 수 없다.
