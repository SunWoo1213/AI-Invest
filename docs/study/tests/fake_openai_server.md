# `backend/tests/fake_openai_server.py` (테스트 도구)

- 작성일: 2026-12-21 (M2b PR 1에서 `test_probe_llm_model.py` 안의 서버를 옮겨 만듦)
- 설계: `docs/harness/records/project/pr-model-m2b-design-2026-12-21.md` 5절 테스트 줄, 11.3 PR 표 1번
- 이 도구의 테스트: [`test_fake_openai_server.md`](test_fake_openai_server.md)

## 1. 한 줄 요약

OpenAI Chat Completions처럼 답하는 로컬 HTTP 서버다. 스크립트, langchain, openai SDK를 모두 진짜로 돌리고 마지막 HTTP만 가짜로 바꾼다. 이것이 없으면 측정 스크립트를 테스트할 때 실제 API를 부르거나(돈, 키), 요청을 만드는 층을 가짜로 바꿔야 한다(그러면 "밖으로 나가는 요청의 모양"을 볼 수 없다).

## 2. 생긴 계기

M2a의 호환 확인 테스트 안에 있었다. M2b의 재생 테스트도 같은 서버로 그래프 한 건을 끝까지 돌린다(설계 5절). 옮기면서 세 가지를 고쳤다.

| 옮기기 전 | 옮긴 뒤 | 이유 |
|---|---|---|
| 응답 ID `chatcmpl-fake`, 도구 호출 ID `call_fake` 고정 | 요청마다 번호: `chatcmpl-fake-N`, `call_fake_N_i` | 실제 서버가 그렇다. Responses API에서는 상수 응답 ID가 LangGraph 메시지를 덮어쓴다(3절 함정). 지금의 Chat Completions 경로에서는 차이가 없었다 |
| 상태가 클래스 변수(테스트마다 fixture가 비움) | 서버 객체마다 상태, 잠금으로 보호 | 서버 둘을 동시에 띄울 수 있고, `ThreadingHTTPServer`의 동시 요청에서 번호가 겹치지 않는다 |
| 호환 확인용 가짜 모델 분기(`gpt-ignores-tools` 등)가 서버 안에 | 서버는 문서 규칙만, 가짜 모델은 테스트 파일의 `reply` 훅 | 재생 테스트는 다른 가짜 행동(역할별 답)이 필요하다. 서버에 테스트별 분기가 쌓이지 않게 한다 |

## 3. 구성 요소

- **`FakeOpenAI(api_key, reply=None)`**: `127.0.0.1`의 빈 포트에 묶는다. `start()`, `stop()`, `base_url`. 주소를 인자로 받지 않는다. 받을 수 있으면 누군가 `0.0.0.0`을 넘긴다.
- **연결 대기열 `request_queue_size = 256`**: 기본값 5면 동시에 6개 넘게 들어온 연결을 운영체제가 끊는다. 병렬 가지가 있는 그래프가 요청을 한꺼번에 보낸다. `test_a_burst_of_simultaneous_requests_is_answered_in_full`이 지킨다.
- **기록 `chat_requests: list[ChatRequest(path, body, status, response)]`**: 키 확인을 통과한 POST만 적는다. 보낸 응답째로 적으므로 테스트가 응답 ID와 사용량을 받은 쪽 기록과 맞대어 볼 수 있다. 401과 GET(모델 조회)은 적지 않는다. "요청이 하나도 안 나갔다"를 `chat_requests == []`로 단언하는 테스트가 있다.
- **문서 규칙(서버에 있음)**: 키가 다르면 401(메시지에 키의 앞뒤 일부), `gpt-6-luna` + 도구 + 추론 강도가 `none`이 아니면 400, 입력이 1,024토큰 이상이면 처음엔 캐시 쓰기·같은 입력이 또 오면 캐시 읽기, `gpt-4o-mini`는 날짜 붙은 이름으로 답, `gpt-no-access`는 404.
- **기본 응답 `_default`**: 앱이 기대하는 모델. 강제된 도구는 스키마의 필수 항목을 채워 부르고, 도구가 있고 아직 결과가 없으면 `calculator_tool`을 한 번 부르고, `json_schema`면 스키마대로, 그 밖에는 "확인".
- **`reply` 훅**: 본문을 받아 메시지 내용(`{"content": ...}` 또는 `{"tool_calls": [...]}`)을 돌려주거나, `None`이면 기본 응답. 도구 호출 ID는 서버가 붙이므로 훅이 ID를 신경 쓰지 않아도 고유하다. 훅이 준 사전을 고치지 않고 새로 만든다.
- **사용량**: 입력 토큰 = (모델 이름 + 메시지 JSON) 길이 ÷ 2, 출력 5. 실제 토크나이저가 아니다. 입력이 다르면 값이 달라진다는 것만 쓴다.

