# PR-MODEL M1 구현 설계와 근거

- 작성일: 2026-12-21
- 상태: **독립 검토를 받았고, 검토가 바꾼 설계로 구현했다.** 2~5절은 검토 전의 설계 그대로 둔다(무엇이 왜 바뀌었는지 보이게). 최종 설계는 7.2절이다.
- 계획: `pr-model-plan-2026-12-21.md` (M1의 범위와 그 독립 검토는 그 문서 5절, 9절)
- 경위: 계획 검토만 받고 코드를 쓰기 시작했다. 사용자가 "구현 전에 어떻게, 왜 그렇게 구현하는지의 근거가 있어야 하고 그 근거를 독립 검토한다"고 지시했다. 그때까지 쓴 코드(작업 폴더의 미커밋 변경 6개 파일)는 이 설계의 시제품으로 두고, 검토 결과에 따라 고치거나 버린다.
- 근거 표기: [검토] 계획의 독립 검토(계획서 9절) · [문서] 공식 문서 · [소스] 설치된 라이브러리 · [코드] 이 저장소 · [판단] 내 판단(검토자가 반박할 대상).

## 1. M1이 하는 일

동작을 바꾸지 않고, 모델을 바꿀 수 있는 자리를 만든다. 기본값은 지금과 같다(`gpt-4o-mini`, 리포트 temperature 0.2, 챗봇 0.3).

완료 뒤에는 환경변수 두 개(`REPORT_LLM_MODEL`, `REPORT_LLM_REASONING_EFFORT`)로 리포트 모델을 바꿀 수 있고, 통하지 않는 조합은 앱이 시작할 때 거부한다.

## 2. 파일 구성

| 파일 | 종류 | 내용 |
|---|---|---|
| `backend/app/core/llm_models.py` | 새 파일 | 모델별 규칙(순수 함수 3개). 다른 모듈을 import하지 않는다 |
| `backend/app/services/llm_factory.py` | 새 파일 | 채팅 모델을 만드는 한 곳 |
| `backend/app/core/config.py` | 수정 | 설정 4개, 빈 문자열 처리, 조합 검증 |
| `backend/app/services/graph/llm.py` | 수정 | `get_llm()`이 팩토리를 쓴다 |
| `backend/app/services/chat_llm.py` | 수정 | `_get_structured_llm()`이 팩토리를 쓴다 |
| `.claude/skills/verify-ai-invest/scripts/hermetic.py` | 수정 | 새 설정 4개의 규칙(`DEFAULT`) |
| `backend/app/services/llm_usage.py` | 새 파일 | 단가표, 토큰 사용량 → 비용 |
| `backend/scripts/probe_llm_model.py` | 새 파일 | 호환 확인 스크립트(실제 호출. 사용자가 실행) |
| `backend/tests/test_llm_models.py`, `test_llm_factory.py`, `test_llm_usage.py` | 새 파일 | 단위 테스트(네트워크 없음) |

## 3. 설계 결정

### D1. 규칙을 `app/core/llm_models.py`에 따로 둔다

- 선택지: (가) `config.py` 안에 · (나) 팩토리 안에 · (다) `core`의 별도 모듈
- 선택: (다)
- 이유: 같은 규칙을 두 곳이 쓴다. 설정 검증(`config.py`)은 시작할 때 거부하고, 팩토리는 temperature를 보낼지 정한다. 팩토리(`services`)는 `config`를 import하므로 `config`가 팩토리를 import하면 순환이다. [코드] `services/*`가 모두 `from ..core.config import settings`
- (가)를 버린 이유: `config.py`는 이미 340줄이고 설정 정의가 일이다. 모델 규칙은 다음 모델이 나올 때마다 고칠 곳이라 찾기 쉬워야 한다. [판단]
- 대가: 파일이 하나 는다.

### D2. "추론 모델이 아닌 것"을 목록으로 둔다

```python
NON_REASONING_MODEL_PREFIXES = ("gpt-4o", "gpt-4.1")
def is_reasoning_model(model): return not model.lower().startswith(NON_REASONING_MODEL_PREFIXES)
```

