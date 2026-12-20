# P0 보안 수정 계획 (2026-12-18)

근거: [FUNCTION_LEVEL_ANALYSIS.md](../../../architecture/FUNCTION_LEVEL_ANALYSIS.md) 1부 2.1절 P0.

## 목표

지금 구조(FastAPI 단일 프로세스)를 유지한 채, 작은 변경으로 막을 수 있는 보안 문제 8건을 고친다. 구조 전환은 이 작업 범위가 아니다.

## 항목별 변경

| ID | 변경 | 파일 |
|---|---|---|
| M-01 | 외부 공급자 실패 사유를 예외 원문 대신 안전한 분류값(`HTTP 402`, `timeout`, 예외 클래스명)으로 남긴다. FMP/Finnhub/CoinGecko 키는 URL 문자열 대신 `params`로 보낸다 | `core/log_sanitizer.py`, `services/external_api_service.py` |
| M-10, C-07, F-05 | latest-context의 `source_status`를 `failed: {exc}` 대신 `failed:<분류값>`으로 바꾼다 | `services/market_service.py` |
| M-03 | 비-live 티커의 mock latest-context는 캐시하지 않는다(결정적이라 매번 만들어도 같다). 라우트에서 티커 형식을 제한한다 | `services/market_service.py`, `main.py` |
| B-01 | `PAYMENT_PROVIDER`가 `toss`도 `mock`도 아니면(미설정·오타) 결제를 비활성으로 보고 checkout이 503을 돌려준다. mock은 명시적으로 `PAYMENT_PROVIDER=mock`일 때만 쓴다 | `services/payment_service.py` |
| N-01 | 이메일 확인은 코드를 보낸 주소(요청 시 저장한 destination)만 인증한다. 확인 요청의 주소가 다르면 400 | `services/notification_service.py`, `api/notifications.py` |
| N-02 | Telegram 연결은 사용자가 chat_id를 먼저 내고, 서버가 그 chat으로 봇을 통해 코드를 보낸다. 응답에 코드를 싣지 않는다. 확인은 코드만으로 하고 저장된 chat_id를 인증한다 | 같은 파일, `schemas.py`, `frontend/src/pages/MyPage.jsx` |
| N-06 | 인증 코드 재요청에 채널별 60초 쿨다운을 둔다(429) | `services/notification_service.py`, `api/notifications.py` |
| C-01, C-16 | `ENVIRONMENT` 기본값을 `production`으로 바꾼다. 개발 모드는 명시적으로 `ENVIRONMENT=development`일 때만이다. `LOCAL_CORS_ORIGINS`는 개발 모드에서만 CORS에 합친다 | `core/config.py`, `.github/workflows/backend-tests.yml` |
| R-04 | `calculator_tool`의 `eval`을 AST 기반 사칙연산 평가기로 바꾼다. 거듭제곱은 허용하지 않고 식 길이를 제한한다 | `services/graph/tools.py` |
| C-06 | `/db-check` 응답에서 DB 접속 정보(host/port 등)를 뺀다. 로그에는 남긴다 | `main.py` |

## 동작 변화와 배포 영향

- **배포 설정 확인 필요**:
  - 운영에서 데모 결제를 쓰고 있었다면 `PAYMENT_PROVIDER=mock`을 명시해야 한다. 그렇지 않으면 checkout이 503을 돌려준다.
  - 로컬 개발 환경은 `ENVIRONMENT=development`를 설정해야 임시 `SECRET_KEY`와 localhost CORS가 동작한다.
- **Telegram 연결 순서가 바뀐다**: chat_id 입력 → 봇이 보낸 코드 입력. 사용자가 봇과 먼저 대화를 시작하지 않았으면 Telegram이 발송을 거부하고 503이 반환된다.
- **AI 리포트**: 사용자 요청이 리포트 생성을 일으키는지 여부는 바뀌지 않는다(생성하지 않음). 프롬프트에 들어가는 공급자 실패 문구만 바뀐다.

## 검증 계획

- `cd backend; pytest -q`: 기존 228개 통과 유지. 항목별 회귀 테스트를 추가한다.
  - M-01: 공급자 실패 시 `limitations`에 키 문자열이 없다.
  - M-03: mock latest-context 호출 후 캐시 크기가 늘지 않는다.
  - B-01: 미설정이면 503, `mock`이면 즉시 활성화.
  - N-01: 다른 주소로 확인하면 400.
  - N-02: connect 응답에 코드가 없고, 코드만으로 확인된다.
  - N-06: 60초 안에 재요청하면 429.
  - C-01: 기본값이 production이고, `SECRET_KEY`가 없으면 기동이 실패한다.
  - R-04: `9**9**9`를 거부한다.
- 프론트엔드: `frontend/node_modules`가 없으면 lint/build를 실행하지 못한다. 실행하지 못하면 그 사실을 기록한다.
