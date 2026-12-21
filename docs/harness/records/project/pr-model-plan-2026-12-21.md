# PR-MODEL 계획: 리포트 모델을 `gpt-6-luna`로 바꾸기 위한 밑작업

- 작성일: 2026-12-21
- 상태: **독립 검토를 받았다(9절). M1은 끝났다.** 지금의 순서와 진행은 바로 아래 0절이 기준이다. 5절은 처음 계획 그대로 두었고, 0절과 다르면 0절을 따른다.
- 사용자 결정: 대체 모델은 `gpt-6-luna`(로드맵 8.6-2). 이번 요청은 교체를 위한 밑작업이다.
- 근거 표기: [문서] 공식 문서의 문장(URL은 8절) · [소스] 라이브러리 소스에서 읽음 · [코드] 이 저장소 · [추론] 문서에서 이끌어 낸 것이고 실행으로 확인하지 않음.

## 0. 지금의 순서와 진행 (2026-12-21 갱신)

5절의 처음 계획은 세 번 바뀌었다. 독립 검토(9절), 후보를 GPT 모델로 한정한 결정(3A.6), M1 구현 설계의 독립 검토(`pr-model-m1-design-2026-12-21.md` 7절)다. 바뀐 결과를 여기 모은다.

| 단계 | 내용 | 상태 | 문서 |
|---|---|---|---|
| M1 | 설정 3개, 모델 생성 함수, 조합 검증 | **완료** (PR #14, 2026-12-21) | `pr-model-m1-design-2026-12-21.md` |
| M2a | 비용 계산(`llm_usage.py`), 호환 확인 스크립트(`probe_llm_model.py`) | **완료** (PR #16, 2026-12-21) | `pr-model-m2a-design-2026-12-21.md` |
| M2b | 3단으로 한다(9.4). ① 호환 확인 실행 ② 저장한 입력을 노드 단위로 다시 돌려 후보를 2~3개로 줄임 ③ 끝까지 생성하는 비교. 그래프만 재생하는 스크립트를 이 단계에서 만든다 | ① **완료**(2026-12-21, 세 후보 모두 통과). ②는 하지 않고 ③을 같은 입력 재생으로 한다(설계 검토 받음, 사용자 승인 전). **사용자가 API 키로 실행한다** | ① `../ai-report/llm-probe-result-2026-12-21.md`, 설계 `pr-model-m2b-design-2026-12-21.md` |
| M3 | 고른 모델로 기본값 교체, 문서 수정 | M2b의 결과로 사용자가 모델을 고른 뒤 | |

**2026-12-21 저녁에 방향이 넓어졌다.** 사용자가 역할마다 다른 모델을 두는 것, 다른 회사 모델, 지금의 호출 방식을 고정 조건으로 두지 않는 것을 정했다. 그 계획은 `pr-model-role-placement-plan-2026-12-21.md`다(독립 검토 받음, 사용자 결정 전). 위 표의 M2b와 M3은 그 문서 10.3절의 단계 1~3과 7에 들어간다. 아래 "후보는 GPT 모델"은 M2b의 첫 측정(단계 3)에만 맞다.

5절과 달라진 점:

- M1에서 비용 계산과 호환 확인 스크립트를 뺐다. M1 안에서 부르는 곳이 없었다. M2a로 옮겼다.
- 설정은 5개가 아니라 3개다. temperature와 타임아웃은 설정으로 빼지 않았다.
- 추론 모델 판별은 접두사 표가 아니라 "추론이 없는 모델의 정확한 이름 9개"다.
- 후보는 `gpt-4o-mini`(기준), `gpt-6-luna`, `gpt-5.4-mini`다. `gpt-5.6-luna`는 호환 확인만 한다(3A.6).
- 측정은 "20건, 나쁘지 않으면 통과"가 아니다. 같은 입력을 저장해 후보마다 다시 돌리는 짝 비교이고, 통과 기준은 거부율 차이의 구간 상한이 사용자가 정한 허용 오차보다 작은 것이다(9.3 필수 1). 허용 오차는 M2b 전에 사용자가 정한다.
- 마감일은 없다. 2027-01-14는 `gpt-4o-mini`가 종료되는 날짜라는 사실로만 쓴다.
- 그 사실이 순서에 주는 영향은 하나다. 2027-01-14 뒤에는 `gpt-4o-mini` 기준선을 다시 잴 수 없다(3A.5). 기준선은 그 전에 재야 한다.

## 1. 왜 지금인가

`gpt-4o-mini`는 2027-01-14에 종료된다. [문서 O1] "Jan 14, 2027 | gpt-4o-mini, gpt-4o-mini-2024-07-18 | Deprecated | gpt-6-luna | Oct 14, 2026". 종료 뒤에는 "The model no longer accepts requests through the standard API."

리포트 생성(`backend/app/services/graph/llm.py:8`)과 챗봇 기본값(`config.py:147`)이 이 모델에 고정이다. [코드]

## 2. 이름만 바꾸면 안 되는 이유

`gpt-6-luna`는 추론(reasoning) 모델이다. 지금 코드의 호출 방식 셋이 그대로는 통하지 않을 가능성이 높다.

| # | 지금 코드 | 공식 문서 | 결과 |
|---|---|---|---|
| 1 | `ChatOpenAI(model=..., temperature=0.2)` (리포트), `temperature=0.3` (챗봇) | [문서 O3] "When reasoning effort is not `none`, remove `temperature`, `top_p`, and `top_logprobs`." 기본 추론 강도는 `medium`이다. [문서 O4] | [추론] 기본 설정으로는 HTTP 400. `langchain-openai`는 `gpt-5*` 이름에만 temperature를 빼 준다. `gpt-6*`에는 그대로 보낸다 [소스 L1] |
| 2 | `with_structured_output(schema, method="function_calling")` (`nodes.py:142`. 사실 추출, 평가자 등) | [문서 O2] "Chat Completions supports function calling only with `reasoning_effort` set to `none`." | [추론] 추론 강도가 `none`이 아니면 실패. 지금 버전(`langchain-openai` 1.6.2)은 도구 호출을 Chat Completions로 보낸다. 1.6.3부터 `gpt-6` + 도구는 Responses API로 자동 전환한다 [소스 L2] |
| 3 | `create_react_agent(llm, tools=...)` (`nodes.py:172`. 조사 에이전트) | 위와 같음 | 위와 같음 |
| 4 | 챗봇의 `with_structured_output(LlmChatPlan)` (기본 방식) | 기본 방식은 `json_schema`다 [소스 L3]. 도구 호출이 아니므로 2번 제한은 받지 않는다. 다만 1번(temperature)은 받는다 | [추론] temperature만 처리하면 통한다. 문서에 Luna에 대한 명시는 없다 |

그 밖에 달라지는 것:

- 추론 토큰은 출력 토큰으로 과금된다. [문서 O4] "billed as output tokens". 단가가 낮아도 건당 비용은 오를 수 있다.
- `stop`과 명시적 `n`은 받지 않는다. [문서 O3] 이 저장소는 둘 다 쓰지 않는다. [코드] `grep` 0건
- 날짜가 붙은 고정 스냅숏이 없다. `gpt-6-luna` 하나뿐이다. [문서 O2] 모델이 조용히 바뀔 수 있으므로 측정 기록이 더 중요하다.
- 리포트의 `ChatOpenAI`에는 `timeout`이 없다. [코드] `llm.py`. 추론을 켜면 지연이 늘 수 있다.

## 3. 단가 [문서 O5] (Standard, 100만 토큰당)

| 모델 | 입력 | 캐시된 입력 | 출력 |
|---|---:|---:|---:|
| `gpt-4o-mini` | $0.15 | $0.075 | $0.60 |
| `gpt-6-luna` | $0.10 | $0.01 | $0.50 |

`gpt-6-luna`는 캐시 쓰기에 입력 단가의 1.25배를 따로 받는다. 27만 2천 토큰을 넘는 요청은 입력 2배, 출력 1.5배다(리포트 1건은 약 7만 3천 토큰이고 호출 15회로 나뉘므로 해당하지 않는다. 2026-09-19 측정).

추론을 끄면(`none`) 토큰 수가 같다고 가정할 때 건당 비용은 내려간다. 2026-09-19 측정의 건당 $0.0127은 입력·출력 비율을 기록하지 않아 정확한 환산은 할 수 없다. 다시 잰다.

## 3A. 다른 후보 (사용자 지시, 2026-12-21 추가)

사용자 지시: "Luna를 고른 것은 최신이라고 판단했기 때문이다. 이 판단이 틀릴 수 있으니 다른 모델 도입도 함께 고려한다."

조사는 공식 문서만 썼다(OpenAI, Anthropic, Google의 모델·가격·종료 페이지, LangChain 문서). 확인일 2026-12-21. 출처 URL은 8절.

### 3A.1 "Luna가 최신인가"

OpenAI의 저가 등급 안에서는 맞다. 전체 모델 목록에 `gpt-6-luna`보다 새로운 저가 모델(`gpt-6.x-luna`, `gpt-6-mini`, `gpt-6-nano`)은 없다. 종료 공지가 지정한 대체 모델이고, 현행 텍스트 모델 중 단가가 가장 낮다.

다만 OpenAI의 모델 선택 안내는 Luna를 "small, repeatable tasks"(필드 추출, 분류)에 권하고, 문서 작성에는 `gpt-6.2-sol`("draft clear documents")과 `gpt-6.1-terra`("clear, natural writing")를 든다. 한국어나 장문에 대한 안내는 없다. 어느 회사도 한국어 장문 작성의 공식 벤치마크를 내지 않는다. **그래서 "최신"은 확인됐고 "이 작업에 맞음"은 측정으로만 정할 수 있다.**

### 3A.2 후보 비교

건당 비용은 가정이다: 입력 60,000 / 출력 13,000 토큰, 캐시와 추론 토큰 없음. 이전 측정은 합계(약 73,000)만 기록했다. 측정된 건당 $0.012를 `gpt-4o-mini` 단가로 역산하면 입력 약 70,700 / 출력 약 2,300이 되어 [추론] 실제 출력 비중은 더 작을 수 있다. 그 경우의 값을 괄호에 적는다.

| 후보 | 입력 / 출력 (100만 토큰당) | 건당 비용 (역산 비율) | 고정 버전 | 종료 | 이 파이프라인에 붙일 때 |
|---|---|---|---|---|---|
| `gpt-6-luna` (OpenAI) | $0.10 / $0.50 | $0.0125 ($0.0082) | 없음 | 공지 없음 | 같은 회사, 같은 패키지. 추론을 꺼야 지금 방식이 통한다(2절) |
| `claude-haiku-5-5` (Anthropic) | $0.10 / $0.50 (요청이 10만 토큰 이하일 때) | $0.0125 ($0.0082) | **있음**(ID 자체가 고정 스냅숏) | 2027-10-07 이전에는 종료하지 않음, 60일 전 공지 | 새 패키지(`langchain-anthropic`). `temperature`를 보내면 400. 사고(thinking)가 기본으로 켜져 있고, 도구를 강제 호출하는 구조화 출력과 부딪힌다. 토큰 수가 OpenAI와 다르게 세어진다 |
| `gpt-5.6-luna` (OpenAI) | $0.20 / $1.20 | $0.0276 ($0.0169) | 없음 | 공지 없음 | Chat Completions 도구 호출 제한이 문서에 없다. 값은 2배 |
| `gemini-3.5-flash-lite` (Google) | $0.30 / $2.50 | $0.0505 ($0.0270) | 없음 | 공지 없음 | 새 패키지(`langchain-google-genai`). 사고가 최소로 켜져 있고 끌 수 있다는 문장이 없다. 값은 3~4배 |
| `gpt-6.1-terra` (OpenAI) | $1.00 / $5.00 | $0.125 | 없음 | 공지 없음 | 도구 호출에 Responses API가 필요하다. 값은 10배. 글쓰기 단계에만 쓰는 방법이 있다 |
| `gpt-4o-mini` (지금) | $0.15 / $0.60 | $0.0168 ($0.012, 측정) | 있음 | **2027-01-14** | — |

뺀 것: `gemini-2.5-flash-lite`(가장 싸지만 과거 사용자에게만 제공), `gemini-3.1-flash-lite`(2027-05-07 종료), `gpt-5.4-nano`(2027-04-01 종료), `gpt-5.4-mini`와 Gemini 4 계열(값이 8배 이상).

### 3A.3 읽는 법

- 가격만 보면 `gpt-6-luna`와 `claude-haiku-5-5`가 같다. 나머지는 2배 이상이다.
- `claude-haiku-5-5`의 장점은 고정 버전과 종료 보장이다. Luna는 고정 버전이 없어 같은 이름 아래에서 동작이 바뀔 수 있다. 단점은 이전 비용이다: 회사와 패키지가 바뀌고, 지금의 구조화 출력 방식(도구 강제 호출)을 바꿔야 하고, API 키와 계정이 하나 더 필요하다.
- 품질이 문제라면 한 등급 위(`gpt-6.1-terra`)를 **글쓰기 단계에만** 쓰는 방법이 있다. 리포트 1건의 호출 15회 중 대부분은 추출과 검사다. 이 방법은 단계별 모델 지정이 있어야 한다.

### 3A.4 계획에 미치는 영향

| # | 바뀌는 것 | 이유 |
|---|---|---|
| 1 | M1의 설정을 **단계별**로 둘 수 있게 한다: 기본 모델 하나 + 글쓰기 단계의 선택적 재지정 | 3A.3의 세 번째 방법을 코드 수정 없이 측정하려면 필요하다. 재지정을 비워 두면 지금과 같다 |
| 2 | 모델 이름을 `회사:모델` 형식으로 받는다(`openai:gpt-6-luna`). 회사를 생략하면 OpenAI | LangChain의 `init_chat_model`이 쓰는 형식이다. 다른 회사 지원을 지금 구현하지는 않는다. 형식만 미리 맞춘다 |
| 3 | 모델별 규칙(추론 모델 여부, temperature 허용, 추론을 끄는 인자)을 이름 접두사 분기가 아니라 **표**로 둔다 | 회사마다 규칙이 다르다(Luna는 `reasoning_effort="none"`, Haiku는 `thinking` 끄기와 temperature 금지). 표에 한 줄을 더하면 후보가 는다 |
| 4 | 단가표와 비용 계산은 회사와 무관한 `usage_metadata`(입력, 출력, 캐시, 추론)를 쓴다 | 세 회사 모두 같은 구조로 준다 |
| 5 | M2의 측정 대상을 **후보 목록**으로 받는다 | 두 모델 고정이 아니라 목록을 돈다 |
| 6 | 다른 회사 후보를 실제로 측정하려면 그 회사의 패키지와 API 키가 필요하다 | 이것은 M1에 넣지 않는다. 사용자가 그 후보를 측정하기로 하면 별도 PR(M1b)로 한다 |

### 3A.5 사용자가 정할 것

M2에서 무엇을 측정할지다. 제안:

- **기본**: `gpt-4o-mini`(기준) + `gpt-6-luna`(추론 끔). 종료일 대응에 필요한 최소.
- **더할 만한 것 1**: `gpt-6-luna`(추론 `low`). 패키지를 올려야 하므로 M1 뒤의 별도 PR이 선행한다.
- **더할 만한 것 2**: `claude-haiku-5-5`. Anthropic 계정과 키, M1b가 선행한다. 가격이 같고 고정 버전이 있어 비교할 가치가 있다.
- **더할 만한 것 3**: 글쓰기 단계만 `gpt-6.1-terra`. 건당 비용이 얼마나 오르는지는 글쓰기 단계의 토큰 비중을 재야 안다.

**일정에 대해 (사용자, 2026-12-21): 이 프로젝트에는 마감일이 없다.** 그래서 "먼저 교체하고 나중에 비교"가 아니라 **후보를 측정한 뒤 고른다.** 2027-01-14는 외부 사실로만 다룬다. 그 날짜가 실제로 막는 것은 하나다: 그 뒤에는 `gpt-4o-mini`로 기준선을 다시 잴 수 없다. 서비스는 배포돼 있지 않아 그날 장애가 나지 않는다. 대응은 둘 중 하나다.

- 종료 전에 기준선을 한 번 잰다(M1이 끝나 있어야 한다).
- 재지 못하면 2026-09-19의 측정 기록 두 건을 기준선으로 쓴다. OpenAI도 이 방법을 안내한다: "If the old model has shut down, use saved outputs, timings, and usage as your baseline." 다만 그 기록은 입력·출력 비율과 리포트 본문을 남기지 않아 품질 비교에는 약하다.

M1이 모델을 설정값으로 빼 두므로, 고른 뒤에 다른 모델로 바꾸는 일은 환경변수 수정이다.

### 3A.6 사용자 결정 (2026-12-21): 지금은 GPT 모델만 쓴다

- 후보는 OpenAI 모델로 한정한다: `gpt-4o-mini`(기준선), `gpt-6-luna`, `gpt-5.4-mini`. `gpt-5.6-luna`는 호환 확인(1단)까지만 넣고 결과를 보고 정한다.
- `claude-haiku-5-5`와 Gemini는 측정하지 않는다. 다른 회사 패키지, 키, 연동 PR(M1b)은 만들지 않는다. 3A.2의 비교표는 조사 기록으로 남긴다.
- Responses API 이전이 필요한 `gpt-6.1-terra`, `gpt-6.2-sol`은 이번 범위 밖이다. 추론을 켜는 실험과 함께 PR-4에서 다룬다.
- 3A.4의 2번(`회사:모델` 형식)은 넣지 않는다. 모델 설정은 모델 이름만 받는다. 남기는 것은 값이 들지 않는 둘뿐이다: 팩토리의 반환 타입을 `BaseChatModel`로 두는 것, 단가표를 표로 두는 것. 다른 회사를 쓰기로 하면 그때 형식을 넓힌다.

## 4. 결정

| # | 결정 | 선택지 | 선택 | 이유 | 대가 |
|---|---|---|---|---|---|
| 1 | 추론 강도 | 가) `none`으로 끄고 지금 방식 유지 · 나) `medium`(기본)으로 켜고 Responses API로 이전 | **가)로 교체하고, 나)는 리포트 품질 작업(PR-4)에서 측정으로 정한다** | 교체의 목적은 종료일 전에 같은 동작을 유지하는 것이다. `none`이면 temperature와 Chat Completions 도구 호출이 모두 허용된다. 바뀌는 변수가 모델 하나뿐이라 전후 비교가 깨끗하다 | 추론의 품질 이득을 지금은 쓰지 않는다 |
| 2 | `langchain-openai` 버전 | 1.6.2 유지 · 1.8.11로 올림 | **이 PR에서는 유지** | `reasoning_effort` 인자는 1.4.1부터 있다 [문서 L4]. 올리면 `gpt-6` + 도구가 Responses API로 자동 전환되어 변수가 하나 더 생긴다. 1.8.8부터는 도구의 `strict` 기본값도 달라진다 | 추론을 켜려면 나중에 올려야 한다. 별도 PR로 둔다 |
| 3 | 모델 이름의 자리 | 코드 상수 · `Settings` | `Settings`에 `REPORT_LLM_MODEL`, `REPORT_LLM_REASONING_EFFORT`, `REPORT_LLM_TEMPERATURE`, `REPORT_LLM_TIMEOUT_SECONDS`. 챗봇에도 `CHATBOT_LLM_REASONING_EFFORT` | 다음 종료 때 코드 수정 없이 바꾼다. 전후 비교를 환경변수로 한다 | 설정이 5개 는다. `hermetic.py` 규칙도 함께 맞춘다(계약 테스트가 강제) |
| 4 | 모델을 만드는 곳 | 지금처럼 두 곳(`graph/llm.py`, `chat_llm.py`) · 한 곳 | 한 함수가 "모델 이름과 추론 강도에 따라 어떤 인자를 보낼지"를 정한다 | 2절 1번 규칙(추론이 켜지면 temperature를 뺀다)을 두 곳에 따로 쓰면 다시 어긋난다 | 챗봇의 지연 import를 유지해야 한다 |
| 5 | 잘못된 조합 | 실행 중 400 · 시작할 때 거부 | `Settings` 검증에서 거부: `gpt-6*`이고 추론 강도가 `none`이 아닌데 `langchain-openai`가 1.6.3 미만이면 오류. 메시지에 고치는 법을 적는다 | 스케줄러가 새벽에 15번 실패하는 것보다 시작이 실패하는 편이 낫다 | 버전 비교 코드가 생긴다 |
| 6 | 비용 계산 | `get_openai_callback`(이전 측정이 씀) · `get_usage_metadata_callback` | 뒤의 것. 단가표는 저장소의 상수 하나(출처 URL과 확인 날짜 포함) | 앞의 것은 LangChain 내장 단가표에 기대므로 새 모델 단가를 모를 수 있다. 뒤의 것은 추론 토큰과 캐시 토큰을 따로 준다 [문서 L5] | 단가가 바뀌면 상수를 손으로 고친다 |
| 7 | `create_react_agent` 폐기 예고 | 지금 옮김 · 나중 | 나중. LangGraph 2.0에서 제거 예정이고 지금은 경고만 낸다 [소스 L6] | 교체와 무관한 변수다 | 폐기 경고가 남는다 |

