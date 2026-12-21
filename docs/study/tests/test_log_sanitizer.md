# `backend/tests/test_log_sanitizer.py` (+ `test_p0_security_hotfix.py`의 `error_label` 테스트)

- 작성일: 2026-12-21 (기준 커밋 `bca9c7e`)
- 대상 코드: [`../code/core-log_sanitizer.md`](../code/core-log_sanitizer.md)

## 1. 이 파일이 지키는 것

외부 API 키가 로그와 응답에 평문으로 나가지 않는다. 2026-06-03에 실제로 나간 적이 있다(오류 사례집 사례 13).

## 2. 테스트마다

| 테스트 | 왜 있나 | 무엇을 확인하나 | 입력을 이렇게 고른 이유 |
|---|---|---|---|
| `test_redacts_data_go_kr_service_key_query_param` | 실제 사고의 재현이다. 로그에 찍힌 것이 이 모양이었다 | 키가 사라지고 `serviceKey=***`가 남는다. `resultType=json`은 그대로다 | `httpx` 예외 문장의 모양(`for url '...'`)을 그대로 썼다. 마지막 확인은 "지나치게 가리지 않는다"는 반대쪽 조건이다 |
| `test_redacts_finnhub_token_and_fred_api_key_query_params` | 파라미터 이름이 API마다 다르다 | `token=`과 `api_key=`가 가려진다 | 키가 **중간**(`&api_key=...&file_type=json`)에 있는 경우를 넣어, 값의 끝을 `&`에서 끊는지 본다 |
| `test_redacts_extra_literal_secret_in_url_path` | ECOS는 키가 경로에 있어 정규식이 못 잡는다 | `extra_secrets`로 넘긴 값이 사라진다 | 경로에 키가 낀 실제 URL 모양 |
| `test_ignores_empty_and_short_extra_secrets` | 설정이 빈 채로 넘어와도 로그가 망가지지 않아야 한다 | `""`와 `"ab"`를 넘겨도 문장이 그대로다 | 3절 참고. 이 입력은 약하다 |
| `test_error_label_never_contains_request_url` (`test_p0_security_hotfix.py`) | 응답과 프롬프트에 가는 실패 이유에 URL이 섞이면 안 된다 | 402 → `"HTTP 402"`, `ReadTimeout` → `"timeout"`, 결과에 키가 없다 | URL에 가짜 키를 넣은 `HTTPStatusError`를 만든다 |

`error_label`은 같은 파일의 두 테스트(`test_provider_failure_reason_does_not_carry_api_key`, `test_latest_context_failure_status_hides_exception_text`)가 실제 호출 경로에서도 확인한다.

## 3. 망가뜨려 본 결과 (2026-12-21)

커밋된 코드의 사본에서 `log_sanitizer.py`를 한 군데씩 틀리게 고치고 두 테스트 파일(21개)을 돌렸다. 고치기 전에는 21개가 통과했다.

| 틀리게 고친 것 | 결과 | 뜻 |
|---|---|---|
| 정규식에서 `serviceKey`를 뺐다 | 1개 실패 (`...service_key_query_param`) | 잡는다 |
| `extra_secrets` 치환을 없앴다 | 1개 실패 (`...literal_secret_in_url_path`) | 잡는다 |
| 빈 값 조건까지 없앴다 (`if True:`) | 1개 실패 (`...empty_and_short...`) | 잡는다 |
| `error_label`이 예외 원문을 돌려주게 했다 | 3개 실패 | 잡는다. 단위 테스트 하나와 호출 경로 테스트 둘 |
| **길이 4 미만 조건만 없앴다** | **모두 통과** | **빈틈 1** |
| **`(?i)`를 뺐다** | **모두 통과** | **빈틈 2** |

- 빈틈 1: 테스트 문장 `"no secrets here"`에 `"ab"`가 없다. 조건이 있든 없든 바뀔 것이 없어서 테스트가 통과한다. 짧은 값이 **본문에 들어 있는** 문장으로 바꿔야 조건을 지킨다.
- 빈틈 2: 모든 테스트가 정규식에 적힌 것과 같은 대소문자를 쓴다. `?APIKEY=...`나 `?Token=...` 같은 입력이 없다.

## 4. 배운 것

1. 테스트가 통과한다는 것과 테스트가 코드를 지킨다는 것은 다르다. 4개가 모두 초록인데 조건 두 개는 지워도 아무도 몰랐다. 코드를 일부러 틀리게 고쳐 보는 것이 이 차이를 찾는 가장 싼 방법이었다.
2. "아무 일도 일어나지 않는다"를 확인하는 테스트는 입력을 잘못 고르기 쉽다. 일이 일어날 수 있는 입력이어야 뜻이 있다.
3. 보안 테스트는 양쪽을 본다. 가려야 할 것이 가려졌는지와, 가리지 말아야 할 것(`resultType=json`)이 남았는지.
4. 사고를 재현하는 테스트에는 사고 때의 입력 모양을 그대로 쓴다. 다만 진짜 키를 테스트에 넣으면 안 된다. 실제로 2026-09-19(`2459583`)에 테스트의 키 문자열을 가짜 값으로 바꾼 일이 있었다.

## 5. 빈틈과 다음에 할 일

- 빈틈 1, 2를 메우는 테스트 두 개를 더한다. 더할 때는 먼저 조건을 지운 코드에서 실패하는 것을 확인한다. 이 문서를 만든 PR에서는 코드를 바꾸지 않았다.
