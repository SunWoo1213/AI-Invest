# API 레퍼런스

이 문서는 백엔드 HTTP API 41개를 한 개씩 설명한다. 각 엔드포인트가 무엇을 받고, 무엇을 돌려주고, 어느 함수와 테이블을 거치고, 어디까지 구현됐는지 적는다. 기능을 추가하거나 바꿀 때 이 문서에서 시작한다.

- 기준: 2026-12-19 작업 트리(커밋되지 않은 변경 포함). 코드와 이 문서가 다르면 코드가 맞다.
- 대상 파일: [main.py](../../backend/app/main.py), [api/](../../backend/app/api/), [schemas.py](../../backend/app/schemas.py), [models.py](../../backend/app/models.py), [services/](../../backend/app/services/).
- 문제 분석은 [FUNCTION_LEVEL_ANALYSIS.md](FUNCTION_LEVEL_ANALYSIS.md)에 있다. 이 문서는 그 ID만 연결하고 분석을 반복하지 않는다. 분석 이후 코드가 바뀐 항목은 "(분석 이후 수정됨)"으로 표시한다.
- 라우트 목록 재생성 명령: `grep -n "@router\.\|@app\.\(get\|post\|put\|patch\|delete\)" backend/app/main.py backend/app/api/*.py`

## 표기 규칙

| 표기 | 뜻 |
|---|---|
| `main:384` | `backend/app/main.py` 384줄 |
| `api/billing:62` | `backend/app/api/billing.py` 62줄 |
| `svc/notification:425` | `backend/app/services/notification_service.py` 425줄 |
| `svc/payment`, `svc/subscription`, `svc/favorite`, `svc/profile`, `svc/chat`, `svc/market`, `svc/pp`, `svc/demo` | 각각 `payment_service.py`, `subscription_service.py`, `favorite_service.py`, `profile_service.py`, `chat_service.py`, `market_service.py`, `price_providers.py`, `demo_market_data.py` |
| `FE:MyPage:217` | `frontend/src/pages/MyPage.jsx` 217줄 |

구현 상태는 다섯 값 중 하나다.

| 상태 | 뜻 |
|---|---|
| 완성 | 설계한 동작을 끝까지 수행한다. |
| 부분 구현 | 동작하지만 일부 입력이나 설정에서 설계한 결과를 내지 않는다. |
| mock·데모 전용 | 실제 결과는 `PAYMENT_PROVIDER=mock` 같은 데모 설정에서만 나온다. |
| 스텁(항상 실패) | 인증 등 앞단 검사 뒤 항상 오류를 돌려준다. |
| 죽은 경로 | 백엔드는 동작하지만 라우팅된 화면 어디에서도 부르지 않는다. |

## 한눈에 보기

| # | Method | Path | 인증·권한 | 상태 | 프론트 호출 위치 |
|---|---|---|---|---|---|
| 1 | GET | `/health` | 없음 | 완성 | 프론트 미사용(외부 헬스체크용) |
| 2 | GET | `/db-check` | 없음 | 완성 | 프론트 미사용(외부 헬스체크용) |
| 3 | POST | `/api/auth/google` | 없음 | 완성 | `FE:Login:84` |
| 4 | GET | `/api/profile/me` | `get_current_user` | 완성 | `FE:App:49`, `FE:MyPage:95` |
| 5 | GET | `/api/profile/nickname-availability` | `get_current_user` | 완성 | `FE:MyPage:160` |
| 6 | PATCH | `/api/profile/nickname` | `get_current_user` | 완성 | `FE:MyPage:176` |
| 7 | GET | `/api/favorites` | `get_current_user` | 완성 | `store/favoriteStore.js:68` |
| 8 | POST | `/api/favorites` | `get_current_user` | 완성 | `store/favoriteStore.js:102,130` |
| 9 | DELETE | `/api/favorites/{ticker}` | `get_current_user` | 완성 | `store/favoriteStore.js:98,155` |
| 10 | POST | `/api/favorites/import-local` | `get_current_user` | 완성 | `store/favoriteStore.js:67` |
| 11 | GET | `/api/market/prices` | 없음 | 부분 구현 | `FE:Home:17`, `FE:CategoryView:22`, `FE:MarketSnapshot:61`, `FE:AssetDetail:95`, `FE:MyPage:96` |
| 12 | GET | `/api/market/news` | 없음 | 부분 구현 | `FE:Home:18` |
| 13 | GET | `/api/market/latest-context/{ticker}` | 없음 | 부분 구현 | `FE:AssetDetail:72` |
| 14 | GET | `/api/market/history/{ticker}` | 없음 | 죽은 경로 | 프론트 미사용 |
| 15 | GET | `/api/reports/{ticker}` | `require_report_access` | 완성 | `FE:AssetDetail:117` |
| 16 | POST | `/api/ai/generate/{ticker}` | `get_current_user` | 스텁(항상 실패) | 프론트 미사용 |
| 17 | POST | `/api/community/{asset_id}/comments` | `get_current_user` + 닉네임 확정 | 완성 | `FE:AssetDetail:189` |
| 18 | GET | `/api/community/{asset_id}/comments` | 없음 | 완성 | `FE:AssetDetail:59` |
| 19 | PUT | `/api/community/{asset_id}/comments/{comment_id}` | `get_current_user` + 작성자 | 완성 | `FE:AssetDetail:220` |
| 20 | DELETE | `/api/community/{asset_id}/comments/{comment_id}` | `get_current_user` + 작성자 | 완성 | `FE:AssetDetail:239` |
| 21 | POST | `/api/community/comments/{comment_id}/report` | `get_current_user` | 부분 구현 | `FE:AssetDetail:262` |
| 22 | POST | `/api/community/comments/{comment_id}/like` | `get_current_user` | 완성 | `FE:AssetDetail:173` |
| 23 | POST | `/api/chat/message` | `require_chatbot_access` | 완성 | `store/chatStore.js:64` |
| 24 | GET | `/api/billing/plans` | 없음 | 완성 | `FE:Pricing:52` |
| 25 | GET | `/api/billing/me` | `get_current_user` | 완성 | `store/subscriptionStore.js:33` |
| 26 | POST | `/api/billing/checkout` | `get_current_user` | mock·데모 전용 | `FE:Pricing:74` |
| 27 | GET | `/api/billing/checkout/{intent_id}` | `get_current_user` | 부분 구현 | `FE:TossBillingAuth:31` |
| 28 | POST | `/api/billing/toss/billing-key` | `get_current_user` | 스텁(항상 실패) | `FE:BillingSuccess:38` |
| 29 | POST | `/api/billing/cancel` | `get_current_user` | 부분 구현 | 프론트 미사용 |
| 30 | POST | `/api/billing/webhook` | 없음(mock만 HMAC 검증) | 부분 구현 | 프론트 미사용(결제사 호출용) |
| 31 | GET | `/api/notifications/preferences` | `get_current_user` | 완성 | `FE:NotificationsSettings:40`(라우트 없음) |
| 32 | PUT | `/api/notifications/preferences` | `get_current_user` + 외부 채널 켤 때 권한 | 부분 구현 | `FE:MyPage:196` |
| 33 | GET | `/api/notifications/channels` | `get_current_user` | 완성 | `FE:MyPage:98,206` |
| 34 | POST | `/api/notifications/channels/telegram/connect` | `require_notification_access` | 완성 | `FE:MyPage:217` |
| 35 | POST | `/api/notifications/channels/telegram/verify` | `require_notification_access` | 완성 | `FE:MyPage:231` |
| 36 | DELETE | `/api/notifications/channels/telegram` | `get_current_user` | 완성 | `FE:MyPage:243` |
| 37 | POST | `/api/notifications/channels/email/verify` | `require_notification_access` | 완성 | `FE:MyPage:253` |
| 38 | POST | `/api/notifications/channels/email/confirm` | `require_notification_access` | 완성 | `FE:MyPage:268` |
| 39 | DELETE | `/api/notifications/channels/email` | `get_current_user` | 완성 | `FE:MyPage:283` |
| 40 | GET | `/api/notifications/history` | `get_current_user` | 죽은 경로 | `FE:NotificationsSettings:42`(라우트 없음) |
| 41 | POST | `/api/notifications/test` | `require_notification_access` | 죽은 경로 | `FE:NotificationsSettings:132`(라우트 없음) |

상태별 개수: 완성 27, 부분 구현 8, 죽은 경로 3, 스텁(항상 실패) 2, mock·데모 전용 1.

`NotificationsSettings.jsx`는 `App.jsx`의 어떤 `<Route>`에도 연결되어 있지 않다(`App.jsx:79-89`). 그래서 이 페이지에만 있는 호출은 실제로 나가지 않는다. `/settings/notifications` 경로는 `MyPage`를 렌더한다(`App.jsx:86`).

## 요청이 처리되는 공통 흐름

### 미들웨어와 CORS

- 미들웨어는 `CORSMiddleware` 하나다(`main:332-339`). 인증 미들웨어, 요청 로깅 미들웨어, rate limit은 없다.
- 허용 origin은 `settings.cors_origins()`와 `BACKEND_CORS_ORIGIN_REGEX`다. `cors_origins()`는 `BACKEND_CORS_ORIGINS`를 쓰고, `ENVIRONMENT == "development"`일 때만 `LOCAL_CORS_ORIGINS`를 앞에 붙인다(`core/config.py:327-338`). `ENVIRONMENT` 기본값은 `"production"`이다(`core/config.py:83`).
- `allow_credentials=True`, 메서드와 헤더는 전부 허용한다.
- 라우터 7개를 `include_router`로 붙인다(`main:341-347`). 시스템·시장·리포트 라우트 8개는 `main.py`에 직접 있다.