## 5. PR 구성

| PR | 내용 | 동작 변화 | 의존 |
|---|---|---|---|
| M1 | 밑작업: 설정, 모델 생성 함수 하나, 조합 검증, 토큰·비용 집계, 호환 확인 스크립트 | 없음(기본값은 `gpt-4o-mini` 그대로) | 없음 |
| M2 | 호환 확인과 전후 측정을 실제로 돌리고 기록 | 없음(코드 변경 없음, 기록만) | M1, 사용자의 API 키 |
| M3 | 기본값을 `gpt-6-luna`로 바꾸고 문서를 고침 | 있음: 리포트와 챗봇의 모델 | M2의 결과가 통과 기준을 넘음 |

### M1: 밑작업

- [ ] `config.py`: 4절 결정 3의 설정 5개. 기본값은 지금 동작과 같게(`gpt-4o-mini`, temperature 0.2, 추론 강도는 "보내지 않음"을 뜻하는 `None`).
- [ ] `hermetic.py`에 새 설정의 규칙(`DEFAULT`). `test_verify_skill_contract.py`가 통과해야 한다.
- [ ] `backend/app/services/llm_factory.py`(새 파일): `build_chat_model(model, temperature, reasoning_effort, timeout, max_retries)`.
  - 규칙을 표로 둔다: 추론 모델 여부(이름 접두사 `gpt-5`, `gpt-6`, `o`), 추론 강도가 `none`이거나 추론 모델이 아니면 temperature를 보내고, 아니면 뺀다.
  - `graph/llm.py`와 `chat_llm.py`가 이 함수를 쓴다.
