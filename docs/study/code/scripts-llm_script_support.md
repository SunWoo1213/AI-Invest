# `backend/scripts/llm_script_support.py`

- 작성일: 2026-12-21 (PR-MODEL M2b PR 1에서 `probe_llm_model.py`에서 옮겨 만듦)
- 설계: `docs/harness/records/project/pr-model-m2b-design-2026-12-21.md` R10, 11.3 PR 표 1번
- 테스트 문서: [`../tests/test_llm_script_support.md`](../tests/test_llm_script_support.md)
- 처음 쓴 곳의 설명: [`scripts-probe_llm_model.md`](scripts-probe_llm_model.md) 4절 "앱 설정을 격리한다", "키를 내보내지 않는다"

## 1. 한 줄 요약

OpenAI를 직접 부르는 측정 스크립트들의 준비 단계다. 이 모듈이 없으면 스크립트마다 같은 준비 코드를 복사하고, 한 스크립트에서 고친 안전장치(게이트웨이 변수 차단, 추적 끄기)가 다른 스크립트에는 빠진다.

## 2. 생긴 계기

M2a의 호환 확인 스크립트(`probe_llm_model.py`)가 처음 만들었다. diff 검토가 두 구멍을 찾아 고쳤다. `LANGSMITH_GATEWAY`가 있으면 langchain이 키를 게이트웨이로 보냈고, 셸의 추적 설정이 프롬프트를 LangSmith로 보낼 수 있었다. M2b가 입력 저장·재생 스크립트를 더한다. 설계 R10이 "복사하면 한쪽만 고쳐진다"며 공용 모듈로 옮기게 했다. 옮기기만 하고 동작은 바꾸지 않았다.

## 3. 구성 요소

| 함수 | 하는 일 | 왜 이렇게 |
|---|---|---|
| `missing_packages(required)` | 이 Python에 없는 패키지 이름 | 키를 묻기 전에 본다. M2a 첫 실제 실행에서 키를 입력한 뒤에야 `ModuleNotFoundError`가 났다. `find_spec`은 import하지 않으므로 설정 격리 전에 불러도 된다. 목록은 스크립트마다 다르므로 인자로 받는다 |
| `print_install_hint(missing, script_module)` | 가상환경으로 다시 돌리는 법 | 안내의 마지막 줄만 스크립트마다 다르다 |
| `read_environment()` | (키, 보낼 주소, 주소를 바꾸는 변수들) | 스크립트가 환경변수를 읽는 곳을 하나로 모은다. 하네스 H2에서 `os.environ` 금지 규칙을 켜면 이 모듈에만 예외를 단다 |
| `print_redirect_refusal(redirecting)` | 거부 이유 | 거부는 경고가 아니라 실행 중단이다(호출하는 쪽이 종료 코드를 돌려준다) |
| `ask_for_api_key()` | 터미널에서 키를 받는다 | `getpass`라 화면과 셸 기록에 남지 않는다. 터미널이 없거나 빈 입력이면 이유를 찍고 `None` |
| `isolate_app_settings()` | 앱 설정에 더미 값을 강제로 넣는다 | 앱 모듈 import가 `Settings`를 만들고 `.env`를 읽는다. `setdefault`가 아니라 덮어쓴다. 셸에 운영 값이 있어도 이 프로세스에는 더미 DB 주소만 있다 |
| `sanitize(text, api_key)` | 키 전체와 `sk-`로 시작하는 모양을 지운다 | OpenAI 401 문장에는 일부 가려진 키(`sk-ab****yz`)가 들어간다 |
| `describe_error(exc, api_key)` | 예외를 (종류, 상태, 코드, 인자, 문장)으로 | 401은 고정 문장, 400과 HTTP가 아닌 실패만 서버 문장(지운 뒤 300자), 나머지는 빈 문장 |

### 버린 대안

