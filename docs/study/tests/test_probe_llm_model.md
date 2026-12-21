# `backend/tests/test_probe_llm_model.py`

- 작성일: 2026-12-21
- 대상 코드: [`../code/scripts-probe_llm_model.md`](../code/scripts-probe_llm_model.md)

## 1. 이 파일이 지키는 것

스크립트의 배선이다. 요청을 앱과 같은 모양으로 만들고, 사용량을 호출마다 모으고, 실패를 한 줄로 기록하고, 키를 어디에도 찍지 않고, 끝나면 바꾼 것을 되돌린다.

**실제 모델이 이 요청을 받아들이는지는 지키지 않는다.** 가짜 서버의 규칙은 내가 문서를 읽고 정한 것이다. 가짜 서버로 통과한 것을 "Luna와 호환된다"의 증거로 쓰면 안 된다.

## 2. 방법: OpenAI처럼 답하는 로컬 서버

테스트가 `127.0.0.1`의 빈 포트에 HTTP 서버(`tests/fake_openai_server.py`의 `FakeOpenAI`, M2b PR 1에서 이 파일에서 옮김)를 띄우고 `OPENAI_BASE_URL`을 그 주소로 바꾼 뒤 `main([...])`을 부른다. 스크립트, langchain, openai SDK가 모두 진짜로 돌고 마지막 HTTP만 가짜다.

- 함수를 바꿔 끼우는 방법(`ChatOpenAI.invoke`를 가짜로)을 쓰지 않은 이유: 이 스크립트가 확인하려는 것이 "밖으로 나가는 요청의 모양"이다. 요청을 만드는 층을 가짜로 바꾸면 볼 것이 없다.
- 이 방법은 독립 검토자가 먼저 시제품으로 돌려 보고(요청 15건, 종료 코드 0) 권했다.

가짜 서버의 규칙. 위 여섯 줄은 공용 서버(`fake_openai_server.py`)에, 아래 다섯 줄 가운데 `gpt-no-access`를 뺀 넷은 이 파일의 `_misbehaving_models`(서버의 `reply` 훅)에 있다:

| 규칙 | 흉내 내는 것 |
|---|---|
| 키가 다르면 401, 메시지에 키의 앞뒤 일부 | 실제 401 메시지 모양 |
| `gpt-6-luna` + 도구 + 추론 강도가 `none`이 아니면 400 | 문서의 제약 |
| 강제 `tool_choice`면 그 스키마에 맞는 인자를 만들어 답함 | 구조화 출력 |
| 도구가 있고 아직 안 불렀으면 `calculator_tool` 호출 | 에이전트 왕복 |
| 입력이 길면 처음엔 캐시 쓰기, 같은 입력이 또 오면 캐시 읽기 | 프롬프트 캐시 |
| `gpt-4o-mini`에는 날짜 붙은 이름으로 답함 | 응답의 모델 이름 |
| `gpt-ignores-tools`는 늘 평문으로 답함 | 도구와 스키마를 무시하는 모델 |
| `gpt-searches`는 검색 도구를 부름 | 검색 도구 차단 확인 |
| `gpt-no-access`는 404 | 계정에 없는 모델 |
| `gpt-calls-a-missing-tool`은 없는 도구를 부름 | 오류로 끝나는 도구 호출 |
| `gpt-empty-final-answer`는 도구 결과를 받고 빈 답 | 최종 답이 없는 왕복 |

스크립트가 환경변수와 `settings`를 바꾸므로, fixture가 그 이름들을 먼저 `monkeypatch`로 건드려 둔다. 그러면 테스트가 끝날 때 원래 값으로 돌아온다. 개발자 셸에 있을 수 있는 게이트웨이, 추적, 프록시 변수도 지운다. 남아 있으면 테스트 요청이 실제 주소로 간다(diff 검토가 찾았다).

## 3. 테스트마다