- [ ] 조합 검증(결정 5).
- [ ] 단위 테스트(네트워크 없음): `ChatOpenAI`에 넘어가는 인자를 조합별로 확인한다. `gpt-4o-mini` 기본값에서 지금과 같은 인자가 나가는지가 회귀 기준이다.
- [ ] `backend/app/services/llm_usage.py`(새 파일): 단가표 상수와 `usage_metadata` → 비용 계산. 추론 토큰과 캐시 토큰을 따로 낸다. 단위 테스트.
- [ ] `backend/scripts/probe_llm_model.py`(새 파일): 2절의 네 가지 호출을 아주 작은 입력으로 한 번씩 보내고 통과·실패, 오류 문장, 토큰 수, 지연을 표로 찍는다.
  - 읽는 환경변수는 `OPENAI_API_KEY` 하나다. 앱 설정과 DB를 읽지 않는다.
  - 확인할 조합: (모델 2개) × (추론 강도 지정 없음 / `none`) × (temperature 있음 / 없음) × (호출 방식 4개).
  - 예상 비용: 호출당 수백 토큰, 전체 $0.01 미만 [추론].
- [ ] 검증: `ruff`, `pytest`, 검증 스킬(LLM이 꺼진 채로 앱이 뜨는지).

### M2: 확인과 측정 (사용자가 키를 가진 환경에서 실행)