### 버린 대안

- **연구자 시제품(`fake_llm.py`)을 그대로 가져오기.** 프롬프트 문장으로 역할(조사·정리·글쓰기·편집장)을 가르는 기능과 SSE 스트리밍이 있었다. PR 1의 테스트는 둘 다 쓰지 않는다. 역할 감지는 프롬프트 문장에 묶여 있어 쓰지 않는 동안 낡는다. PR 4가 필요할 때 `reply` 훅으로 넣는다. 시제품에서 가져온 것은 고유 ID와 잠금이다.
- **`unittest.mock`이나 `respx`로 HTTP를 가로채기.** SDK의 전송 층을 바꾸면 실제 소켓 연결이 없어지고, "127.0.0.1 밖으로 나가는 연결이 0"을 재는 PR 3의 테스트와 섞기 어렵다(추정).

### 알아 둘 함정

- **ID가 고유해야 하는 이유는 경로마다 다르다(2026-12-21 실행, langchain-openai 1.6.2, langgraph 1.2.11).**
  - Chat Completions(이 서버가 답하는 경로): 응답 ID를 상수로 바꿔도 메시지가 합쳐지지 않았다. langchain이 메시지 ID를 응답 ID가 아니라 `lc_run--…`으로 붙인다. 지금 테스트에서는 차이가 없다.
  - Responses API(`use_responses_api=True`): `langchain_openai/chat_models/base.py`가 `AIMessage(id=response.id)`로 응답 ID를 메시지 ID로 쓴다. 응답 ID가 같으면 LangGraph의 메시지 합치기(같은 ID면 바꿔 끼움)가 두 번째 AIMessage로 첫 번째를 덮어쓴다. 도구 왕복 두 번짜리 에이전트가 메시지 6개 대신 3개로 끝났다.
  - 그래서 ID를 고유하게 두는 것은 Responses 경로를 더해도 서버가 맞게 동작하게 하려는 것이다. 이 서버에는 Responses 경로가 없으므로 "ID가 같으면 그래프가 틀린다"를 증명하는 테스트는 두지 않았다. 고유하다는 것 자체를 단언한다.
- 사용량이 프롬프트 길이에서 나오므로 도구 호출 ID가 길어지면 입력 토큰이 는다. 옮긴 뒤 호환 확인의 도구 왕복 호출이 4~5토큰 늘었다. 토큰 숫자를 정확히 단언하는 테스트를 쓰면 이 계산에 묶인다.

## 4. 쓰는 곳

`tests/test_probe_llm_model.py`(fixture `fake_openai`, 훅 `_misbehaving_models`), `tests/test_fake_openai_server.py`. 설계상 PR 3·4의 테스트가 쓴다.

## 5. 알려진 한계

- 스트리밍(`stream=True`)을 지원하지 않는다. 재생은 `stream_mode="updates"`만 써서 스트리밍 요청이 나가지 않는다(설계 V3).
- Responses API(`/v1/responses`)가 없다. 설계 12.2 H의 Responses 경우는 PR 2에서 실제 서버로 묻는다.
- 문서 규칙은 문서를 읽고 정한 것이다. 이 서버로 통과한 것은 실제 모델과의 호환을 증명하지 않는다.

## 6. 고칠 때 볼 것

- 서버에 테스트 하나만의 분기를 더하고 싶으면 `reply` 훅으로 넣는다.
- `chat_requests`에 적는 범위를 넓히면(401, GET) `chat_requests == []`를 단언하는 테스트의 뜻이 바뀐다.
- 묶는 주소를 바꾸지 않는다. `test_listens_only_on_the_loopback_address`가 지킨다.

## 7. 검수할 때 볼 것

1. 가짜가 "잘못 답하는 경우"를 낼 수 있나. 늘 성공만 하는 가짜로는 실패 처리 코드가 테스트되지 않는다(`test_probe_llm_model.md` 5절 1번).
2. 가짜의 규칙마다 근거(문서, 관찰)가 있나.
3. 가짜가 실제와 다른 점이 테스트의 결론을 바꾸나(토큰 계산, 스트리밍 없음).

## 8. 스스로 답해 볼 질문

1. 도구 호출 ID를 훅이 아니라 서버가 붙이는 이유는 무엇인가.
2. 401 요청을 기록하지 않는 것은 어떤 테스트의 뜻을 지키나.
3. 응답 ID를 상수로 바꿔도 지금 테스트의 에이전트 왕복이 통과하는 이유는 무엇인가. Responses API로 바꾸면 왜 깨지나.
