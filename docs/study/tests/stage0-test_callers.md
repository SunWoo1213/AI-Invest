# experiments/stage0/tests/test_callers.py

돌리는 법: `cd experiments/stage0 && python -m pytest tests/test_callers.py -q`. 네트워크를 쓰지 않는다.

## 1. 이 파일이 지키는 것

두 회사 SDK에 보내는 요청이 설계대로의 항목을 담는가, 멈춘 이유가 검증보다 먼저 실패 이름으로 나뉘는가, 대소문자 고치기가 실패와 따로 세지는가.

## 어떻게 키 없이 SDK를 시험하나

```python
http = httpx2.Client(transport=httpx2.MockTransport(handler))
openai.OpenAI(api_key="fake-key-for-tests-only", http_client=http, max_retries=0)
```

- 두 SDK는 HTTP를 `httpx2`라는 라이브러리로 보낸다(SDK가 함께 깔아 준다). `MockTransport`는 "실제로 보내지 않고 이 함수(`handler`)를 부른다"는 가짜 전송기다.
- `handler`는 SDK가 만든 요청을 받아 본문을 `sent` 목록에 모으고, 우리가 만든 가짜 응답을 돌려준다.
- 그래서 **SDK가 실제로 만드는 요청 본문**을 읽을 수 있다. 우리가 넘긴 인자가 아니라 SDK를 거친 뒤의 모양이다.
- 키는 지어낸 글자다. 진짜 키를 읽지 않는다. `max_retries=0`은 가짜 오류에 재시도하며 기다리지 않게 한다.

## 2. 테스트마다

### `test_openai_request_has_the_designed_fields`, `test_anthropic_request_has_the_designed_fields`

본문에 `text.format.type == "json_schema"`, `strict`, `reasoning.effort == "medium"`, `store == False`, `max_output_tokens == 16000`(OpenAI), `max_tokens == 16000`, `output_config.effort`, `output_config.format`, 온도 없음(Anthropic)이 있는가. 생각 토큰을 응답의 어느 항목에서 읽는지도 본다. 응답의 입력 토큰 100과 출력 토큰 30이 `Reply`에 그대로 옮겨지는지도 본다. 입력 토큰을 0으로 읽으면 실제 비용이 줄어 적히고 돈의 상한이 늦게 걸린다(고침 계획 2.6의 40, 41번).

### `test_openai_stops_are_named_before_validation`, `test_anthropic_stops_are_named_before_validation`

- **왜**: 설계가 가장 걱정한 섞임. 잘린 응답의 글은 끊긴 JSON(`'{"J1": "pa'`)이라 검증하면 반드시 실패한다. 멈춘 이유를 먼저 보지 않으면 `truncated_by_limit`이 `schema_mismatch`로 적힌다.
- **입력**: OpenAI는 미완료 이유 셋과 거부 항목, Anthropic은 `max_tokens`, `refusal`, `schema_enforcement_failed`, 그리고 표에 없는 `pause_turn`.

### `test_enum_case_is_fixed_and_counted`, `test_parse_reply_separates_fixed_case_from_schema_mismatch`

`"Fact"`, `"CONFIRMED"`는 고치고 2번으로 센다. 항목이 빠진 답, JSON이 아닌 글은 `schema_mismatch`.

### `test_enum_values_match_the_schema`

`schemas.ENUM_VALUES`가 클래스의 `Literal`과 같은가. 같은 값을 두 곳에 적은 대가를 이 테스트가 막는다.

## 3. 망가뜨려 본 결과

| 고친 것 | 떨어진 테스트 |
|---|---|
| `store=False`를 지움 | `test_openai_request_has_the_designed_fields` |
| OpenAI의 `max_output_tokens` 이유를 표에서 지움 | `test_openai_stops_are_named_before_validation` |
| Anthropic의 `schema_enforcement_failed`를 표에서 지움 | `test_anthropic_stops_are_named_before_validation` |
| 대소문자 고치기를 끔 | 이 파일의 둘과 `test_run.py`의 연습 실행 |
| 40 Anthropic 응답의 입력 토큰을 0으로 읽음 | `test_anthropic_request_has_the_designed_fields` (고침 계획 1단계에서 단언을 더함) |
| 41 OpenAI 응답의 입력 토큰을 0으로 읽음 | `test_openai_request_has_the_designed_fields` (같음) |

40, 41번은 첫 묶음에서 살아남았다. 2026-12-29 같은 변이를 다시 적용해 잡히는 것을 확인했다. 38번(Anthropic 응답에서 글 덩어리 가운데 마지막이 아니라 첫째를 읽음)은 여전히 살아남는다. 고침 계획이 이 단계에서 뺀 번호다. 가짜 응답의 글 덩어리가 하나뿐이라 첫째와 마지막이 같다.

## 4. 배운 것

- `responses.parse`를 쓰면 안 된다는 것은 이 방식(가짜 HTTP)으로 알아냈다. 문서를 읽는 것만으로는 SDK가 어느 순간에 검증하는지 알 수 없었다.
- SDK의 편의 함수는 실패의 종류를 하나의 예외로 합칠 수 있다.

## 5. 빈틈과 다음에 할 일

- 가짜 응답은 우리가 지은 모양이다. 실제 응답에 어떤 항목이 빠지거나 더해지는지는 실제로 불러 봐야 안다. 첫 실제 실행의 `calls/*.json`을 보고 이 테스트의 가짜 응답을 실제 모양에 맞춘다.