- 선택지: (가) 추론 모델의 접두사 목록(`gpt-5`, `gpt-6`, `o`) · (나) 비추론 모델의 목록 · (다) LangChain의 모델 프로필 조회
- 선택: (나)
- 이유: [검토 9.3-3] (가)는 새 이름이 나오면 "추론 아님"으로 떨어져, 추론 강도를 생략한 채 temperature를 보내게 된다(위험한 쪽으로 실패). (나)는 모르는 이름을 추론 모델로 보고 추론 강도 설정을 요구한다(안전한 쪽으로 실패). (다)는 설치된 1.6.2의 프로필에 `gpt-6-luna`가 없다. [소스]
- 접두사로 맞추는 이유: 응답과 설정에 `gpt-4o-mini-2024-07-18`처럼 날짜가 붙은 이름이 온다. `gpt-4o`가 `gpt-4o-mini`도 덮는다.
- 대가: 목록의 모델(`gpt-4o*`, `gpt-4.1*`)은 모두 2027-01-14에 종료된다. 그 뒤에는 목록이 죽은 코드가 된다. M3 뒤에 지울지 정한다. [판단]

### D3. 추론 모델은 추론 강도가 정확히 `"none"`일 때만 허용한다

- 선택지: (가) `none`만 허용 · (나) 다른 값도 허용하고 temperature만 뺀다
- 선택: (가)
- 이유: 이 앱은 Chat Completions로 도구를 호출한다(구조화 출력 2곳, 조사 에이전트). [문서 O2] "Chat Completions supports function calling only with `reasoning_effort` set to `none`." (나)는 글쓰기 호출은 통하지만 도구 호출이 실패한다. 추론을 켜려면 Responses API로 옮겨야 하고 그것은 이번 범위 밖이다(계획 결정 1, 2).
- 대가: 추론을 켜는 실험을 하려면 이 규칙을 고쳐야 한다. 그때 고칠 곳은 `reasoning_effort_problem` 하나다.

### D4. 비추론 모델에 추론 강도가 설정돼 있으면 거부한다

- 선택지: (가) 거부 · (나) 조용히 무시하고 보내지 않음 · (다) 그대로 보냄
- 선택: (가)
- 이유: `gpt-4o-mini`가 `reasoning_effort`를 받는지 확인하지 못했다(계획 9.6). (다)는 확인 안 된 요청을 보낸다. (나)는 설정과 실제 동작이 달라져 측정 결과를 잘못 읽게 한다. [판단]
- 대가: 모델을 `gpt-4o-mini`로 되돌릴 때 추론 강도 변수도 함께 비워야 한다. 오류 문장이 그렇게 알려 준다.

### D5. 검증을 두 곳에서 한다: 설정을 읽을 때와 모델을 만들 때

- 설정(`Settings.reject_unusable_llm_settings`): 리포트와 챗봇의 (모델, 추론 강도) 두 쌍을 검사하고, 문제가 있으면 앱이 뜨지 않는다.
- 팩토리(`build_chat_model`): 같은 함수로 다시 검사하고 `ValueError`.
- 이유: 설정 검증만 있으면 테스트나 스크립트가 `settings` 값을 바꿔 끼웠을 때 빠진다. 팩토리 검증만 있으면 스케줄러가 새벽에 자산마다 실패한다(실패는 자산별로 로그만 남는다. [코드] `ai_service.py:1004-1006`).
- **검토자가 볼 것 [판단]**: 리포트 생성이 꺼져 있어도(`ENABLE_AI_REPORT_GENERATION=false`) 설정이 잘못되면 앱이 뜨지 않는다. 엄격한 쪽을 골랐다. 꺼져 있을 때는 건너뛰는 것이 맞는지.

### D6. 팩토리를 두 함수로 나눈다

```python
construct_chat_model(*, model, temperature, reasoning_effort, timeout=None, max_retries=None)  # 받은 대로 보낸다
build_chat_model(*, model, temperature, reasoning_effort, timeout=None, max_retries=None)      # 규칙을 적용하고 construct를 부른다
```

- 선택지: (가) 함수 하나 · (나) 함수 하나 + `validate=False` 인자 · (다) 둘로 나눔
- 선택: (다)
- 이유: 호환 확인 스크립트는 "문서상 실패해야 하는 조합"(Luna + 추론 `medium` + 도구)을 일부러 보내 오류 문장을 받아야 한다. [검토 9.3-4] 앱 코드는 `build`만 쓴다. (나)는 앱 코드에서 실수로 검증을 끌 수 있는 인자를 남긴다. [판단]
- `None`인 인자는 `ChatOpenAI`에 넘기지 않는다. 지금 리포트 모델은 `timeout`과 `max_retries`를 주지 않으므로 그대로 두기 위해서다. [코드] `graph/llm.py`