| 테스트 | 왜 있나 |
|---|---|
| `test_cases_for_a_non_reasoning_model` | 비추론 모델에는 추론 강도를 보내지 않고 조합이 둘뿐이다 |
| `test_cases_for_reasoning_models_expect_failure_only_where_the_docs_say_so` | 독립 검토가 고친 것. 실패 예상은 Luna 하나 |
| `test_app_cases_cover_every_call_the_app_makes` | 앱의 호출 다섯 가지가 목록에서 빠지지 않는다 |
| `test_models_built_outside_the_factory_stay_on_chat_completions` | 직접 만든 모델도 호출 경로를 고정한다 |
| `test_exit_code_follows_only_the_calls_that_must_succeed` | 관찰 조합은 종료 코드를 바꾸지 않는다. 아무것도 못 돌리면 실패 |
| `test_full_run_against_a_local_server` | 전체 한 바퀴. 줄 수, 사용량, 도구 왕복, 캐시, 응답 모델 이름, 격리된 환경, 키가 출력에 없음 |
| `test_requests_have_the_shapes_the_plan_needs_checked` | 문서가 답하지 않는 세 가지(강제 `tool_choice`, `parallel_tool_calls:false`, `strict`)가 실제로 요청에 실려 나간다 |
| `test_a_model_that_ignores_tools_and_schemas_counts_as_failed` | 예외가 없어도 실패로 친다 |
| `test_the_search_tool_never_reaches_the_real_search` | 외부 검색이 나가지 않는다 |
| `test_an_expected_failure_counts_only_when_the_request_was_rejected` | 예상한 실패는 400만 |
| `test_a_tool_call_that_ends_in_an_error_is_not_a_round_trip` | 오류 `ToolMessage`는 성공이 아니다 |
| `test_a_tool_round_trip_without_a_final_answer_is_not_a_success` | 최종 답이 있어야 한다 |
| `test_nothing_is_sent_when_requests_would_go_somewhere_else` | 주소를 바꾸는 변수 셋 각각에 대해 아무것도 보내지 않는다. 이름은 모듈 상수가 아니라 파일 위의 `REDIRECTING`에 직접 적었다. 상수에서 하나가 빠지면 그 이름의 경우가 실패한다 |
| `test_a_requested_model_that_was_skipped_fails_the_run` | 한 모델이 통과해도 다른 모델을 건너뛰면 실패 |
| `test_model_without_access_is_skipped_and_the_run_fails` | 접근 못 하는 모델에는 호출을 보내지 않는다 |
| `test_wrong_key_stops_the_run_without_printing_any_part_of_the_key` | 틀린 키. 출력 어디에도 키의 조각이 없다 |
| `test_without_a_key_and_without_a_terminal_nothing_is_sent` | 키가 없으면 아무것도 보내지 않는다 |
| `test_a_python_without_the_packages_is_reported_before_the_key_is_asked_for` | 첫 실제 실행에서 난 문제의 재현. 수정을 빼면 실패한다 |
| `test_settings_and_search_tool_are_put_back_after_a_run` | 바꾼 것을 되돌린다 |

## 4. 망가뜨려 본 결과 (2026-12-21)

스크립트를 20군데(비용 계산 11군데는 `test_llm_usage.md`) 틀리게 고쳤다. 처음에 5군데가 모든 테스트를 통과했다.

| 틀리게 고친 것 | 처음 | 테스트를 고친 뒤 |
|---|---|---|
| 추론 모델 앱 조합에서 추론 강도 생략 | 잡음 | |
| 모든 추론 모델에 실패를 예상 | 잡음 | |
| 401에 서버 문장을 그대로 씀 | (전체 실행으로는 도달 못 함) | 잡음 |
| 일부 가려진 키를 지우지 않음 | 잡음 | |
| 키를 전혀 지우지 않음 | 잡음 | |
| 관찰 조합의 실패도 종료 코드에 반영 | 잡음 | |
| 아무것도 못 돌렸는데 종료 코드 0 | 잡음 | |
| 도구를 부르지 않아도 성공 | **통과** | 잡음 |
| 스키마 객체가 아니어도 성공 | **통과** | 잡음 |
| 키가 없어도 계속 진행 | 잡음 | |
| 설정의 키를 되돌리지 않음 | 잡음 | |
| 검색 도구를 되돌리지 않음 | 잡음 | |
| 접근 못 하는 모델에도 호출 | 잡음 | |
| 캐시용 입력을 짧게 | 잡음 | |
| "medium + 도구"에 temperature를 보냄 | 잡음 | |
| 실제 검색 도구를 그대로 둠 | **통과** | 잡음 |
| 더미 설정을 넣지 않음 | **통과** | 잡음 |
| 응답 지문을 모으지 않음 | 잡음 | |
| 챗봇에 `function_calling` 사용 | 잡음 | |
| 직접 만든 모델에서 `use_responses_api=False` 삭제 | **통과** | 잡음 |

처음에 통과한 다섯 가지와 고친 방법:

1. **도구를 안 불러도 성공, 2. 스키마 객체가 아니어도 성공.** 가짜 서버가 늘 올바르게 답했다. 판정 코드의 "실패" 쪽이 한 번도 돌지 않았다. 도구와 스키마를 무시하는 가짜 모델(`gpt-ignores-tools`)을 더했다.
3. **실제 검색 도구를 그대로 둠.** 가짜 서버가 검색 도구를 부른 적이 없었다. 검색을 부르는 가짜 모델(`gpt-searches`)을 더하고, 서버에 돌아온 도구 결과가 스크립트의 고정 문장인지 본다.
4. **더미 설정을 넣지 않음.** 테스트 환경(`conftest.py`)에 이미 더미 설정이 있어서 스크립트가 넣지 않아도 돌았다. 실행 뒤의 환경변수 값을 단언하게 했다.
5. **`use_responses_api=False` 삭제.** M1에서 본 것과 같은 종류다. 설치된 버전에서는 이 줄이 없어도 결과가 같다. 모델을 만드는 부분을 함수로 꺼내 값을 직접 단언했다.

