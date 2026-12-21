# `backend/tests/test_llm_script_support.py`

- 작성일: 2026-12-21 (M2b PR 1)
- 대상 코드: [`../code/scripts-llm_script_support.md`](../code/scripts-llm_script_support.md)

## 1. 이 파일이 지키는 것

공용 준비 단계의 함수 하나하나다. 키가 오류 문장으로 새지 않고, 요청이 엉뚱한 주소로 가지 않고, 키를 받는 단계가 빈 값을 넘기지 않는다. 스크립트 전체를 돌리는 확인(순서, 격리된 환경, 키가 출력에 없음)은 각 스크립트의 테스트에 있다([`test_probe_llm_model.md`](test_probe_llm_model.md)).

## 2. 테스트마다

| 테스트 | 왜 있나 | 입력 |
|---|---|---|
| `test_sanitize_removes_whole_and_partly_masked_keys` | 401 문장의 일부 가린 키와 키 전체를 지운다 | 실제 401 문장 모양 |
| `test_sanitize_removes_a_key_that_does_not_look_like_an_openai_key` | `sk-`로 시작하지 않는 키(호환 서버, 프록시)도 받은 키 그대로 지운다 | 연결 실패 문장 안의 `proxy-key-…` |
| `test_authentication_errors_never_show_the_server_message` | 401은 서버 문장 대신 고정 문장 | 일부 가린 키가 든 문장 |
| `test_error_messages_are_kept_only_where_they_answer_the_question` | 서버 문장은 400과 HTTP가 아닌 실패에만 | 400, 429, `ValueError` |
| `test_missing_packages_names_only_what_this_python_lacks` | 있는 패키지는 빼고 없는 것만 | 표준 라이브러리 `json`과 없는 이름 |
| `test_requests_go_to_openai_unless_a_base_url_is_given` | 주소가 없거나 빈 문자열이면 OpenAI 주소 | 둘 다 (빈 문자열은 셸에서 `export OPENAI_BASE_URL=`로 생긴다) |
| `test_every_redirecting_variable_is_reported` | 주소를 바꾸는 변수 셋을 모두 보고한다 | 셋 다 설정. 이름은 모듈 상수가 아니라 테스트의 `REDIRECTING`에 직접 적었다(4절 3번) |
| `test_a_typed_key_is_trimmed_and_a_blank_one_is_refused` | 입력한 키의 공백을 자르고, 빈 입력은 거부한다 | 앞뒤 공백과 줄바꿈, 공백만 |

`test_sanitize_removes_whole_and_partly_masked_keys`, `test_authentication_errors_never_show_the_server_message`, `test_error_messages_are_kept_only_where_they_answer_the_question` 세 개는 `test_probe_llm_model.py`에서 옮겼다. 옮기면서 401 테스트를 조였다(4절).

## 3. 망가뜨려 본 결과 (2026-12-21)

모듈을 10군데 틀리게 고치고(마지막 줄은 뒤에 독립 검토가 더 찾은 11번째) 이 파일과 `test_probe_llm_model.py`를 돌렸다.

| 틀리게 고친 것 | 처음 | 테스트를 고친 뒤 |
|---|---|---|
| 주소를 바꾸는 변수를 무시 | 잡음 | |
| 기본 주소를 다른 곳으로 | 잡음 | |
| 추적을 끄지 않음 | 잡음(전체 실행) | |
| 더미 DB 주소를 넣지 않음 | 잡음(전체 실행) | |
| 일부 가린 키를 지우지 않음 | 잡음 | |
| 401에도 서버 문장 쪽 분기를 타지 않고 빈 문장 | **통과** | 잡음 |
| 모든 상태 코드에 서버 문장 | 잡음 | |
| 패키지 확인이 늘 빈 목록 | 잡음 | |
| 터미널이 없어도 키를 물음 | 잡음 | |
| 빈 입력도 키로 돌려줌 | **통과** | 잡음 |
| `sanitize`에서 `redact_secrets`를 뺌(모양 정규식만 남김) | **통과**(독립 검토) | 잡음 |

## 4. 배운 것

1. 옮겨 온 401 테스트는 "서버 문장이 없다"만 봤다. 그래서 401을 다른 분기로 보내 빈 문장을 돌려줘도 통과했다. "없다"만 단언하면 아무것도 하지 않는 코드도 통과한다. 고정 문장이 나온다고 단언하게 했다.
2. 빈 입력을 그대로 돌려주는 실수는 호환 확인의 `main`이 `if not api_key`로 한 번 더 막아 겉으로 드러나지 않았다. 공용 함수는 다른 스크립트가 같은 겹 방어 없이 부를 수 있다. 함수 자체의 약속을 따로 단언했다.

3. 처음에는 주소를 바꾸는 변수 목록을 모듈 상수(`REDIRECTING_ENV_NAMES`)에서 읽어 기대값을 만들었다. 독립 검토가 상수에서 `LANGSMITH_GATEWAY`를 지워 보니 모든 테스트가 통과했다. 기대값을 검사 대상에서 만들면 대상이 틀려도 기대값이 같이 틀린다. 세 이름을 테스트에 직접 적었다(`test_probe_llm_model.py`도 같다). 다시 지워 보니 이 파일의 `test_every_redirecting_variable_is_reported`와 `test_probe_llm_model.py`의 `test_nothing_is_sent_when_requests_would_go_somewhere_else[LANGSMITH_GATEWAY]`가 실패했다(2026-12-21).

4. 테스트의 키가 모두 `sk-`로 시작해서, `sanitize`의 두 겹(받은 키 그대로 지우기, `sk-` 모양 지우기) 가운데 하나를 빼도 다른 하나가 같은 일을 했다. 겹마다 그 겹만 막을 수 있는 입력이 있어야 한다. `sk-`로 시작하지 않는 키로 테스트를 더했고, `redact_secrets`를 빼면 실패하는 것을 확인했다(2026-12-21).

## 5. 빈틈

- `print_install_hint`, `print_redirect_refusal`의 문장은 단언하지 않는다. 사람이 읽는 안내다. 패키지 이름이 안내에 들어가는지는 `test_probe_llm_model.py`가 본다.
- `isolate_app_settings`를 직접 부르는 테스트는 없다. 이 함수는 `os.environ`을 덮어쓰므로, 공용 pytest 프로세스에서는 호출 전에 monkeypatch로 이름을 건드려 둬야 한다. 그 준비가 이미 된 `test_probe_llm_model.py`의 전체 실행이 결과를 단언한다.