### D7. `use_responses_api=False`를 명시한다

- 이유: [검토 9.3-2] `langchain-openai` 1.6.3부터 `gpt-6` + 도구 호출을 Responses API로 자동 전환한다. 지금은 1.6.2로 고정이지만, 누군가 패키지를 올리면 호출 경로가 조용히 바뀐다. 이 필드는 1.6.2에도 있고 라이브러리가 가장 먼저 본다. [소스] `chat_models/base.py:1206`
- 확인할 것: `gpt-4o-mini`에서 이 인자를 더해도 보내는 요청 본문이 지금과 같은가. 테스트로 확인한다(5절).

### D8. `ChatOpenAI`를 함수 안에서 import한다

- 이유: 챗봇의 규칙 기반 경로는 `langchain`이 없어도 import되게 돼 있다. [코드] `chat_llm.py`의 기존 주석. `chat_llm`은 팩토리도 함수 안에서 import한다.
- **검토자가 볼 것**: 팩토리 모듈 맨 위에서 `langchain_core`의 `BaseChatModel`을 import한다(반환 타입). 기존 의도("langchain 없이도")와 맞는지. `requirements.txt`에 `langchain-openai`가 고정돼 있어 실제로 없는 환경이 있는지.

### D9. 설정 4개

| 설정 | 기본값 | 이유 |
|---|---|---|
| `REPORT_LLM_MODEL` | `gpt-4o-mini` | 지금 값 |
| `REPORT_LLM_TEMPERATURE` | `0.2` | 지금 값. 측정에서 값을 바꿔 볼 수 있게 설정으로 둔다 |
| `REPORT_LLM_REASONING_EFFORT` | `None` | 비추론 모델에는 보내지 않는다 |
| `CHATBOT_LLM_REASONING_EFFORT` | `None` | 챗봇 모델도 같은 규칙을 받는다 |

- 챗봇의 temperature(0.3)는 설정으로 빼지 않고 `chat_llm.py`의 상수로 둔다. 바꿔 볼 계획이 없다. [판단]
- 타임아웃 설정은 넣지 않는다. [검토 9.5] 지금 리포트 모델에는 타임아웃이 없고(SDK 기본 600초), M2의 지연 측정을 보고 정한다.
- 계획 4절 결정 3은 설정 5개(`REPORT_LLM_TIMEOUT_SECONDS` 포함)였다. 위 이유로 4개로 줄인다.
- 글쓰기 단계의 모델을 따로 지정하는 설정(계획 3A.4-1)은 넣지 않는다. 그 용도였던 `gpt-6.1-terra`가 범위 밖이 됐다(3A.6).
- 빈 문자열은 `None`으로 바꾼다. `.env`에 `REPORT_LLM_REASONING_EFFORT=`처럼 값 없이 적으면 빈 문자열이 온다. 기존 `empty_optional_int_as_none`과 같은 방식이다. [코드] `config.py:246`

### D10. 테스트가 바꿔 끼우는 이름을 유지한다

- `nodes.get_llm`, `nodes._llm_with_flexible_structured_output`, `chat_llm._get_structured_llm`. [검토 9.4], [코드] `test_ai_report_quality_gate.py:337, 803`, `test_chat_llm.py:44, 62`
- `get_llm()`의 반환 타입만 `ChatOpenAI`에서 `BaseChatModel`로 바꾼다. 호출하는 쪽은 `with_structured_output`, `invoke`, `create_react_agent`에 넘기는 것뿐이고 모두 `BaseChatModel`에 있다.

### D11. 비용 계산 (`llm_usage.py`)

```python
@dataclass(frozen=True)
class ModelPrice: input, cached_input, cache_write, output   # 100만 토큰당 USD
PRICES: dict[str, ModelPrice]                                 # gpt-4o-mini, gpt-6-luna, gpt-5.4-mini
price_for(model_name) -> ModelPrice                           # 날짜 접미사를 떼고 찾는다. 없으면 오류
cost_usd(usage_by_model) -> float
```