### diff 검토를 반영한 뒤 (같은 날)

검토가 고치게 한 9군데를 다시 틀리게 고쳤다. 8개를 잡았고 1개가 통과했다.

| 틀리게 고친 것 | 처음 | 테스트를 고친 뒤 |
|---|---|---|
| 주소를 바꾸는 환경변수를 무시 | 잡음 | |
| 추적을 끄지 않음 | 잡음 | |
| 오류로 끝난 도구 호출도 성공 | 잡음 | |
| 건너뛴 모델이 있어도 종료 코드 0 | 잡음 | |
| 400이 아닌 실패도 예상한 실패로 침 | 잡음 | |
| 모든 상태 코드에 서버 문장 | 잡음 | |
| 음수 일반 입력을 그대로 계산(`llm_usage`) | 잡음 | |
| 최종 답이 없어도 성공 | **통과** | 잡음 |
| 건너뛴 모델을 기록하지 않음 | 잡음 | |

통과한 하나: 가짜 서버가 도구 결과 뒤에 늘 본문 있는 답을 줬다. 빈 답을 주는 가짜 모델을 더했다. 4절의 1, 2번과 같은 종류다.

### 공용 모듈로 옮긴 뒤 (M2b PR 1, 2026-12-21)

- `sanitize`, `describe_error`를 직접 부르던 세 테스트(`test_sanitize_removes_whole_and_partly_masked_keys`, `test_authentication_errors_never_show_the_server_message`, `test_error_messages_are_kept_only_where_they_answer_the_question`)는 [`test_llm_script_support.md`](test_llm_script_support.md)로 옮겼다. 두 개는 그대로이고, 401 테스트는 옮기면서 "서버 문장이 없다" 대신 "고정 문장이 나온다"를 단언하게 조였다(그 문서 4절 1번). 그 뒤 `sk-`가 아닌 키를 지우는 테스트와, 주소를 바꾸는 변수 이름을 직접 적는 변경이 더해졌다(그 문서 4절 3·4번).
- 나머지 테스트는 뜻이 같다. 바뀐 것은 서버를 띄우는 fixture와, 받은 요청을 읽는 이름(`requests`, `paths` → `chat_requests`의 `body`, `path`)이다.
- 가짜 서버의 ID가 요청마다 달라지면서, 도구 왕복 호출의 입력 토큰이 4~5 늘었다(가짜 서버가 길어진 도구 호출 ID까지 센다). 결과와 종료 코드는 같다.

## 5. 배운 것

1. 가짜가 늘 성공만 하면 실패를 다루는 코드는 테스트되지 않는다. 가짜 서버에 "잘못 답하는 모델"을 넣는 것이 테스트 세 개의 값을 했다.
2. 테스트 환경이 이미 안전하면 "안전하게 만드는 코드"는 테스트되지 않는다. 결과가 아니라 그 코드가 남긴 상태를 봐야 한다.
3. 같은 구멍(`use_responses_api`)이 두 PR에서 연달아 나왔다. "지금 버전에서는 효과가 없는 방어 코드"는 값을 직접 단언해야 한다는 것을 M1에서 적어 두고도 다시 빠뜨렸다. 망가뜨려 보기가 잡았다.
4. 망가뜨려 보기는 내가 떠올린 실수만 잡는다. 독립 검토가 찾은 것 가운데 "게이트웨이 환경변수로 키가 다른 곳에 간다"는 내 목록에 넣을 수 없었다. 라이브러리가 그 변수를 읽는다는 것을 몰랐기 때문이다. 두 방법은 서로를 대신하지 않는다.
5. 전체 실행으로 도달하지 못하는 가지(채팅 호출 도중의 401)는 작은 단위 테스트로 따로 잡는다.

## 6. 빈틈

- 실제 API의 응답 모양(401 문장, 캐시 토큰 항목 이름, `shutdown_date`)은 가짜 서버가 흉내 낸 것이다. 설계 8.3절의 첫 실행 점검표로 확인한다.
- 가짜 서버 테스트 40군데와 독립 검토 두 번을 거치고도, 첫 실제 실행은 패키지가 없는 Python에서 넘어졌다. 테스트는 테스트가 도는 환경을 벗어난 문제를 찾지 못한다.
- 터미널에서 키를 묻는 경로(`getpass`)는 테스트하지 않는다. 터미널이 있어야 한다.
- 출력 줄의 모양(열 순서, 정렬)은 단언하지 않는다. 사람이 읽는 것이고 JSONL이 기계용이다.
