# 단계 0 작은 시험

설계서: [`docs/harness/records/project/stage0-small-test-design-2026-12-24.md`](../../docs/harness/records/project/stage0-small-test-design-2026-12-24.md).
코드 설명: [`docs/study/code/stage0-run.md`](../../docs/study/code/stage0-run.md).

지은 사실표 두 개로 세 가지를 본다.

- 일 A: 모델이 사실표에서 번호를 단 주장 목록을 쓰는가.
- 일 B: 모델이 그 목록을 쉬운 글과 전문가 글로 옮기는가.
- 일 C: 편집장 모델이 일부러 결함을 심은 글을 잡는가.

앱(`backend/`)과는 서로 불러 쓰지 않는다. 리포트 생성과도 관계없다.

## 준비

이 폴더에서 돈다. 가상환경은 저장소 밖에 두어도 된다.

```bash
cd experiments/stage0
python3 -m venv /tmp/stage0-venv
/tmp/stage0-venv/bin/pip install -r requirements.txt
```

## 연습 모드 (키 없음, 돈 안 듦)

```bash
/tmp/stage0-venv/bin/python run.py --dry-run
```

모델 대신 써 둔 가짜 응답(`canned/`, 없으면 `data/`의 기준 자료)으로 끝까지 돈다.
결과는 `runs/<시각>-dry/`에 생기고 커밋하지 않는다(`.gitignore`).
돌리기 전에 읽을 것(용어 풀이, 기준 주장 목록, 멀쩡한 글, 심은 결함)이 `review.md` 1절에 나오므로, 실제로 돌리기 전 검수에도 이 모드를 쓴다.

## 실제 모드 (돈이 든다)

```bash
export OPENAI_API_KEY=...      # 직접 넣는다
export ANTHROPIC_API_KEY=...
/tmp/stage0-venv/bin/python run.py --spend            # 90번 모두
/tmp/stage0-venv/bin/python run.py --spend --task a   # 일 하나만 (a, b, c)
```

- `--spend`가 없으면 돌지 않는다.
- 이 스크립트가 읽는 환경변수는 `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` 둘뿐이다. `.env` 파일은 읽지 않는다. 키와 HTTP 머리는 출력하지도 파일에 쓰지도 않는다. 다만 두 SDK는 클라이언트를 만들 때 자기 설정 변수(`OPENAI_ORG_ID`, `OPENAI_PROJECT_ID`, `ANTHROPIC_BASE_URL` 같은 것)가 있으면 스스로 읽는다. 돌리는 셸에 그런 변수가 있는지 먼저 본다.
- 돌기 전에 자체 확인(심은 글 10벌이 코드의 세기를 지나고 심은 자리에서만 다른가)을 하고, 떨어지면 돌지 않는다.
- 돌기 전에 모델이 있는지 모델 API로 확인한다.
- 호출 수와 가정한 크기로 계산한 비용을 먼저 보여 준다. 가정이지 잰 값이 아니다.
- 호출마다 "지금까지 쓴 돈 + 이 호출이 들 수 있는 가장 큰 돈"이 3달러를 넘으면 그 호출 전에 멈춘다.

## 결과 폴더 `runs/<시각>/`

| 파일 | 내용 |
|---|---|
| `calls/NNN_<일>_<사실표>_..._<모델>.json` | 보낸 지시와 입력, 받은 글, 멈춘 이유, 실패 이름, 토큰 수, 걸린 시간, 달러, 코드가 센 것 |
| `counts.json` | 호출마다 코드가 센 것만 모은 것 |
| `summary.md` | 합격 기준 1, 3, 5, 6, 7의 결과, 호출마다의 표, 추정과 실제 비용 |
| `review.md` | 사용자가 읽는 판정지. 모델 이름과 번호를 달고 쓴 글인지는 가렸다 |
| `answers.md` | 판정지의 답(어느 목록과 글을 어느 모델이 썼는지, 섞은 씨앗) |

실패 이름: `refusal`, `truncated_by_limit`, `schema_mismatch`, `unexpected_stop`(그 밖의 멈춘 이유), `api_error`(SDK가 재시도한 뒤에도 난 통신 오류). `enum_case_fixed`는 실패가 아니라 고친 횟수다.

## 시험

```bash
/tmp/stage0-venv/bin/python -m pytest -q
```

연습 모드와 가짜 HTTP 응답으로만 돈다. 네트워크와 키를 쓰지 않는다. CI에서는 돌지 않는다.