- **준비 단계 전체를 함수 하나로**(`prepare() -> (key, url) | None`). 입력 저장 스크립트(PR 3)는 OpenAI 키가 필요 없고 공급자 키를 쓴다. 한 덩어리로 묶으면 쓰지 않는 단계를 끄는 인자가 붙는다. 작은 함수를 두고 순서는 각 스크립트의 `main`이 정한다.
- **밑줄 이름 유지**(`_read_environment`). 다른 모듈이 부르는 함수에 "내부용" 표시를 두면 읽는 사람이 속는다. 밑줄을 뗐다.
- **종료 코드 상수도 옮기기.** 종료 코드의 뜻은 스크립트마다 정한다. 옮기지 않았다.

### 알아 둘 함정

- `isolate_app_settings`는 앱 모듈을 import하기 **전에** 불러야 한다. 이 모듈 맨 위의 `app.core.log_sanitizer`는 설정을 읽지 않는 모듈이라 괜찮다. 설정을 읽는 앱 모듈을 여기 맨 위에서 import하면 격리가 늦는다.
- 더미 값의 이름은 `llm-script`다. 옮기기 전에는 `probe`였다. DB에 연결하지 않으므로 보이는 차이는 없다.

## 4. 쓰는 곳

`scripts/probe_llm_model.py`의 `main`(패키지 → 주소 변수 → 키 → 격리 순서)과 `describe_error`(`_run_call`, `_check_access`). 설계상 PR 3(입력 저장)과 PR 4(재생)가 쓴다.

## 5. 바뀐 역사

- 2026-12-21 M2b PR 1: `probe_llm_model.py`에서 옮김. 옮기기 전과 뒤의 `probe_llm_model.main`을 같은 가짜 서버에 여섯 상황(전체 실행, 주소 변수, 터미널 없음, 빈 키, 틀린 키, 패키지 없음)으로 돌려 출력과 종료 코드가 같음을 확인했다.

## 6. 알려진 한계

- 주소를 바꾸는 변수 목록(`REDIRECTING_ENV_NAMES`)은 M2a 때 찾은 셋이다. 설계 12.2 S는 재생 스크립트에서 `OPENAI_BASE_URL`과 프록시 변수(`HTTP_PROXY` 등)도 막으라고 한다. 호환 확인은 `OPENAI_BASE_URL`을 일부러 받으므로(테스트가 쓴다) 이 PR에서는 목록을 바꾸지 않았다. PR 3·4에서 스크립트별로 정한다.
- 키가 OpenAI 키 하나라고 가정한다. 공급자 키 여섯 개(설계 K)는 PR 3의 `load_provider_keys()`가 다룬다.

## 7. 고칠 때 볼 것

- `isolate_app_settings`의 값은 `Settings`의 필수 필드를 따라간다. 필수 필드가 늘면 스크립트가 import에서 실패한다(`test_probe_llm_model.py`의 전체 실행이 잡는다).
- 라이브러리가 새 주소 변수를 읽기 시작하면 `REDIRECTING_ENV_NAMES`에 더하고, 두 테스트 파일의 `REDIRECTING`에도 같은 이름을 적는다. 테스트는 상수를 읽지 않고 이름을 직접 적는다. 상수에서 이름이 빠져도 테스트가 실패하게 하려는 것이다.
- 이 모듈을 고치면 쓰는 스크립트 전부가 바뀐다. 그것이 목적이다. 한 스크립트만 다르게 해야 하면 그 스크립트에서 감싼다.

## 8. 검수할 때 볼 것

1. 공용으로 옮긴 함수가 한 스크립트의 사정(문장, 종료 코드)을 품고 있지 않나.
2. 환경을 읽고 쓰는 곳이 이 모듈 밖에 새로 생기지 않았나.
3. 옮긴 뒤에도 호출 순서(패키지를 키보다 먼저, 격리를 앱 import보다 먼저)가 지켜지나. 순서는 이 모듈이 아니라 각 `main`이 지킨다.

## 9. 스스로 답해 볼 질문

1. `missing_packages`가 `import`를 하지 않고 `find_spec`을 쓰는 이유는 무엇인가.
2. 준비 단계를 함수 하나로 묶지 않은 이유는 무엇인가. 묶으면 PR 3에서 무엇이 생기나.
3. 더미 값의 이름을 바꾼 것이 동작 변화가 아니라고 말할 수 있는 근거는 무엇인가.
