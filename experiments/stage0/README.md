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
편집장(일 C)의 가짜 답은 답지에서 만든다. 답지가 `fail`인 칸은 탈락, `pass`와 `either`인 칸은 통과로 답한다.
결과는 `runs/<시각>-dry/`에 생기고 커밋하지 않는다(`.gitignore`).
돌리기 전에 읽을 것(용어 풀이, 기준 주장 목록, 멀쩡한 글, 심은 결함)이 `review.md` 1절에 나오므로, 실제로 돌리기 전 검수에도 이 모드를 쓴다.

## 실제 모드 (돈이 든다)

```bash
export OPENAI_API_KEY=...      # 직접 넣는다
export ANTHROPIC_API_KEY=...
/tmp/stage0-venv/bin/python run.py --spend            # 90번 모두
/tmp/stage0-venv/bin/python run.py --spend --task a   # 일 하나만 (a, b, c)
```

- `--spend`가 없으면 돌지 않는다. `--dry-run`과 함께 붙여도 돌지 않는다.
- 이 스크립트가 읽는 환경변수는 `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` 둘뿐이다. `.env` 파일은 읽지 않는다. 키와 HTTP 머리는 출력하지도 파일에 쓰지도 않는다.
- 다만 두 SDK는 클라이언트를 만들 때 자기 변수를 스스로 읽는다. 돌리는 셸에 아래 변수가 있는지 먼저 본다(SDK `openai` 3.76.1, `anthropic` 2.25.0의 소스에서 확인).
  - OpenAI: `OPENAI_ADMIN_KEY`, `OPENAI_ORG_ID`, `OPENAI_PROJECT_ID`, `OPENAI_WEBHOOK_SECRET`, `OPENAI_BASE_URL`, `OPENAI_CUSTOM_HEADERS`, `OPENAI_LOG`
  - Anthropic: `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL`, `ANTHROPIC_CUSTOM_HEADERS`, `ANTHROPIC_WEBHOOK_SIGNING_KEY`, `ANTHROPIC_LOG`, `ANTHROPIC_PROFILE`, `ANTHROPIC_CONFIG_DIR`, 그리고 워크로드 인증 변수(`ANTHROPIC_FEDERATION_RULE_ID`, `ANTHROPIC_ORGANIZATION_ID`, `ANTHROPIC_IDENTITY_TOKEN`, `ANTHROPIC_IDENTITY_TOKEN_FILE`, `ANTHROPIC_SERVICE_ACCOUNT_ID`, `ANTHROPIC_WORKSPACE_ID`, `ANTHROPIC_SCOPE`)
  - 둘 다: 프록시 변수(`HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, `NO_PROXY`)
  - Anthropic SDK는 클라이언트를 만들 때 설정 파일 `~/.config/anthropic/active_config`도 연다(`ANTHROPIC_CONFIG_DIR`이 있으면 그 폴더).
- 돌기 전에 자체 확인(심은 글 10벌이 코드의 세기를 지나고 심은 자리에서만 다른가)과 답지 확인(값이 `pass`, `fail`, `either` 가운데 하나인가, 멀쩡한 글은 모두 `pass`이고 심은 기준은 `fail`인가)을 하고, 떨어지면 돌지 않는다.
- 돌기 전에 모델이 있는지 모델 API로 확인한다.
- 호출 수와 가정한 크기로 계산한 비용을 먼저 보여 준다. 가정이지 잰 값이 아니다.
- 돈의 상한은 3달러다. 호출마다 보낼 요청을 먼저 만들고, "지금까지 쓴 돈 + 이 호출이 들 수 있는 가장 큰 돈"이 3달러를 넘으면 그 호출 전에 멈춘다. 가장 큰 돈은 출력 한도(16,000토큰)를 다 쓰고, 입력은 "가정한 입력의 두 배"와 "보낼 지시문, 입력, 스키마의 UTF-8 바이트 수 + 2,000" 가운데 큰 쪽이라고 보고 계산한다.
- 응답이 보고한 입력 토큰이 그 큰 쪽보다 많으면 그 호출 바로 뒤에 멈춘다. 토큰 수가 바이트 수를 넘지 않는다는 것과 두 회사가 요청에 더하는 숨은 토큰이 2,000 안이라는 것은 추론이고 확인한 값이 아니라서 둔 장치다.
- 그래서 상한은 호출 하나만큼은 넘을 수 있다. 멈추는 것은 넘긴 호출의 뒤다.
- 호출 도중에 키가 거부되면(인증, 권한 오류) 그 자리에서 멈춘다. 오류의 종류와 상태 번호만 적고 공급자의 오류 글은 적지 않는다(OpenAI의 401 글에는 키의 일부가 들어 있다).

## 종료 코드

| 코드 | 뜻 |
|---|---|
| 0 | 끝까지 돌았다 |
| 1 | 자체 확인이나 답지 확인에서 떨어져 호출을 한 번도 하지 않았다 |
| 2 | 옵션이 잘못됐거나, 키가 든 환경변수가 비었거나, 모델 확인에서 멈췄다. 결과 폴더를 만들지 않는다 |
| 3 | 도는 도중에 멈췄다. 돈의 상한, 응답이 보고한 입력 토큰이 최악의 가정보다 많음, 호출 도중의 키 거부. 멈춘 이유는 `summary.md`의 "멈춘 이유"에 있다 |

## 결과 폴더 `runs/<시각>/`

| 파일 | 내용 |
|---|---|
| `calls/NNN_<일>_<사실표>_..._<모델>.json` | 보낸 지시와 입력, 받은 글, 멈춘 이유, 실패 이름, 토큰 수, 걸린 시간, 달러, 코드가 센 것 |
| `counts.json` | 호출마다 코드가 센 것만 모은 것 |
| `summary.md` | 합격 기준 1, 3, 5, 6, 7의 결과, 참고 줄(함께 어기는 칸, 채점에서 뺀 칸, 답지를 다시 볼 칸), 호출마다의 표, 추정과 실제 비용 |
| `review.md` | 사용자가 읽는 판정지. 모델 이름과 번호를 달고 쓴 글인지는 가렸다 |
| `answers.md` | 판정지의 답(어느 목록과 글을 어느 모델이 썼는지, 섞은 씨앗) |

실제 실행의 결과 폴더는 커밋한다(설계서 3.8). 지은 값과 모델의 답뿐이고 키는 들어가지 않는다. 그래도 커밋하기 전에 한 번 읽는다. 연습 모드의 결과(`runs/*-dry/`)는 커밋하지 않는다.

합격 기준 5~7은 이렇게 센다(고침 계획 `docs/harness/records/project/stage0-materials-fix-plan-2026-12-29.md` 2.2).

- 답지(`data/answer_key.json`)의 칸은 `pass`, `fail`, `either` 가운데 하나다. `either`는 따로 매긴 두 조(모두 Claude 계열 모델)의 답이 갈린 칸이라 채점에서 뺀다.
- 답지의 값은 `data/key_labels.json`(답지를 쓴 쪽이 아닌 두 조가 따로 매긴 결과)에서 나온다. 둘이 같으면 그 값, 갈리면 `either`다. 그래서 심은 기준 말고도 `fail`인 칸(함께 어기는 칸)이 있다. 두 파일이 맞는지는 `tests/test_checks.py`의 `test_answer_key_is_what_the_two_labellers_decided`가 본다.
- 기준 5: 심은 기준의 칸 10개 가운데 두 번 모두 탈락으로 잡은 것이 8개 이상.
- 기준 6: 멀쩡한 글에서 잘못된 탈락 0번.
- 기준 7: 심은 글의 다른 기준 가운데 답이 `pass`인 칸에서 잘못된 탈락이 채점한 판정의 10% 이하. 비율 옆에 윌슨 95% 구간과 칸의 수를 적고, 채점하는 칸이 15칸보다 적으면 "거친 값"이라고 적는다.
- 받지 못한 판정이 하나라도 있으면 그 모델의 기준 5~7은 "잴 수 없음"이다.

실패 이름: `refusal`, `truncated_by_limit`, `schema_mismatch`, `unexpected_stop`(그 밖의 멈춘 이유), `api_error`(SDK가 재시도한 뒤에도 난 통신 오류). `enum_case_fixed`는 실패가 아니라 고친 횟수다.

## 시험

```bash
/tmp/stage0-venv/bin/python -m pytest -q
```

연습 모드와 가짜 HTTP 응답으로만 돈다. 네트워크와 키를 쓰지 않는다. CI에서는 돌지 않는다.

## 답지를 따로 매길 꾸러미 (`labelpack.py`)

편집장이 받는 입력 12벌(사실표 2개 × 멀쩡한 글과 심은 글 5벌)을 답 없이 섞어서 저장소 밖에 쓴다. 고침 계획 2.1의 따로 매기기에 쓴다.

```bash
/tmp/stage0-venv/bin/python run.py --dry-run --task c --out /tmp/stage0-runs
/tmp/stage0-venv/bin/python labelpack.py /tmp/stage0-runs/<시각>-dry /tmp/stage0-packet /tmp/stage0-secret/mapping.json
```

- 연습 모드 결과의 `calls/`에서 일 C의 요청 가운데 지시문과 입력만 꺼낸다. 받은 답, 코드가 센 것, 파일 이름은 쓰지 않는다.
- 같은 글의 요청은 모델과 회차가 달라도 같아야 하고, 서로 다른 요청이 12벌이 아니면 멈춘다.
- 꾸러미 폴더에는 `set-01.md`~`set-12.md`만 쓴다. 어느 번호가 어느 글인지는 다른 경로의 대응표에 쓴다.
- 두 경로가 저장소 안이거나, 대응표가 꾸러미 폴더 안이거나, 꾸러미 폴더가 비어 있지 않으면 쓰지 않는다(종료 코드 2).
- 매기는 쪽에는 꾸러미 폴더의 경로만 준다. 저장소를 읽지 말라는 것은 지시이고 기술로 막지는 않는다.