- [ ] `probe_llm_model.py`를 돌린다. 2절 표의 [추론] 네 칸을 관찰한 값으로 바꾼다.
- [ ] 전후 측정: 같은 자산, 같은 날, 두 모델. 2026-09-19 측정과 같은 지표(통과·폴백·거부, 재작성 횟수, 호출 수, 토큰, 비용, 시간)에 추론 토큰을 더한다. [문서 O6] "use the same tasks to compare quality, latency, and cost per successful task, including usage from retries and corrections."
  - 실행 수단: 2026-09-19에 쓴 측정 스크립트는 이 저장소 밖(포트폴리오 폴더의 `tools/`)에 있다. 이 저장소의 `backend/scripts/`로 옮겨 온다. 로드맵의 "생성 CLI"(PR-4 0단계)와 겹치므로 그 계획과 맞춘다.
  - DB는 일회용을 쓴다(`CLAUDE.md` 금지 2). 운영 DB에 쓰지 않는다.
  - 규모: **사용자가 정한다.** 제안은 자산군마다 1개씩 5개 자산 × 모델 2개 × 2회 = 20건. 2026-09-19 단가로 약 $0.25 [추론].
- [ ] 통과 기준(제안): 호환 확인 4개 모두 통과. 측정에서 거부율이 `gpt-4o-mini`보다 나쁘지 않고, 건당 비용이 1.5배를 넘지 않고, 건당 시간이 2배를 넘지 않는다. 기준값은 사용자와 정한다.
- [ ] 결과를 `docs/harness/records/ai-report/`에 기록한다. `benchmark-checklist`를 거친다.

