# `backend/tests/test_fake_openai_server.py`

- 작성일: 2026-12-21 (M2b PR 1)
- 대상: [`fake_openai_server.md`](fake_openai_server.md)

## 1. 이 파일이 지키는 것

가짜 서버의 약속이다. 이 약속이 깨지면 그 서버로 돌린 다른 테스트의 결론이 틀린다. 외부에서 닿지 않는다, ID가 요청마다 다르다, 받은 요청과 보낸 응답이 함께 기록된다, 틀린 키는 거절된다, 한꺼번에 온 요청을 끊지 않는다.

서버의 문서 규칙(Luna 400, 캐시, 스냅숏 이름)은 여기서 따로 시험하지 않는다. `test_probe_llm_model.py`의 전체 실행이 그 규칙에 기대어 단언하므로, 규칙이 깨지면 그쪽이 실패한다(3절).

## 2. 테스트마다

| 테스트 | 왜 있나 | 입력 |
|---|---|---|
| `test_listens_only_on_the_loopback_address` | 테스트 중에 같은 네트워크의 다른 기기가 키를 받는 서버에 닿지 않는다 | |
| `test_every_response_and_tool_call_gets_its_own_id` | 같은 요청을 두 번 보내도 응답 ID와 도구 호출 ID가 다르다 | 같은 본문 두 번. 본문이 같아야 "입력에서 ID를 만든다" 같은 구현도 잡는다 |
| `test_tool_calls_from_a_reply_hook_get_ids_too` | 훅이 준 도구 호출 둘도 서로 다른 ID | 한 응답에 호출 둘 |
| `test_each_request_is_recorded_with_the_usage_it_was_given` | 기록의 본문·경로·응답이 실제로 오간 것과 같고, 사용량이 입력마다 다르다 | 짧은 입력과 긴 입력 |
| `test_a_wrong_key_is_rejected_and_not_recorded` | 401이고 기록에 남지 않는다 | |
| `test_a_burst_of_simultaneous_requests_is_answered_in_full` | 한꺼번에 온 요청이 모두 답을 받고, ID가 겹치지 않고, 모두 기록된다. M2b 재생은 병렬 가지 셋이 있는 그래프를 이 서버로 돌린다 | 50개를 `threading.Barrier`로 같은 순간에 보냄 |

요청은 표준 라이브러리 `urllib`로 보낸다. SDK를 거치면 SDK가 ID를 어떻게 다루는지가 섞인다. 개발자 셸의 프록시 설정을 타지 않게 빈 `ProxyHandler`를 쓴다.

## 3. 망가뜨려 본 결과 (2026-12-21)

서버를 9군데 틀리게 고치고 이 파일과 `test_probe_llm_model.py`를 돌렸다. 모두 잡았다.

| 틀리게 고친 것 | 잡은 테스트 |
|---|---|
| 응답 ID 상수 | `test_every_response_and_tool_call_gets_its_own_id` |
| 도구 호출 ID 상수 | 위 + `test_tool_calls_from_a_reply_hook_get_ids_too` |
| `0.0.0.0`에 묶음 | `test_listens_only_on_the_loopback_address` |
| 기록하지 않음 | 이 파일 1개 + 호환 확인 3개 |
| 기록에 응답을 남기지 않음 | `test_each_request_is_recorded_with_the_usage_it_was_given` |
| 사용량이 입력과 무관 | 위 + 호환 확인 전체 실행 |
| 틀린 키도 받음 | `test_a_wrong_key_is_rejected_and_not_recorded` + 호환 확인 1개 |
| Luna 400 규칙 없음 | 호환 확인 전체 실행 |
| 캐시 읽기 없음 | 호환 확인 전체 실행 |

## 4. 배운 것

1. 처음에는 "LangGraph 에이전트가 도구 왕복의 메시지를 모두 남긴다"는 테스트를 더해 ID가 고유해야 하는 이유를 증명하려 했다. ID를 상수로 바꿔도 통과했다. 지금 버전의 스트리밍하지 않는 호출은 메시지 ID를 응답 ID가 아니라 `lc_run-…`으로 붙이기 때문이다. 실패할 수 없는 테스트라 지웠다. 독립 검토가 같은 에이전트를 Responses API로 돌려 보니 상수 응답 ID가 앞의 AIMessage를 덮어썼다(langchain-openai가 메시지 ID를 응답 ID로 붙인다). 이유는 "지금 경로에서는 차이가 없고, Responses 경로에서는 깨진다"로 문서에 남기고, 테스트는 고유하다는 약속 자체를 단언한다.

2. 처음 쓴 서버는 동시 요청을 시험하지 않았다. 독립 검토가 동시에 보내 보니 8개 가운데 1개, 50개 가운데 42개가 연결 재설정으로 실패했다. `ThreadingHTTPServer`는 요청마다 스레드를 만들지만, 그 전에 연결이 들어가는 대기열(`listen`의 backlog)은 `request_queue_size` 기본값 5다. 스레드가 받기 전에 넘친 연결은 운영체제가 끊는다. 대기열을 256으로 늘렸다. 테스트는 수정 전 세 번 모두 실패, 수정 후 다섯 번 모두 통과했다(2026-12-21).

## 5. 빈틈

- 동시 요청은 50개까지 시험한다. macOS는 대기열을 `kern.ipc.somaxconn`(이 기기 128)에서 자르므로 서버의 256이 그대로 쓰이지 않는다.
- 스트리밍, Responses API는 서버에 없으므로 시험하지 않는다.
