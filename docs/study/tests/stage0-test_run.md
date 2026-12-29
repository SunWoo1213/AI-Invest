# experiments/stage0/tests/test_run.py

돌리는 법: `cd experiments/stage0 && python -m pytest tests/test_run.py -q`. 결과 폴더는 pytest가 주는 임시 폴더(`tmp_path`)에 생기고 저장소에는 남지 않는다.

## 1. 이 파일이 지키는 것

스크립트를 처음부터 끝까지: 돈이 드는 모드는 `--spend` 없이 돌지 않는다, 키가 없으면 분명한 말로 멈춘다, 연습 모드는 완전한 결과 폴더를 만든다, 판정지는 가려져 있다, 돈의 상한은 넘기 전에 멈춘다, 키는 어디에도 새지 않는다.

## 2. 테스트마다

### `test_plan_has_ninety_calls`

A 6, B 8, 견줄 짝 4, C 72. 설계 3.6의 수.

### `test_real_run_needs_spend_flag`

`run.main(["--out", …])`(아무 모드도 없음)이 2를 돌려주고 폴더를 만들지 않는다.

### `test_real_run_without_keys_stops_with_a_clear_message`

`monkeypatch.delenv`로 두 환경변수를 지운 채 `--spend`로 부른다. 종료 코드 2, 출력에 비어 있는 변수의 이름, 추적 정보(`Traceback`) 없음. `monkeypatch`는 테스트가 끝나면 환경을 되돌려 준다.

### `test_dry_run_writes_a_complete_blinded_run_folder`

연습 모드로 90번을 돌리고 확인: `calls/` 90개, `review.md`에 모델 이름(`gpt-6`, `claude-`)과 "번호 없이 쓴 글"이 없음, `answers.md`에는 있음, `summary.md`에 "호출: 90 / 90", `enum_case_fixed: 3번`, "못 미침" 없음, 호출 기록의 `request`에 정해진 네 항목만 있음(키나 머리가 들어갈 자리가 없다).

### `test_one_task_only`

`--task a`면 6번.

### `test_spend_cap_stops_before_the_call_that_could_cross_it`

`monkeypatch.setattr(run, "SPEND_CAP_USD", 0.05)`로 상한을 낮춘다. terra 한 번의 최악이 0.05달러를 넘으므로 A의 6번을 다 돌기 전에 멈추고 종료 코드 3, `summary.md`에 까닭이 적힌다.

- **함정**: `run.py`가 `from plan import SPEND_CAP_USD`로 값을 가져왔으므로 `plan.SPEND_CAP_USD`를 바꾸면 효과가 없다. 쓰는 쪽 모듈(`run`)의 이름을 바꿔야 한다.

### `test_rejected_key_stops_without_showing_the_key`, `test_missing_model_stops_the_run`, `test_server_error_is_recorded_as_api_error`

`RealBackend`에 가짜 HTTP를 물린다. 401 응답의 글에 키를 넣어 두고, 멈춤의 말에 그 키가 없는지 본다. 404는 "찾지 못했다", 500은 `api_error`와 `InternalServerError:500`.

## 3. 망가뜨려 본 결과

| 고친 것 | 떨어진 테스트 |
|---|---|
| 상한을 최악 비용 없이 확인(`spent > SPEND_CAP_USD`) | `test_spend_cap_stops_before_the_call_that_could_cross_it` |
| 오류 글을 그대로 씀(`return str(error)`) | `test_rejected_key_stops_without_showing_the_key`, `test_server_error_is_recorded_as_api_error` |
| `--spend` 없이 실제 모드 허용 | `test_real_run_needs_spend_flag` |
| 판정지에 모델 이름을 적음 | `test_dry_run_writes_a_complete_blinded_run_folder` |

## 4. 배운 것

- 비밀이 새지 않는다는 것은 "비밀을 넣은 가짜 오류를 주고 출력에서 찾아본다"로 시험할 수 있다.
- 돈의 상한처럼 실제로 돈을 써야 닿는 규칙도, 상한 값을 낮추면 연습 모드로 시험할 수 있다.

## 5. 빈틈과 다음에 할 일

- 실제 모드의 끝에서 끝까지(키 있음, 실제 응답)는 시험하지 않는다. 사용자가 `--task a`로 먼저 돌려 보는 것이 첫 확인이다.
- 키가 거부되어 도중에 멈춘 경우(종료 코드 3)의 결과 폴더 모양은 시험하지 않는다.