### M3: 교체

- [ ] 기본값: `REPORT_LLM_MODEL`과 `CHATBOT_LLM_MODEL`을 `gpt-6-luna`로, 추론 강도를 `none`으로.
- [ ] 문서: `gpt-4o-mini`가 적힌 현행 문서(README, 아키텍처 문서, 환경변수 안내)를 고친다. `.env.example`은 에이전트가 읽지 못하므로 사용자가 고친다.
- [ ] 되돌리는 법: 환경변수 두 개를 이전 값으로. 2027-01-14 이후에는 되돌릴 곳이 없다.
- [ ] 종료일 전 확인: 운영 환경의 환경변수가 옛 모델을 가리키고 있지 않은지(배포가 아직 없으므로 지금은 `.env`만 해당).

## 6. 하지 않는 것

- 추론 켜기와 Responses API 이전, `langchain-openai` 올리기: PR-4의 측정에서 정한다.
- `create_agent`로 옮기기: 별도 PR.
- 프롬프트 수정: 새 모델에서 문체가 달라져도 이 PR에서는 프롬프트를 고치지 않는다. 고치면 전후 비교가 흐려진다. 측정에서 드러난 차이는 PR-4와 PR-FORMAT의 재료로 넘긴다.
- Langfuse 연결: PR-OBS. 다만 M1의 토큰 집계는 PR-OBS가 그대로 쓴다.
- CI에서 모델 종료일 확인([문서 O1]의 권고): CI에 API 키가 필요하다. 지금은 넣지 않는다.

