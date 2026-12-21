# `backend/tests/test_llm_factory.py`

- 작성일: 2026-12-21
- 대상 코드: [`../code/services-llm_factory.md`](../code/services-llm_factory.md)

## 1. 이 파일이 지키는 것

모델을 만드는 코드를 한 곳으로 옮겼어도 OpenAI에 보내는 요청은 전과 같다. 설정을 바꾸면 요청이 따라 바뀐다.

## 2. 방법: 네트워크 없이 요청 본문을 만들어 본다

`ChatOpenAI._get_request_payload(messages, **kwargs)`는 보낼 본문을 dict로 만든다. 도구와 구조화 출력은 `bind_tools(...).kwargs`, `with_structured_output(...).first.kwargs`를 함께 넘긴다.

- 밑줄로 시작하는 내부 함수다. 그래도 쓴 이유: 버전이 1.6.2로 고정이고, 이름이 바뀌면 조용히 통과하지 않고 `AttributeError`로 실패한다. 독립 검토자가 이 함수의 결과와 실제로 전송된 본문이 같다는 것을 녹음 서버로 확인했다.
- 본문에 보이지 않는 것(타임아웃, 재시도 횟수)은 따로 비교한다.

## 3. 테스트마다

| 테스트 | 왜 있나 |
|---|---|
| `test_report_model_sends_the_same_requests_as_before_the_factory` | "동작 변화 없음"의 증거. 옛 방식으로 만든 모델과 평문·도구·구조화 출력 본문을 비교한다 |
| `test_chatbot_model_sends_the_same_request_as_before_the_factory` | 챗봇도 같다. 타임아웃과 `max_retries=0` 포함 |
| `test_requests_stay_on_chat_completions_for_a_gpt_6_model_with_tools` | 패키지를 올려도 호출 경로가 바뀌지 않게 한다 |
| `test_reasoning_model_request_carries_effort_none_and_temperature` | Luna로 바꿨을 때 보내야 하는 두 값 |
| `test_unusable_combination_is_refused_before_any_request` | 설정을 거치지 않고 불러도 막는다 |
| `test_report_model_follows_the_settings` | 설정을 바꾸면 리포트 모델이 바뀐다 |
| `test_chatbot_model_follows_the_settings` | 챗봇도 같다 |

## 4. 망가뜨려 본 결과 (2026-12-21)

코드를 14군데 틀리게 고치고 전체 테스트를 돌렸다(설정 쪽 5군데는 `test_llm_models.md`에 있다).

| 틀리게 고친 것 | 처음 | 테스트를 고친 뒤 |
|---|---|---|
| `use_responses_api` 줄 삭제 | **모두 통과** | 1개 실패 |
| temperature를 보내지 않음 | 3개 실패 | |
| 팩토리 검증 삭제 | 1개 실패 | |
| 리포트 temperature 0.2 → 0.3 | 1개 실패 | |
| 챗봇 `max_retries` 삭제 | 1개 실패 | |
| 챗봇 `timeout` 삭제 | 1개 실패 | |
| 추론 강도를 보내지 않음 | 1개 실패 | |
| 리포트가 설정 대신 고정 모델을 씀 | **모두 통과** | 1개 실패 |
| 챗봇이 추론 강도 설정을 무시 | **모두 통과** | 1개 실패 |

처음에 통과한 세 가지:

1. `use_responses_api` 줄을 지워도 통과했다. 설치된 1.6.2는 이 값이 없어도 Chat Completions로 보내기 때문이다. 테스트는 "지금 결과"만 봤고, 이 줄이 막으려는 것은 "패키지를 올린 뒤"다. 결과와 함께 값을 명시했는지(`model.use_responses_api is False`)도 확인하게 고쳤다.
2. 리포트가 설정을 읽지 않고 `"gpt-4o-mini"`를 그대로 써도 통과했다. 모든 테스트가 기본값으로 돌았기 때문이다. **이 PR의 목적(설정으로 모델을 바꾼다)을 확인하는 테스트가 없었다.**
3. 챗봇도 같았다.

## 5. 배운 것

1. "전과 같다"를 확인하는 테스트만으로는 새 기능을 지키지 못한다. 기본값에서 같다는 것과 설정을 따른다는 것은 다른 테스트다.
2. 앞으로 생길 일을 막는 코드는 지금의 결과로 테스트할 수 없다. 의도(값을 명시했다)를 단언해야 한다.
3. 테스트를 다 쓴 뒤에 코드를 망가뜨려 보는 데 든 것은 스크립트 하나였고, 14군데에서 빈틈 3개가 나왔다.

## 6. 빈틈

- 실제 API가 이 본문을 받아들이는지는 이 파일로 알 수 없다. M2의 확인 스크립트가 맡는다.
