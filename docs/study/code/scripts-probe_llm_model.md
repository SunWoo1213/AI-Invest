# `backend/scripts/probe_llm_model.py`

- 작성일: 2026-12-21 (PR-MODEL M2a에서 새로 만듦)
- 설계와 독립 검토: `docs/harness/records/project/pr-model-m2a-design-2026-12-21.md` (P1~P9, 8절)
- 테스트 문서: [`../tests/test_probe_llm_model.md`](../tests/test_probe_llm_model.md)
- 공용 준비 단계: [`scripts-llm_script_support.md`](scripts-llm_script_support.md) (M2b PR 1에서 이 파일에서 옮김)

## 1. 한 줄 요약

후보 모델마다 이 앱이 보내는 다섯 가지 호출을 실제로 한 번씩 보내, 통하는지와 사용량을 표로 찍는 스크립트다. 이 스크립트가 없으면 "문서에 된다고 적혀 있다"만으로 모델을 바꾸게 된다. 문서가 답하지 않는 질문(강제 도구 선택, `strict` 스키마, 캐시 토큰)이 남아 있다.

사람이 API 키를 가지고 돌린다. 테스트나 CI는 실제 API를 부르지 않는다.

## 2. 돌리는 법

    cd backend
    python -m scripts.probe_llm_model
    python -m scripts.probe_llm_model gpt-6-luna --jsonl probe.jsonl

키는 `OPENAI_API_KEY` 환경변수에서 읽고, 없으면 터미널에서 묻는다(`getpass`: 화면과 셸 기록에 남지 않는다). `.env`를 열지 않는다. 키를 받는 것을 포함한 준비 단계는 `llm_script_support.py`에 있고, 이 스크립트의 `main`은 그 함수들을 정해진 순서(패키지 → 주소 변수 → 키 → 설정 격리)로 부른다.

## 3. 구조: 조합 정의 / 실행기 / 출력

| 부분 | 함수 | 하는 일 |
|---|---|---|
| 조합 정의 | `cases_for(model)` | 모델 하나에 보낼 조합 목록. 네트워크가 없는 순수 함수 |
| 모델 만들기 | `build_probe_model(...)` | 조합에 맞는 `ChatOpenAI` |
| 실행기 | `_run_call(...)` | 호출 하나를 사용량 집계 안에서 돌려 `ProbeResult` 한 줄을 만든다 |
| 호출 묶음 | `_probe_model(...)` | 다섯 가지 호출과 캐시 호출을 정의하고 조합마다 돌린다 |
| 출력 | `format_row`, `exit_code_for`, `main` | 한 줄 출력, JSONL, 종료 코드 |

이렇게 나눈 이유: M2b의 측정 스크립트가 실행기(호출 하나를 사용량과 함께 기록)를 다시 쓴다. 조합 정의가 순수 함수라 네트워크 없이 테스트한다.

## 4. 결정마다

### 조합과 예상 (`cases_for`)

| 조합 | 대상 | 예상 | 왜 |
|---|---|---|---|
| 앱 조합 | 모든 모델 | 성공 | 모델을 바꾼 뒤 앱이 보낼 요청 그대로. 종료 코드를 정한다 |
| 캐시 | 모든 모델 | 관찰 | 같은 긴 입력을 두 번. 캐시 토큰이 어떻게 돌아오는지 본다 |
| 강도 생략 + temperature | 추론 모델 | 관찰 | 추론 강도를 안 주면 어떻게 되나 |
| medium + 도구 | 추론 모델 | `gpt-6-luna`만 실패, 나머지 관찰 | 문서에 "안 된다"는 문장이 있는 것은 Luna뿐이다 |

- **"관찰"이 있는 이유.** 처음 설계는 "추론 모델은 강도를 생략하면 실패한다"를 세 후보 모두에 예상으로 적었다. 독립 검토가 문서를 다시 읽고 틀렸다고 했다. 문서가 실패를 말하는 것은 `gpt-6-luna`의 "추론 + 도구 호출" 하나다. 나머지에 예상을 적으면, 모델이 문서대로 동작했는데 스크립트가 "예상과 다름"을 찍는다. 근거가 없는 곳에는 예상을 적지 않고 결과만 기록한다.
- **캐시 조합이 따로 있는 이유.** 캐시는 앞부분이 1,024토큰 이상일 때만 생긴다. 앱 조합의 입력은 수십~수백 토큰이라 캐시 항목이 늘 0이다. 이것도 독립 검토가 찾았다.
- 관찰 조합은 종료 코드에 영향을 주지 않는다. 실패해도 그것이 답이다.