## 7. 위험

| 위험 | 대응 |
|---|---|
| 2절의 [추론]이 틀렸다 | M2의 호환 확인이 M3보다 먼저다. 틀리면 4절 결정을 다시 한다 |
| `reasoning_effort="none"`에서도 품질이나 형식이 달라져 거부율이 오른다 | M2의 통과 기준. 넘지 못하면 추론 켜기(결정 1의 나)를 함께 측정한다 |
| 2027-01-14 뒤에는 옛 모델로 기준선을 잴 수 없다 | 마감일은 없다(3A.5). 종료 전에 기준선을 재면 좋고, 못 재면 2026-09-19 기록을 쓴다 |
| 고정 스냅숏이 없어 모델이 바뀐다 | 측정 스크립트를 저장소에 두어 다시 돌릴 수 있게 한다 |
| 측정이 운영 데이터를 건드린다 | 일회용 DB, `AI_INVEST_SKIP_DOTENV=1`, 키는 환경변수로만 |

## 8. 출처

- O1: https://developers.openai.com/api/docs/deprecations
- O2: https://developers.openai.com/api/docs/models/gpt-6-luna
- O3: https://developers.openai.com/api/docs/guides/latest-model/gpt-6-astra.md#migration-quickstart , https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create
- O4: https://developers.openai.com/api/docs/guides/reasoning
- O5: https://developers.openai.com/api/docs/pricing
- O6: https://developers.openai.com/api/docs/deprecations (교체 전 비교), https://developers.openai.com/api/docs/guides/text (스냅숏 고정과 평가)
- L1: `langchain-openai` 1.6.2와 1.8.11의 `chat_models/base.py`, `validate_temperature`와 `_construct_responses_api_payload`
- L2: `langchain-openai` 1.6.3 릴리스 노트 "support GPT-6 request constraints (#40443)", 1.8.11의 `_use_responses_api`
- L3: 같은 파일의 `with_structured_output` 시그니처(`method = "json_schema"`). 통합 문서의 설명("defaults to using function calling")과 다르다. 소스를 따른다
- L4: https://docs.langchain.com/oss/python/integrations/chat/openai
- L5: https://docs.langchain.com/oss/python/langchain/models
- L6: `langgraph-prebuilt` 1.1.3의 `chat_agent_executor.py` (`LangGraphDeprecatedSinceV10`, 제거 예정 2.0)

- 후보 조사: https://developers.openai.com/api/docs/models/all , https://developers.openai.com/api/docs/guides/model-selection , https://platform.claude.com/docs/en/about-claude/pricing , https://platform.claude.com/docs/en/models/haiku-5-5/overview , https://platform.claude.com/docs/en/about-claude/model-deprecations , https://aistudio.google.com/docs/pricing , https://aistudio.google.com/docs/deprecations , https://reference.langchain.com/python/langchain/chat_models/base/init_chat_model

조사 원문(영문, 인용문 포함)은 이 세션의 조사 보고에 있다. 공식 문서에서 찾지 못한 것: Luna의 `presence_penalty`·`frequency_penalty` 허용 여부, 추론이 켜진 상태의 `json_schema` 응답 형식에 대한 명시, Luna 전용 이전 안내서.

## 9. 독립 검토

검토자: 내 결론을 받지 않은 `pstack:poteto-agent`(opus, high). 공식 문서 원문을 받아 문장을 대조했고, 설치된 `langchain-openai` 1.6.2와 PyPI의 1.6.3·1.8.11 소스를 읽었고, 로컬 기록 서버로 실제 요청 본문을 잡았다. 실제 API 호출은 하지 않았다. 필수 4건, 권장 5건, 선택 4건, 확인 1건.

### 9.1 문서·소스 주장 대조

[문서] O1~O6과 [소스] L1~L6은 모두 원문에서 찾았다. 바로잡을 것 둘:

- `stop`과 `n`에 대한 문장은 이전 안내서가 아니라 Chat Completions 레퍼런스에 있다. `n`은 Luna를 지목하지 않는다.
- L3: `with_structured_output`의 기본값은 부모 클래스에서 `function_calling`이고 `ChatOpenAI`가 `json_schema`로 덮어쓴다. 문서 설명과 소스가 다른 이유다.

