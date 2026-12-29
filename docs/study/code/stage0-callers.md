# experiments/stage0/callers.py — 두 회사의 모델을 부르고 답을 읽기

## 1. 한 줄 요약

OpenAI와 Anthropic의 공식 SDK로 모델을 한 번 부르고, 응답에서 글, 멈춘 이유, 토큰 수를 같은 모양(`Reply`)으로 꺼낸다. 받은 JSON을 검증하고 고르기 값의 대소문자를 맞춘다. 이 파일이 없으면 두 회사의 서로 다른 응답 모양이 스크립트 곳곳에 퍼진다.

## 2. 생긴 계기

설계 1절(근거)과 3.8(호출 모양, 실패 이름). 구현하며 OpenAI 호출 방법을 바꿨다(설계 9.2의 1번).

## 3. 구성 요소

### `Reply` (23–30줄)

두 회사 응답의 공통 모양. `failure`가 `None`이면 정상으로 끝난 것이다.

### `call_openai` (77–87줄)

```python
client.responses.create(
    model=..., instructions=지시, input=입력,
    text={"format": {"type": "json_schema", "name": ..., "schema": ..., "strict": True}},
    reasoning={"effort": "medium"},
    max_output_tokens=16000,
    store=False,
)
```

| 인자 | 왜 |
|---|---|
| `text.format`의 `json_schema`, `strict: True` | 모델이 스키마 모양으로만 답하게 한다 |
| `reasoning.effort = "medium"` | 네 모델의 깊이를 같게(설계 3.6) |
| `max_output_tokens=16000` | Anthropic과 같은 한도. 돈의 상한이 최악을 계산하려면 끝이 있어야 한다 |
| `store=False` | 기본으로는 응답이 30일 동안 저장된다(설계 3.8) |

- **버린 대안: `responses.parse(..., text_format=모델)`** (설계의 첫 판). 가짜 HTTP 응답으로 돌려 보니, 출력 한도에 잘린 응답(`status: "incomplete"`)에서 `parse`는 상태를 돌려주기 **전에** `pydantic_core.ValidationError`를 냈다. 원인은 SDK의 `openai/lib/_parsing/_responses.py`가 받자마자 검증하는 것이다. 그러면 "우리 한도에 잘림"(`truncated_by_limit`)과 "모델이 형식을 어김"(`schema_mismatch`)을 가를 수 없다. Anthropic에서 `messages.parse`를 피한 것과 같은 까닭이다.

### `read_openai` (47–74줄)

1. 출력의 `message` 항목에서 `output_text`를 모으고, `refusal` 항목이 있으면 거부로 친다.
2. `status`가 `completed`면 정상, `incomplete`면 `incomplete_details.reason`으로 이름을 붙인다(`OPENAI_INCOMPLETE`, 17–20줄).
3. 생각에 쓴 토큰은 `usage.output_tokens_details.reasoning_tokens`(2026-12-26 SDK 소스와 공식 안내서로 확인). 이 수는 `output_tokens` 안에 들어 있다. 그래서 비용은 `output_tokens`만으로 계산하고 생각 토큰은 따로 더하지 않는다.

### `call_anthropic`, `read_anthropic` (90–98줄, 33–44줄)

```python
client.messages.create(
    model=..., max_tokens=16000, system=지시,
    messages=[{"role": "user", "content": 입력}],
    output_config={"effort": "medium", "format": {"type": "json_schema", "schema": ...}},
)
```

- 온도(`temperature`)를 주지 않는다. API 판 `2026-10-21`에서는 받지 않는다(설계 1절).
- `max_tokens` 16,000: 생각 토큰도 여기에 들어간다. SDK는 스트리밍 없이 21,333을 넘으면 `ValueError`로 막는다(SDK 소스로 확인).
- 멈춘 이유(`stop_reason`)를 `ANTHROPIC_STOPS`(11–16줄) 표로 실패 이름에 옮긴다. 표에 없는 것은 `unexpected_stop`. `dict.get(키, 기본값)`은 키가 없을 때 기본값을 준다.
- 글은 **마지막** 텍스트 덩어리(`texts[-1]`)를 쓴다. 생각 덩어리는 `type`이 `text`가 아니라서 빠진다.

### `fix_enum_case` (101–114줄)

JSON을 깊이 따라 내려가며(목록이면 항목마다, 사전이면 값마다 자기 자신을 다시 부른다. 이것을 재귀라고 한다) 고르기 항목의 값이 허용 값과 대소문자만 다르면 소문자로 바꾸고 바꾼 수를 센다. 예: `"Caution"` → `"caution"`, 1번.

- **왜 실패로 치지 않나**: 설계 3.2 "대소문자를 맞춘 뒤에 검증하고, 맞춰야 했던 횟수를 따로 센다". Haiku 5.5에서 알려진 버릇이다.
- **함정**: 허용 값에 없는 다른 값(`"cautious"`)은 고치지 않는다. 그 뒤의 검증에서 `schema_mismatch`가 된다.

### `parse_reply` (117–126줄)

`json.loads` → `fix_enum_case` → `model_validate`. 어디서 실패하든 `schema_mismatch`. `(답, 실패 이름, 고친 수)`를 돌려준다.

## 4. 쓰는 곳

`run.RealBackend.ask`(부르기), `run.run_one`(검증), `dry.py`(`Reply`).

## 5. 바뀐 역사

- 브랜치 `feat/stage0-small-test-script`의 첫 커밋에서 만들었다. OpenAI는 설계의 `responses.parse` 대신 `responses.create`로 시작했다.

## 6. 알려진 한계

- 실제 API에 보내 보지 않았다. 확인은 SDK에 가짜 HTTP 전송기(`httpx2.MockTransport`)를 물려 SDK가 실제로 만드는 요청 본문을 읽은 것까지다.
- `steered`, `reasoning_deadline_exceeded` 같은 OpenAI의 다른 미완료 이유는 모두 `unexpected_stop`이다.

## 7. 고칠 때 볼 것

- 멈춘 이유를 보기 전에 검증하는 쪽으로 바꾸지 않는다. 테스트 `test_openai_stops_are_named_before_validation`, `test_anthropic_stops_are_named_before_validation`이 지킨다.
- 생각 토큰을 비용에 따로 더하지 않는다. 두 번 세게 된다.

## 8. 검수할 때 볼 것

- SDK의 편의 함수(`parse`)가 실패를 어떤 모양으로 감추는가?
- 토큰의 어느 항목이 청구의 기준인가? 같은 토큰을 두 번 세지 않는가?

## 9. 스스로 답해 볼 질문

1. OpenAI 응답이 `status: "incomplete"`, 이유 `content_filter`면 어떤 실패 이름이 되는가?
2. Anthropic 응답이 `end_turn`인데 글이 없으면 `run_one`은 무엇으로 적는가?