### 앱의 실제 부품을 가져다 쓴다

`StructuredFacts`, `EvaluationResult`(리포트의 구조화 출력), `tools`(검색과 계산 도구), `LlmChatPlan`과 `SYSTEM_PROMPT`(챗봇), `build_chat_model`(팩토리), temperature 상수를 앱에서 import한다. 스크립트에 스키마를 복사해 두면 앱이 바뀐 뒤에도 옛 요청을 확인하게 된다.

- 구조화 출력 방식도 앱과 같다. 리포트는 `method="function_calling"`(강제 `tool_choice` + `parallel_tool_calls:false`가 나간다), 챗봇은 기본값(`json_schema`, `strict:true`). 문서가 답하지 않는 질문이 이 둘이다.
- 에이전트는 운영과 같은 `create_react_agent`와 같은 도구 정의를 쓴다. 검색 도구의 안쪽(`_ddg_search`)만 `_FixedSearch`로 바꾼다. 도구 정의(이름, 설명, 인자)는 요청 본문에 그대로 나가야 하고, 외부 검색은 나가면 안 된다.
- 질문에 "반드시 calculator_tool을 써서"를 넣었다. 도구 정의를 받아들이는지뿐 아니라 도구 호출 → 결과 → 다음 답의 왕복이 되는지 봐야 한다.

### 성공 판정을 엄격하게

- 구조화 출력: 스키마의 객체가 돌아와야 성공. `function_calling` 방식은 모델이 도구를 부르지 않으면 예외 없이 `None`을 돌려준다. "예외가 없었다"를 성공으로 치면 이 경우를 놓친다.
- 에이전트: 오류가 아닌 `ToolMessage`가 있고, 마지막 메시지가 본문이 있는 답이어야 성공. 도구 없이 답해도 예외는 나지 않는다. 없는 도구를 부르거나 인자가 틀려도 `ToolMessage`는 생긴다(`status`가 `error`). 처음에는 `ToolMessage`가 있는지만 봤고 diff 검토가 고쳤다. 앱은 마지막 메시지의 본문을 쓴다(`nodes.py`).
- 예상한 실패: HTTP 400일 때만 맞은 것으로 친다. 429나 타임아웃으로 실패한 것은 문서가 말한 거절이 아니다.

### 앱 설정을 격리한다 (`isolate_app_settings`, 지금은 `llm_script_support.py`)

앱 모듈을 import하면 `Settings`가 만들어지고, 저장소 `.env`를 읽으며, 그 값은 운영 DB일 수 있다.

- `AI_INVEST_SKIP_DOTENV=1`과 더미 `DATABASE_URL`, `SECRET_KEY` 등을 **강제로** 넣는다. 처음 설계는 `setdefault`(없을 때만)였다. 셸에 운영 값이 export돼 있으면 그 값이 설정에 들어간다. DB에 연결하지는 않지만, 이 프로세스에 운영 주소가 있을 이유가 없다.
- 두 기능 스위치를 끈다. 모델은 인자로 받으므로 모델 설정을 쓰지 않는다. 꺼 두면 셸에 남은 `REPORT_LLM_MODEL` 값이 설정 검증에 걸려 import가 실패하지 않는다.
- 앱 모듈의 import가 함수 안에 있는 이유가 이것이다. 격리가 먼저 돼야 한다. 모듈 맨 위에는 설정을 읽지 않는 것(`llm_models`, `log_sanitizer`, `llm_usage`)만 있다.
- 키는 `settings.OPENAI_API_KEY`에 직접 넣고 끝나면 되돌린다. 팩토리가 키를 설정에서 읽기 때문이다.

### 키를 내보내지 않는다 (`sanitize`, `describe_error`, 주소 변수 거부는 지금 `llm_script_support.py`)

