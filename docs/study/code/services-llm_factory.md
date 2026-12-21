# `backend/app/services/llm_factory.py` (+ `graph/llm.py`, `chat_llm._get_structured_llm`)

- 작성일: 2026-12-21 (PR-MODEL M1에서 새로 만듦)
- 설계와 독립 검토: `docs/harness/records/project/pr-model-m1-design-2026-12-21.md`
- 테스트 문서: [`../tests/test_llm_factory.md`](../tests/test_llm_factory.md)

## 1. 한 줄 요약

채팅 모델 객체(`ChatOpenAI`)를 만드는 유일한 곳이다. 이 모듈이 없으면 모델 이름이 코드 두 곳에 박혀 있어, 모델을 바꾸려면 코드를 고쳐 배포해야 한다.

## 2. 전과 후

전: 리포트는 `ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key=...)`를 `graph/llm.py`에서, 챗봇은 같은 클래스를 `chat_llm.py`에서 따로 만들었다.

후: 둘 다 `build_chat_model(model=..., temperature=..., reasoning_effort=..., timeout=..., max_retries=...)`를 부른다. 모델과 추론 강도는 설정에서 온다.

기본값에서는 OpenAI에 보내는 요청이 전과 같다. 테스트와, 독립 검토자의 녹음 서버 비교(요청 본문 5종이 바이트 단위로 같음)로 확인했다.

## 3. 구성 요소

### `build_chat_model(...) -> ChatOpenAI`

1. `reasoning_effort_problem`으로 조합을 검사하고 문제가 있으면 `ValueError`.
   - 설정 검증이 이미 있는데 또 하는 이유: 테스트나 스크립트가 설정을 거치지 않고 부를 수 있다. 한 줄이다.
2. `use_responses_api=False`를 넣는다.
   - 이유: `langchain-openai` 1.6.3부터 "`gpt-6` + 도구 호출"을 Responses API로 자동 전환한다. 지금은 1.6.2로 고정이지만, 패키지를 올리는 순간 호출 경로가 조용히 바뀐다. 이 앱의 규칙(추론 `none`이면 도구 호출 가능)은 Chat Completions 기준이다.
3. `None`인 인자는 넘기지 않는다.
   - 이유: 리포트 모델은 전에 `timeout`과 `max_retries`를 주지 않았다. `None`을 넘기는 것과 넘기지 않는 것이 같은지 확인하는 대신, 전과 같은 인자만 넘긴다.

버린 설계:

- 함수 둘(`construct`는 받은 대로, `build`는 검증 후). 확인 스크립트가 실패 조합을 보내려고 둔 것인데, 검증 없는 공개 함수가 앱 코드에 생긴다. 스크립트가 `ChatOpenAI`를 직접 만들면 된다.
- 반환 타입 `BaseChatModel`. 다른 회사 모델을 받을 자리로 넣었으나 범위가 GPT 모델로 정해졌다. 쓰지 않는 일반화다.
- 함수 안의 지연 import. `main.py`가 시작할 때 리포트 파이프라인을 불러오므로 langchain 없이 뜨는 앱은 없다.

### `graph/llm.py`의 `get_llm()`, `chat_llm._get_structured_llm()`

- 이름을 유지했다. 테스트가 이 이름을 바꿔 끼운다(`nodes.get_llm`, `chat_llm._get_structured_llm`).
- temperature는 상수다(리포트 0.2, 챗봇 0.3). 설정으로 빼지 않은 이유: 바꿔 볼 계획이 없고, 설정은 하나마다 검증·문서·hermetic 규칙이 따라붙는다.
- `chat_llm`은 팩토리를 함수 안에서 import한다. 기존 코드가 그랬고 바꿀 이유가 없어 그대로 뒀다.

## 4. 알려진 한계

1. 리포트 모델에는 타임아웃이 없다(SDK 기본 600초). 전부터 그랬다. M2의 지연 측정을 보고 정한다.
2. 팩토리의 `ValueError`가 스케줄러까지 올라오면 `provider_unavailable`로 분류된다(`ai_service.py`). 설정 검증이 있어 운영에서는 도달하지 않는다.

## 5. 고칠 때 볼 것

- 인자를 더하면 "전과 같은 요청" 테스트가 깨지는지 본다. 깨지면 의도한 변화인지 확인한다.
- `use_responses_api=False`를 지우려면 Responses API로 옮기는 작업과 함께 한다. 추론 강도 규칙도 그때 바뀐다.
- `langchain-openai`를 올린 뒤에는 `test_llm_factory.py`를 먼저 돌린다.

## 6. 검수할 때 볼 것

1. "동작을 바꾸지 않는 리팩터링"이라는 PR을 보면: 무엇으로 같다고 확인했나. 이 PR은 밖으로 나가는 요청 본문을 비교했다.
2. 라이브러리가 이름이나 버전에 따라 동작을 바꾸는 곳을 보면: 그 선택을 코드에 명시했나.
3. 새 함수의 인자 가운데 지금 아무도 쓰지 않는 것이 있나. 있으면 왜 있나.
4. 같은 객체를 만드는 곳이 둘 이상이면: 한 곳을 고칠 때 다른 곳을 빠뜨리지 않게 돼 있나.

## 7. 스스로 답해 볼 질문

1. `use_responses_api=False`가 지금 버전에서는 아무 효과가 없는데 왜 넣었나. 테스트는 이것을 어떻게 지키나.
2. 팩토리와 설정 검증이 같은 규칙을 두 번 확인하는 이유는 무엇인가.
3. 검증 없는 `construct_chat_model`을 지운 이유는 무엇인가.