- 입력은 `get_usage_metadata_callback()`이 주는 모양 그대로다: `{모델 이름: {input_tokens, output_tokens, input_token_details: {cache_read, cache_creation}, output_token_details: {reasoning}}}`. [검토 9.4] 가짜 모델로 확인한 모양
- 식: (입력 − 캐시 읽기 − 캐시 쓰기) × 입력 단가 + 캐시 읽기 × 캐시 단가 + 캐시 쓰기 × 쓰기 단가 + 출력 × 출력 단가. 추론 토큰은 출력에 들어 있어 다시 더하지 않는다. [문서] 프롬프트 캐싱 안내서의 식, [검토 9.4]
- 모르는 모델이면 0이 아니라 오류를 낸다. 이전 방식(`get_openai_callback`)이 Luna를 조용히 $0으로 셈한 것이 이유다. [검토 9.4]
- 단가 [문서 O5]: `gpt-4o-mini` 0.15 / 0.075 / 0.60, `gpt-6-luna` 0.10 / 0.01 / 0.50에 캐시 쓰기 0.125, `gpt-5.4-mini` 0.75 / 0.075 / 4.50.
- **검토자가 볼 것**: `gpt-4o-mini`와 `gpt-5.4-mini`의 캐시 쓰기 단가. 조사에서는 "이전 모델은 캐시 쓰기에 추가 요금이 없다"였다. 그래서 입력 단가와 같게 둔다. 이 해석이 문서와 맞는지.
- 27만 2천 토큰 할증은 요청 단위라 모델별 합계로는 계산할 수 없다. 이 앱의 요청은 그보다 훨씬 작다. 계산하지 않고 모듈 설명에 한계를 적는다.
- 순수 함수로 둔다(langchain을 import하지 않음). PR-OBS가 같은 함수를 쓴다.

### D12. 호환 확인 스크립트 (`scripts/probe_llm_model.py`)

- 맨 앞에서 테스트와 같은 방식으로 환경을 만든다: `AI_INVEST_SKIP_DOTENV=1`, 더미 `DATABASE_URL`·`SECRET_KEY` 등. 그 뒤에 앱 모듈을 import한다. `.env`를 읽지 않고 DB에 연결하지 않는다. [검토 9.3-4], [코드] `tests/conftest.py`
- `OPENAI_API_KEY`는 실행하는 사람이 셸 환경변수로 준다. 스크립트는 키를 출력하지 않는다.
- 실제 스키마와 도구를 쓴다: `StructuredFacts`, `EvaluationResult`, `LlmChatPlan`, `graph.tools.tools`. 복사본이 아니다.
- 모델마다 네 가지 호출을 한 번씩: 평문, 구조화 출력(`function_calling`), 도구를 쓰는 에이전트(계산기 도구로 답할 수 있는 질문), 챗봇 구조화 출력(`json_schema`).
- 조합: 추론 모델은 `none`(성공 예상), 강도 생략 + temperature(실패 예상), `medium` + 도구(실패 예상). 비추론 모델은 강도 없음(성공 예상), `none`(모름).
- 호출마다 성공·실패, 오류 문장, 토큰 사용량, 비용, 지연을 표로 찍는다. `models.retrieve`로 종료일도 찍는다.
- **검토자가 볼 것**: 에이전트 호출이 검색 도구(DuckDuckGo)를 부르면 외부 호출이 생긴다. 계산기만 쓰게 도구를 줄일지, 실제 도구 목록을 그대로 줄지.
- 이 스크립트는 자동 테스트로 덮을 수 없다(실제 호출). 테스트는 "조합 목록을 만드는 함수"에만 둔다.

### D13. `hermetic.py` 규칙

새 설정 4개를 `DEFAULT`로 둔다. 검증 스킬은 LLM을 끈 채 도므로 모델 설정은 기본값이면 된다. 넣지 않으면 `test_verify_skill_contract.py`의 "모든 설정에 규칙이 있다"가 실패한다. [코드]

## 4. 일부러 하지 않는 것

- `회사:모델` 형식, 다른 회사 지원(계획 3A.6).
- 챗봇의 `settings.OPENAI_API_KEY` 직접 확인을 팩토리 함수로 바꾸는 것([검토 9.4]의 권고). 지금은 OpenAI만 쓴다.
- `create_react_agent` → `create_agent` 이전, 패키지 올리기, 엄격 스키마.
- 프롬프트 수정.

## 5. 검증