- 401이면 서버 메시지를 쓰지 않고 고정 문장을 찍는다. OpenAI의 401 메시지에는 키의 앞뒤 몇 글자가 들어 있다.
- 그 밖의 오류 메시지는 `sanitize`를 거친다. 키 전체(`redact_secrets`)와 `sk-`로 시작하는 모양(일부만 가려진 키)을 지운다.
- 요청을 보내는 주소를 맨 먼저 찍는다. `OPENAI_BASE_URL`이 엉뚱한 곳을 가리키면 키가 거기로 간다.
- `OPENAI_API_BASE`, `OPENAI_PROXY`, `LANGSMITH_GATEWAY`가 하나라도 있으면 **실행하지 않는다**. 처음에는 경고만 했다. diff 검토가 돌려 보니 `LANGSMITH_GATEWAY`가 있으면 langchain이 실제 키를 실어 게이트웨이로 보냈고, 화면에는 OpenAI 주소가 찍혔다. 경고는 사람이 읽어야 막는다. 키가 걸린 일은 코드가 막는다.
- LangSmith 추적을 강제로 끈다. 켜져 있으면 프롬프트가 나간다.

### 그 밖

- 키를 묻기 전에 필요한 패키지가 이 Python에 있는지 본다(`missing_packages`). 첫 실제 실행에서 패키지가 없는 Python으로 돌려, 키를 입력한 뒤에야 `ModuleNotFoundError`가 났다. `openai`를 함수 안에서 늦게 import하기 때문이다. 늦은 import는 앱 설정 격리를 위해 필요하므로 그대로 두고, 있는지만 먼저 확인한다(`find_spec`은 import하지 않는다).

- 호출마다 `timeout=60`, `max_retries=0`. 재시도가 있으면 실패 한 번이 여러 번의 과금이 되고, 지연 숫자가 재시도를 포함한다.
- 모델마다 먼저 `models.retrieve`. 계정에 그 모델이 없으면 다섯 번 실패하는 대신 한 줄로 건너뛴다. 응답에 `shutdown_date`가 있으면 찍는다.
- 종료 코드: 성공해야 하는 호출이 하나도 돌지 않았거나, 요청한 모델 가운데 건너뛴 것이 있으면 1이다. "확인하지 못했다"가 0이면 안 된다. 교체하려는 모델만 건너뛰고 통과하는 실행이 가능했다.
- 오류 문장은 400과 HTTP가 아닌 실패(파싱 등)에만 붙인다. 그 밖의 상태 코드는 코드와 종류만 찍는다.
- 모델 조회가 403이면 호출은 보내 본다. 조회 권한이 없는 제한 키일 수 있다(확인하지 못한 가정이다).

## 5. 설계와 달라진 것

1. 설계는 `os.environ`을 쓰는 줄에 린트 예외 주석(`noqa: TID251`)을 미리 달자고 했다. 달지 않았다. 그 규칙은 아직 켜져 있지 않고(하네스 H2에서 켤 예정), 없는 규칙의 예외 주석은 읽는 사람을 헷갈리게 한다. 환경변수를 만지는 곳을 두 함수(`_read_environment`, `_isolate_app_settings`)로 모아 두었다. H2에서 그 두 곳에 단다. M2b PR 1에서 두 함수는 `llm_script_support.py`의 `read_environment`, `isolate_app_settings`가 됐다. 이 스크립트에는 이제 `os.environ`이 없다.
2. 모델을 만드는 부분을 `build_probe_model`로 꺼냈다. 망가뜨려 보니 "직접 만든 모델에서 `use_responses_api=False`를 지움"을 어떤 테스트도 잡지 못했고, 안쪽 함수로는 테스트할 수 없었다.

## 5A. 첫 실제 실행 (2026-12-21)

세 후보 모두 앱의 호출 다섯 가지를 받았다. 결과와 해석은 `docs/harness/records/ai-report/llm-probe-result-2026-12-21.md`.

## 5B. 공용 모듈로 옮김 (2026-12-21, M2b PR 1)

M2b의 입력 저장·재생 스크립트가 같은 준비 단계를 쓴다(설계 `pr-model-m2b-design-2026-12-21.md` R10). 복사하면 M2a 검토가 찾은 것(게이트웨이 변수 차단, 추적 끄기)이 한쪽에만 고쳐진다.

