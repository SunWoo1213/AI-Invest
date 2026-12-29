# experiments/stage0/dry.py — 연습 모드의 가짜 응답

## 1. 한 줄 요약

키도 네트워크도 없이, 모델 대신 파일에 써 둔 응답을 돌려준다. 이 파일이 없으면 스크립트를 확인하려고 매번 돈을 써야 한다.

## 2. 생긴 계기

설계 3.8 "연습 모드: 키 없이, 모델 대신 파일에 써 둔 가짜 응답으로 끝까지 돈다".

## 3. 구성 요소

### `canned_path`, `canned_text` (11–26줄)

| 일 | 가짜 응답 |
|---|---|
| A | `canned/a_<사실표>.json`이 있으면 그것, 없으면 기준 주장 목록 `data/<사실표>/claims.json` |
| B | 기준 글 `data/<사실표>/easy.json`, `expert.json` |
| B 견줄 짝 | `canned/b_plain_<사실표>.json` (번호 없는 글) |
| C | `data/answer_key.json`에서 만든 답. 답지가 `fail`인 기준은 `fail`, `pass`와 `either`인 기준은 `pass` |

- `canned/a_ust10y.json`은 기준 목록을 복사하고 주장 C4의 `direction`을 `"Caution"`으로 바꾼 것이다. `fix_enum_case`가 실제로 도는지 보려는 것이다. 연습 결과의 `enum_case_fixed: 3번`은 이 파일을 세 모델이 받아서다.
- **왜 `either`를 바꾸나**: 판정의 값은 `pass`와 `fail` 둘뿐이다(`schemas.Verdict`). 답지의 `either`를 그대로 넣으면 가짜 답이 스키마를 어겨 일 C의 36번이 모두 `schema_mismatch`가 된다. `either` 칸은 채점에서 빠지므로 `pass`로 답해도 점수는 같다. 고침 계획 2.2 2번.
- 답지는 `tables.load_answer_key`로 읽는다. 규칙에 어긋난 답지면 가짜 답을 만들기 전에 멈춘다.
- C의 가짜 답이 답지를 따르므로 연습 결과의 합격 기준 5~7은 늘 "맞음"이다. 판정 결과가 아니라 **세는 코드가 끝까지 도는지**의 확인이다.

### `dry_reply` (29–38줄)

`Reply`를 만든다. 토큰 수는 `plan.assumed_tokens`의 가정한 크기다. 그래서 연습 결과의 돈은 가정이고, `summary.md`에 그렇게 적힌다. 멈춘 이유는 `"dry_run"`.

## 4. 쓰는 곳

`run.DryBackend`.

## 5. 바뀐 역사

- 브랜치 `feat/stage0-small-test-script`의 첫 커밋에서 만들었다.
- 브랜치 `fix/stage0-materials-and-key`(고침 계획 `docs/harness/records/project/stage0-materials-fix-plan-2026-12-29.md` 2.2): 일 C의 가짜 답을 답지에서 만들며 `either`를 `pass`로 바꾼다.

## 6. 알려진 한계

- 연습 모드는 실패(거부, 잘림, 형식 어김)를 만들지 않는다. 실패의 길은 `tests/test_callers.py`와 `tests/test_run.py`가 가짜 HTTP로 확인한다.
- `canned/a_ust10y.json`은 기준 목록의 복사본이다. 기준 목록을 고쳐도 따라가지 않는다. 연습 모드에서만 쓰므로 결과에 영향은 없다.

## 7. 고칠 때 볼 것

- 지시나 세기를 바꾸고 연습 모드가 지나는지 본 다음에 실제로 돌린다.

## 8. 검수할 때 볼 것

- 연습 모드가 실제 모드와 다른 길을 타는 곳은 이 파일 하나뿐인가?

## 9. 스스로 답해 볼 질문

1. 연습 결과에서 합격 기준 5가 "맞음"인 것은 무엇을 보여 주고 무엇을 보여 주지 않는가?
2. 답지의 `either`를 가짜 답에서 `fail`로 바꾸면 연습 결과의 어느 숫자가 바뀌고 어느 숫자는 그대로인가?