| 확인 | 방법 |
|---|---|
| 기본값에서 요청 본문이 지금과 같다 | 테스트: 옛 방식 `ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key=...)`와 `get_llm()`이 만든 모델의 요청 본문(`_get_request_payload`)을 비교한다. 챗봇도 같다 |
| 규칙 | 테스트: 모델 × 추론 강도 조합별로 `is_reasoning_model`, `sends_temperature`, `reasoning_effort_problem` |
| 팩토리 | 테스트: Luna + `none`이면 본문에 `reasoning_effort: "none"`과 temperature가 있다. 잘못된 조합은 `ValueError` |
| 설정 검증 | 테스트: `Settings(REPORT_LLM_MODEL="gpt-6-luna")`는 거부되고 오류 문장에 고치는 법이 있다. 빈 문자열은 `None` |
| 비용 | 테스트: 2026-09-19 측정에서 역산한 토큰(입력 69,000 / 출력 3,900)으로 `gpt-4o-mini` 비용이 측정값(약 $0.0127)과 맞는다. 캐시와 추론 토큰이 있을 때 이중 계산하지 않는다. 모르는 모델은 오류 |
| 기존 동작 | `pytest` 전체(지금 241개), `ruff check .` |
| 검증 스킬 | `verify-ai-invest`로 앱이 뜨는지(`hermetic.py` 규칙 포함) |
| 실패 확인 | `hermetic.py`에서 새 규칙 한 줄을 빼면 계약 테스트가 실패하는지 |

## 6. 위험

| 위험 | 대응 |
|---|---|
| `use_responses_api=False`가 요청을 바꾼다 | 5절 첫 줄의 테스트 |
| 시작할 때의 검증이 정상 환경을 막는다 | 기본값은 통과한다. `.env`에 `CHATBOT_LLM_MODEL`만 옛 값으로 적혀 있어도 통과한다 |
| 접두사 `gpt-4o`가 의도하지 않은 이름에 맞는다 | 현행 모델 목록에서 `gpt-4o`, `gpt-4.1`로 시작하는 추론 모델이 있는지 검토자가 확인한다 |
| 비용 식이 틀린다 | 측정값과 맞추는 테스트. 검토자가 문서의 식과 대조한다 |

## 7. 독립 검토 (2026-12-21)

검토자는 이 설계서와 초안 코드만 받았고, 내 결론은 받지 않았다. 저장소 사본에서 실행해 확인했다. 실제 API 호출은 하지 않았다.

### 7.1 검토가 찾은 것

| 결정 | 판정 | 검토자가 확인한 것 | 바꾼 내용 |
|---|---|---|---|
| D1 규칙을 `core/llm_models.py`에 | 유지 | 순환 import 없음. `config` import 0.068초, langchain을 불러오지 않음 | 없음 |
| D2 비추론 접두사 목록 | **변경** | `gpt-4o`·`gpt-4.1`로 시작하는 추론 모델은 없다. 그런데 접두사가 `gpt-4o-transcribe`, `gpt-4o-realtime-preview`, `gpt-4o-mini-search-preview` 같은 채팅용이 아닌 모델을 통과시킨다 | 종료 안내 페이지에 나오는 ID 9개의 정확한 집합. `.lower()`도 뺀다 |
| D3 추론 모델은 `none`만 | 유지 | 공식 문서 두 문장을 원문으로 확인 | 없음 |
| D4 비추론 + 강도는 거부 | 유지 | 반박할 근거 없음 | 오류 문장에 변수 이름을 넣는다 |
| D5 시작할 때 거부 | **변경** | 리포트 생성 기본값은 켜짐, 챗봇은 꺼짐. 초안은 꺼진 기능의 설정 오타로도 공개 API 전체가 뜨지 않는다 | 기능 스위치가 켜진 쌍만 검사한다 |
| D6 두 함수로 나눔 | **변경** | `construct_chat_model`도 공개 함수라 `validate=False`와 위험이 같다 | `build_chat_model` 하나. 실패 조합을 보내야 하는 확인 스크립트는 `ChatOpenAI`를 직접 만든다 |
| D7 `use_responses_api=False` | 유지 | 1.6.2, 1.6.3, 1.8.11 소스 모두 이 값을 가장 먼저 본다. 녹음 서버로 옛 방식과 새 방식의 요청 본문 5종을 비교해 바이트 단위로 같았다 | 없음 |
| D8 지연 import | **변경** | `main.py`가 시작할 때 `ai_service` → graph → langchain을 불러온다. langchain 없는 앱 프로세스는 없다. 주석이 틀렸다 | 팩토리 맨 위에서 import. 반환 타입은 `ChatOpenAI` 그대로 |
| D9 설정 4개 | **변경** | `REPORT_LLM_TEMPERATURE`는 바꿔 볼 계획이 없고 범위 검사도 없었다(5를 받아들임) | 설정 3개. temperature는 상수 |
| D10 바꿔 끼우는 이름 유지 | 유지 | 테스트 4곳 확인 | 없음 |
| D11 비용 계산 | 식은 유지, 테스트 변경 | 단가와 식이 문서와 같다. 역산한 토큰으로 하는 테스트는 같은 단가로 되돌아가는 동어반복이다 | 문서의 계산 예제를 정답으로 쓴다. 별도 PR로 옮긴다 |
| D12 확인 스크립트 | 변경 | 앱 모듈 import는 네트워크 0건, DB 파일 없음 | 실제 도구 목록 + 가짜 검색. 별도 PR로 옮긴다 |
| D13 hermetic 규칙 | 유지 | 한 줄 빼면 계약 테스트 실패 | 없음 |