### DB 세션 (`get_db`)

- 요청마다 `AsyncSessionLocal()` 세션 하나를 연다(`db/session.py:24-29`). `expire_on_commit=False`, `autoflush=False`다.
- 자동 commit은 없다. 쓰기가 있는 핸들러와 서비스가 직접 `await db.commit()`을 부른다.
- 자동 rollback도 없다. 예외가 나면 세션을 닫을 뿐이다. 몇몇 경로만 직접 `rollback()`한다(`api/auth:133`, `api/notifications:157,222`, `svc/payment:763,767`).
- 같은 요청 안의 의존성(`get_current_user`, `require_*`)은 FastAPI 의존성 캐시 때문에 같은 세션을 공유한다.

### 인증·권한 의존성 (`backend/app/api/deps.py`)

| 의존성 | 위치 | 검사 내용 | 실패 시 |
|---|---|---|---|
| `get_current_user` | `deps.py:15` | `Authorization: Bearer <JWT>`를 `SECRET_KEY`·`ALGORITHM`으로 디코드한다. `sub`를 int로 바꿔 `users`에서 찾는다. | 401 `Could not validate credentials`, 헤더 `WWW-Authenticate: Bearer`. 토큰이 없으면 `OAuth2PasswordBearer`가 401 `Not authenticated`를 낸다. |
| `require_report_access` | `deps.py:74` | `get_current_user` 뒤 `get_user_entitlements().can_view_reports`(PLUS·PRO 활성) | 403 `AI report access requires an active Plus or Pro subscription.` |
| `require_chatbot_access` | `deps.py:87` | `can_use_chatbot`(PRO 활성) | 403 `Chatbot access requires an active Pro subscription.` |
| `require_notification_access` | `deps.py:100` | `can_use_notifications`(PLUS·PRO 활성) | 403 `Email/Telegram notifications require an active Plus or Pro subscription.` |
| `get_optional_current_user` | `deps.py:50` | 토큰이 없거나 틀려도 `None` | 호출하는 라우트가 없다. |
| `get_current_entitlements` | `deps.py:67` | entitlement 반환 | 호출하는 라우트가 없다. |

- JWT는 `create_access_token`이 만든다(`core/security.py:6-19`). 페이로드는 `sub`와 `exp`뿐이고 유효기간은 `ACCESS_TOKEN_EXPIRE_MINUTES` 기본 7일이다(`core/config.py:95`). 토큰 폐기 API는 없다.
- entitlement 계산은 `svc/subscription:175`의 `get_user_entitlements`다. `subscriptions`에서 사용자 행 중 `updated_at`이 가장 최근인 1건을 읽는다(`svc/subscription:74-96`). `current_period_end`가 지났으면 읽는 시점에 `EXPIRED`로 본다(`svc/subscription:117-126`). `ACTIVE`이거나, `CANCELED`이면서 `cancel_at_period_end=True`이고 기간이 남았으면 유료 권한을 준다(`svc/subscription:129-143`).

| 등급 | `can_view_reports` | `can_use_chatbot` | `can_use_notifications` |
|---|---|---|---|
| FREE 또는 비활성 | false | false | false |
| PLUS 활성 | true | false | true |
| PRO 활성 | true | true | true |

### 오류 응답 형식

- 전역 예외 핸들러가 없다(`exception_handler` grep 0건).
- `HTTPException`은 `{"detail": ...}`로 나간다. `detail`은 대부분 문자열이다. 객체를 쓰는 곳은 두 군데다.
  - `/db-check` 503: `{"detail": {"message": "..."}}`
  - 댓글 작성 403: `{"detail": {"code": "NICKNAME_REQUIRED", "message": "..."}}`
- Pydantic 검증 실패는 FastAPI 기본 422다. `detail`은 `{loc, msg, type, ...}` 객체의 배열이다.
- 잡히지 않은 예외는 Starlette 기본 500 `Internal Server Error`(평문)다.

### AI 리포트 생성과의 관계

- AI 리포트는 스케줄러 잡 `generate_daily_reports`만 만든다(`main:210-232`, `ENABLE_SCHEDULER`와 `ENABLE_AI_REPORT_GENERATION`이 모두 true일 때).
- 41개 엔드포인트 중 리포트 생성을 일으키는 것은 없다. `/api/ai/generate/{ticker}`도 항상 403이다. 엔드포인트마다 이 사실을 다시 적는다.

---

## 1. 시스템

### 1.1 GET `/health`

