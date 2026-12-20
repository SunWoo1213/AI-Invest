# P0 보안 수정 구현 기록 (2026-12-18)

- 계획: [p0-security-hotfix-plan-2026-12-18.md](p0-security-hotfix-plan-2026-12-18.md)
- 근거 분석: [FUNCTION_LEVEL_ANALYSIS.md](../../../architecture/FUNCTION_LEVEL_ANALYSIS.md)의 P0 항목
- 사용자 요청이 AI 리포트를 생성하는 경로: **이번 변경으로 생기지 않았다.** 스케줄러 주기·대상·쿨다운도 바뀌지 않았다.

## 목적

함수 단위 분석에서 나온 높음 등급 중, 외부에서 바로 악용되거나 비밀값이 새는 항목을 먼저 막는다.

## 항목별 변경

| ID | 문제 | 변경 | 파일 |
|---|---|---|---|
| M-01 | httpx 예외 문자열에 요청 URL(쿼리의 `apikey`·`token`)이 들어가고, 그 문자열이 `limitations`를 거쳐 LLM 프롬프트에 실렸다 | `error_label(exc)` 추가: `HTTP 402`·`timeout`·예외 타입명만 돌려준다. 실패 사유 3곳을 이것으로 교체. FMP·Finnhub 키는 URL 문자열이 아니라 `params`로 전달 | `core/log_sanitizer.py`, `services/external_api_service.py` |
| M-10 / C-07 / F-05 | latest-context `source_status`가 예외 원문을 그대로 응답에 노출 | `failed: {error_label(exc)}` | `services/market_service.py` |
| M-03 | `MARKET_LIVE_TICKERS` 밖의 임의 ticker마다 mock 결과를 캐시에 넣어, 공개 라우트로 메모리를 키울 수 있었다 | mock 결과는 캐시하지 않는다. 라우트 `ticker`에 `max_length=20`, 형식 `^[A-Za-z0-9.^=\-]+$` (위반 시 422) | `services/market_service.py`, `main.py` |
| C-06 | 공개 `/db-check`가 DB source·scheme·host·port를 응답 | 응답은 `{"status": "db_connected"}` 또는 메시지만 담은 503. 진단값은 서버 로그에만 | `main.py` |
| B-01 | `PAYMENT_PROVIDER`가 비면 mock으로 떨어져 결제 없이 PRO가 활성화됐다 | 비었거나 `toss`·`mock`이 아니면 `disabled` → `PaymentProviderUnavailable` → 503 | `services/payment_service.py` |
| N-01 | 이메일 확인 단계가 요청 본문의 주소를 저장했다. A 주소로 코드를 받고 B 주소로 확인하면 B가 인증됐다 | `verify_channel`은 코드를 보낸 저장 주소만 인증. 다른 주소가 오면 400 | `services/notification_service.py`, `api/notifications.py` |
| N-02 | Telegram 연결 응답에 인증 코드가 실려, 남의 `chat_id`를 넣어도 인증할 수 있었다 | `connect {chat_id}` → 봇이 그 chat으로 코드 발송(실패 시 503, 상태 `delivery_failed`) → `verify {code}`. 응답의 `verification_code`는 항상 `null` | `schemas.py`(`TelegramConnectRequest` 추가, `TelegramVerifyRequest.chat_id` 제거), `api/notifications.py`, `services/notification_service.py`(`send_telegram_verification_code`, `_send_telegram_text`), `frontend/src/pages/MyPage.jsx` |
| N-06 | 인증 코드 재요청 제한이 없어 메일·봇 발송을 무한히 부를 수 있었다 | 채널별 60초 쿨다운(429). 발송 실패 코드는 쿨다운 대상에서 제외 | `services/notification_service.py`, `api/notifications.py` |
| R-04 | `calculator_tool`이 `eval`을 썼다(`9**9**9` 같은 입력으로 CPU 고정, builtins 차단만으로는 탈출 가능) | AST 평가기: 숫자·`+ - * /`·단항 부호만 허용, 200자 제한. 거듭제곱·이름·호출은 `Error ...` | `services/graph/tools.py` |
| C-01 / C-16 | `ENVIRONMENT` 기본값이 `development`라, 운영에서 값을 빠뜨리면 임시 `SECRET_KEY`와 localhost CORS가 켜졌다 | 기본값 `production`. `LOCAL_CORS_ORIGINS`는 `development`일 때만 허용 목록에 넣는다 | `core/config.py` |