| 옮긴 것 (`llm_script_support.py`) | 남긴 것 (이 파일) |
|---|---|
| `read_environment`, `isolate_app_settings`, `missing_packages`(패키지 목록을 인자로), `sanitize`, `describe_error`, `ask_for_api_key`, `print_install_hint`, `print_redirect_refusal`, `REDIRECTING_ENV_NAMES`, `OPENAI_DEFAULT_BASE_URL` | `REQUIRED_PACKAGES`, `Case`·`cases_for`, `ProbeResult`, `format_row`·`_token_totals`, `exit_code_for`·`surprising`, `_FixedSearch`, `build_probe_model`, `_run_call`, `_probe_model`, `_check_access`, 종료 코드 |

- 남긴 기준: 호환 확인의 질문(조합, 예상, 판정, 표)에 묶인 것. `_FixedSearch`의 고정 문장은 "probe run"을 말하고 테스트가 그 문장을 본다. `_token_totals`는 일반적인 합산이지만 쓰는 곳이 표 한 줄뿐이고, 설계가 다른 쓰는 곳을 정하지 않았다. 두 번째 쓰는 곳이 생길 때 옮긴다.
- `REQUIRED_PACKAGES`를 남긴 이유: 스크립트마다 필요한 패키지가 다르다. 테스트가 이 이름을 바꿔 끼워 "키를 묻기 전에 패키지를 본다"를 확인한다.
- 동작: 출력 문장, 순서, 종료 코드는 같다. 옮기기 전과 뒤의 `main`을 같은 가짜 서버에 여섯 상황으로 돌려 출력이 같음을 확인했다. 격리용 더미 값의 이름만 `probe`에서 `llm-script`로 바뀌었다(DB에 연결하지 않아 보이는 차이는 없다).

## 6. 알려진 한계

1. 호출마다 한 번씩만 보낸다. "통하는가"를 보는 것이지 "얼마나 자주 실패하는가"를 보는 것이 아니다. 빈도는 M2b가 잰다.
2. 입력이 짧다. 여기서 나온 비용과 지연은 리포트 한 건의 비용과 지연이 아니다.
3. 가짜 서버 테스트는 배선만 증명한다. 실제 모델이 받아들이는지는 사람이 돌린 결과가 증거다.
4. 사용량 집계(`get_usage_metadata_callback`)는 부를 때마다 langchain의 전역 목록에 항목을 하나 더한다. 수십 번 부르고 끝나는 이 스크립트에서는 문제없다. M2b가 실행기를 오래 사는 프로세스에서 반복해 쓰면 안 된다.

## 7. 고칠 때 볼 것

- 앱이 LLM 호출을 더하면(새 구조화 출력, 새 도구) `_probe_model`의 `actions`와 `cases_for`의 `app_calls`에 더한다. `test_app_cases_cover_every_call_the_app_makes`가 목록을 고정하고 있다.
- 후보 모델을 바꾸면 `DEFAULT_MODELS`, `llm_usage.PRICES`, 그리고 문서에 실패가 적힌 모델이면 `MODELS_DOCUMENTED_TO_REJECT_TOOLS_WITH_REASONING`.
- `isolate_app_settings`(`llm_script_support.py`)에 넣는 값은 `Settings`의 필수 필드를 따라간다. 필수 필드가 늘면 스크립트가 import에서 실패한다(테스트가 잡는다).

## 8. 검수할 때 볼 것

1. 실제 외부 서비스를 부르는 스크립트를 보면: 어디로 보내는지 먼저 알려 주나. 그 주소를 바꾸는 길이 코드가 아는 하나뿐인가(라이브러리가 읽는 환경변수를 찾아봤나). 비밀값이 출력, 로그, 오류 메시지 어디로도 나가지 않나.
2. "성공"을 무엇으로 판정하나. 예외가 없다는 것과 원하는 결과가 왔다는 것은 다르다.
3. 예상을 적은 곳마다 근거가 있나. 근거 없는 예상은 틀린 경보를 만든다.
4. 스크립트가 앱의 부품을 가져다 쓰나, 복사해 두었나.
5. 아무것도 하지 못했을 때의 종료 코드는 무엇인가.

## 9. 스스로 답해 볼 질문

1. 더미 설정을 `setdefault`가 아니라 강제로 넣는 이유는 무엇인가.
2. `with_structured_output(..., method="function_calling")`이 예외 없이 실패하는 경우는 언제인가. 스크립트는 그것을 어떻게 잡나.
3. 캐시 조합을 앱 조합과 따로 둔 이유는 무엇인가.
4. `gpt-5.4-mini`의 "medium + 도구"에 실패를 예상하지 않는 이유는 무엇인가.