- 위치: [main.py:350](../../backend/app/main.py#L350) `health_check`
- 인증: 없음.
- 요청: 없음.
- 응답: `{"status": "ok", "project": PROJECT_NAME, "database": "not_checked", "database_check": "/db-check"}`. 오류 응답이 없다.
- 호출 흐름: 핸들러가 상수 dict를 반환한다. DB와 외부 호출이 없다.
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 완성. 앱 프로세스 생존만 확인하도록 설계됐고 그대로 동작한다.
- 프론트: 프론트 미사용. 배포 헬스체크용이다.
- 관련 ID: 없음.

### 1.2 GET `/db-check`

- 위치: [main.py:360](../../backend/app/main.py#L360) `db_check`
- 인증: 없음.
- 요청: 없음.
- 응답: 200 `{"status": "db_connected"}`.
- 오류: 503 `{"detail": {"message": "Database connectivity check failed."}}`는 쿼리가 예외를 낼 때다. 503 `"... returned an unexpected result."`는 결과가 1이 아닐 때다.
- 호출 흐름: `get_db` 세션에서 `SELECT 1`을 실행한다. 실패하면 `settings.database_url_diagnostics()`를 서버 로그에만 남긴다(`main:374-377`).
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 완성. 응답에 DB 주소를 넣지 않는다.
- 프론트: 프론트 미사용.
- 관련 ID: C-06(응답의 host/port 노출. 분석 이후 수정됨).

## 2. 인증

### 2.1 POST `/api/auth/google`

- 위치: [api/auth.py:89](../../backend/app/api/auth.py#L89) `login_with_google`
- 인증: 없음.
- 요청 body `GoogleLoginRequest`: `credential: str`(Google Identity Services ID token). 길이 검증은 없다.
- 응답 `AuthTokenResponse`: `access_token`, `token_type="bearer"`, `id`, `email`, `nickname`, `nickname_confirmed`, `profile_complete`. 뒤의 두 필드는 둘 다 `nickname_confirmed_at is not None`이다.
- 오류:
  - 503 `Google login is not configured.`는 `GOOGLE_CLIENT_ID`가 비어 있을 때다(`api/auth:47-51`).
  - 503 `Google authentication dependency is not installed.`는 `google-auth` import가 실패했을 때다.
  - 401 `Invalid Google credential.`는 `verify_oauth2_token`이 `ValueError`를 낼 때다.
  - 401 `Google credential does not include required profile data.`는 `email` 또는 `sub`가 없을 때다.
  - 401 `Google email is not verified.`는 `email_verified`가 거짓일 때다.
- 호출 흐름:
  1. `_verify_google_credential`(`api/auth:46`)이 `google_id_token.verify_oauth2_token`을 동기로 부른다. Google 공개키를 받으러 네트워크를 쓴다.
  2. `users.google_sub`로 찾는다(`api/auth:98`). 없으면 `users.email`로 찾는다(`api/auth:103`).
  3. 둘 다 없으면 `_build_unique_nickname`(`api/auth:32`)으로 닉네임을 정하고 `users`에 INSERT한다. 닉네임은 Google `name` 또는 이메일 앞부분을 30자로 자르고, 겹치면 `-2`, `-3`을 붙인다.
  4. 이메일로 찾았으면 그 행의 `google_sub`를 새 값으로 덮어쓴다(`api/auth:119`).
  5. 신규 가입이면 `send_welcome_notification_for_channel(channel="email")`(`svc/notification:662`)을 같은 요청 안에서 부른다.
  6. `create_access_token({"sub": str(user.id)})`로 JWT를 만든다.
- 부수 효과:
  - `users` INSERT 또는 `google_sub` UPDATE.
  - 신규 가입이면 `notification_events`에 `welcome` 이벤트를 만들고 Gmail API로 바로 보낸다. 채널 인증과 구독 등급을 보지 않는다. 계정 이메일로 보낸다. 발송이 실패해도 로그만 남기고 로그인은 성공한다(`api/auth:132-134`).
  - AI 리포트 생성 없음.
- 상태: 완성. 검증, 가입, 토큰 발급이 끝까지 동작한다(`backend/tests`에 관련 테스트가 있다).
- 프론트: `FE:Login:84`.
- 관련 ID: C-02(가입 요청 안의 동기 Gmail·Google 호출), C-03(이메일 일치로 `google_sub` 덮어쓰기), C-04(토큰 폐기 없음), C-09(닉네임 대소문자 규칙 불일치).

## 3. 프로필

### 3.1 GET `/api/profile/me`

- 위치: [api/profile.py:39](../../backend/app/api/profile.py#L39) `get_my_profile`
- 인증: `get_current_user`.
- 요청: 없음.
- 응답 `ProfileMeResponse`: `id`, `email`, `nickname`, `nickname_confirmed`, `profile_complete`, `nickname_confirmed_at`, `notification_preferences`(dict. 키는 `telegram_enabled`, `email_enabled`, `price_change_enabled`, `news_enabled`, `report_enabled`, `daily_digest_enabled`, `price_change_threshold_percent`, `quiet_hours_start`, `quiet_hours_end`, `timezone`, `updated_at`).
- 오류: 401(인증).
- 호출 흐름: `get_or_create_preferences`(`svc/notification:387`)가 `notification_preferences`를 PK `user_id`로 읽는다. 행이 없으면 만든다.
- 부수 효과: 첫 호출에서 `notification_preferences` INSERT와 commit이 일어난다. GET인데 쓰기가 있다. AI 리포트 생성 없음.
- 상태: 완성. 프로필과 설정을 한 번에 반환한다.
- 프론트: `FE:App:49`(로그인 직후 프로필 확인), `FE:MyPage:95`.
- 관련 ID: C-18(GET 중 INSERT), N-12(동시 첫 요청 시 PK 충돌).

### 3.2 GET `/api/profile/nickname-availability`

- 위치: [api/profile.py:57](../../backend/app/api/profile.py#L57) `get_nickname_availability`
- 인증: `get_current_user`.
- 요청 query: `nickname: str`, 1~40자(`Query(min_length=1, max_length=40)`).
- 응답 `NicknameAvailabilityResponse`: `nickname`(공백 정리한 값), `available`, `valid`, `message`. 규칙 위반도 200으로 `valid=false`를 돌려준다.
- 오류: 401, 422(길이).
- 호출 흐름: `check_nickname_availability`(`svc/profile:39`).
  - `validate_nickname`(`svc/profile:21`): 연속 공백을 하나로 바꾼 뒤 2~20자, 정규식 `^[0-9A-Za-z가-힣 _-]+$`를 본다.
  - `find_user_by_nickname`(`svc/profile:32`): `lower(users.nickname)`로 대소문자를 무시하고 찾는다. 자기 자신이면 사용 가능으로 본다.
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:MyPage:160`.
- 관련 ID: C-09.

### 3.3 PATCH `/api/profile/nickname`

- 위치: [api/profile.py:66](../../backend/app/api/profile.py#L66) `patch_nickname`
- 인증: `get_current_user`.
- 요청 body `NicknameUpdateRequest`: `nickname: str`, 1~40자. 서비스가 다시 2~20자로 검사한다.
- 응답 `NicknameUpdateResponse`: `id`, `email`, `nickname`, `nickname_confirmed=true`, `profile_complete=true`, `nickname_confirmed_at`.
- 오류: 409는 규칙 위반이거나 이미 쓰는 닉네임일 때다. `detail`은 한국어 메시지다(`api/profile:74-75`). 422는 스키마 길이 위반일 때다. 동시 요청으로 DB UNIQUE가 깨지면 잡지 않은 `IntegrityError`가 500이 된다.
- 호출 흐름: `update_user_nickname`(`svc/profile:64`)이 가용성을 다시 확인하고 `users.nickname`, `users.nickname_confirmed_at = utcnow()`를 쓴다.
- 부수 효과: `users` UPDATE. 이 값이 있어야 댓글을 쓸 수 있다(5.1 참고). AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:MyPage:176`.
- 관련 ID: C-09.

## 4. 즐겨찾기

공통: 모든 라우트가 `get_current_user`만 요구한다. 등급 제한이 없다. 테이블은 `user_favorite_assets`다. 티커는 `strip()`만 하고 대소문자를 바꾸지 않는다(`svc/favorite:9-10`).

### 4.1 GET `/api/favorites`

- 위치: [api/favorites.py:19](../../backend/app/api/favorites.py#L19) `get_favorites`
- 요청: 없음.
- 응답 `list[FavoriteAssetResponse]`: `id`, `symbol`, `name`, `categoryKey`, `source`, `created_at`. `created_at` 내림차순이다.
- 오류: 401.
- 호출 흐름: `list_user_favorites`(`svc/favorite:24`) → `user_favorite_assets` SELECT → `favorite_to_response`(`svc/favorite:13`)가 DB 컬럼명(`ticker`, `display_name`, `category_key`)을 프론트 키로 바꾼다.
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `store/favoriteStore.js:68`(로컬 목록이 비었을 때).
- 관련 ID: 없음.

### 4.2 POST `/api/favorites`

- 위치: [api/favorites.py:28](../../backend/app/api/favorites.py#L28) `add_favorite`
- 요청 body `FavoriteAssetCreate`: `symbol` 1~80자(필수), `name` ≤255, `categoryKey` ≤80, `source` ≤30(기본 `"manual"`).
- 응답 `FavoriteAssetResponse`. 이미 있으면 갱신한 행을 200으로 돌려준다.
- 오류: 400 `Ticker is required.`는 공백만 있는 `symbol`일 때다. 401, 422도 있다.
- 호출 흐름: `upsert_user_favorite`(`svc/favorite:33`)가 `(user_id, ticker)`로 찾는다. `assets.ticker`가 같은 행이 있으면 `asset_id`를 연결한다. 없으면 INSERT, 있으면 `display_name`·`category_key`·`source`를 덮어쓴다.
- 부수 효과: `user_favorite_assets` INSERT 또는 UPDATE. 티커가 실제 자산인지 검증하지 않는다. 즐겨찾기는 정시 digest 알림 대상이 된다(`svc/notification:720`). AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `store/favoriteStore.js:102,130`.
- 관련 ID: C-10(SELECT 후 INSERT 경합, 대소문자 미정규화).

### 4.3 DELETE `/api/favorites/{ticker}`

- 위치: [api/favorites.py:48](../../backend/app/api/favorites.py#L48) `remove_favorite`
- 요청 path: `ticker: str`(검증 없음).
- 응답: 204, 본문 없음. 행이 없어도 204다.
- 오류: 401.
- 호출 흐름: `delete_user_favorite`(`svc/favorite:78`) → `(user_id, ticker)` SELECT → DELETE.
- 부수 효과: `user_favorite_assets` DELETE. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `store/favoriteStore.js:98,155`.
- 관련 ID: 없음.

### 4.4 POST `/api/favorites/import-local`

- 위치: [api/favorites.py:57](../../backend/app/api/favorites.py#L57) `import_local_favorites`
- 요청 body `FavoriteImportRequest`: `favorites: list[FavoriteAssetCreate]`(기본 빈 배열). 목록 길이 제한이 없다.
- 응답: 병합 후 사용자의 전체 즐겨찾기 `list[FavoriteAssetResponse]`.
- 오류: 401, 422.
- 호출 흐름: 각 항목의 `source`가 비면 `"local_import"`를 넣는다 → `import_user_favorites`(`svc/favorite:95`)가 항목마다 `upsert_user_favorite`를 부른다 → `list_user_favorites`.
- 부수 효과: 항목마다 INSERT 또는 UPDATE와 commit이 따로 일어난다. 서버에만 있는 항목은 지우지 않는다(합집합 병합). AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `store/favoriteStore.js:67`(로컬 목록이 있을 때 로그인 직후).
- 관련 ID: C-10, F-09(합집합 병합으로 삭제가 되살아남).

## 5. 시장 데이터

공통:
- 시장 라우트 네 개는 인증이 없다.
- 가격과 뉴스는 DB가 아니라 프로세스 메모리 `market_cache`(`core/cache.py:1-10`)에 있다. 스케줄러 잡 `update_prices_task`, `update_news_task`(`svc/market:412,426`)와 기동 warm-up(`main:172-184`)이 채운다.
- `MARKET_LIVE_TICKERS` 기본값은 `DGS10,XAU,BTC-USD,NVDA,005930.KS,^GSPC,^IXIC,KRW=X,^KS11`이다(`core/config.py:105`). 이 9개만 외부 공급자에서 받는다. 나머지 티커는 `demo_market_data.py`가 티커 문자열로 만든 결정적 mock 값이다. `"*"`이면 전부 live다(`svc/demo:33-44`).

### 5.1 GET `/api/market/prices`

- 위치: [main.py:384](../../backend/app/main.py#L384) `get_market_prices`
- 요청: 없음.
- 응답: `market_cache["prices"]` 그대로. 그룹 키 `macro`, `us_top10`, `kr_top10`, `bonds`, `commodities`, `cryptos` 아래에 라벨별 `{symbol, price, change_pct, history_prices, marketCap, currentPrice, changePercent}`가 있다(`svc/market:147-156`). response model이 없다. 기동 직후 warm-up 전에는 `{}`다.
- 오류: 없음.
- 호출 흐름: 핸들러는 캐시를 읽기만 한다. 채우는 쪽은 `update_prices_task` → `_collect_prices_group`(`svc/market:355`) → live면 `fetch_asset_data`(`svc/market:159`) → `fetch_market_snapshot`, `fetch_commodity_data`, `fetch_us_bond_data`, `fetch_kr_bond_data`. live 판정은 `fetch_asset_data` 한 곳에서만 한다. 비-live면 `mock_price_payload`다(PR-0에서 M-13 중복 판정 제거). 실패하면 직전 값을 이어 쓰고, 직전 값이 없으면 0을 넣는다(`svc/market:344-352`).
- 부수 효과: 없음. 요청이 외부 호출을 일으키지 않는다. AI 리포트 생성 없음.
- 상태: 부분 구현. live 9종 밖 자산은 mock 가격이다. `_coerce_normalized_payload`가 `provider_meta`를 버리므로(`svc/market:122-144`) 응답만 보고 mock인지 알 수 없다.
- 프론트: `FE:Home:17`, `FE:CategoryView:22`, `FE:MarketSnapshot:61`, `FE:AssetDetail:95`, `FE:MyPage:96`.
- 관련 ID: F-01, M-04(mock 표시 없음), M-02, M-05, M-07(실패값 캐시), M-15(메모리 캐시), F-07(단일 자산에 전체 목록 요청).

### 5.2 GET `/api/market/news`

- 위치: [main.py:389](../../backend/app/main.py#L389) `get_market_news`
- 요청: 없음.
- 응답: `market_cache["news"]`. 그룹 `macro`, `us_top10`, `kr_top10`, `cryptos`, `commodities` 아래에 라벨별 `{symbol, items: [...]}`다. response model이 없다.
- 오류: 없음.
- 호출 흐름: 캐시를 읽기만 한다. 채우는 쪽은 `update_news_task` → `_collect_news_group`(`svc/market:387`) → live면 `fetch_market_news_items`(`svc/pp:1493`), 비-live면 `mock_news_items`(`svc/demo:153`)다. 시간 초과나 예외가 나면 그 라벨을 결과에서 뺀다.
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 부분 구현. 비-live 티커 뉴스는 mock이다.
- 프론트: `FE:Home:18`.
- 관련 ID: M-04, M-08, M-09(네이버 HTML 스크래핑).

### 5.3 GET `/api/market/latest-context/{ticker}`

- 위치: [main.py:394](../../backend/app/main.py#L394) `get_latest_market_context`
- 요청:
  - path `ticker`: 최대 20자, 정규식 `^[A-Za-z0-9.^=\-]+$`.
  - query `force_refresh: bool = False`.
- 응답: `{ticker, symbol, fetched_at, ttl_seconds, source="multi-provider", source_status, news, events}`. `source_status`는 `"fresh"` 또는 `"failed: <분류>"`다. 분류는 `error_label`이 만든 `HTTP 429`, `timeout`, 예외 클래스명 같은 값이다(`core/log_sanitizer.py:21-28`). 비-live면 `mock_latest_context`(`svc/demo:169`)의 값이다.
- 오류: 422(path 형식). 공급자 실패는 오류가 아니라 200 + `failed: ...`다.
- 호출 흐름: `fetch_latest_asset_context`(`svc/market:248`).
  1. `market_cache["latest_context"][ticker]`가 TTL(`MARKET_LATEST_CONTEXT_TTL_MINUTES`, 기본 10분) 안이면 그대로 반환한다.
  2. `force_refresh=true`라도 마지막 수집이 300초 안이면 캐시를 반환한다. TTL과 쿨다운 판정은 `_fetched_within` 하나가 기준값만 바꿔 한다(PR-0, M-13).
  3. 비-live 티커는 캐시하지 않고 mock을 반환한다(`svc/market:258-260`).
  4. live면 `fetch_latest_provider_context`(`svc/pp:1557`)를 8초 제한으로 부른다. 내부에서 `fetch_market_news_items`와 `fetch_finnhub_earnings_events`(`svc/pp:1517`)를 부른다.
- 부수 효과: live 티커면 외부 공급자 호출과 `market_cache["latest_context"]`, `market_cache["last_updated"]["latest_context"]` 쓰기가 일어난다. AI 리포트 생성 없음.
- 상태: 부분 구현. live 9종만 실데이터이고 나머지는 mock 뉴스·일정이다.
- 프론트: `FE:AssetDetail:72`(새로고침 버튼은 `?force_refresh=true`).
- 관련 ID: C-07(비인증 force_refresh), M-03(임의 문자열 캐시. 비-live는 분석 이후 수정됨), M-10, F-05(`failed: {exc}` 원문. 분석 이후 수정됨), H-08(챗봇도 이 함수를 부름).

### 5.4 GET `/api/market/history/{ticker}`

- 위치: [main.py:402](../../backend/app/main.py#L402) `get_market_history`
- 요청:
  - path `ticker: str`(검증 없음. `strip().upper()`).
  - query `period`: `1d|1mo|1y|5y`, 기본 `1y`.
- 응답: `{ticker, series_type, unit, points, legacy}`와 선택 필드 `provider_meta`. `points`는 `{date, value}` 배열이고 `legacy`는 `{date, close, value}` 배열이다.
- 오류:
  - 404는 한국 국채(`KTB_*`) 또는 미국 국채(`DGS10`, `DGS30`, `DGS1`, `DGS3MO`, `DGS2MO`) 데이터가 비었을 때다.
  - 500은 그 외 예외다. `detail`은 `redact_secrets(str(e))`다.
  - 422는 `period` 형식이 틀렸을 때다.
- 호출 흐름:
  1. 비-live 티커면 `mock_history_payload`(`svc/demo:137`)를 반환한다. 기본 설정에서 `KTB_*`는 비-live이므로 국채 분기(`main:411-442`)에 도달하지 않는다.
  2. 한국 국채는 `fetch_kr_bond_history`(ECOS), 미국 국채는 `fetch_us_bond_history`(FRED)를 부른다. `macro_service.py`에 있다.
  3. 나머지는 `fetch_market_history`(`svc/pp:1346`)가 티커 종류별로 FRED, FMP, CoinGecko, data.go.kr로 나눈다. 결과는 `_history_cache`의 `history:{TICKER}:{period}` 키로 12시간 캐시한다(`svc/pp:40`). 공급자 예외는 빈 `points`로 바꿔 캐시한다.
- 부수 효과: 외부 공급자 호출과 모듈 전역 `_history_cache` 쓰기. AI 리포트 생성 없음.
- 상태: 죽은 경로. `frontend/src`에서 이 경로를 부르는 곳이 없다. `history_prices` 필드를 읽는 프론트 코드도 없다(grep 0건).
- 프론트: 프론트 미사용.
- 관련 ID: C-06(500 detail에 예외 문자열), M-07(예외 결과 12시간 캐시), M-11(KRW=X는 1점), M-16(`0101500`·`0102000` 옛 코드. PR-0에서 제거).

## 6. AI 리포트

### 6.1 GET `/api/reports/{ticker}`

- 위치: [main.py:498](../../backend/app/main.py#L498) `get_latest_report`
- 인증: `require_report_access`(PLUS·PRO 활성).
- 요청 path: `ticker: str`. 정규화하지 않고 `assets.ticker`와 정확히 비교한다.
- 응답: `{ticker, bull_summary, bear_summary, final_content, created_at, metadata}`. 세 본문 필드는 `redact_secrets`를 거친다. `metadata`는 항상 `{}`다(`main:490-495`). `schemas.AIReportResponse`와 모양이 같지만 `response_model`로 지정하지 않았다.
- 오류:
  - 401(인증), 403(등급).
  - 404 `No report found for ticker: {ticker}`는 저장된 리포트가 없을 때다.
- 호출 흐름: 핸들러 안에서 `ai_reports JOIN assets`를 `created_at DESC, id DESC`로 정렬해 1건을 읽는다(`main:504-512`). 서비스 함수를 거치지 않는다.
- 부수 효과: 없음. 저장된 리포트를 읽기만 하고 AI 리포트를 생성하지 않는다. 리포트가 없어도 생성을 예약하지 않는다.
- 상태: 완성.
- 프론트: `FE:AssetDetail:117`(구독 권한이 있을 때만 부른다).
- 관련 ID: C-11(`metadata` 항상 `{}`), C-17(인덱스·대소문자), F-02(다른 자산 리포트가 보이는 프론트 버그), F-12(쓰지 않는 metadata 분기), R-01~R-03(저장된 리포트 품질).

### 6.2 POST `/api/ai/generate/{ticker}`

- 위치: [main.py:482](../../backend/app/main.py#L482) `generate_report`
- 인증: `get_current_user`.
- 요청 path: `ticker: str`(쓰지 않음). body 없음.
- 응답: 성공 응답이 없다.
- 오류: 토큰이 유효하면 항상 403 `Manual AI report generation is disabled. Reports are generated by the backend scheduler.`이다(`main:475-479`). 토큰이 없거나 틀리면 401이다.
- 호출 흐름: `get_current_user`(users 조회) → `ensure_report_generation_allowed` → 403.
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 스텁(항상 실패). `ensure_report_generation_allowed`에 분기가 없고 무조건 `raise`한다.
- 프론트: 프론트 미사용.
- 관련 ID: C-11(삭제 대상).

## 7. 커뮤니티

공통:
- 테이블은 `comments`, `comment_likes`(PK `user_id, comment_id`), `comment_reports`(PK `user_id, comment_id`), `assets`다.
- 비즈니스 로직이 서비스가 아니라 라우터 파일 `api/community.py`에 있다.
- `{asset_id}`는 숫자면 먼저 `assets.id`로 찾고, 없거나 숫자가 아니면 `assets.ticker`로 찾는다(`_resolve_asset`, `api/community:18-29`).
- 댓글 본문(`CommentCreate.content`, `CommentUpdate.content`)에 길이 제한이 없다.

### 7.1 POST `/api/community/{asset_id}/comments`

- 위치: [api/community.py:124](../../backend/app/api/community.py#L124) `create_comment`
- 인증: `get_current_user` + `nickname_confirmed_at`이 있어야 한다(`_ensure_comment_profile_complete`, `api/community:113`).
- 요청: path `asset_id: str`, body `CommentCreate{content: str}`.
- 응답 `CommentResponseWithAuthor`: `id`, `user_id`, `asset_id`, `content`, `created_at`, `likes_count=0`, `reports_count=0`, `author_nickname`.
- 오류:
  - 403 `{"code": "NICKNAME_REQUIRED", "message": ...}`는 닉네임을 확정하지 않았을 때다.
  - 404 `자산을 찾을 수 없습니다`는 DB와 가격 캐시 어디에도 없는 자산일 때다.
  - 422 `댓글 내용을 입력해주세요`는 공백만 있는 본문일 때다.
  - 401.
- 호출 흐름: `_resolve_or_create_asset_for_comment`(`api/community:59`)가 DB에서 자산을 못 찾으면 `market_cache["prices"]`에서 라벨이나 `symbol`이 일치하는 항목을 찾는다. 찾으면 `assets`에 `name=ticker`로 INSERT하고, 카테고리는 캐시 그룹명으로 정한다(`api/community:32-43`). 그 뒤 `comments` INSERT.
- 부수 효과: `comments` INSERT. 필요하면 `assets` INSERT. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:AssetDetail:189`.
- 관련 ID: H-04(rate limit 없음), H-05(길이 제한 없음), H-11(숫자 키를 PK로 해석), H-12(Asset 자동 생성 경합), H-17(로직이 라우터에 있음).

### 7.2 GET `/api/community/{asset_id}/comments`

- 위치: [api/community.py:149](../../backend/app/api/community.py#L149) `get_comments`
- 인증: 없음.
- 요청: path `asset_id: str`.
- 응답: `List[CommentResponseWithAuthor]`. `created_at` 내림차순이다. 각 항목에 `likes_count`와 `reports_count`가 있다. 페이지네이션이 없다.
- 오류: 없음. 자산을 못 찾으면 `[]`다.
- 호출 흐름: `_resolve_asset` → `comments JOIN users LEFT JOIN comment_likes LEFT JOIN comment_reports`를 `GROUP BY comment.id`로 집계한다(`api/community:155-168`).
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:AssetDetail:59`.
- 관련 ID: H-03(페이지네이션 없음, L×R 조인), H-11, H-17(비로그인에게 `reports_count` 노출).

### 7.3 PUT `/api/community/{asset_id}/comments/{comment_id}`

- 위치: [api/community.py:178](../../backend/app/api/community.py#L178) `update_comment`
- 인증: `get_current_user` + 작성자 본인. 닉네임 확정은 보지 않는다.
- 요청: path `asset_id: str`, `comment_id: int`. body `CommentUpdate{content: str}`.
- 응답 `CommentResponseWithAuthor`(좋아요·신고 수를 다시 센다).
- 오류:
  - 404 `자산을 찾을 수 없습니다`, 404 `댓글을 찾을 수 없습니다`, 404 `해당 자산의 댓글이 아닙니다`.
  - 403 `수정 권한이 없습니다`.
  - 422 `댓글 내용을 입력해주세요`.
  - 401.
- 호출 흐름: `_resolve_asset` → `_get_comment_or_404` → 소유자 검사 → `comments.content` UPDATE → `_count_likes`, `_count_reports`.
- 부수 효과: `comments` UPDATE. 수정 시각 컬럼은 없다. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:AssetDetail:220`.
- 관련 ID: H-05.

### 7.4 DELETE `/api/community/{asset_id}/comments/{comment_id}`

- 위치: [api/community.py:208](../../backend/app/api/community.py#L208) `delete_comment`
- 인증: `get_current_user` + 작성자 본인.
- 요청: path `asset_id: str`, `comment_id: int`.
- 응답: 200 `{"message": "삭제 완료"}`. 204가 아니다.
- 오류: 404 세 종류(7.3과 같음), 403 `삭제 권한이 없습니다`, 401.
- 호출 흐름: `_resolve_asset` → `_get_comment_or_404` → 소유자 검사 → `db.delete(comment)`.
- 부수 효과: `comments` 하드 삭제. ORM cascade로 그 댓글의 `comment_likes`, `comment_reports`도 지운다(`models.py:138-139`). AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:AssetDetail:239`.
- 관련 ID: 없음.

### 7.5 POST `/api/community/comments/{comment_id}/report`

- 위치: [api/community.py:230](../../backend/app/api/community.py#L230) `report_comment`
- 인증: `get_current_user`.
- 요청: path `comment_id: int`. body가 없다. 신고 사유를 받지 않는다.
- 응답(모델 없음): `{status: "reported" | "already_reported", comment_id, reports_count, deleted}`.
- 오류: 404 `댓글을 찾을 수 없습니다`, 400 `본인 댓글은 신고할 수 없습니다`, 401.
- 호출 흐름: `_get_comment_or_404` → `comment_reports`에서 `(user_id, comment_id)` SELECT → 없으면 INSERT → `_count_reports` → 100건 이상(`REPORT_DELETE_THRESHOLD`, `api/community:15`)이면 댓글을 삭제한다.
- 부수 효과: `comment_reports` INSERT. 임계값에 닿으면 `comments`와 cascade로 신고·좋아요 기록까지 하드 삭제한다. AI 리포트 생성 없음.
- 상태: 부분 구현. 프론트는 신고 사유 버튼 3개를 보여 주지만 서버는 사유를 받지도 저장하지도 않는다.
- 프론트: `FE:AssetDetail:262`(body `{}`).
- 관련 ID: H-01(동시 요청 경합), H-02(100건 하드 삭제), F-06(사유 미저장).

### 7.6 POST `/api/community/comments/{comment_id}/like`

- 위치: [api/community.py:272](../../backend/app/api/community.py#L272) `toggle_like`
- 인증: `get_current_user`.
- 요청: path `comment_id: int`.
- 응답(모델 없음): `{status: "success", action: "liked" | "unliked", comment_id}`. 갱신된 좋아요 수는 주지 않는다.
- 오류: 404 `댓글을 찾을 수 없습니다`, 401.
- 호출 흐름: `_get_comment_or_404` → `comment_likes` SELECT → 있으면 DELETE, 없으면 INSERT.
- 부수 효과: `comment_likes` INSERT 또는 DELETE. 본인 댓글에도 누를 수 있다. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:AssetDetail:173`.
- 관련 ID: H-01.

## 8. 챗봇

### 8.1 POST `/api/chat/message`

- 위치: [api/chat.py:13](../../backend/app/api/chat.py#L13) `post_chat_message`
- 인증: `require_chatbot_access`(PRO 활성).
- 요청 body `ChatMessageRequest`:
  - `message` 1~500자(필수).
  - `current_path: str = "/"`.
  - `context: ChatContext{ticker, category, authenticated}`.
  - `conversation_id`, `client_message_id`: 받지만 서버가 쓰지 않는다.
  - `history: list[ChatTurn]`: 최대 24개. `ChatTurn.role` ≤20자, `content` 1~2000자.
- 응답 `ChatResponse`: `answer`, `intent`, `confidence`, `actions[]`(`type`, `label`, `url`, `reason`, `confidence`, `requires_auth`), `cards[]`(`type`, `ticker`, `name`, `category`, `route`, `description`), `requires_auth`, `safe_completion`, `disclaimer`.
- 오류: 401, 403(PRO 아님), 422(길이).
- 호출 흐름: `handle_chat_message`(`svc/chat:36`).
  1. `ENABLE_LLM_CHATBOT`(기본 false)와 `OPENAI_API_KEY`가 모두 있으면 `_try_llm_response`(`svc/chat:163`)를 부른다.
     - 저장된 리포트 요약(`_fetch_saved_report`, `svc/chat:507`, `ai_reports JOIN assets`)과 캐시 시세(`chat_grounding.asset_snapshot`·`asset_snippet`)로 grounding을 만든다.
     - `chat_llm.compose_chat_answer`(`chat_llm.py:152`)가 `ChatOpenAI`로 OpenAI를 호출한다(`chat_llm.py:177`).
     - `CHATBOT_GROUNDING_GUARD`(기본 true)면 `guard_answer`(`chat_grounding.py:208`)가 근거 없는 수치를 찾아 confidence를 낮추고 주의 문구를 붙인다.
     - 어떤 예외든 `None`을 반환해 규칙 경로로 넘어간다.
  2. 규칙 경로는 `chat_tools.py`의 키워드 매칭으로 의도를 정한다. 의도는 `non_financial`, `auth`, `report`, `community`, `favorite`, `current_page`, `market_summary`, 카테고리 이동, 자산 이동이다.
  3. `market_summary` 의도에 티커가 있으면 `fetch_latest_asset_context`(5.3)를 부른다. 티커가 없으면 `chat_grounding.macro_overview_lines`로 `market_cache["prices"]`를 요약한다.
- 부수 효과:
  - DB 쓰기 없음. 대화를 저장하지 않는다. history는 클라이언트가 보낸 값을 그대로 쓴다.
  - LLM 경로가 켜져 있으면 메시지마다 OpenAI 호출 1회.
  - `market_summary` 경로는 live 티커에 대해 외부 공급자 호출과 `market_cache["latest_context"]` 쓰기를 일으킬 수 있다.
  - AI 리포트 생성 없음. 저장된 리포트를 읽기만 하고, 없으면 "자동 생성은 하지 않으며"라고 답한다(`svc/chat:321`).
- 상태: 완성. 기본 설정에서는 규칙 기반 응답이고 LLM은 설정으로 켠다.
- 프론트: `store/chatStore.js:64`. `ChatbotLauncher`는 `can_use_chatbot`일 때만 렌더된다(`App.jsx:92`).
- 관련 ID: H-04(rate limit 없음), H-06, H-07(의도·종목 오판정), H-08(클라이언트 `context.ticker` 신뢰), H-09(history role 위조), H-10(수치 가드 비교 기준), H-13(LLM 경로의 비금융 필터 부재), H-14, F-17(PRO 전용 이후 남은 비로그인 분기), F-10(로그아웃 시 대화 잔존).

## 9. 구독·결제

공통:
- 결제 공급자는 `get_payment_provider()`(`svc/payment:409`)가 정한다. `PAYMENT_PROVIDER`가 `toss`면 `TossPaymentsProvider`, `mock`이면 `MockPaymentProvider`다. 그 외 값이나 미설정이면 `PaymentProviderUnavailable`이 나고 라우트는 503을 반환한다(`svc/payment:397-415`). 기본값은 `None`이다(`core/config.py:159`).
- 테이블은 `subscriptions`, `billing_events`다.
- 요금표 `PLAN_CATALOG`는 FREE 0원, PLUS 1000원, PRO 3000원이다(`svc/subscription:39-67`).

### 9.1 GET `/api/billing/plans`

- 위치: [api/billing.py:37](../../backend/app/api/billing.py#L37) `list_billing_plans`
- 인증: 없음.
- 응답 `list[BillingPlanResponse]`: `tier`, `name`, `monthly_price_krw`, `billing_cycle`, `can_view_reports`, `can_use_chatbot`, `description`. 알림 권한 필드는 없다.
- 오류: 없음.
- 호출 흐름: `get_billing_plans()`(`svc/subscription:70`)가 상수 목록을 반환한다.
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:Pricing:52`.
- 관련 ID: B-12(요금이 `PLAN_CATALOG`와 `TOSS_*_AMOUNT_KRW` 두 곳에 있음).

### 9.2 GET `/api/billing/me`

- 위치: [api/billing.py:42](../../backend/app/api/billing.py#L42) `get_my_billing_state`
- 인증: `get_current_user`.
- 응답 `BillingMeResponse`: `tier`, `status`(`NONE|ACTIVE|PAST_DUE|CANCELED|EXPIRED`), `current_period_start`, `current_period_end`, `cancel_at_period_end`, `entitlements{can_view_reports, can_use_chatbot, can_use_notifications}`. 권한이 없으면 `tier`는 `FREE`다.
- 오류: 401.
- 호출 흐름: `get_user_entitlements`(`svc/subscription:175`) → `get_user_subscription`(`subscriptions` 최신 1건) → `build_entitlements`.
- 부수 효과: 없음. 만료를 DB에 반영하지 않고 읽는 시점에만 계산한다. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `store/subscriptionStore.js:33`.
- 관련 ID: B-09(만료가 읽기 시점 계산뿐), F-11(일시 오류 시 프론트가 FREE로 되돌림).

### 9.3 POST `/api/billing/checkout`

- 위치: [api/billing.py:62](../../backend/app/api/billing.py#L62) `create_checkout_session`
- 인증: `get_current_user`.
- 요청 body `BillingCheckoutRequest`: `tier: FREE|PLUS|PRO`, `success_url`, `cancel_url`(선택 문자열. 검증 없음). 비면 `http://localhost:5173/billing/success`, `/billing/cancel`을 쓴다.
- 응답 `BillingCheckoutResponse`: `checkout_url`, `activated`.
- 오류:
  - 400 `Free plan does not require checkout.`
  - 503은 공급자가 설정되지 않았거나, plan id·Toss client key가 없을 때다.
  - 401, 422.
- 호출 흐름:
  - mock: `activate_mock_subscription`(`svc/payment:645`)이 `subscriptions`에 `provider="mock"`, `provider_subscription_id="mock_{user_id}"` 행을 만들거나 갱신한다. `ACTIVE`, 30일 기간을 쓴다. 같은 사용자의 다른 `ACTIVE`·`CANCELED` 행은 `EXPIRED`로 바꾼다. 응답은 `{checkout_url: success_url, activated: true}`다.
  - toss: `create_toss_billing_auth_session`(`svc/payment:547`)이 intent id와 customer key를 만들고 `billing_events`에 `event_type="billing_intent.created"`, `processed_status="pending"`, 만료 30분짜리 요약을 INSERT한다. 응답 `checkout_url`은 `{success_url의 origin}/billing/toss/auth?intent_id=...`다.
  - `get_payment_provider`는 mock과 toss만 돌려주므로 다른 분기는 없다(PR-0에서 B-11 `create_checkout_session` 제거).
- 부수 효과: mock이면 결제 없이 유료 구독이 바로 활성화된다. toss면 `billing_events` INSERT만 있다. AI 리포트 생성 없음.
- 상태: mock·데모 전용. 실제로 구독이 열리는 경로는 mock뿐이다. Toss 경로는 intent 생성까지만 가고 9.5에서 501로 끝난다.
- 프론트: `FE:Pricing:74`. `activated`가 true면 `/billing/success`로, 아니면 `checkout_url`로 이동한다.
- 관련 ID: B-01(mock 폴백. 분석 이후 수정됨. 이제 미설정이면 503), B-07(intent를 감사 로그 테이블에 저장), B-08(`success_url` 미검증), B-11(호출자 없는 `create_checkout_session`. PR-0에서 제거).

### 9.4 GET `/api/billing/checkout/{intent_id}`

- 위치: [api/billing.py:104](../../backend/app/api/billing.py#L104) `get_checkout_intent`
- 인증: `get_current_user`.
- 요청 path: `intent_id: str`.
- 응답 `TossBillingIntentResponse`: `provider="toss"`, `mode="billing_auth"`, `intent_id`, `client_key`, `customer_key`, `tier`, `amount_krw`, `order_name`, `success_url`, `fail_url`. 결제 상태가 아니라 Toss 카드 인증 창을 여는 데 필요한 값이다.
- 오류:
  - 503 `Toss billing is not configured.`는 공급자가 toss가 아닐 때다. Toss client key가 없을 때도 503이다.
  - 404 `Billing intent was not found.`는 intent가 없거나, 다른 사용자 것이거나, 30분이 지났거나, tier를 읽지 못할 때다.
  - 401.
- 호출 흐름: `get_toss_billing_auth_intent`(`svc/payment:601`)가 `billing_events`에서 `provider="toss"`, `provider_event_id=intent_id`, `user_id`, `event_type="billing_intent.created"`로 찾고 `normalized_summary`를 읽는다.
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 부분 구현. Toss 정기결제 흐름의 앞 단계만 동작한다.
- 프론트: `FE:TossBillingAuth:31`.
- 관련 ID: B-06, B-07.

### 9.5 POST `/api/billing/toss/billing-key`

- 위치: [api/billing.py:133](../../backend/app/api/billing.py#L133) `finalize_toss_billing_key`
- 인증: `get_current_user`.
- 요청 body `TossBillingKeyRequest`: `intent_id`, `authKey`(alias), `customerKey`(alias). snake_case 이름도 받는다.
- 응답: 성공 응답이 없다. `TossBillingKeyResponse{finalized, message}`는 선언만 되어 있다.
- 오류:
  - 503은 공급자가 toss가 아닐 때다.
  - 404는 intent가 없을 때다.
  - 400 `Toss customerKey does not match the billing intent.`
  - 위 검사를 모두 통과하면 항상 501 `Toss billing key finalization requires the approved billing schema migration ...`이다(`api/billing:152-158`).
- 호출 흐름: `get_payment_provider` → `get_toss_billing_auth_intent` → customer key 비교 → 501. `TossPaymentsProvider.issue_billing_key`(`svc/payment:333`)와 `charge_billing_key`(`svc/payment:356`)는 정의만 있고 부르는 곳이 없다.
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 스텁(항상 실패). 정상 입력의 끝이 무조건 501이다.
- 프론트: `FE:BillingSuccess:38`. Toss 리다이렉트로 돌아오면 이 호출이 실패한다.
- 관련 ID: B-06.

### 9.6 POST `/api/billing/cancel`

- 위치: [api/billing.py:161](../../backend/app/api/billing.py#L161) `cancel_subscription`
- 인증: `get_current_user`.
- 요청: body 없음.
- 응답 `BillingCancelResponse`: `{canceled: true, message: "Subscription cancellation is scheduled at the end of the current period."}`.
- 오류:
  - 400 `No active provider-backed subscription is available to cancel.`는 DB에 `status="ACTIVE"`인 행이 없을 때다.
  - 503은 공급자가 설정되지 않았을 때다.
  - 401.
- 호출 흐름: `get_cancelable_subscription`(`svc/payment:705`) → `provider.cancel_subscription`(mock `svc/payment:141`, toss `svc/payment:251`. 둘 다 외부 호출 없이 `CANCELED` 결과를 만든다) → `apply_cancellation_result`(`svc/payment:716`).
- 부수 효과: `subscriptions`의 `status="CANCELED"`, `cancel_at_period_end=true`, `canceled_at`, `updated_at` UPDATE. 기간 끝까지 권한은 유지된다. AI 리포트 생성 없음.
- 상태: 부분 구현. 결제사 API를 부르지 않고 로컬 상태만 바꾼다. 마이페이지에 취소 버튼이 없다.
- 프론트: 프론트 미사용.
- 관련 ID: B-09(DB ACTIVE만 봄), B-10(provider 취소 미호출).

### 9.7 POST `/api/billing/webhook`

- 위치: [api/billing.py:183](../../backend/app/api/billing.py#L183) `receive_billing_webhook`
- 인증: 사용자 인증 없음. 검증은 공급자마다 다르다.
  - mock: `PAYMENT_WEBHOOK_SECRET`로 raw body의 HMAC-SHA256을 계산해 `x-payment-signature` 또는 `x-mock-signature`(`sha256=` 접두사 허용)와 비교한다(`svc/payment:153-165`).
  - toss: 서명을 검증하지 않는다(`svc/payment:263-269`).
- 요청: raw JSON body. 스키마 모델이 없다.
  - mock은 `id`(또는 `event_id`), `type`, `data{tier, provider_plan_id, status, user_id, provider_subscription_id, current_period_start, current_period_end, cancel_at_period_end}`를 읽는다.
  - toss는 `eventType`, `createdAt`, `data{orderId, paymentKey, billingKey, customerKey, status}`와 헤더 `tosspayments-webhook-transmission-id`를 읽는다.
- 응답 `BillingWebhookAckResponse`: `{received: true}`. 중복·무시·처리 실패도 200이다.
- 오류:
  - 400은 서명이 없거나 틀릴 때, secret이 미설정일 때(mock), JSON이 아니거나 객체가 아닐 때, event id가 없을 때(mock)다.
  - 503은 공급자가 설정되지 않았을 때다.
- 호출 흐름: `verify_webhook_signature` → `parse_webhook_event` → `normalize_event` → `process_webhook_event`(`svc/payment:733`).
  - 같은 `(provider, provider_event_id)`가 `billing_events`에 있으면 중복으로 보고 끝낸다.
  - 없으면 `billing_events` INSERT 후 `apply_subscription_transition`(`svc/payment:803`)이 `subscriptions`를 만들거나 갱신한다. `ACTIVE`면 같은 사용자의 다른 유효 구독을 `EXPIRED`로 바꾼다.
  - toss 이벤트는 `status=None`으로 정규화되므로 구독을 바꾸지 않고 `processed_status="ignored"`로 기록만 한다.
  - 처리 중 예외가 나면 rollback 후 `processed_status="failed"`로 저장한다. `IntegrityError`는 중복으로 본다.
- 부수 효과: `billing_events` INSERT. mock은 `subscriptions` INSERT·UPDATE도 한다. AI 리포트 생성 없음.
- 상태: 부분 구현. mock 이벤트만 구독 상태를 바꾸고, Toss 이벤트는 저장만 한다.
- 프론트: 프론트 미사용(결제사 서버가 호출).
- 관련 ID: B-02(이벤트 순서 역전), B-03(failed 재처리 불가), B-04(모든 IntegrityError를 중복 처리), B-05(Toss 서명 미검증).

## 10. 알림

공통:
- 테이블은 `notification_preferences`(PK `user_id`), `notification_channel_connections`, `notification_events`다. `notification_rules`, `asset_notification_snapshots`는 이 라우트들이 쓰지 않는다.
- 외부 발송은 Telegram Bot API(`_send_telegram_text`, `svc/notification:1054`)와 Gmail API(`_send_gmail_message`, `svc/notification:1107`)다. 둘 다 async 함수 안에서 동기 `urllib.request.urlopen`을 timeout 8초로 부른다.
- 정기 발송은 API가 아니라 스케줄러가 한다. `create_scheduled_digest_notifications`(`svc/notification:720`)가 정시 digest를 만들고 `send_pending_notifications`(`svc/notification:973`)가 1분마다 pending을 보낸다(`main:240-296`).
- 인증 코드는 `secrets.token_urlsafe(8)`에서 `-`, `_`를 뺀 최대 10자 대문자 문자열이다(`svc/notification:150-151`). 유효 30분, 재요청 쿨다운 60초다(`svc/notification:40-41`).

### 10.1 GET `/api/notifications/preferences`

- 위치: [api/notifications.py:59](../../backend/app/api/notifications.py#L59) `get_preferences`
- 인증: `get_current_user`.
- 응답 `NotificationPreferenceResponse`: `telegram_enabled`, `email_enabled`, `price_change_enabled`, `news_enabled`, `report_enabled`, `daily_digest_enabled`, `price_change_threshold_percent`, `quiet_hours_start`, `quiet_hours_end`, `timezone`, `updated_at`.
- 오류: 401.
- 호출 흐름: `get_or_create_preferences`(`svc/notification:387`).
- 부수 효과: 행이 없으면 `notification_preferences` INSERT. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:NotificationsSettings:40`(라우트 없음). 실제 화면은 `/api/profile/me`의 `notification_preferences`를 쓴다.
- 관련 ID: N-12.

### 10.2 PUT `/api/notifications/preferences`

- 위치: [api/notifications.py:68](../../backend/app/api/notifications.py#L68) `put_preferences`
- 인증: `get_current_user`. 요청이 `telegram_enabled=true` 또는 `email_enabled=true`를 포함할 때만 `can_use_notifications`를 검사한다(`api/notifications:77-84`).
- 요청 body `NotificationPreferenceUpdate`: 모든 필드 선택.
  - bool 6개: `telegram_enabled`, `email_enabled`, `price_change_enabled`, `news_enabled`, `report_enabled`, `daily_digest_enabled`.
  - `price_change_threshold_percent`: 0.1~50.
  - `quiet_hours_start`, `quiet_hours_end`: ≤5자. 형식 검증 없음.
  - `timezone`: ≤80자.
- 응답 `NotificationPreferenceResponse`.
- 오류: 403(외부 채널을 켜는데 FREE), 401, 422.
- 호출 흐름: `model_dump(exclude_unset=True)` → `update_preferences`(`svc/notification:402`). 값이 `None`인 키는 건너뛴다.
- 부수 효과: `notification_preferences` UPSERT. AI 리포트 생성 없음.
- 상태: 부분 구현. 발송 로직이 읽는 값은 `telegram_enabled`, `email_enabled`뿐이다(`_active_channels`, `svc/notification:541`). `daily_digest_enabled`, `quiet_hours_*`, `timezone`은 저장만 된다. `price_change_enabled`, `news_enabled`, `report_enabled`는 테스트에서만 부르는 `evaluate_notifications`(`svc/notification:786`)만 읽는다.
- 프론트: `FE:MyPage:196`.
- 관련 ID: N-08(digest가 `daily_digest_enabled`를 무시), N-11(`null`로 초기화 불가), N-07(평가 함수 죽은 코드).

### 10.3 GET `/api/notifications/channels`

- 위치: [api/notifications.py:100](../../backend/app/api/notifications.py#L100) `get_channels`
- 인증: `get_current_user`.
- 응답 `list[NotificationChannelResponse]`: `id`, `channel`, `destination`, `verified`, `verification_status`(`pending`, `verified`, `invalid_code`, `expired`, `delivery_failed`), `verified_at`, `updated_at`. 인증 코드는 포함하지 않는다.
- 오류: 401.
- 호출 흐름: `list_channels`(`svc/notification:416`).
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:MyPage:98,206`.
- 관련 ID: 없음.

### 10.4 POST `/api/notifications/channels/telegram/connect`

- 위치: [api/notifications.py:108](../../backend/app/api/notifications.py#L108) `connect_telegram`
- 인증: `require_notification_access`.
- 요청 body `TelegramConnectRequest`: `chat_id` 3~32자, 정규식 `^-?\d+$`.
- 응답 `ChannelConnectResponse`: `channel="telegram"`, `verification_code=null`, `verification_expires_at`, `message`. 코드는 응답에 넣지 않고 Telegram으로 보낸다.
- 오류:
  - 429 `Verification code was requested recently. Try again shortly.`는 60초 안에 다시 요청했을 때다.
  - 503 `Telegram verification code delivery failed. ...`는 봇 토큰이 없거나 Telegram API가 실패했을 때다.
  - 401, 403, 422.
- 호출 흐름: `create_channel_verification`(`svc/notification:425`)이 `notification_channel_connections` 행을 만들거나 갱신한다. `verified=false`, `status="pending"`, 새 코드와 만료 시각을 쓴다. 그 뒤 `send_telegram_verification_code`(`svc/notification:1035`)가 그 `chat_id`로 코드를 보낸다. 실패하면 `status="delivery_failed"`로 바꾼다.
- 부수 효과: 채널 행 쓰기. Telegram API 호출. 기존에 인증된 Telegram 채널도 미인증으로 되돌린다. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:MyPage:217`. `FE:NotificationsSettings:78`은 `chat_id` 없이 `{}`를 보내므로 422가 난다. 다만 이 페이지는 라우트가 없다.
- 관련 ID: N-02(chat_id 소유 증명. 코드를 응답으로 주던 부분은 분석 이후 수정됨), N-03(동기 urlopen).

### 10.5 POST `/api/notifications/channels/telegram/verify`

- 위치: [api/notifications.py:134](../../backend/app/api/notifications.py#L134) `verify_telegram`
- 인증: `require_notification_access`.
- 요청 body `TelegramVerifyRequest`: `code` 4~40자.
- 응답 `NotificationChannelResponse`(인증된 채널).
- 오류: 400은 `Verification code was not requested.`, `Invalid verification code.`, `Verification code expired.`, `Verification destination is missing.`일 때다. 401, 403, 422도 있다.
- 호출 흐름: `verify_channel`(`svc/notification:471`)이 코드와 만료를 확인하고 `verified=true`, `status="verified"`로 바꾸고 코드를 지운다. 그 뒤 `send_welcome_notification_for_channel(channel="telegram")`(`svc/notification:662`)을 부른다.
- 부수 효과: 채널 행 UPDATE. 틀린 코드면 `invalid_code`, 만료면 `expired`를 commit한다. 처음 인증이면 `notification_events`에 `welcome` 이벤트를 만들고 바로 Telegram으로 보낸다. 환영 메시지가 실패해도 200이다. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:MyPage:231`.
- 관련 ID: N-02, N-03.

### 10.6 DELETE `/api/notifications/channels/telegram`

- 위치: [api/notifications.py:162](../../backend/app/api/notifications.py#L162) `disconnect_telegram`
- 인증: `get_current_user`(등급 무관).
- 응답: 204. 행이 없어도 204다.
- 오류: 401.
- 호출 흐름: `delete_channel(channel="telegram")`(`svc/notification:511`).
- 부수 효과: `notification_channel_connections` DELETE. 이미 쌓인 pending 이벤트는 지우지 않는다. 발송 시 채널이 없으므로 `failed`가 된다(`svc/notification:996-1002`). AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:MyPage:243`.
- 관련 ID: 없음.

### 10.7 POST `/api/notifications/channels/email/verify`

- 위치: [api/notifications.py:170](../../backend/app/api/notifications.py#L170) `request_email_verification`
- 인증: `require_notification_access`.
- 요청 body `EmailVerifyRequest`: `email: EmailStr | None`. 비면 계정 이메일을 쓴다. 소문자로 바꾼다.
- 응답 `ChannelConnectResponse`: `channel="email"`, `verification_code=null`, `verification_expires_at`, `message`.
- 오류:
  - 429는 60초 안에 다시 요청했을 때다.
  - 503 `Gmail verification code delivery failed. {error}`는 Gmail 설정이 없거나 API가 실패했을 때다.
  - 401, 403, 422.
- 호출 흐름: `create_channel_verification(channel="email")` → `send_email_verification_code`(`svc/notification:1076`) → `_send_gmail_message`. Gmail은 refresh token으로 access token을 받은 뒤 보낸다(`svc/notification:1148`).
- 부수 효과: 채널 행 쓰기. Gmail API 호출. 기존 인증 상태를 되돌린다. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:MyPage:253`.
- 관련 ID: N-06(주소 제한 없음. 사용자·채널당 60초 쿨다운은 분석 이후 추가됨), N-03.

### 10.8 POST `/api/notifications/channels/email/confirm`

- 위치: [api/notifications.py:197](../../backend/app/api/notifications.py#L197) `confirm_email`
- 인증: `require_notification_access`.
- 요청 body `EmailConfirmRequest`: `code` 4~40자, `email: EmailStr | None`.
- 응답 `NotificationChannelResponse`.
- 오류: 10.5의 400 메시지에 `Verification code was issued for a different destination.`이 더해진다. 이 400은 `email`이 코드를 보낸 주소와 다를 때다. 401, 403, 422도 있다.
- 호출 흐름: `verify_channel(channel="email", destination=...)` → `send_welcome_notification_for_channel(channel="email")`.
- 부수 효과: 10.5와 같다. 환영 메일은 `welcome:{user_id}:email` dedupe 키를 쓰므로 가입 때 이미 보냈으면 다시 보내지 않는다. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:MyPage:268`.
- 관련 ID: N-01(확인 요청 주소를 저장하던 문제. 분석 이후 수정됨).

### 10.9 DELETE `/api/notifications/channels/email`

- 위치: [api/notifications.py:227](../../backend/app/api/notifications.py#L227) `disconnect_email`
- 인증: `get_current_user`.
- 응답: 204.
- 오류: 401.
- 호출 흐름: `delete_channel(channel="email")`.
- 부수 효과: `notification_channel_connections` DELETE. AI 리포트 생성 없음.
- 상태: 완성.
- 프론트: `FE:MyPage:283`.
- 관련 ID: 없음.

### 10.10 GET `/api/notifications/history`

- 위치: [api/notifications.py:235](../../backend/app/api/notifications.py#L235) `get_history`
- 인증: `get_current_user`.
- 요청 query: `limit: int`, 1~100, 기본 50.
- 응답 `list[NotificationHistoryResponse]`: `id`, `ticker`, `event_type`, `severity`, `title`, `body`, `channel`, `status`, `error_message`, `created_at`, `sent_at`. 최신순이다.
- 오류: 401, 422.
- 호출 흐름: `list_history`(`svc/notification:526`) → `notification_events` SELECT.
- 부수 효과: 없음. AI 리포트 생성 없음.
- 상태: 죽은 경로. 유일한 호출자 `NotificationsSettings.jsx`가 라우트에 연결되어 있지 않다.
- 프론트: `FE:NotificationsSettings:42`(라우트 없음).
- 관련 ID: N-13, F-13.

### 10.11 POST `/api/notifications/test`

- 위치: [api/notifications.py:244](../../backend/app/api/notifications.py#L244) `send_test_notification`
- 인증: `require_notification_access`.
- 요청 body `NotificationTestRequest`: `ticker` ≤80자(비면 `"TEST"`), `message` ≤500자.
- 응답 `NotificationTestResponse`: `created_events`, `sent_events`, `failed_events`, `message`, `delivery_status`. `delivery_status`는 `get_delivery_configuration_status()`(`svc/notification:84`)의 결과다. 스케줄러 상태, Gmail·Telegram 설정 여부, 빠진 설정 키 이름을 담고 값은 담지 않는다.
- 오류: 401, 403, 422.
- 호출 흐름: `create_test_notification`(`svc/notification:637`).
  1. `_active_channels`로 `in_app`과, 권한이 있고 인증되고 켜진 외부 채널을 고른다.
  2. `create_notification_events`가 채널마다 `event_type="test"` 이벤트를 만든다. `in_app`은 바로 `sent`, 외부 채널은 `pending`이다.
  3. `send_pending_notifications(limit=20)`을 부른다. 이 함수는 사용자로 거르지 않는다. 그래서 다른 사용자의 pending 이벤트도 이 요청 안에서 보낸다.
- 부수 효과: `notification_events` INSERT. 전역 pending 큐 최대 20건 발송. 외부 API 호출. AI 리포트 생성 없음.
- 상태: 죽은 경로. 라우팅된 화면이 부르지 않는다. 백엔드 동작은 끝까지 수행한다.
- 프론트: `FE:NotificationsSettings:132`(라우트 없음).
- 관련 ID: N-04(잠금 없는 중복 발송), N-05(전역 큐 처리), N-03(이벤트 루프 블로킹), N-13.

---

## 05-API-명세서.md에서 지금 틀린 설명

[05-API-명세서.md](../deliverables/05-API-명세서.md)의 한 줄 설명 중 현재 코드와 맞지 않는 항목이다. 이 문서는 그 파일을 고치지 않았다.

| 엔드포인트 | 명세서 설명 | 현재 동작 |
|---|---|---|
| POST `/api/ai/generate/{ticker}` | "운영 한정. 리포트 생성" | 누구에게나 항상 403이다. 리포트를 생성하는 경로가 아니다. |
| POST `/api/billing/toss/billing-key` | "Toss 빌링키 등록 → 구독 활성화" | 검사 통과 후 항상 501이다. 빌링키를 발급하지 않고 구독도 활성화하지 않는다. |
| POST `/api/billing/webhook` | 인증 "서명검증" | mock만 HMAC을 검증한다. Toss 웹훅은 검증 없이 저장하고 구독을 바꾸지 않는다. |
| POST `/api/billing/checkout` | "결제(빌링) 인텐트 생성" | mock에서는 결제 없이 구독을 바로 활성화한다. toss에서만 intent를 만든다. 공급자 미설정이면 503이다. |
| GET `/api/billing/checkout/{intent_id}` | "인텐트 상태 조회" | 상태가 아니라 Toss 카드 인증 창 파라미터(`client_key`, `customer_key`, 금액 등)를 반환한다. toss 공급자에서만 동작한다. |
| GET `/api/market/history/{ticker}?period=` | "기간별 히스토리" | live 9종 밖 티커는 mock 시계열을 반환한다. 프론트가 부르지 않는다. |
| GET `/api/market/latest-context/{ticker}` | "티커 최신 컨텍스트" | live 9종 밖 티커는 mock 뉴스·일정을 반환한다. |
| 5.7 알림 각주 | "알림 기능은 PLUS 이상 entitlement에서 동작" | PLUS 이상이 필요한 것은 채널 연결·확인 4개와 `/test`, 그리고 외부 채널을 켜는 PUT뿐이다. 설정 조회, 채널 목록, 이력, 채널 해제는 로그인만 요구한다. |
| 5.5 DELETE 댓글 | 표에 응답 코드 없음. 5.10은 삭제를 204로 적음 | 댓글 삭제는 200 `{"message": "삭제 완료"}`다. 204는 즐겨찾기·채널 삭제만이다. |
| 5.10 공통 에러 규약 | 200·201·204·401·403·404·422만 나열 | 400(검증·중복 신고), 409(닉네임), 429(인증 코드 재요청), 501(billing-key), 503(공급자·발송 실패, DB 확인)도 쓴다. 201을 반환하는 엔드포인트는 없다. |