### 9.2 2절의 [추론]을 관찰로 바꾼 것 (1.6.2가 실제로 보내는 요청 본문)

| 호출 방식 | 설정 | 보내진 것 | 문서상 결과 |
|---|---|---|---|
| 평문 체인(글쓰기) | Luna, 이름만 바꿈 | Chat Completions, `temperature: 0.2`, 추론 강도 없음 | 생략하면 `medium`(모델 페이지, 추론 안내서) → temperature 규칙 위반. 거부 예상 |
| 같음 | Luna, `reasoning_effort="none"` | 위 + `reasoning_effort: "none"` | 허용 |
| 구조화 출력(`function_calling`) | Luna, `none` | Chat Completions, 도구 1개(`strict` 없음), 강제 `tool_choice`, `parallel_tool_calls: false` | 함수 호출은 `none`에서 허용. 강제 `tool_choice`를 받는지는 문서에 없다 |
| 조사 에이전트 | Luna, `none` | Chat Completions, 도구 2개, `reasoning_effort: "none"` | 허용. 레퍼런스의 Luna 예제와 같은 모양 |
| 챗봇(`json_schema`) | Luna, `none` | `response_format: json_schema`, `strict: true` | 허용 예상. 명시 문장은 없다 |

`bind_tools`, `with_structured_output`, `create_react_agent` 어느 것도 `reasoning_effort`를 지우거나 바꾸지 않는다. **결정 1(추론 `none`, 1.6.2 유지)은 공식 이전 안내와 일치한다**: "Preserve your current effective reasoning effort where supported."

### 9.3 필수

| # | 계획 | 관찰 | 고침 |
|---|---|---|---|
| 1 | M2: 20건으로 재고 "거부율이 나쁘지 않다"로 판정 | 기준선 거부율이 50%쯤이라 모델당 10건이면 95% 구간이 ±31%p다. 차이 50%p까지 잡음과 구분되지 않는다. 입력도 흔들린다: 시세·뉴스가 같은 날에도 바뀌고 조사 에이전트가 실시간 검색을 한다. 재작성 한도 7회에 이미 닿아 있어 재작성 횟수와 건당 비용은 한도가 정한다 | (a) 자산마다 그래프 입력(`initial_state`)을 한 번 만들어 저장하고 모든 후보에 같은 입력을 넣는다. 그래프만 돌리면 DB에 쓰지 않는다. (b) 검색 결과는 기록해 재생한다. (c) 자산별로 짝지어 비교한다. (d) 표본이 큰 보조 지표를 함께 낸다: 편집장 통과/호출 수, 초안별 게이트 실패, 구조화 출력 파싱 실패(0이어야 함), 도구 호출 오류(0이어야 함). (e) 판정은 "거부율 차이의 구간 상한이 사용자가 정한 허용 폭 미만". 비용은 성공 1건당 비용(거부된 시도 포함). 허용 폭 25%p면 모델당 약 49건, 20%p면 약 77건이 필요하다(표준 공식, 추론). 돈은 건당 약 $0.01이라 제약이 아니고 시간이 제약이다(100건에 약 2.2시간) |
| 2 | 결정 5: `langchain-openai` 버전을 보고 거부 | 버전이 1.6.2로 고정이라 조건이 항상 참이다. 그리고 전제가 틀렸다: 어느 버전도 `gpt-6`의 temperature를 빼 주지 않고, Responses로 넘어가는 것은 도구가 있는 호출뿐이다. 1.8.x는 응답 내용 형식의 기본값도 바뀐다(조사 에이전트의 마지막 메시지가 문자열이 아닐 수 있음. 실행으로 확인하지 않음) | 버전 비교 코드를 넣지 않는다. 모델을 만들 때 `use_responses_api=False`를 명시해 경로를 라이브러리 버전과 무관하게 고정한다. 검증은 "추론 모델이고 추론 강도가 `none`이 아니면 시작할 때 거부" 하나로 줄인다 |
| 3 | 추론 모델을 이름 접두사(`gpt-5`, `gpt-6`, `o`)로 판정, 추론 강도 기본값은 "보내지 않음" | Luna에서 생략하면 `medium`이다. 접두사 `o`는 관련 없는 이름에도 맞는다. 새 이름이 나오면 위험한 쪽으로 실패한다 | 표를 뒤집는다. **비추론 모델을 명시 목록으로** 둔다(`gpt-4o-mini`, `gpt-4o`, `gpt-4.1*`). 그 밖의 모델은 추론 강도를 반드시 설정하게 한다. temperature는 "비추론 모델이거나 강도가 정확히 `none`"일 때만 보낸다 |
| 4 | 확인 스크립트는 앱 설정을 읽지 않는다 | 실제 스키마와 팩토리를 시험하려면 앱 설정을 불러와야 하고, 그러면 `.env`를 읽는다(금지 2). 스키마를 복사하면 운영 코드가 아닌 것을 시험한다 | 스크립트 맨 앞에서 테스트와 같은 방식으로 `AI_INVEST_SKIP_DOTENV=1`과 더미 값을 넣은 뒤 앱을 불러온다. `models.retrieve`로 종료일도 찍는다. 조합에 "문서상 실패해야 하는 것"(Luna `medium` + 도구, `gpt-4o-mini` + `reasoning_effort`)을 넣어 오류 문장을 받는다 |