초안의 버그도 찾았다.

- `config.py`가 `reasoning_effort_problem`을 import하지 않았다. `Settings()`는 모듈을 import할 때 만들어지므로 앱과 테스트 전체가 뜨지 않았다(`pytest`: 22 errors during collection). 설계서 5절에 "pytest 전체"라고 적어 놓고 초안에서 한 번도 돌리지 않았다.
- `sends_temperature`는 검증을 통과한 조합에서 항상 참이다. 통과하는 조합이 (비추론, 없음)과 (추론, `none`) 둘뿐이기 때문이다. 도달하지 않는 분기였다.
- 설계서의 인용 `ai_service.py:1004-1006`이 틀렸다. 팩토리의 `ValueError`는 996~1003행에서 `provider_unavailable`로 분류된다.

### 7.2 최종 설계 (구현한 것)

- `app/core/llm_models.py`: `NON_REASONING_MODELS`(ID 9개), `reasoning_effort_problem(model, effort, *, model_setting, effort_setting)`. 함수 하나.
- `app/services/llm_factory.py`: `build_chat_model` 하나. 검증하고, `use_responses_api=False`를 넣고, `None`인 인자는 넘기지 않는다.
- `config.py`: 설정 3개(`REPORT_LLM_MODEL`, `REPORT_LLM_REASONING_EFFORT`, `CHATBOT_LLM_REASONING_EFFORT`). 앞뒤 공백을 떼고 빈 값은 `None`. 켜진 기능의 조합만 검사하고 오류 문장에 변수 이름을 넣는다.
- temperature는 상수(`graph/llm.py`의 0.2, `chat_llm.py`의 0.3).
- `llm_usage.py`와 `scripts/probe_llm_model.py`는 이 PR에 넣지 않는다. M1 안에서 부르는 곳이 없고, 입력의 모양은 실제 호출로만 확인된다. M2 직전의 PR로 옮긴다.

검토의 권고 가운데 받아들이지 않은 것은 없다.

### 7.3 검증 결과

| 확인 | 결과 |
|---|---|
| 초안의 import 누락 | 고치기 전 `pytest` 22 errors during collection → 고친 뒤 통과 (검토자 측정) |
| 전체 테스트 | 268 passed, 1 skipped. 변경 전은 241 passed, 1 skipped. 새 테스트 27개 |
| 린트 | `ruff check .` 통과 |
| 기본값에서 요청이 같다 | 테스트(평문, 도구, 구조화 출력, 챗봇)와 검토자의 녹음 서버 비교(5종 바이트 동일) |
| 실제 앱 | `verify-ai-invest`로 띄워 `doctor`가 healthy (hermetic 검사 포함) |
| 새 테스트가 코드를 지키는가 | 코드를 14군데 틀리게 고쳐 돌렸다. 처음에는 3군데가 모두 통과했다. 테스트를 더해 14군데 모두 실패하게 했다. 표는 `docs/study/tests/test_llm_factory.md` |

### 7.4 확인하지 못한 것

- 실제 API에서 Luna + `none`이 강제 `tool_choice`, `parallel_tool_calls: false`, `json_schema strict`를 받는지. M2의 확인 스크립트로 본다(사용자가 실행).
- `langchain-openai` 1.6.3 이상에서 `use_responses_api=False`의 효과는 소스로만 읽었다.