## 동작 변화 (배포 영향)

1. **데모가 mock 결제를 쓴다면 `PAYMENT_PROVIDER=mock`을 명시해야 한다.** 비워 두면 checkout이 503이다.
2. **로컬 개발은 `ENVIRONMENT=development`를 명시해야 한다.** 생략하면 `SECRET_KEY`가 필수이고 `http://localhost:5173`이 CORS에서 빠진다.
3. Telegram 연결 순서가 바뀌었다. 사용자는 봇과 먼저 대화를 시작해야 한다(봇은 대화를 먼저 시작할 수 없어 발송이 실패하고 503이 된다).
4. `/db-check` 응답에서 `database` 필드가 사라졌다. 이 필드를 보던 모니터링이 있다면 서버 로그를 본다.
5. API 계약 변화: `POST /api/notifications/channels/telegram/connect`는 본문 `{chat_id}`가 필수, `/verify`는 `{code}`만 받는다. 프론트는 같은 커밋에서 맞췄다.

DB 스키마 변경 없음. 인증(JWT·로그인) 방식 변경 없음.

## 검증

백엔드 (`backend/`에서, CI와 같은 환경변수, `ENVIRONMENT` 미지정 = production 기본값):

```
DATABASE_URL=sqlite+aiosqlite:///./ci.db PROJECT_NAME=ci API_V1_STR=/api/v1 SECRET_KEY=<ci용 더미> python -m pytest -q -p no:cacheprovider
→ 252 passed (수정 전 228 passed)
```

- 수정 전 동작을 고정하던 테스트 5개를 새 동작으로 바꿨다: Telegram 계약 2개, 결제 미설정→mock 1개, checkout `provider=None` 파라미터 2개.
- 새 테스트 `tests/test_p0_security_hotfix.py`: `error_label`, FMP 실패 사유에 키 없음, mock 비캐시, `source_status` 분류값, ticker 422, 계산기 정상/거부, `ENVIRONMENT` 기본값과 CORS, `/db-check` 응답.
- `tests/test_notifications_api.py`: 코드가 chat으로만 가고 응답에 없음, 봇 발송 실패 503, 숫자 아닌 `chat_id` 422, 다른 이메일로 확인 시 400(연결은 미인증 유지), 재요청 429.
- `tests/test_subscription_api.py`·`test_payment_service.py`: 미설정·빈 문자열·오타(`tosss`)는 503/예외이고 사용자 등급이 FREE로 남음, `mock` 명시 시 기존대로 활성화.

프론트엔드 (`frontend/`에서):

- `npm ci` (lockfile 그대로 설치, lockfile 변경 없음)
- `npx eslint src/pages/MyPage.jsx` → 오류 없음
- `npm run build` → 성공. 500 kB 초과 청크 경고는 이번 변경 전부터 있던 것

## 실행하지 않은 것

- 실제 Telegram 봇·Gmail로 코드를 보내는 수동 확인(봇 토큰과 실제 계정이 필요).
- 전체 `npm run lint`(변경 파일만 검사).
- 실제 Postgres에서의 실행(테스트는 SQLite).

## 남은 위험·후속

- 이미 로그나 리포트 프롬프트에 남았을 수 있는 FMP·Finnhub 키는 코드 수정으로 회수되지 않는다. 발급처에서 교체를 권한다.
- 쿨다운은 DB의 `verification_expires_at - 30분`으로 계산한다. 여러 요청이 동시에 들어오면 둘 다 통과할 수 있다(행 잠금 없음). 남용 방지 목적이라 지금은 허용한다.
- 레거시 `frontend/src/pages/NotificationsSettings.jsx`(라우팅되지 않음)는 옛 Telegram 계약을 쓴다. 삭제는 별도 승인 대상이라 그대로 뒀다.
- 분석 문서의 P1 이하(커뮤니티 권한 H-01/H-02, 리포트 R-01/R-05 등)는 이번 범위가 아니다.