### 9.4 권장 (반영)

- **이전 측정 방식은 Luna의 비용을 조용히 $0으로 셈한다**(`langchain_community`의 단가표에 없으면 오류 없이 0. 실행으로 확인). `get_usage_metadata_callback`은 스레드에서 도는 동기 노드와 그 안의 에이전트까지 한 합계로 모은다(가짜 모델로 확인).
- 비용 식: (입력 − 캐시 읽기 − 캐시 쓰기) × 입력 단가 + 캐시 읽기 × 캐시 단가 + 캐시 쓰기 × 쓰기 단가 + 출력 × 출력 단가. 추론 토큰은 출력에 이미 들어 있으므로 다시 더하지 않는다. 단가표에 캐시 쓰기 단가를 넣는다. 응답의 모델 이름은 날짜 접미사를 떼고 찾고, 모르는 모델이면 0이 아니라 오류를 낸다.
- 이전 측정값에서 비율을 풀 수 있다: 출력 약 3,900, 입력 약 69,000 토큰. 같은 토큰이면 Luna(`none`)의 건당 비용은 약 $0.0089~$0.0106이다(추론). 3절의 "환산할 수 없다"는 틀렸다.
- 2026-09-19 측정은 `.env`를 그대로 썼다. 지금은 금지 2에 걸린다. 그 숫자와 직접 비교하지 않고, M2 안의 같은 조건 비교만 판정에 쓴다. 스크립트를 옮길 때 필요한 시세 공급자 키의 **이름** 목록을 적는다.
- 공급자에 묶이지 않게 하는 최소 변경: 팩토리 반환 타입을 `BaseChatModel`로, 모델 설정을 `openai:gpt-6-luna` 형식으로(지금은 `openai`만 허용), temperature·추론 규칙은 팩토리의 OpenAI 분기 안에만, 챗봇의 `OPENAI_API_KEY` 직접 확인을 "설정된 공급자의 키가 있는가"로, 단가표 키를 (공급자, 모델)로, 스크립트는 모델 목록을 인자로. 새 공급자의 키는 반드시 `Settings` 필드로 넣는다(그래야 검증 스킬의 계약 테스트가 자동으로 비운다). 테스트가 바꿔 끼우는 함수 이름 셋(`nodes.get_llm`, `nodes._llm_with_flexible_structured_output`, `chat_llm._get_structured_llm`)은 유지한다.
- OpenAI 후보 보강: `gpt-5.4-mini`($0.75/$4.50)는 추론 기본값이 `none`이고 **날짜 스냅숏으로 고정할 수 있고** 종료 공지가 없다. 지금 구조(1.6.2, Chat Completions)에 그대로 붙는다. 모델 선택 안내는 "자료를 최종 결과물로 바꾸는" 작업에 가장 싼 열에서도 `gpt-6.2-sol`을 권한다($2/$10, 추론을 끌 수 없고 Responses 이전이 필요).
- 측정은 3단으로: ① 호환 확인을 후보 전부에(몇 센트) ② 고정 입력으로 노드 단위 재생(합성, 글쓰기, 평가)을 해 후보를 2~3개로 줄임 ③ 끝까지 생성하는 비교는 기준선과 최종 후보 1~2개에만.
- M3에서 고칠 문서 위치를 목록으로 둔다. `.env.example`이 `CHATBOT_LLM_MODEL`을 명시하고 있어, 그것을 복사한 `.env`가 기본값 변경을 덮을 수 있다(추론). 사용자가 직접 확인한다.
- M2는 PR-4 0단계의 생성 CLI를 기다리지 않는다. "그래프만 재생" 스크립트를 M2에서 만들고 CLI가 나중에 흡수한다.

### 9.5 선택

- 엄격(strict) 스키마: 챗봇 경로는 이미 `strict: true`로 보낸다. `StructuredFacts`는 엄격 모드를 켜면 통과하지 못한다(`dict[str, Any]` 필드). 이 PR에서는 켜지 않는다.
- 리포트 LLM에는 timeout이 없어 SDK 기본값(600초, 재시도 2회)을 따른다. M1에서는 그대로 두고 M2의 호출별 지연을 보고 정한다.
- 종료된 모델 ID로 돌면 자산마다 실패를 반복한다. 멈추는 처리는 PR-OBS로 넘긴다.

### 9.6 실제 호출로만 정할 수 있는 것

1. 9.2의 네 방식이 Luna(`none`)에서 실제로 성공하는가. 특히 강제 `tool_choice`, `parallel_tool_calls: false`, `json_schema` + `strict: true`. → **성공한다**(2026-12-21 실행, `../ai-report/llm-probe-result-2026-12-21.md`). `gpt-5.4-mini`, `gpt-5.6-luna`도 같다.
2. 이 계정에서 Luna에 접근할 수 있는가(Free 등급은 지원하지 않는다). → **접근 가능.**
3. 실제 사용량에 캐시 쓰기 토큰이 오는가, `none`에서 추론 토큰이 0인가. → **Luna 두 모델에는 온다. 추론 토큰은 0이다.**
4. 품질, 거부율, 지연, 성공 1건당 비용.
