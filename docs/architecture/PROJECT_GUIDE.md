# AI-Invest 프로젝트 가이드

- 기준: 2026-12-19 작업 트리(커밋 `616ca96` 위의 미커밋 변경 포함)
- 용도: 기능을 추가하거나 바꾸거나 마무리할 때 여는 작업 문서다. 어디를 고쳐야 하는지 찾는 데 쓴다.
- 이 문서가 다루지 않는 것은 아래 문서에 있다.
  - 전체 요약 지도: [CODE_UNDERSTANDING.md](CODE_UNDERSTANDING.md)
  - 함수별 문제와 개선 우선순위(문제 ID `C-`, `M-`, `R-`, `H-`, `N-`, `B-`, `F-`): [FUNCTION_LEVEL_ANALYSIS.md](FUNCTION_LEVEL_ANALYSIS.md)
  - 엔드포인트별 요청·응답: [API_REFERENCE.md](API_REFERENCE.md)
- 표기
  - 근거는 `파일:줄`로 단다. 백엔드 경로는 `backend/app/` 아래, 프론트엔드 경로는 `frontend/src/` 아래를 기준으로 줄인다.
  - **[죽은 코드]** 는 앱과 테스트 어디에서도 부르지 않는 코드다.
  - **[테스트 전용]** 은 테스트만 부르는 코드다.
  - 줄 번호는 위 기준 시점의 값이다. 코드를 고치면 어긋난다.

---

## 1. 한 장 요약

### 1.1 제품이 하는 일

- 지수, 미국·한국 주식, 채권, 원자재, 환율, 암호화폐의 시세와 뉴스를 보여 준다.
- 스케줄러가 정해진 자산에 대해 LangGraph로 AI 투자 리포트를 만들어 DB에 저장한다. 사용자는 저장된 리포트만 읽는다.
- Google 로그인, 닉네임, 즐겨찾기, 자산별 댓글·좋아요·신고가 있다.
- 구독 등급은 FREE, PLUS, PRO다. PLUS 이상은 리포트와 외부 알림을 쓴다. PRO는 챗봇도 쓴다.
- 알림은 in-app, Telegram, Gmail 세 채널이다. 정시 다이제스트를 보낸다.

### 1.2 실행 구조

```
브라우저 (React + Vite SPA)
  │  axios apiClient, Authorization: Bearer <JWT>  (토큰은 localStorage)
  ▼
FastAPI 프로세스 1개 (backend/app/main.py)
  ├─ 라우터: auth, profile, favorites, community, chat, billing, notifications
  ├─ main.py 직접 라우트: /health, /db-check, /api/market/*, /api/reports/{ticker}, /api/ai/generate/{ticker}
  ├─ APScheduler (같은 프로세스, 같은 이벤트 루프)
  │    ├─ update_prices_task      매 MARKET_PRICES_REFRESH_MINUTES분
  │    ├─ update_news_task        매 MARKET_NEWS_REFRESH_MINUTES분
  │    ├─ generate_daily_reports  기동 60초 뒤, 이후 매 REPORT_SCHEDULER_INTERVAL_HOURS시간
  │    ├─ notification_digest_*   NOTIFICATION_DIGEST_SEND_TIMES (cron)
  │    └─ notification_delivery   매 NOTIFICATION_DELIVERY_INTERVAL_MINUTES분
  ├─ 메모리 캐시
  │    ├─ core/cache.py market_cache  (prices, news, latest_context)
  │    └─ services/price_providers.py 모듈 전역 dict (snapshot, history, profile, failed-call)
  └─ LangGraph 리포트 파이프라인 (services/graph/, 동기 노드)
  │
  ├─ PostgreSQL (SQLAlchemy async, asyncpg)
  └─ 외부: Finnhub, FMP, CoinGecko, FRED, ECOS, data.go.kr, open.er-api, 네이버 검색,
          DuckDuckGo, OpenAI, Google OAuth, Gmail API, Telegram Bot API, Toss Payments
```

### 1.3 관심사별 위치

| 관심사 | 위치 |
|---|---|
| 앱 조립, 스케줄러, 시장·리포트 라우트, 스키마 점검 | `main.py` |
| 환경 변수 | `core/config.py` (`Settings`, `settings`) |
| JWT 발급 | `core/security.py` |
| JWT 검증, 권한 검사 | `api/deps.py` |
| 시장 데이터 캐시 | `core/cache.py`, `services/price_providers.py` |
| 시세·뉴스 수집 | `services/market_service.py`, `services/price_providers.py`, `services/macro_service.py` |
| live 티커와 mock 데이터 | `services/demo_market_data.py` |
| 리포트 생성 오케스트레이션 | `services/ai_service.py` |
| 리포트 그래프 | `services/graph/` (`graph.py`, `nodes.py`, `state.py`, `tools.py`, `llm.py`) |
| 챗봇 | `api/chat.py`, `services/chat_service.py`, `chat_tools.py`, `chat_llm.py`, `chat_grounding.py` |
| 구독 권한 | `services/subscription_service.py` |
| 결제 | `api/billing.py`, `services/payment_service.py` |
| 알림 | `api/notifications.py`, `services/notification_service.py` |
| 즐겨찾기, 프로필, 커뮤니티 | `api/favorites.py` + `services/favorite_service.py`, `api/profile.py` + `services/profile_service.py`, `api/community.py` |
| ORM 모델, 요청·응답 스키마 | `models.py`, `schemas.py` |
| DB 마이그레이션 | `backend/alembic/versions/` |
| 프론트 라우트 | `frontend/src/App.jsx` |
| 프론트 상태 | `frontend/src/store/` (Zustand) |
| 백엔드 테스트 | `backend/tests/` (pytest, `httpx.AsyncClient` + `dependency_overrides`, SQLite) |

---

## 2. 요청 하나의 일생

### 2.1 자산 상세 화면 열기 (`/detail/NVDA`)

1. `App.jsx:82`가 `/detail/:ticker`를 `AssetDetail`에 연결한다.
2. 앱이 처음 뜰 때 토큰이 있으면 `App.jsx:44-63`이 세 요청을 보낸다.
   - `subscriptionStore.fetchMe` 가 `GET /api/billing/me`를 부른다. 결과의 `entitlements.can_view_reports`가 리포트 요청 여부를 정한다.
   - `favoriteStore.syncWithServer` 가 즐겨찾기를 맞춘다.
   - `GET /api/profile/me` 결과로 `authStore.updateUser`를 부른다.
3. `AssetDetail.jsx:88-90`의 effect가 `fetchLatestContext(false)`(`AssetDetail.jsx:66-86`)를 부른다.
   - 요청은 `GET /api/market/latest-context/NVDA`다.
   - `main.py:394-399`가 경로를 `^[A-Za-z0-9.^=\-]+$`, 20자 이하로 검사한 뒤 `market_service.fetch_latest_asset_context`를 부른다.
   - `market_service.py:248-285`는 다음 순서로 처리한다.
     1. `market_cache["latest_context"][ticker]`가 `MARKET_LATEST_CONTEXT_TTL_MINUTES` 안이면 그대로 돌려준다.
     2. `force_refresh=true`여도 직전 조회가 300초 안이면 캐시를 돌려준다.
     3. live 티커가 아니면 `demo_market_data.mock_latest_context`를 돌려주고 캐시하지 않는다.
     4. live 티커면 `price_providers.fetch_latest_provider_context`(`price_providers.py:1557`)를 8초 제한으로 부른다. 이 함수는 `fetch_market_news_items`와 `fetch_finnhub_earnings_events`를 부른다.
     5. 실패하면 `source_status`에 `failed: <error_label>`을 넣는다. 결과는 캐시에 쓴다.
4. `AssetDetail.jsx:92-156`의 effect가 `fetchData`를 실행한다.
   1. `GET /api/market/prices`를 부른다. `main.py:384-386`은 `market_cache["prices"]`를 그대로 돌려준다. 외부 호출은 없다. 화면은 그룹을 돌며 `symbol`이 티커와 같은 항목을 찾는다(`AssetDetail.jsx:95-109`).
   2. 토큰이 있고 `can_view_reports`가 참이면 `GET /api/reports/NVDA`를 부른다(`AssetDetail.jsx:111-145`).
      - `main.py:498-524`의 `get_latest_report`가 `require_report_access`(`api/deps.py:74`)를 먼저 통과해야 한다.
      - `require_report_access`는 `get_current_user`(JWT 검증과 `users` 조회)와 `subscription_service.get_user_entitlements`(`subscriptions` 조회)를 부른다.
      - 통과하면 `ai_reports`를 `assets`와 조인해 최신 1건을 읽는다. 본문은 `redact_secrets`를 거친다. `metadata`는 항상 `{}`다.
      - 404이면 화면은 "예약 생성 대기" 상태를 만든다. 403이면 Paywall을 보인다.
      - 리포트를 생성하는 호출은 이 경로 어디에도 없다.
   3. `fetchComments`(`AssetDetail.jsx:57-64`)가 `GET /api/community/NVDA/comments`를 부른다. `api/community.py:149-176`이 `_resolve_asset`으로 `assets` 행을 찾는다. 행이 없으면 빈 목록이다. 행이 있으면 `comments`, `users`, `comment_likes`, `comment_reports`를 조인해 집계한다.
5. 시세 캐시는 요청이 채우지 않는다. 스케줄러의 `update_prices_task`(`market_service.py:412-423`)가 5분마다 채운다. 기동 직후에는 `ENABLE_MARKET_WARMUP`이 켜져 있으면 `main.py:172-184`가 백그라운드로 한 번 채운다. 그 전까지 `/api/market/prices`는 `{}`다.
6. 프론트엔드는 `/api/market/history/{ticker}`를 부르지 않는다. 이 라우트(`main.py:402-472`)는 테스트만 부른다.

### 2.2 스케줄 AI 리포트 실행

1. 기동 시 `ENABLE_SCHEDULER`와 `ENABLE_AI_REPORT_GENERATION`이 둘 다 참이면 `main.py:210-232`가 `generate_daily_reports` 잡을 등록한다. 첫 실행은 `REPORT_SCHEDULER_STARTUP_DELAY_SECONDS` 뒤다. 이후 `REPORT_SCHEDULER_INTERVAL_HOURS`마다 돈다. `max_instances=1`이다.
2. `ai_service.generate_daily_reports`(`ai_service.py:944`)가 시작한다.
   1. 쿨다운 기준 시각을 `datetime.now()`로 계산한다(`ai_service.py:951`). 로컬 시각이다. 함정 7.2를 본다.
   2. `AsyncSessionLocal()` 세션 하나를 연다. 모든 티커가 이 세션을 같이 쓴다.
   3. `ensure_scheduled_report_assets`(`ai_service.py:277`)가 `REPORT_SCHEDULER_TARGET_TICKERS`의 티커마다 `assets` 행을 만들거나 이름·카테고리를 갱신하고 커밋한다.
   4. 티커마다 `ai_reports`에 쿨다운 안의 행이 있으면 건너뛴다(`ai_service.py:972-982`).
   5. `generate_report_for_ticker`(`ai_service.py:986`)를 부른다. 성공 후 10초 쉰다. 한 번에 최대 `REPORT_SCHEDULER_MAX_REPORTS_PER_RUN`건 만든다.
   6. 실패 유형별로 롤백하고 로그만 남긴다(`ai_service.py:992-1020`). 실패는 DB에 기록되지 않는다.
3. `generate_report_for_ticker`(`ai_service.py:772-941`)는 다음 순서로 일한다.
   1. `market_cache`에서 시세와 뉴스를 찾는다(`ai_service.py:780-781`). 시세가 없으면 `market_service.ensure_price_cache_for_ticker`로 그 티커만 채운다(`ai_service.py:784`). 그래도 없으면 `ValueError`다.
   2. `fetch_latest_asset_context`로 최신 뉴스·이벤트를 받고 캐시 뉴스와 합친다(`ai_service.py:790-791`).
   3. 직전 리포트 본문을 읽는다(`ai_service.py:793-801`). writer 프롬프트에 들어간다.
   4. `_build_report_facts`가 자산군별 필수·선택 팩트 표(`ASSET_FACT_REQUIREMENTS`)를 채운다. `_grade_report_readiness`가 등급을 매긴다(`ai_service.py:803-805`). `blocked`이면 `ReportReadinessError`를 던진다(`ai_service.py:837`). LLM은 부르지 않는다.
   5. `initial_state`(`ai_service.py:839-878`)를 만들고 `graph_app.ainvoke`를 부른다(`ai_service.py:881`).
4. 그래프(`services/graph/graph.py`)는 다음 순서로 노드를 돈다.

   ```
   START ─┬─ financial_agent ─┐
          ├─ news_agent ──────┼─ synthesizer_node ─┬─ bull_agent_node ──┐
          └─ macro_agent ─────┘                    ├─ bear_agent_node ──┼─ research_packet_node ─ writer_node
                                                   └─ risk_officer_node ┘
   writer_node ─ report_format_validator_node ─(route_format_check)─ fact_checker_node
               ─(route_fact_check)─ qualitative_claim_checker_node
               ─(route_qualitative_check)─ evaluator_node ─(route_evaluation)─ END
                                          └─ evaluator_bypass_node ─ END   (ENABLE_REPORT_EVALUATOR=false)
   게이트가 실패하면 writer_node로 돌아간다. revision_count >= REPORT_MAX_REVISIONS이면 END로 간다.
   ```

   - LLM을 부르는 노드: `financial_agent`, `news_agent`, `macro_agent`(ReAct 에이전트 `_run_research_agent`, `nodes.py:156`, 도구는 `tools.py`의 `search_tool`, `calculator_tool`), `synthesizer_node`(구조화 출력 `StructuredFacts`), `writer_node`, `evaluator_node`(구조화 출력 `EvaluationResult`).
   - LLM을 부르지 않는 노드: `bull_agent_node`, `bear_agent_node`, `risk_officer_node`, `research_packet_node`, 세 게이트 노드, `evaluator_bypass_node`.
   - 노드는 동기 함수다. 비동기 공급자 호출은 `_run_async`(`nodes.py:145`)로 감싼다.
   - 게이트 노드는 실패할 때 `revision_count`를 1 올리고 `feedback`에 사유를 붙인다(`nodes.py:987-1001`, `1021-1035`, `1054-1068`). `evaluator_node`는 통과해도 올린다(`nodes.py:1140`).
5. 그래프가 끝나면 `_build_generation_metadata`(`ai_service.py:673`)가 메타데이터를 만든다. `quality_status`는 `is_pass`가 참이면 `"pass"`다.
6. `is_pass`가 거짓이면 `_attempt_numeric_sanitization_fallback`(`ai_service.py:727`)을 시도한다. 포맷은 통과하고 숫자 게이트만 실패한 경우에 근거 없는 숫자를 `(수치 미확인)`으로 바꾸고 결정적 게이트 3개를 다시 검사한다. 통과하면 `is_pass=True`로 저장한다. 이 경로는 LLM 편집장을 거치지 않는다(R-01). 실패하면 `ReportQualityError`다(`ai_service.py:899`).
7. `assets` 행을 찾고 `AIReport` 행을 만들어 커밋한다(`ai_service.py:909-939`). 저장 컬럼은 4절 `ai_reports`를 본다.

### 2.3 알림: 이벤트 생성부터 Telegram·Gmail 발송까지

알림 이벤트를 만드는 경로는 네 개다. 가격 변동·뉴스·새 리포트 평가(`evaluate_notifications`)는 스케줄러에 등록되어 있지 않다(N-07).

| 경로 | 시작점 | 이벤트 생성 함수 |
|---|---|---|
| 정시 다이제스트 | `main.py:244-261` cron 잡 | `create_scheduled_digest_notifications` (`notification_service.py:720`) |
| 테스트 알림 | `POST /api/notifications/test` (`api/notifications.py:245`) | `create_test_notification` (`notification_service.py:637`) |
| 채널 연결 환영 | `verify_telegram`, `confirm_email` (`api/notifications.py:135`, `198`) | `send_welcome_notification_for_channel` (`notification_service.py:662`) |
| 가입 환영 메일 | `login_with_google` (`api/auth.py:126` 부근) | `send_welcome_notification_for_channel` |

다이제스트 경로를 따라간다.

1. 기동 시 `ENABLE_SCHEDULER`와 `ENABLE_NOTIFICATION_SCHEDULER`가 둘 다 참이면 `main.py:273-287`이 `NOTIFICATION_DIGEST_SEND_TIMES`의 시각마다 cron 잡을 `NOTIFICATION_TIMEZONE` 기준으로 등록한다. `main.py:288-296`이 발송 잡을 등록한다. `ENABLE_NOTIFICATION_SCHEDULER` 기본값은 `False`다.
2. `run_notification_digest_job`(`main.py:244`)이 `get_db()`로 세션을 얻고 `create_scheduled_digest_notifications`를 부른다.
3. `create_scheduled_digest_notifications`(`notification_service.py:720-783`)는 다음 순서로 일한다.
   1. `user_favorite_assets` 전체를 사용자별로 묶는다.
   2. 사용자마다 `get_or_create_preferences`로 `notification_preferences` 행을 얻는다.
   3. `_active_channels`(`notification_service.py:541`)로 채널을 고른다. 기본은 `in_app`이다. `build_entitlements(...).can_use_notifications`가 참이고 `notification_channel_connections`에 인증된 연결이 있고 해당 `*_enabled`가 참일 때만 `telegram`, `email`을 더한다. 다이제스트는 이 중 `telegram`, `email`만 남긴다.
   4. `_build_digest_notification_body`로 본문을 만든다. 시세는 `market_cache`에서 읽는다.
   5. `create_notification_events`(`notification_service.py:591`)가 채널마다 `(user_id, dedupe_key, channel)`이 없을 때만 `notification_events` 행을 만든다. `dedupe_key`는 `digest:{user_id}:{날짜}:{HHMM}`이다. `in_app`은 바로 `sent`, 나머지는 `pending`이다. 사용자마다 커밋한다.
4. 같은 잡이 이어서 `send_pending_notifications`를 부른다. 1분 발송 잡(`main.py:263-271`)도 같은 함수를 부른다.
5. `send_pending_notifications`(`notification_service.py:973-1028`)는 다음 순서로 일한다.
   1. `status="pending"`이고 채널이 `telegram`, `email`이고 `next_attempt_at`이 지난 행을 오래된 순으로 최대 50건 읽는다. 잠금은 없다(N-04).
   2. 행마다 인증된 채널 연결을 찾는다. 없으면 바로 `failed`다.
   3. `telegram`이면 `_send_telegram`(`notification_service.py:1031`)이 `_normalize_app_links`로 본문의 localhost 링크를 `FRONTEND_BASE_URL`로 바꾼 뒤 `_send_telegram_text`(`notification_service.py:1054`)로 `https://api.telegram.org/bot<token>/sendMessage`에 POST한다.
   4. `email`이면 `_send_email`(`notification_service.py:1103`)이 `_send_gmail_message`(`notification_service.py:1107`)를 부른다. 이 함수는 `_refresh_gmail_access_token`으로 OAuth 토큰을 받은 뒤 Gmail `messages/send`에 POST한다.
   5. 두 발송 모두 동기 `urllib.request.urlopen`(timeout 8초)이다. 이벤트 루프를 막는다(N-03).
   6. 성공이면 `sent`와 `sent_at`을 쓴다. 실패면 `attempts`를 올리고 `next_attempt_at = now + 2^attempts분`으로 미룬다. `attempts`가 3이 되면 `failed`다.
   7. 배치 끝에 한 번 커밋한다.

---

## 3. 모듈 지도

각 모듈은 목적, 의존, 호출자, 공개 함수 순서로 적는다. 밑줄로 시작하는 내부 함수는 묶어서 한 줄로 적는다.

### 3.1 진입점과 코어

#### `main.py`

- 목적: FastAPI 앱을 만들고 라우터를 붙인다. lifespan에서 스키마 점검, 캐시 워밍업, 스케줄러 등록을 한다. 시장·리포트 라우트를 직접 정의한다.
- 의존: `core/*`, `db/session.py`, `models.py`, `services/ai_service.py`, `market_service.py`, `demo_market_data.py`, `notification_service.py`, `price_providers.py`, `macro_service.py`, `api/*`.
- 호출자: uvicorn (`uvicorn app.main:app`), 테스트.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `REQUIRED_TABLES`, `REQUIRED_AI_REPORT_COLUMNS`, `REQUIRED_USER_COLUMNS` | 상수 집합 | bootstrap을 끈 기동에서 반드시 있어야 하는 테이블과 컬럼 |
| `ensure_ai_report_metadata_columns` | `async (conn) -> None` | `ai_reports`에 품질 메타 컬럼을 `ADD COLUMN IF NOT EXISTS`로 붙인다 |
| `ensure_user_profile_columns` | `async (conn) -> None` | `users.nickname_confirmed_at`을 붙인다 |
| `get_schema_gaps` | `(sync_conn) -> list[str]` | 위 상수와 실제 DB를 비교해 빠진 항목을 돌려준다 |
| `verify_database_schema` | `async (conn) -> None` | 빠진 항목이 있으면 `RuntimeError`로 기동을 멈춘다 |
| `prepare_database_on_startup` | `async () -> None` | bootstrap이 켜지면 `create_all`과 ALTER를 하고 실패는 경고만 남긴다. 꺼지면 `verify_database_schema`를 부른다 |
| `lifespan` | `async (app)` | 위 함수, 워밍업 태스크, APScheduler 잡 5종을 등록하고 종료 시 정리한다 |
| `health_check` | `GET /health` | 프로세스 생존만 응답한다 |
| `db_check` | `GET /db-check` | `SELECT 1` 결과만 응답한다 |
| `get_market_prices`, `get_market_news` | `GET /api/market/prices`, `/news` | `market_cache`를 그대로 돌려준다 |
| `get_latest_market_context` | `GET /api/market/latest-context/{ticker}` | `fetch_latest_asset_context`를 부른다 |
| `get_market_history` | `GET /api/market/history/{ticker}` | 비 live면 mock, 한국·미국 채권은 macro 함수, 나머지는 `fetch_market_history`. 프론트 호출자 없음 |
| `ensure_report_generation_allowed` | `(user) -> None` | 항상 403을 던진다 |
| `generate_report` | `POST /api/ai/generate/{ticker}` | 항상 403. **[죽은 코드]** 성격(C-11) |
| `report_metadata_payload` | `(report) -> dict` | 항상 `{}` (C-11) |
| `get_latest_report` | `GET /api/reports/{ticker}` | PLUS 이상만. 최신 저장 리포트 1건 |

#### `core/config.py`

- 목적: 환경 변수를 `Settings`로 읽고 검증한다. 모듈 전역 `settings`를 만든다. 루트 `.env`를 읽는다(`ROOT_ENV_FILE`).
- 의존: `pydantic_settings`.
- 호출자: 거의 모든 모듈.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `normalize_database_url` | `(value: str) -> str` | 따옴표 제거, `postgres://`를 `postgresql+asyncpg://`로 바꾼다, `sslmode`를 `ssl`로 옮긴다 |
| `build_asyncpg_connect_args` | `(database_url, prepared_statement_cache_size) -> dict` | asyncpg `connect_args`를 만든다 |
| `Settings` | `BaseSettings` | 필드 목록은 5절. 검증기 `resolve_database_url`, `resolve_secret_key`, 최소값 보정 검증기들 |
| `Settings.cors_origins` | `() -> list[str]` | `BACKEND_CORS_ORIGINS`를 쪼갠다. `ENVIRONMENT == "development"`면 `LOCAL_CORS_ORIGINS`를 앞에 더한다 |
| `Settings.database_connect_args` | `() -> dict` | `build_asyncpg_connect_args` 결과 |
| `Settings.database_url_diagnostics` | `() -> dict` | source, scheme, host, port. 로그에만 쓴다 |
| `settings` | `Settings()` | 전역 인스턴스. import 시점에 검증한다. 필수 값이 없으면 import가 실패한다 |

#### `core/cache.py`

- 목적: 프로세스 메모리 dict `market_cache` 하나를 둔다. 키는 `prices`, `news`, `latest_context`, `last_updated`다.
- 쓰는 곳: `market_service.py`(쓰기), `main.py`, `ai_service.py`, `chat_tools.py`, `chat_grounding.py`, `notification_service.py`, `api/community.py`(읽기).

#### `core/clock.py`

- `utcnow() -> datetime`: 시간대 없는(naive) UTC 현재 시각. 모델 기본값과 구독·알림·결제·프로필 서비스가 쓴다.

#### `core/security.py`

- `create_access_token(data: dict) -> str`: `exp`를 더해 `SECRET_KEY`, `ALGORITHM`으로 JWT를 서명한다. 호출자는 `api/auth.py`뿐이다.

#### `core/log_sanitizer.py`

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `error_label` | `(exc) -> str` | 응답·프롬프트에 실어도 되는 분류값(`HTTP 402`, `timeout`, 예외 클래스명) |
| `redact_secrets` | `(value, extra_secrets=None) -> str` | 쿼리 문자열의 키·토큰 값과 넘긴 리터럴 시크릿을 `***`로 바꾼다 |

#### `db/session.py`, `db/base.py`

| 이름 | 하는 일 |
|---|---|
| `engine` | `settings.DATABASE_URL`로 만든 async 엔진 |
| `AsyncSessionLocal` | 세션 팩토리. `expire_on_commit=False`, `autoflush=False`. `ai_service`가 직접 쓴다 |
| `get_db()` | FastAPI 의존성용 세션 제너레이터. 스케줄러 잡도 `async for db in get_db()`로 쓴다 |
| `Base` | `DeclarativeBase`. `models.py`와 `alembic/env.py`가 쓴다 |

### 3.2 모델과 스키마

#### `models.py`

- 목적: ORM 모델 15개와 `AssetCategory` enum을 정의한다. 테이블별 설명은 4절에 있다.
- `get_kst_now() -> datetime`: KST aware 시각. `Comment.created_at`, `CommentReport.created_at` 기본값에만 쓴다.
- `AssetCategory`: `INDEX`, `BOND_US`, `BOND_KR`, `STOCK_US`, `STOCK_KR`, `COMMODITY`, `CRYPTO`.
- `NotificationRule`: 읽고 쓰는 코드가 없다. **[죽은 코드]** (C-13, N-13).

#### `schemas.py`

- 목적: Pydantic 요청·응답 계약. 라우터가 `response_model`과 요청 본문으로 쓴다.

| 묶음 | 클래스 | 쓰는 곳 |
|---|---|---|
| 인증·프로필 | `GoogleLoginRequest`, `AuthTokenResponse`, `ProfileMeResponse`, `NicknameAvailabilityResponse`, `NicknameUpdateRequest`, `NicknameUpdateResponse` | `api/auth.py`, `api/profile.py` |
| 구독·결제 | `SubscriptionTier`(FREE, PLUS, PRO), `SubscriptionStatus`, `BillingPlanResponse`, `SubscriptionEntitlementsResponse`, `BillingMeResponse`, `BillingCheckoutRequest`, `BillingCheckoutResponse`, `TossBillingIntentResponse`, `TossBillingKeyRequest`, `TossBillingKeyResponse`, `BillingCancelResponse`, `BillingWebhookAckResponse` | `api/billing.py`, `subscription_service.py`, `payment_service.py` |
| 커뮤니티 | `CommentCreate`, `CommentUpdate`, `CommentResponse`(부모 클래스), `CommentResponseWithAuthor` | `api/community.py` |
| 챗봇 | `ChatContext`, `ChatTurn`, `ChatMessageRequest`, `ChatAction`, `ChatCard`, `ChatResponse` | `api/chat.py`, `chat_service.py` |
| 즐겨찾기 | `FavoriteAssetCreate`, `FavoriteAssetResponse`, `FavoriteImportRequest` | `api/favorites.py` |
| 알림 | `NotificationPreferenceResponse`, `NotificationPreferenceUpdate`, `NotificationChannelResponse`, `ChannelConnectResponse`, `TelegramConnectRequest`, `TelegramVerifyRequest`, `EmailVerifyRequest`, `EmailConfirmRequest`, `NotificationHistoryResponse`, `NotificationTestRequest`, `NotificationTestResponse` | `api/notifications.py` |
| 쓰이지 않음 | `UserResponse`, `AssetResponse`, `AIReportResponse` | **[죽은 코드]** |

### 3.3 API 라우터 (`api/`)

엔드포인트별 요청·응답과 상태 코드는 [API_REFERENCE.md](API_REFERENCE.md)를 본다. 여기서는 파일 단위 역할과 의존만 적는다. 모든 라우터는 `main.py:341-347`에서 붙는다.

| 파일 | prefix | 목적 | 권한 의존성 | 부르는 서비스 |
|---|---|---|---|---|
| `deps.py` | 없음 | JWT 검증과 구독 권한 검사 | 아래 표 | `subscription_service.get_user_entitlements` |
| `auth.py` | `/api/auth` | Google ID 토큰 검증, 사용자 생성·연결, JWT 발급, 가입 환영 메일 | 없음 | `core/security.create_access_token`, `notification_service.send_welcome_notification_for_channel` |
| `profile.py` | `/api/profile` | 내 정보, 닉네임 중복 확인, 닉네임 확정 | `get_current_user` | `profile_service`, `notification_service.get_or_create_preferences` |
| `favorites.py` | `/api/favorites` | 즐겨찾기 목록·추가·삭제·로컬 목록 가져오기 | `get_current_user` | `favorite_service` |
| `community.py` | `/api/community` | 댓글 CRUD, 좋아요 토글, 신고 | 조회 없음, 쓰기 `get_current_user` | 없음. 라우트 안에서 직접 SQL |
| `chat.py` | `/api/chat` | 챗봇 메시지 | `require_chatbot_access` | `chat_service.handle_chat_message` |
| `billing.py` | `/api/billing` | 요금제, 내 구독, checkout, Toss intent, 취소, 웹훅 | `get_current_user` (웹훅은 서명 검증) | `subscription_service`, `payment_service` |
| `notifications.py` | `/api/notifications` | 알림 설정, 채널 연결·검증·해제, 이력, 테스트 | 연결·검증·테스트는 `require_notification_access`, 나머지는 `get_current_user` | `notification_service` |

`api/deps.py`의 함수:

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `get_current_user` | `async (token, db) -> User` | Bearer JWT를 풀고 `sub`로 `users`를 조회한다. 실패는 401 |
| `require_report_access` | `async (current_user, db) -> User` | `can_view_reports`가 거짓이면 403. PLUS, PRO |
| `require_chatbot_access` | `async (current_user, db) -> User` | `can_use_chatbot`이 거짓이면 403. PRO |
| `require_notification_access` | `async (current_user, db) -> User` | `can_use_notifications`가 거짓이면 403. PLUS, PRO |
| `get_optional_current_user` | `async (token, db) -> User \| None` | **[죽은 코드]** (H-14) |
| `get_current_entitlements` | `async (current_user, db) -> SubscriptionEntitlements` | **[죽은 코드]** |

라우터 안 내부 함수:

- `auth.py`: `_normalize_nickname`, `_build_unique_nickname`, `_verify_google_credential`(동기 Google 검증, C-02).
- `community.py`: `_resolve_asset`(숫자 id 또는 ticker), `_category_from_cache_group`, `_find_cached_asset_payload`, `_resolve_or_create_asset_for_comment`(첫 댓글 때 캐시에 있는 티커로 `assets` 행을 만든다), `_get_comment_or_404`, `_count_likes`, `_count_reports`, `_comment_response_payload`, `_ensure_comment_profile_complete`.
- `notifications.py`: `_preference_response`, `_create_verification_or_429`.
- `profile.py`: `_profile_complete`, `_preference_payload`.
- `billing.py`: `finalize_toss_billing_key`는 검증 뒤 항상 501이다(B-06).

### 3.4 서비스: 시장 데이터

#### `services/market_service.py`

- 목적: 자산 목록 상수를 두고 `market_cache`를 채운다. 자산 상세의 latest-context를 관리한다.
- 의존: `core/cache.py`, `demo_market_data.py`, `macro_service.py`, `price_providers.py`.
- 호출자: `main.py`(스케줄러, 라우트), `ai_service.py`, `chat_service.py`, `chat_grounding.py`, `chat_tools.py`(상수).

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `INDICES`, `BONDS`, `KR_BONDS`, `COMMODITIES`, `FX`, `CRYPTOS`, `US_TOP10`, `KR_TOP10`, `ALL_ASSETS` | `{라벨: 티커}` | 화면과 챗봇이 아는 자산 목록의 원본 |
| `COMMODITIES_NEWS_SYMBOLS`, `NEWS_ASSETS` | dict | 뉴스 수집 대상. 금·은은 `GC=F`, `SI=F`로 뉴스를 찾는다 |
| `MACRO_ASSETS` 등 `*_ASSETS`, `PRICE_CACHE_ASSET_GROUPS` | `{그룹: {라벨: {ticker, category}}}` | 캐시 그룹 키(`macro`, `us_top10`, `kr_top10`, `bonds`, `commodities`, `cryptos`)와 수집 카테고리 |
| `fetch_asset_data` | `async (ticker, category) -> dict` | 비 live면 mock. 원자재·채권은 macro 함수, 나머지는 `fetch_market_snapshot` |
| `fetch_latest_asset_context` | `async (ticker, *, force_refresh=False) -> dict` | 2.1절 3단계 |
| `ensure_price_cache_for_ticker` | `async (ticker) -> dict \| None` | 리포트가 워밍업보다 먼저 돌 때 한 티커만 캐시에 채운다 |
| `update_prices_task` | `async () -> None` | 6개 그룹을 병렬로 모아 `market_cache["prices"]`를 통째로 바꾼다. 실패한 항목은 직전 값이나 0으로 채운다 |
| `update_news_task` | `async () -> None` | 5개 그룹 뉴스를 모아 `market_cache["news"]`를 바꾼다 |
| `_normalize_payload` | | **[죽은 코드]** |
| 내부 | | `_coerce_normalized_payload`(여기서 `provider_meta`가 버려진다, M-04), `_to_frontend_shape`, `_build_asset_group`, `_latest_context_ttl_seconds`, `_resolve_provider_news_symbol`, `_is_latest_context_fresh`, `_is_latest_context_force_refresh_cooldown`, `_carry_forward_price_payload`, `_collect_prices_group`, `_collect_news_group` |

#### `services/price_providers.py`

- 목적: 외부 시세·뉴스 공급자 호출을 한곳에 모은다. 공급자별 동시성 제한, 실패 쿨다운, TTL 캐시, FMP 일일 예산을 가진다.
- 의존: `httpx`, `settings`, `log_sanitizer`.
- 호출자: `market_service.py`, `macro_service.py`, `main.py`.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `fetch_market_snapshot` | `async (ticker, category=None) -> dict` | 카테고리와 티커로 공급자를 고른다. 미국 주식은 Finnhub, 암호화폐는 CoinGecko, 환율은 open.er-api, 한국 주식·지수는 data.go.kr, `^IXIC`는 FRED, 그 밖의 지수와 원자재는 FMP. 가격 0이면 직전 유효값을 쓴다. 5분 캐시 |
| `fetch_market_history` | `async (ticker, period="1y") -> dict` | 같은 방식으로 이력 공급자를 고른다. 12시간 캐시 |
| `fetch_market_news_items` | `async (ticker, limit=5) -> list` | 미국 주식은 Finnhub 회사 뉴스, 한국 주식은 네이버 검색, 암호화폐·환율·기타는 Finnhub 카테고리 뉴스 |
| `fetch_finnhub_earnings_events` | `async (symbol, limit=8) -> list` | 미국 주식의 최근 30일 실적 일정 |
| `fetch_latest_provider_context` | `async (ticker, limit=8) -> dict` | 뉴스와 이벤트를 묶는다 |
| `fetch_fmp_history`, `fetch_stooq_history`, `fetch_fred_history`, `fetch_data_go_stock_history`, `fetch_data_go_index_history`, `fetch_coingecko_history` | `async (ticker, period="1y") -> dict` | 공급자별 이력. 같은 모듈 안에서만 부른다 |
| 공급자 스냅샷 내부 | | `_fetch_finnhub_stock_snapshot`, `_fetch_coingecko_snapshot`, `_fetch_fx_snapshot`, `_fetch_data_go_snapshot`, `_fetch_fred_snapshot`, `_fetch_fmp_snapshot`, `_fetch_fmp_quote_snapshot`, `_fetch_stooq_snapshot`, 시가총액 `_fetch_fmp_profile_market_cap`, `_fetch_finnhub_profile_market_cap` |
| HTTP·캐시 내부 | | `_get_json`, `_get_text`(공급자 세마포어와 실패 쿨다운), `_provider_semaphore`, `_cache_get`, `_cache_get_stale`, `_cache_set`, `_should_skip_failed_call`, `_mark_failed_call`, `_reserve_fmp_call`(일일 예산), 키 함수 `_finnhub_token`, `_fmp_key` 등 |
| Stooq 경로 | | 기본 설정에서 도달하지 않는다(M-12). `ENABLE_STOOQ_FALLBACK=true`일 때만 일부 쓴다 |
| 모듈 전역 캐시 | `_snapshot_cache`, `_history_cache`, `_profile_cache`, `_failed_call_cache` | `core/cache.py`와 별개인 두 번째 메모리 캐시 |

#### `services/macro_service.py`

- 목적: 채권 금리(미국 FRED, 한국 ECOS)와 원자재 스냅샷을 정규화한다.
- 호출자: `market_service.py`, `main.py`.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `fetch_commodity_data` | `async (ticker) -> dict` | `fetch_market_snapshot(ticker, "COMMODITY")`를 감싼다 |
| `fetch_us_bond_data` | `async (series_id) -> dict` | FRED 이력으로 현재값과 변화율을 만든다 |
| `fetch_us_bond_history` | `async (series_id, limit=30) -> list` | FRED 관측값 목록 |
| `fetch_kr_bond_data` | `async (asset_ticker, *, lookback_days=90, end_date=None) -> dict` | ECOS 국고채 금리 스냅샷 |
| `fetch_kr_bond_history` | `async (asset_ticker, *, lookback_days=90, end_date=None) -> list` | ECOS 국고채 이력 |
| `ALPHA_VANTAGE_API_KEY` | 모듈 상수 | 대입만 하고 쓰지 않는다. **[죽은 코드]** |
| 내부 | | `_normalize_history`, `_format_ecos_date`, `_parse_ecos_history_rows`, `_normalize_kr_bond_item_code`, `_build_ecos_date_range`, `_should_skip_failed_call`, `_mark_failed_call` |

#### `services/demo_market_data.py`

- 목적: `MARKET_LIVE_TICKERS` 밖의 티커에 결정적 가짜 시세·이력·뉴스를 만든다. 무료 공급자 호출 수를 줄이려는 장치다.
- 호출자: `market_service.py`, `main.py`.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `is_live_market_ticker` | `(ticker) -> bool` | 설정 목록에 있으면 참. 값이 `*`이면 모두 참 |
| `mock_price_payload` | `(ticker, category=None) -> dict` | 가짜 현재가·변화율. `provider_meta`를 담지만 `market_service`가 버린다 |
| `mock_history_payload` | `(ticker, period="1y", category=None) -> dict` | 가짜 이력. `provider_meta.provider="demo_mock"` |
| `mock_news_items` | `(ticker, limit=5) -> list` | "demo market update" 한 건 |
| `mock_latest_context` | `(ticker, symbol=None, *, limit=8) -> dict` | `source="demo_mock"` |
| `mock_history_points`, `mock_provider_meta` | | 위 함수의 재료 |

#### `services/external_api_service.py`

- 목적: 리포트 노드용 구조화 팩트를 공급자에서 직접 받는다. `price_providers.py`와 같은 공급자를 따로 구현한 사본이다(M-08).
- 호출자: `graph/nodes.py`.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `fetch_fmp_financials_structured` | `async (ticker) -> dict` | FMP 재무 팩트 (`financial_agent`) |
| `fetch_finnhub_news_structured` | `async (ticker) -> dict` | Finnhub 뉴스 팩트 (`news_agent`) |
| `fetch_coingecko_data_structured` | `async (ticker) -> dict` | CoinGecko 팩트 (`macro_agent`, 암호화폐) |
| `format_provider_facts` | `(payload) -> str` | 팩트 dict를 프롬프트용 문자열로 바꾼다 |
| `fetch_fmp_financials`, `fetch_finnhub_news`, `fetch_coingecko_data` | `async (ticker) -> str` | **[죽은 코드]** |

### 3.5 서비스: AI 리포트

#### `services/ai_service.py`

- 목적: 스케줄 리포트 대상 자산을 정하고, 팩트 준비도를 매기고, 그래프를 돌려 결과를 `ai_reports`에 저장한다.
- 의존: `market_cache`, `market_service`, `graph/graph.py`, `graph/nodes.py`(게이트 함수), `AsyncSessionLocal`.
- 호출자: `main.py`의 리포트 잡뿐이다. 사용자 요청 경로에는 없다.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `SCHEDULED_REPORT_ASSET_CATALOG`, `SCHEDULED_REPORT_TICKER_ALIASES` | dict | 기본 대상 5종의 이름·카테고리와 별칭 |
| `ASSET_FACT_REQUIREMENTS` | dict | 자산군별 필수·선택 팩트 키 |
| `ReportQualityError`, `ReportReadinessError` | `Exception` | 품질 게이트 실패, 준비도 blocked |
| `get_asset_category` | `(ticker) -> AssetCategory` | `market_service` 상수로 카테고리를 정한다. 모르면 `STOCK_US` |
| `ensure_scheduled_report_assets` | `async (db) -> list[Asset]` | 대상 티커의 `assets` 행을 만들거나 고친다 |
| `find_cached_payload` | `(cache_bucket, ticker)` | 캐시 그룹을 돌며 티커를 찾는다 |
| `merge_news_items` | `(*groups) -> list` | 뉴스 목록을 합치고 중복을 뺀다 |
| `generate_report_for_ticker` | `async (ticker, db) -> dict` | 2.2절 3단계 |
| `generate_daily_reports` | `async () -> None` | 2.2절 2단계 |
| 내부 | | `_configured_scheduled_report_tickers`, `_scheduled_report_asset_spec`, `_scheduled_report_jobs`, `_iso_now`, `_parse_iso_datetime`, `_has_positive_value`, `_fact_is_present`, `_build_fact_matrix`, `_fact_matrix_summary`, `_grade_report_readiness`, `_build_report_facts`, `_stringify_summary_item`, `_summary_from_facts`, `_blocked_research_packet`, `_build_generation_metadata`, `_attempt_numeric_sanitization_fallback` |

#### `services/graph/state.py`

- `AgentState(TypedDict)`: 그래프 상태. 입력(`ticker`, `category`, `price_data`, `news_data`, `latest_context`, `report_facts`, `previous_report`), 수집 결과(`*_context`, `*_facts`), 파이프라인 결과(`structured_facts`, `bull_thesis`, `bear_thesis`, `risk_review`, `research_packet`, `draft_report`), 게이트 결과(`*_check_pass`, `*_check_feedback`, `feedback`, `revision_count`, `is_pass`, `evaluator_skipped`), 호환 필드(`analysis_result`, `final_report`, `retry_count`).

#### `services/graph/graph.py`

- 목적: 노드를 엮어 `graph_app`(별칭 `app`)을 컴파일한다. `MemorySaver` 체크포인터를 붙이지만 아무도 읽지 않는다(R-09).
- 호출자: `ai_service.py`, `backend/print_graph.py`.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `route_format_check` | `(state) -> str` | 통과면 `fact_checker_node`, 한도 도달이면 `END`, 아니면 `writer_node` |
| `route_fact_check` | `(state) -> str` | 통과면 `qualitative_claim_checker_node` |
| `route_qualitative_check` | `(state) -> str` | 통과면 `evaluator_node`, 평가기가 꺼져 있으면 `evaluator_bypass_node` |
| `route_evaluation` | `(state) -> str` | `is_pass`거나 한도 도달이면 `END` |
| `workflow`, `graph_app`, `app` | | 그래프 정의와 컴파일 결과 |

#### `services/graph/nodes.py`

- 목적: 그래프 노드와 결정적 게이트 함수를 둔다.
- 의존: `graph/llm.py`, `graph/tools.py`, `external_api_service.py`, `langgraph.prebuilt.create_react_agent`.
- 호출자: `graph.py`(노드), `ai_service.py`(게이트 함수 5개).

| 이름 | 종류 | 하는 일 |
|---|---|---|
| `financial_agent` | LLM 노드 | 미국 주식이면 FMP 팩트를 받고 ReAct 조사를 한다. 지수·채권·원자재·암호화폐는 바로 끝낸다 |
| `news_agent` | LLM 노드 | Finnhub 뉴스 팩트와 ReAct 조사 |
| `macro_agent` | LLM 노드 | 암호화폐면 CoinGecko 팩트, 그 외 거시 조사 |
| `synthesizer_node` | LLM 노드 | 세 조사 결과를 `StructuredFacts`로 합친다 |
| `bull_agent_node`, `bear_agent_node`, `risk_officer_node` | 결정적 노드 | `structured_facts`에서 상승·하락·위험 관점을 고른다 |
| `research_packet_node` | 결정적 노드 | 출처 표와 섹션별 근거 묶음을 만든다 |
| `writer_node` | LLM 노드 | 허용 숫자 목록과 피드백을 넣어 한국어 리포트를 쓴다. `draft_report`, `final_report`를 쓴다 |
| `report_format_validator_node` | 게이트 | 필수 섹션 10개(`REQUIRED_REPORT_SECTIONS`)와 분석 틀 섹션 검사 |
| `fact_checker_node` | 게이트 | 본문 숫자가 근거 집합에 있는지 검사 (R-03) |
| `qualitative_claim_checker_node` | 게이트 | `QUALITATIVE_CLAIM_RULES`의 주장에 근거어가 있는지 검사 (R-02) |
| `evaluator_node` | LLM 게이트 | `EvaluationResult`로 PASS·FAIL과 피드백 |
| `evaluator_bypass_node` | 결정적 노드 | 평가기를 끈 경우 `is_pass=True` |
| `StructuredFacts`, `EvaluationResult` | Pydantic | 구조화 출력 스키마 |
| `sanitize_unsupported_numbers` | 공개 함수 | 근거 없는 숫자를 `(수치 미확인)`으로 바꾼다. `ai_service` 폴백이 쓴다 |
| `_find_unsupported_numbers`, `_missing_report_sections`, `_missing_framework_sections`, `_find_unsupported_qualitative_claims` | 게이트 판정 함수 | 노드와 `ai_service` 폴백이 같이 쓴다 |
| 내부 | | `_llm_with_flexible_structured_output`, `_run_async`(R-13), `_run_research_agent`, 숫자 추출 `_normalize_numeric_token`, `_collect_supported_numbers`, `_fact_number_payload`, `_iter_checked_numeric_tokens`, `_describe_supported_numbers`, 섹션 파싱 `_extract_markdown_sections` 등, 근거 텍스트 `_collect_evidence_text`, 역할 노드 도우미 `_role_evidence`, `_fallback_thesis`, 패킷 도우미 `_source_table_from_state`, `_packet_section`, `_evaluator_time_context` |

#### `services/graph/tools.py`, `services/graph/llm.py`

| 이름 | 하는 일 |
|---|---|
| `search_tool(query) -> str` | DuckDuckGo 검색. 실패하면 안내 문자열을 돌려준다 |
| `calculator_tool(expression) -> str` | `ast` 기반 사칙연산만 계산한다. 200자 제한 |
| `tools` | ReAct 에이전트에 주는 목록 |
| `get_llm() -> ChatOpenAI` | `gpt-4o-mini`, temperature 0.2. 모델 이름은 코드에 고정이다 |

### 3.6 서비스: 챗봇

- 흐름: `api/chat.py`(`require_chatbot_access`) 다음에 `chat_service.handle_chat_message`가 온다. 금융 질문인지 거른다. `ENABLE_LLM_CHATBOT`이 켜져 있으면 LLM 경로를 먼저 시도한다. 실패하면 규칙 경로로 답한다. 리포트는 저장본만 읽는다.

| 파일 | 이름 | 시그니처 | 하는 일 |
|---|---|---|---|
| `chat_service.py` | `handle_chat_message` | `async (payload, current_user, db) -> ChatResponse` | 진입점. 의도별 응답 함수로 나눈다 |
| | 내부 | | `_try_llm_response`, `_auth_help_response`, `_report_help_response`, `_community_help_response`, `_favorite_help_response`, `_current_page_response`, `_market_summary_response`, `_fetch_saved_report`(`ai_reports` SELECT), `_summarize_report`, `_packet_items`, `_clean_text`, `_context_ticker`, `_looks_like_category_request`, `_is_ambiguous`, `_quote_path` |
| `chat_tools.py` | `is_financial_query` | `(query) -> bool` | 키워드·티커 패턴으로 금융 질문을 판정한다 |
| | `detect_feature` | `(query) -> str \| None` | auth, report, community, favorite, current_page, market_summary 중 하나 |
| | `find_asset_candidates` | `(query, limit=5) -> list[AssetCandidate]` | 정적 목록(`market_service` 상수)과 캐시에서 자산 후보를 찾는다 |
| | `find_category`, `category_action`, `action_for_asset`, `login_action`, `card_for_asset`, `ambiguous_bond_candidates`, `display_name_for_ticker` | | 응답 액션·카드 생성 도우미 |
| | `AssetCandidate`, `normalize_query` | | 후보 dataclass, 질의 정규화 |
| `chat_llm.py` | `compose_chat_answer` | `async (*, message, history, grounding) -> LlmChatPlan \| None` | grounding만 쓰도록 지시한 구조화 출력 호출. 실패는 `None` |
| | `LlmChatPlan` | Pydantic | answer, intent, confidence, action_indices |
| | 내부 | | `_get_structured_llm`, `_grounding_block`, `_history_messages` |
| `chat_grounding.py` | `asset_snapshot`, `asset_snippet` | `(ticker) -> dict \| str \| None` | 캐시 시세로 grounding 조각을 만든다 |
| | `macro_overview_lines` | `(limit=4) -> tuple` | 시장 요약 줄 |
| | `extract_numbers`, `collect_grounded_numbers` | | 숫자 집합 추출 |
| | `guard_answer` | `(answer, grounding) -> GuardResult` | 근거 없는 수치가 있으면 경고를 붙이고 confidence를 낮춘다 |

### 3.7 서비스: 구독·결제

#### `services/subscription_service.py`

- 목적: 사용자의 현재 구독을 읽고 권한(entitlements)을 계산한다.
- 호출자: `api/deps.py`, `api/billing.py`, `api/notifications.py`, `notification_service.py`.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `SubscriptionSnapshot`, `SubscriptionEntitlements` | dataclass | 구독 값, 권한 값(`can_view_reports`, `can_use_chatbot`, `can_use_notifications`) |
| `get_billing_plans` | `() -> list[BillingPlanResponse]` | 요금제 목록 |
| `get_user_subscription` | `async (user_id, db) -> SubscriptionSnapshot \| None` | 최신 구독 1건 |
| `normalize_subscription_snapshot` | `(subscription) -> SubscriptionSnapshot` | 기간이 지난 구독을 EXPIRED로 본다 |
| `has_active_paid_access` | `(subscription) -> bool` | PLUS·PRO이고 ACTIVE이거나, 기간 말 취소 예약 중이면 참 |
| `build_entitlements` | `(subscription) -> SubscriptionEntitlements` | 등급별 권한 계산 |
| `get_user_entitlements` | `async (user, db) -> SubscriptionEntitlements` | 위 두 함수를 합친 진입점 |

#### `services/payment_service.py`

- 목적: 결제 공급자 경계. mock 즉시 활성화, Toss 빌링 인증 intent, 구독 취소, 웹훅 기록과 상태 전이.
- 호출자: `api/billing.py`.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `resolve_payment_provider_name` | `() -> str` | `toss`, `mock`, `disabled` 중 하나. 미설정과 오타는 `disabled` |
| `get_payment_provider` | `() -> PaymentProvider` | `disabled`이면 `PaymentProviderUnavailable`. 라우터가 503으로 바꾼다 |
| `PaymentProvider`, `MockPaymentProvider`, `TossPaymentsProvider` | 클래스 | `cancel_subscription`, `verify_webhook_signature`, `parse_webhook_event`, `normalize_event`를 구현한다 |
| `MockPaymentProvider.create_checkout_session`, `TossPaymentsProvider.create_checkout_session` | | 라우터가 다른 분기를 타서 부르지 않는다(B-11) |
| `TossPaymentsProvider.issue_billing_key`, `charge_billing_key` | | **[죽은 코드]** (B-06) |
| `activate_mock_subscription` | `async (db, user, tier, period_days=30) -> Subscription` | 결제 없이 ACTIVE 구독을 만들고 이전 구독을 EXPIRED로 바꾼다 |
| `create_toss_billing_auth_session` | `async (db, user, tier, success_url, fail_url) -> CheckoutSession` | `billing_events`에 `billing_intent.created` 행을 쓰고 인증 페이지 URL을 돌려준다 |
| `get_toss_billing_auth_intent` | `async (db, user_id, intent_id)` | 위 행을 다시 읽는다 |
| `get_cancelable_subscription`, `apply_cancellation_result` | | 취소 대상 조회와 결과 반영 |
| `process_webhook_event` | `async (db, event) -> WebhookProcessResult` | `billing_events`에 기록하고 `apply_subscription_transition`으로 구독을 바꾼다 |
| `find_billing_event`, `apply_subscription_transition`, `find_subscription_by_provider` | | 웹훅 처리 하위 단계 |
| 값 도우미 | | `get_plan_id`, `tier_from_plan_id`, `parse_tier`, `status_from_event_type`, `optional_str`, `parse_int`, `parse_datetime`, `build_toss_basic_authorization`, `require_toss_secret_key`, `require_toss_client_key`, `get_toss_amount_krw`, `generate_toss_customer_key`, `generate_toss_intent_id`, `append_query_params`, `frontend_origin_from_url`, `mock_provider_subscription_id` |
| 예외 | | `PaymentProviderUnavailable`, `PaymentSignatureVerificationError`, `PaymentWebhookParseError` |

### 3.8 서비스: 알림, 즐겨찾기, 프로필

#### `services/notification_service.py`

- 목적: 알림 설정, 채널 인증, 이벤트 생성, 발송.
- 의존: `market_cache`, `subscription_service`, `urllib`(동기 HTTP).
- 호출자: `api/notifications.py`, `api/profile.py`, `api/auth.py`, `main.py`.

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `get_delivery_configuration_status` | `() -> dict` | 스케줄러·Telegram·Gmail 설정 누락 목록 |
| `notification_scheduler_timezone`, `notification_digest_schedule_times` | | 다이제스트 cron 설정 해석 |
| `get_or_create_preferences` | `async (db, user_id)` | 설정 행이 없으면 만든다 (N-12) |
| `update_preferences` | `async (db, user_id, updates)` | `None` 값은 건너뛴다 (N-11) |
| `list_channels`, `delete_channel` | | 채널 연결 조회·삭제 |
| `create_channel_verification` | `async (db, *, user_id, channel, destination=None)` | 6자리 코드와 30분 만료를 저장한다. 60초 안 재요청은 `VerificationCooldownError` |
| `verify_channel` | `async (db, *, user_id, channel, code, destination=None)` | 코드·만료·발송 주소를 확인하고 `verified=True`로 바꾼다 |
| `send_telegram_verification_code`, `send_email_verification_code` | `async (db, connection) -> DeliveryResult` | 인증 코드를 저장된 주소로 보낸다 |
| `create_notification_events` | `async (db, *, user_id, ticker, event_type, title, body, payload, dedupe_key, channels, severity="info") -> int` | 채널별 이벤트 행 생성. 모든 이벤트 종류가 이 함수를 지난다(환영 이벤트 제외) |
| `create_test_notification` | `async (db, *, user_id, ticker, message)` | 테스트 이벤트를 만들고 전역 pending 큐를 20건 발송한다 (N-05) |
| `send_welcome_notification_for_channel` | `async (db, *, user_id, channel, destination)` | 환영 이벤트를 만들고 즉시 1회 발송한다 |
| `create_scheduled_digest_notifications` | `async (db, *, schedule_label=None) -> int` | 2.3절. `daily_digest_enabled`를 보지 않는다 (N-08) |
| `send_pending_notifications` | `async (db, *, limit=50) -> tuple[int, int]` | 2.3절 5단계 |
| `list_history` | `async (db, *, user_id, limit=50)` | 최근 이벤트 |
| `evaluate_notifications` 와 `_evaluate_price_change`, `_evaluate_news`, `_evaluate_report`, `_already_in_cooldown`, `_find_news_items`, `_news_fingerprint` | | **[테스트 전용]** (N-07). `asset_notification_snapshots`를 쓰는 유일한 코드 |
| 본문 도우미 | | `_build_report_notification_body`, `_build_test_notification_body`, `_build_price_change_notification_body`, `_build_news_notification_body`, `_build_digest_notification_body`, `_digest_asset_payload`, `_digest_schedule_context`, `_build_asset_detail_url`, `_normalize_app_links`, `_format_notification_price` |
| 발송 내부 | | `_active_channels`, `_send_telegram`, `_send_telegram_text`, `_send_email`, `_send_gmail_message`, `_refresh_gmail_access_token`, `_http_error_message`, `_safe_error_detail` |

#### `services/favorite_service.py`

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `normalize_ticker` | `(value) -> str` | 앞뒤 공백 제거. 대소문자는 그대로 둔다 (C-10) |
| `favorite_to_response` | `(favorite) -> dict` | 응답 dict |
| `list_user_favorites` | `async (db, user_id)` | 목록 |
| `upsert_user_favorite` | `async (db, *, user_id, ticker, display_name, category_key, source="manual")` | 있으면 갱신, 없으면 추가. `assets` 행이 있으면 `asset_id`를 연결한다 |
| `delete_user_favorite` | `async (db, *, user_id, ticker) -> bool` | 삭제 |
| `import_user_favorites` | `async (db, *, user_id, favorites)` | 로컬 즐겨찾기를 한 건씩 upsert |

#### `services/profile_service.py`

| 이름 | 시그니처 | 하는 일 |
|---|---|---|
| `normalize_nickname`, `validate_nickname` | | 형식 검사. `(ok, normalized, reason)` |
| `find_user_by_nickname` | `async (db, nickname)` | 대소문자 무시 조회 (C-09) |
| `check_nickname_availability` | `async (db, *, nickname, current_user) -> dict` | 사용 가능 여부 |
| `update_user_nickname` | `async (db, *, current_user, nickname) -> User` | 닉네임과 `nickname_confirmed_at`을 저장 |

### 3.9 프론트엔드 (`frontend/src/`)

#### 진입점과 라우트

- `main.jsx`: `App`을 `StrictMode`로 렌더한다.
- `App.jsx`: `Header`, 라우트, `Toaster`, `ChatbotLauncher`(PRO만)를 배치한다. 토큰이 바뀌면 구독·즐겨찾기·프로필을 동기화한다(`App.jsx:44-63`). `CategoryWrapper`가 `:type`을 제목으로 바꾼다.

| 경로 | 페이지 | 부르는 API | 쓰는 스토어 |
|---|---|---|---|
| `/` | `pages/Home.jsx` | `/api/market/prices`, `/api/market/news` | 없음 |
| `/category/:type` | `pages/CategoryView.jsx` | `/api/market/prices` | auth, favorite |
| `/market/:ticker` | `pages/MarketSnapshot.jsx` | `/api/market/prices` | 없음 |
| `/detail/:ticker` | `pages/AssetDetail.jsx` | latest-context, prices, reports, community 전부 | auth, subscription, favorite |
| `/login` | `pages/Login.jsx` | `/api/auth/google` (Google GSI 스크립트) | auth |
| `/pricing` | `pages/Pricing.jsx` | `/api/billing/plans`, `/api/billing/checkout` | auth, subscription |
| `/mypage`, `/settings/notifications` | `pages/MyPage.jsx` | profile, nickname, notifications preferences·channels, `/api/market/prices` | auth, favorite, subscription |
| `/billing/success` | `pages/BillingSuccess.jsx` | Toss 인증 파라미터가 있으면 `/api/billing/toss/billing-key` (항상 501) | auth, subscription |
| `/billing/cancel` | `pages/BillingCancel.jsx` | 없음 | auth, subscription |
| `/billing/toss/auth` | `pages/TossBillingAuth.jsx` | `/api/billing/checkout/{intent_id}`, Toss SDK `requestBillingAuth` | auth |
| 라우트 없음 | `pages/NotificationsSettings.jsx` | `/api/notifications/history`, `/test` 등 | **[죽은 코드]** (F-13) |

#### 스토어 (`store/`, Zustand)

| 파일 | 상태 | 액션 | API |
|---|---|---|---|
| `authStore.js` | `token`, `user` (localStorage `token`, `user`) | `login`, `updateUser`, `logout` | 없음 |
| `subscriptionStore.js` | `tier`, `status`, `entitlements`, `isLoading`, `error` | `fetchMe(token)`, `clear` | `GET /api/billing/me` |
| `favoriteStore.js` | `favorites` (로컬 저장과 서버 동기화) | `isFavorite`, `syncWithServer`, `toggleFavorite`, `addFavorite`, `removeFavorite`, `clearFavorites` | `/api/favorites`, `/import-local`, `DELETE /api/favorites/{ticker}` |
| `chatStore.js` | 패널 열림, `messages` | `open`, `close`, `toggle`, `clear`, `sendMessage`, `retryLast` | `POST /api/chat/message` |

#### 유틸 (`utils/`)

| 파일 | 내보내는 것 | 하는 일 | 쓰는 곳 |
|---|---|---|---|
| `apiClient.js` | `apiClient`, `authHeader(token)`, `API_BASE_URL` | axios 인스턴스. 인터셉터가 없어 요청마다 `authHeader`를 넘긴다 | 페이지 대부분, 스토어 |
| `constants.js` | `ASSET_NAMES`, `resolveAssetName` | 티커 표시 이름 | 페이지, 죽은 컴포넌트 |
| `formatters.js` | `formatPrice`, `formatPercent`, `formatChangeBadge`, `formatMarketCap`, `formatTicker` | 숫자·티커 표시 | 페이지 |
| `assetCategories.js` | `getUiCategory(categoryKey, symbol)` | 캐시 그룹으로 UI 카테고리를 정한다 | `AssetDetail`, `CategoryView` |
| `chatContext.js` | `buildChatContext({ location, authState })` | 현재 경로에서 티커·카테고리를 뽑는다 | `ChatbotLauncher` |
| `tossPayments.js` | `loadTossPaymentsSdk()` | Toss SDK 스크립트 로더 | `TossBillingAuth` |

#### 컴포넌트 (`components/`)

| 파일 | 하는 일 | 쓰는 곳 |
|---|---|---|
| `Header.jsx` | 내비게이션, 로그인 상태, `PlanBadge` | `App.jsx` |
| `PlanBadge.jsx` | 등급 배지 | `Header`, `Pricing` |
| `Paywall.jsx` | 구독 유도 박스 | `AssetDetail` |
| `ReportCard.jsx` | `react-markdown`으로 리포트 렌더. metadata 분기는 실행되지 않는다(F-12) | `AssetDetail` |
| `ChatbotLauncher.jsx`, `ChatbotPanel.jsx`, `ChatMessageList.jsx`, `ChatActionCard.jsx` | 챗봇 버튼, 패널, 메시지, 액션 버튼 | `App.jsx`부터 차례로 |
| `ProtectedRoute.jsx`, `PriceCard.jsx`, `TickerChips.jsx`, `SparklineChart.jsx`, `ui/Button.jsx` | 가져오는 곳이 없다 | **[죽은 코드]** (F-13) |

---

## 4. 데이터 모델

모든 테이블은 `models.py`에 있다. 마이그레이션은 `backend/alembic/versions/`의 세 파일이다. `20260601_0001`이 앞 8개 테이블, `20260602_0001`이 알림·즐겨찾기 6개 테이블, `20260602_0002`가 `users.nickname_confirmed_at`을 만든다. 현재 head는 `20260602_0002`다.

| 테이블 | 핵심 컬럼 | 관계 | 쓰는 코드 | 읽는 코드 |
|---|---|---|---|---|
| `users` | `id`, `email`(unique), `google_sub`(unique), `nickname`(unique), `nickname_confirmed_at`, `created_at` | 거의 모든 사용자 테이블의 부모 | `api/auth.login_with_google`, `profile_service.update_user_nickname` | `deps.get_current_user`, 커뮤니티 조인 |
| `assets` | `id`, `ticker`(unique), `name`, `category`(`AssetCategory`) | `ai_reports`, `comments`, `user_favorite_assets` | `ai_service.ensure_scheduled_report_assets`, `ai_service.generate_report_for_ticker`, `community._resolve_or_create_asset_for_comment` | 리포트 조회, 커뮤니티, 즐겨찾기, 챗봇 |
| `ai_reports` | `asset_id`, `bull_summary`, `bear_summary`, `final_content`, `quality_status`, `quality_feedback`, `format_check_pass`, `fact_check_pass`, `qualitative_check_pass`, `revision_count`, `data_as_of`, `source_summary`, `risk_summary`, `analysis_framework`, `metadata_json`, `created_at` | `assets` N:1 | `ai_service.generate_report_for_ticker`뿐 | `main.get_latest_report`, `ai_service`(쿨다운, 직전 본문), `chat_service._fetch_saved_report`, `notification_service._evaluate_report`(테스트 전용) |
| `comments` | `user_id`, `asset_id`, `content`, `created_at`(KST, timezone 있음) | `users`, `assets` N:1 | `api/community.py` | `api/community.py` |
| `comment_likes` | PK(`user_id`, `comment_id`) | 연결 테이블 | `community.toggle_like` | 댓글 집계 |
| `comment_reports` | PK(`user_id`, `comment_id`), `created_at`(KST) | 연결 테이블 | `community.report_comment` (임계치에서 댓글 하드 삭제, H-02) | 댓글 집계 |
| `subscriptions` | `user_id`, `tier`, `status`, `provider`, `provider_subscription_id`, `current_period_start`, `current_period_end`, `cancel_at_period_end`, `canceled_at`, `ended_at` | `users` N:1, unique(`provider`, `provider_subscription_id`) | `payment_service` (mock 활성화, 취소, 웹훅 전이) | `subscription_service.get_user_subscription` |
| `billing_events` | `provider`, `provider_event_id`, `event_type`, `processed_status`, `subscription_id`, `user_id`, `payload_hash`, `normalized_summary`, `error_message` | unique(`provider`, `provider_event_id`) | `payment_service` (웹훅, Toss intent) | `payment_service` |
| `user_favorite_assets` | `user_id`, `asset_id`(nullable), `ticker`, `display_name`, `category_key`, `source` | unique(`user_id`, `ticker`) | `favorite_service` | `favorite_service`, 다이제스트 |
| `notification_preferences` | PK `user_id`, `telegram_enabled`, `email_enabled`, `price_change_enabled`, `news_enabled`, `report_enabled`, `daily_digest_enabled`, `price_change_threshold_percent`, `quiet_hours_*`, `timezone` | `users` 1:1 | `get_or_create_preferences`, `update_preferences` | `_active_channels`, 프로필 응답 |
| `notification_channel_connections` | `user_id`, `channel`, `destination`, `verified`, `verification_status`, `verification_code`, `verification_expires_at`, `verified_at` | unique(`user_id`, `channel`) | `create_channel_verification`, `verify_channel`, `delete_channel` | `_active_channels`, `send_pending_notifications` |
| `notification_rules` | `user_id`, `ticker`, `event_type`, `threshold_json`, `enabled` | `users` N:1 | 없음 | 없음. **[죽은 코드]** |
| `asset_notification_snapshots` | PK `ticker`, `last_price`, `last_change_percent`, `last_news_fingerprints`, `last_report_id` | `ai_reports` FK | `evaluate_notifications` (테스트 전용) | 같은 함수 |
| `notification_events` | `user_id`, `ticker`, `event_type`, `title`, `body`, `payload_json`, `dedupe_key`, `status`, `channel`, `attempts`, `next_attempt_at`, `sent_at`, `error_message` | unique(`user_id`, `dedupe_key`, `channel`) | `create_notification_events`, `send_welcome_notification_for_channel`, `send_pending_notifications` | `send_pending_notifications`, `list_history` |

- 시각 규약: `comments`, `comment_reports`만 KST timezone 있는 값이다. 나머지는 naive UTC다(C-14).
- `notification_events.status` 값: `pending`, `sent`, `failed`. `channel` 값: `in_app`, `telegram`, `email`.
- `subscriptions.tier`, `status`는 문자열 컬럼이다. 값은 `SubscriptionTier`, `SubscriptionStatus` enum의 `value`다.

---

## 5. 설정값

모든 값은 `core/config.py`의 `Settings` 필드다. 환경 변수 이름이 필드 이름과 같다. 시크릿 값은 적지 않는다. "읽는 곳"이 비어 있는 필드는 정의만 있고 쓰이지 않는다(C-12).

### 5.1 앱·DB·보안

| 필드 | 기본값 | 바꾸는 것 | 읽는 곳 |
|---|---|---|---|
| `PROJECT_NAME` | 없음(필수) | FastAPI 제목, `/health` 응답 | `main.py` |
| `API_V1_STR` | 없음(필수) | 없음 | 없음 |
| `DATABASE_URL` | `None` | DB 연결. 없으면 `POSTGRES_URL_NON_POOLING`, `POSTGRES_URL` 순으로 대신 쓴다. 셋 다 없으면 기동 실패 | `db/session.py`, `alembic/env.py` |
| `POSTGRES_URL`, `POSTGRES_URL_NON_POOLING` | `None` | `DATABASE_URL` 대체값 | `config.py` |
| `ENVIRONMENT` | `"production"` | `"development"`일 때만 임시 `SECRET_KEY`, localhost CORS를 켠다. 알림 링크의 localhost 보정도 이 값을 본다 | `config.py`, `notification_service.py` |
| `BACKEND_CORS_ORIGINS` | `""` | 허용 origin 목록(쉼표) | `Settings.cors_origins` |
| `BACKEND_CORS_ORIGIN_REGEX` | `None` | 허용 origin 정규식 | `main.py` |
| `LOCAL_CORS_ORIGINS` | localhost·127.0.0.1의 5173 | development일 때 더하는 origin | `Settings.cors_origins` |
| `ENABLE_DB_SCHEMA_BOOTSTRAP` | `True` | 기동 때 `create_all`과 ALTER 실행. 끄면 스키마 점검만 하고 빠지면 기동 실패 | `main.py` |
| `SQLALCHEMY_ECHO` | `False` | SQL 로그 | `db/session.py` |
| `DB_POOL_PRE_PING` | `True` | 연결 사전 점검 | `db/session.py` |
| `DB_PREPARED_STATEMENT_CACHE_SIZE` | `None` | asyncpg prepared statement 캐시. 풀러 환경에서 0으로 둔다 | `config.py` |
| `SECRET_KEY` | `""` | JWT 서명. 비어 있으면 development 밖에서 기동 실패. 공개된 옛 값이면 기동 실패 | `security.py`, `deps.py` |
| `ALGORITHM` | `"HS256"` | JWT 알고리즘 | `security.py`, `deps.py` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `10080` (7일) | JWT 만료 | `security.py` |
| `GOOGLE_CLIENT_ID` | `None` | 없으면 로그인이 503 | `api/auth.py` |

### 5.2 스케줄러와 시장 데이터

| 필드 | 기본값 | 바꾸는 것 | 읽는 곳 |
|---|---|---|---|
| `ENABLE_SCHEDULER` | `True` | 스케줄러 전체 | `main.py`, `notification_service.py` |
| `ENABLE_MARKET_WARMUP` | `True` | 기동 직후 시세·뉴스 한 번 수집 | `main.py` |
| `MARKET_PRICES_REFRESH_MINUTES` | `5` (최소 1) | 시세 잡 주기 | `main.py` |
| `MARKET_NEWS_REFRESH_MINUTES` | `60` (최소 1) | 뉴스 잡 주기, 뉴스 캐시 TTL | `main.py`, `price_providers.py` |
| `MARKET_LATEST_CONTEXT_TTL_MINUTES` | `10` (최소 1) | latest-context 캐시 TTL | `market_service.py`, `demo_market_data.py` |
| `MARKET_LIVE_TICKERS` | `DGS10,XAU,BTC-USD,NVDA,005930.KS,^GSPC,^IXIC,KRW=X,^KS11` | 실데이터를 받는 티커. `*`이면 전부. 나머지는 mock | `demo_market_data.py` |
| `MARKET_PRICE_FETCH_TIMEOUT_SECONDS` | `55` (최소 5) | 자산 1개 시세 수집 제한 | `market_service.py` |
| `MARKET_NEWS_FETCH_TIMEOUT_SECONDS` | `20` (최소 5) | 자산 1개 뉴스 수집 제한 | `market_service.py` |
| `DATA_GO_KR_FETCH_TIMEOUT_SECONDS` | `25` (최소 5) | data.go.kr 호출 제한 | `price_providers.py` |
| `DATA_GO_KR_MAX_CONCURRENCY` | `2` (최소 1) | data.go.kr 동시 호출 수 | `price_providers.py` |
| `FMP_FETCH_TIMEOUT_SECONDS` | `10` (최소 5) | FMP 호출 제한 | `price_providers.py` |
| `FMP_DAILY_CALL_BUDGET` | `180` (최소 0) | FMP 하루 호출 상한 | `price_providers.py` |
| `ENABLE_STOOQ_FALLBACK` | `False` | FMP 이력이 비면 Stooq 시도 | `price_providers.py` |
| `STOOQ_FETCH_TIMEOUT_SECONDS` | `12` (최소 5) | Stooq 호출 제한 | `price_providers.py` |
| `FRED_API_KEY`, `ECOS_API_KEY`, `FMP_API_KEY`, `FINNHUB_API_KEY`, `COINGECKO_DEMO_API_KEY`, `DATA_GO_KR_API_KEY`, `STOOQ_API_KEY` | `None` | 공급자 키. 없으면 해당 공급자 호출이 빈 결과가 된다 | `price_providers.py`, `macro_service.py`, `external_api_service.py` |
| `ALPHA_VANTAGE_API_KEY` | `None` | 없음. `macro_service.py`가 대입만 한다 | 사실상 없음 |

### 5.3 AI 리포트

| 필드 | 기본값 | 바꾸는 것 | 읽는 곳 |
|---|---|---|---|
| `OPENAI_API_KEY` | `None` | 리포트 그래프와 LLM 챗봇의 OpenAI 호출 | `graph/llm.py`, `chat_llm.py`, `chat_service.py` |
| `ENABLE_AI_REPORT_GENERATION` | `True` | 리포트 잡 등록과 생성 함수 자체 | `main.py`, `ai_service.py` |
| `REPORT_SCHEDULER_INTERVAL_HOURS` | `6` | 리포트 잡 주기 | `main.py` |
| `REPORT_SCHEDULER_STARTUP_DELAY_SECONDS` | `60` (최소 0) | 기동 후 첫 실행까지 지연 | `main.py` |
| `REPORT_SCHEDULER_TARGET_TICKERS` | `DGS10,XAU,BTC-USD,NVDA,005930.KS` | 리포트 대상 | `ai_service.py` |
| `REPORT_SCHEDULER_MAX_REPORTS_PER_RUN` | `5` | 1회 실행당 최대 생성 수 | `ai_service.py` |
| `REPORT_SCHEDULER_ASSET_COOLDOWN_HOURS` | `6` | 같은 자산 재생성 간격 | `ai_service.py` |
| `REPORT_SCHEDULER_COVERAGE` | `"conservative"` | 다른 값이면 경고 로그만 남긴다. 동작은 같다 | `ai_service.py` |
| `ENABLE_REPORT_EVALUATOR` | `True` | 끄면 `evaluator_bypass_node`로 간다 | `graph.py`, `nodes.py`, `ai_service.py` |
| `REPORT_MAX_REVISIONS` | `7` | 게이트 실패 시 writer 재작성 한도 | `graph.py` |
| `ENABLE_LLM_REPORT_CRITICS`, `REPORT_CRITIC_MODE` | `False`, `"deterministic"` | 메타데이터에 기록만 한다. 분기는 없다 | `ai_service.py` |

### 5.4 챗봇

| 필드 | 기본값 | 바꾸는 것 | 읽는 곳 |
|---|---|---|---|
| `ENABLE_LLM_CHATBOT` | `False` | LLM 답변 경로 | `chat_service.py`, `chat_llm.py` |
| `CHATBOT_LLM_MODEL` | `"gpt-4o-mini"` | 챗봇 모델 | `chat_llm.py` |
| `CHATBOT_HISTORY_MAX_TURNS` | `10` | 프롬프트에 넣는 이전 턴 수 | `chat_llm.py` |
| `CHATBOT_LLM_TIMEOUT_SECONDS` | `20` | LLM 호출 제한 | `chat_llm.py` |
| `CHATBOT_GROUNDING_GUARD` | `True` | `guard_answer` 수치 검사 | `chat_service.py` |

### 5.5 결제

| 필드 | 기본값 | 바꾸는 것 | 읽는 곳 |
|---|---|---|---|
| `PAYMENT_PROVIDER` | `None` | `toss` 또는 `mock`만 유효. 그 밖의 값이면 checkout과 웹훅이 503 | `payment_service.py` |
| `PAYMENT_WEBHOOK_SECRET` | `None` | mock 웹훅 서명 검증 | `payment_service.py` |
| `PAYMENT_PLUS_PLAN_ID`, `PAYMENT_PRO_PLAN_ID` | `None` | 플랜 id. 없으면 공급자별 기본 문자열 | `payment_service.py` |
| `PAYMENT_MOCK_CHECKOUT_BASE_URL` | `None` | 부르지 않는 mock checkout 세션에서만 쓴다(B-11) | `payment_service.py` |
| `TOSS_API_BASE_URL` | `https://api.tosspayments.com` | Toss API 주소 | `payment_service.py` |
| `TOSS_CLIENT_KEY`, `TOSS_SECRET_KEY` | `None` | Toss 키 | `payment_service.py` |
| `TOSS_PLUS_AMOUNT_KRW`, `TOSS_PRO_AMOUNT_KRW` | `1000`, `3000` (최소 0) | 등급별 금액 | `payment_service.py` |
| `TOSS_BILLING_SUCCESS_URL`, `TOSS_BILLING_FAIL_URL` | `None` | 없음 | 없음 |
| `ENABLE_BILLING_SCHEDULER`, `BILLING_RENEWAL_INTERVAL_MINUTES`, `BILLING_RETRY_LIMIT`, `BILLING_RETRY_BACKOFF_HOURS` | `False`, `60`, `3`, `24` | 없음. 갱신 스케줄러가 없다 | 없음 |

### 5.6 알림

| 필드 | 기본값 | 바꾸는 것 | 읽는 곳 |
|---|---|---|---|
| `ENABLE_NOTIFICATION_SCHEDULER` | `False` | 다이제스트와 발송 잡 등록 | `main.py`, `notification_service.py` |
| `NOTIFICATION_DELIVERY_INTERVAL_MINUTES` | `1` | 발송 잡 주기 | `main.py` |
| `NOTIFICATION_DIGEST_SEND_TIMES` | `"09:00,13:00,18:00"` | 다이제스트 시각 | `notification_service.py` |
| `NOTIFICATION_TIMEZONE` | `"Asia/Seoul"` | 다이제스트 cron 시간대 | `main.py`, `notification_service.py` |
| `NOTIFICATION_DIGEST_MAX_ASSETS` | `20` (최소 1) | 다이제스트에 담는 자산 수 | `notification_service.py` |
| `NOTIFICATION_DEFAULT_PRICE_THRESHOLD_PERCENT`, `NOTIFICATION_DEFAULT_COOLDOWN_MINUTES` | `3`, `180` | 테스트 전용 평가 함수에서만 쓴다 | `notification_service.py` |
| `NOTIFICATION_EVALUATION_INTERVAL_MINUTES` | `10` | 없음 | 없음 |
| `FRONTEND_BASE_URL` | `"http://localhost:5173"` | 알림 본문 링크의 기준 주소 | `notification_service.py` |
| `TELEGRAM_BOT_TOKEN` | `None` | Telegram 발송 | `notification_service.py` |
| `TELEGRAM_WEBHOOK_SECRET` | `None` | 없음 | 없음 |
| `EMAIL_PROVIDER` | `None` | `gmail`이 아니면 이메일 발송 실패. 비어 있으면 `gmail`로 본다 | `notification_service.py` |
| `EMAIL_FROM_ADDRESS`, `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REFRESH_TOKEN` | `None` | Gmail 발송. 하나라도 없으면 발송 실패 | `notification_service.py` |

프론트엔드 환경 변수는 `VITE_API_BASE_URL`(기본 `http://localhost:8000`)과 `VITE_GOOGLE_CLIENT_ID` 두 개다.

---

## 6. 기능 추가 레시피

각 레시피는 손대야 하는 곳을 순서대로 적는다. 끝에 테스트를 붙인다. 백엔드 검증은 `backend/`에서 `pytest`, 프론트엔드 검증은 `frontend/`에서 `npm run lint`, `npm run build`다.

### 6.1 새 API 엔드포인트

1. 요청·응답 모델을 `schemas.py`의 해당 묶음에 추가한다.
2. 로직을 `services/<영역>_service.py`에 함수로 둔다. 라우트 안에 SQL을 늘리지 않는다. `community.py`는 예외로 남아 있는 형태다.
3. 라우트를 `api/<영역>.py`에 추가한다. 새 파일이면 `APIRouter(prefix="/api/<영역>")`를 만든다.
4. 권한 의존성을 고른다.
   - 로그인만 필요하면 `Depends(get_current_user)`.
   - 등급이 필요하면 `require_report_access`, `require_chatbot_access`, `require_notification_access` 중 하나. 새 권한이면 `SubscriptionEntitlements`에 필드를 더하고 `build_entitlements`에서 계산한 뒤 `deps.py`에 `require_*`를 만든다.
5. 새 라우터 파일이면 `main.py:43`의 import와 `main.py:341-347`의 `include_router`에 추가한다.
6. 시장·리포트 계열 라우트는 지금 `main.py`에 직접 있다. 새 라우트를 같은 곳에 두면 `main.py`가 더 커진다. 새 라우터 파일을 권한다.
7. `backend/tests/test_<영역>_api.py`에 테스트를 둔다. `test_favorites_api.py`처럼 `app.dependency_overrides[...get_db]`와 `httpx.AsyncClient(transport=ASGITransport(app=app))`를 쓴다.
8. 프론트에서 부를 때는 `apiClient`와 `authHeader(token)`을 같이 넘긴다. 인터셉터가 없다.
9. [API_REFERENCE.md](API_REFERENCE.md)에 엔드포인트를 추가한다.

### 6.2 새 시장 데이터 티커 또는 공급자

티커 하나를 화면에 보이게 하려면 다음을 고친다.

1. `market_service.py:32-105`의 그룹 dict(`INDICES`, `US_TOP10` 등)에 `라벨: 티커`를 넣는다. 캐시 그룹·수집 카테고리는 `*_ASSETS` 정의(`market_service.py:179-190`)를 따라 자동으로 정해진다.
2. 뉴스도 필요하면 `update_news_task`가 쓰는 dict(`market_service.py:426-436`)에 들어가는지 확인한다.
3. 실데이터를 받으려면 `MARKET_LIVE_TICKERS` 운영 값에 티커를 넣는다. 기본값을 바꾸려면 `config.py:105`와 `demo_market_data.py`의 `DEFAULT_LIVE_TICKERS`를 같이 바꾼다. 넣지 않으면 mock이 나간다(7.3).
4. `price_providers.fetch_market_snapshot`(`price_providers.py:1284`)의 분기가 그 티커를 올바른 공급자로 보내는지 확인한다. 미국 주식은 `US_STOCK_SYMBOLS`, 한국 지수는 `KR_INDEX_NAMES`, 암호화폐는 `COINGECKO_TICKER_MAP`, FMP 심볼 변환은 `FMP_SYMBOL_CANDIDATES`에 등록한다.
5. 이력이 필요하면 `fetch_market_history`(`price_providers.py:1346`) 분기도 확인한다. 채권은 `main.py:411-454`의 하드코딩 목록을 고친다.
6. 프론트 표시 이름은 `utils/constants.js`의 `ASSET_NAMES`에, 새 그룹이면 `App.jsx:24-31`의 `CategoryWrapper` map과 `utils/assetCategories.js`에 넣는다.
7. 챗봇 후보는 `chat_tools._static_assets`가 `market_service` 상수에서 만든다. 새 그룹 dict를 만들었다면 여기에 한 줄을 더한다.
8. 커뮤니티 첫 댓글 때 `assets` 행 카테고리는 `community._category_from_cache_group`이 정한다. 새 그룹이면 여기에 매핑을 더한다.
9. 리포트 대상으로 만들려면 `REPORT_SCHEDULER_TARGET_TICKERS`에 넣고 `ai_service.SCHEDULED_REPORT_ASSET_CATALOG`에 이름·카테고리를 더한다. `get_asset_category`가 모르는 티커는 `STOCK_US`로 본다.

새 공급자를 붙이려면 다음을 고친다.

1. 키가 필요하면 `Settings`에 `<PROVIDER>_API_KEY: str | None = None`을 더하고 `docs/guides/ENVIRONMENT_VARIABLE_SETUP.md`에 적는다.
2. `price_providers.py`에 `_<provider>_key()`와 `_fetch_<provider>_snapshot`을 만든다. HTTP는 `_get_json(provider, url, params=...)`로 부른다. 이 함수가 세마포어와 실패 쿨다운을 처리한다.
3. 키는 URL 문자열에 넣지 말고 `params`나 헤더로 넘긴다. 로그와 예외 문자열은 `redact_secrets`를 거친다. 응답이나 프롬프트로 나가는 실패 사유는 `error_label`만 쓴다(M-01).
4. 실패 결과(가격 0, 빈 목록)를 긴 TTL로 캐시하지 않는다(M-02).
5. `fetch_market_snapshot` 분기에 연결한다. 리포트 노드도 같은 공급자를 쓰려면 `external_api_service.py`에 사본을 만들지 말고 `price_providers.py` 함수를 부른다(M-08).
6. 테스트는 `test_price_providers.py`에 `_get_json`을 스텁으로 바꿔 쓴다.

### 6.3 새 LangGraph 노드 또는 게이트

1. 새 상태 필드를 `graph/state.py`의 `AgentState`에 더한다.
2. `ai_service.generate_report_for_ticker`의 `initial_state`(`ai_service.py:839-878`)에 초기값을 넣는다.
3. `graph/nodes.py`에 `def <name>(state: AgentState) -> dict[str, Any]`를 만든다. 바꾼 필드만 dict로 돌려준다. 노드는 동기다. 비동기 호출은 `_run_async`로 감싼다.
4. `graph/graph.py`에서 `workflow.add_node`로 등록하고 엣지를 잇는다. 병렬 합류는 `add_edge([...], "다음노드")` 형태다.
5. 게이트라면 다음 규칙을 지킨다.
   - 실패 시 `*_check_pass=False`, `feedback`에 사유를 붙이고 `revision_count`를 1 올린다. 올리지 않으면 무한 루프가 된다.
   - `route_*` 함수를 만들어 통과, `writer_node`, `END`(`REPORT_MAX_REVISIONS` 도달)로 나눈다.
   - 판정 로직은 `_find_*` 같은 순수 함수로 분리한다.
   - `ai_service._attempt_numeric_sanitization_fallback`(`ai_service.py:727`)이 결정적 게이트를 다시 검사한다. 새 결정적 게이트를 여기에도 추가한다. 빠뜨리면 폴백 경로가 새 게이트를 건너뛰고 저장한다.
6. 결과를 DB에 남기려면 `_build_generation_metadata`(`ai_service.py:673`)에 키를 더한다. `metadata_json`에 들어간다. 별도 컬럼이 필요하면 6.6을 따른다.
7. LLM 노드는 `get_llm()` 또는 `_llm_with_flexible_structured_output(schema)`를 쓴다. 외부 텍스트는 지시와 구분해 넣는다(R-12).
8. 테스트는 `test_ai_report_quality_gate.py`에 둔다. 실제 LLM은 부르지 않는다. 판정 함수를 직접 부르거나 노드를 스텁으로 바꾼다.
9. 그래프 그림은 `backend/print_graph.py`로 확인한다.

### 6.4 새 알림 채널 또는 이벤트 종류

새 채널(예: Slack)을 붙이려면 다음을 고친다.

1. `notification_service.DELIVERY_CHANNELS`에 채널 이름을 더한다.
2. `NotificationPreference`에 `<channel>_enabled` 컬럼을 더한다. 마이그레이션은 6.6을 따른다. `schemas.NotificationPreferenceResponse`, `NotificationPreferenceUpdate`, `api/notifications._preference_response`, `api/profile._preference_payload`도 고친다.
3. `_active_channels`(`notification_service.py:541`)에 연결·설정 확인 분기를 더한다.
4. `_send_<channel>(destination, event) -> DeliveryResult`를 만든다. 동기 `urlopen`을 새로 쓰지 말고 `httpx.AsyncClient`를 쓴다(N-03).
5. `send_pending_notifications`(`notification_service.py:1003-1008`)와 `send_welcome_notification_for_channel`(`notification_service.py:700-705`)의 채널 분기에 추가한다.
6. 인증 흐름이 필요하면 `create_channel_verification`, `verify_channel`을 재사용하고 `api/notifications.py`에 connect·verify·delete 라우트를 더한다. 권한은 `require_notification_access`다.
7. 설정 키를 `Settings`에 더하고 `get_delivery_configuration_status`에 누락 검사를 더한다.
8. 프론트는 `pages/MyPage.jsx`의 채널 섹션에 연결 UI를 더한다. `NotificationsSettings.jsx`는 라우트가 없다.

새 이벤트 종류(예: 가격 급변)를 만들려면 다음을 고친다.

1. 본문 함수 `_build_<type>_notification_body`를 만든다. 기존 본문처럼 한국어와 English를 같이 쓴다. 링크는 `_build_asset_detail_url`로 만든다.
2. 생성 함수를 만들고 `create_notification_events`로 행을 만든다. `dedupe_key`는 같은 사건이 두 번 만들어지지 않도록 사건 단위로 정한다(예: `price:{user_id}:{ticker}:{날짜}`). `event_type`은 40자 이하 문자열이다.
3. 이 생성 함수를 부를 스케줄러 잡을 `main.py`의 `ENABLE_NOTIFICATION_SCHEDULER` 블록(`main.py:240-302`)에 등록한다. `evaluate_notifications`는 지금 어떤 잡도 부르지 않는다. 그 함수를 살려 쓰려면 등록부터 해야 한다.
4. 사용자 설정 플래그(`price_change_enabled` 등)를 생성 함수에서 확인한다. 다이제스트처럼 플래그를 빠뜨리지 않는다(N-08).
5. 테스트는 `test_notification_service.py`에 둔다.

### 6.5 새 프론트엔드 페이지와 스토어

1. `pages/<Name>.jsx`를 만든다. 기본 내보내기 함수 컴포넌트다.
2. `App.jsx`에 import와 `<Route path=... element={<Name />} />`를 더한다.
3. 메뉴가 필요하면 `components/Header.jsx`에 링크를 더한다.
4. 상태를 여러 화면이 나눠 쓰면 `store/<name>Store.js`를 만든다. `create((set, get) => ({ ...상태, 액션 }))` 형태로 기존 스토어를 따른다. 화면 하나만 쓰면 `useState`로 충분하다.
5. API는 `apiClient`와 `authHeader(token)`으로 부른다. 토큰은 `useAuthStore`의 `token`을 쓴다.
6. 로그인 직후 한 번 불러야 하는 데이터면 `App.jsx:44-63`의 effect에 추가하고, 로그아웃 때 비우는 `clear` 액션을 만든다.
7. 구독 등급에 따라 막으려면 `useSubscriptionStore`의 `entitlements`를 읽는다. 서버도 `require_*`로 막아야 한다.
8. 오류 응답의 `detail`은 문자열이 아닐 수 있다. 422는 배열이다. `AssetDetail.jsx`의 `getApiDetailMessage`처럼 문자열로 바꿔 렌더한다(F-03).
9. 티커가 바뀌는 페이지는 티커별로 상태를 나누거나 티커가 바뀔 때 상태를 비운다(F-02).
10. `npm run lint`, `npm run build`로 확인한다. 프론트엔드 테스트는 없다.

### 6.6 DB 컬럼 추가

스키마의 출처가 네 곳이다(C-05). `models.py`, Alembic, `create_all`, `main.py`의 ALTER·점검 목록이다. 새 컬럼은 네 곳을 모두 맞춘다.

1. `models.py`의 모델에 `Mapped[...] = mapped_column(...)`을 더한다. 시각은 `DateTime`, 기본값은 `utcnow`로 둔다(7.2).
2. `backend/alembic/versions/`에 새 리비전을 만든다. `down_revision = "20260602_0002"`(현재 head)로 잇는다. `op.add_column`과 `downgrade`의 `op.drop_column`을 쓴다. 적용은 `backend/`에서 `alembic upgrade head`다.
3. bootstrap 경로(`ENABLE_DB_SCHEMA_BOOTSTRAP=true`)는 `create_all`이 기존 테이블에 컬럼을 더하지 않는다. 기존 DB에도 붙여야 하면 `main.py`의 `ensure_ai_report_metadata_columns` 또는 `ensure_user_profile_columns`에 `ALTER TABLE ... ADD COLUMN IF NOT EXISTS`를 더한다. 다른 테이블이면 같은 형태의 함수를 만들고 `prepare_database_on_startup`(`main.py:144`)에서 부른다.
4. bootstrap을 끈 기동에서 컬럼 존재를 강제하려면 `main.py`의 `REQUIRED_AI_REPORT_COLUMNS` 또는 `REQUIRED_USER_COLUMNS`에 이름을 더한다. 다른 테이블이면 집합을 만들고 `get_schema_gaps`(`main.py:119`)에 검사를 더한다. 새 테이블이면 `REQUIRED_TABLES`에 더한다.
5. 응답에 노출하면 `schemas.py`와 해당 라우트·서비스 변환 함수를 고친다.
6. 쓰는 코드와 읽는 코드를 4절 표에서 찾아 같이 고친다.
7. 테스트는 SQLite로 `create_all`을 쓰는 경우가 많다. 모델만 고쳐도 테스트는 통과한다. 운영 DB 반영은 마이그레이션으로 따로 확인한다.

---

## 7. 알아 둘 함정

### 7.1 스케줄러와 캐시는 웹 프로세스 안에 있다

- 시세·뉴스 캐시는 두 곳의 프로세스 메모리 dict다(`core/cache.py`, `price_providers.py`의 `_snapshot_cache` 등). 재시작하면 비고, 워밍업이 끝날 때까지 `/api/market/prices`가 `{}`다.
- worker나 인스턴스를 늘리면 스케줄러 잡이 프로세스 수만큼 돈다. 리포트 LLM 비용과 다이제스트 발송이 중복된다. 캐시도 프로세스마다 다르다.
- `max_instances=1`은 같은 잡 id 안에서만 막는다. 다이제스트 잡, 1분 발송 잡, `/test` 요청은 서로 막지 않고 같은 pending 행을 동시에 보낼 수 있다.
- 관련 문제: C-08, M-15, R-06, N-04.

### 7.2 시각은 대부분 naive UTC다

- 모델 기본값은 `core/clock.utcnow()`로 시간대 없는 UTC다. 비교할 때는 같은 함수를 쓴다.
- 예외 두 가지가 있다.
  - 리포트 쿨다운은 `datetime.now()`(로컬 시각)로 계산한다(`ai_service.py:951`). UTC 호스트에서는 맞고, KST 로컬 실행에서는 쿨다운이 걸리지 않는다. 리포트 잡의 첫 실행 시각도 `datetime.now()`다(`main.py:231`).
  - `comments.created_at`, `comment_reports.created_at`은 KST timezone 있는 값이다.
- 관련 문제: R-05, C-14.

### 7.3 `MARKET_LIVE_TICKERS` 밖의 티커는 가짜 데이터다

- 기본 live 티커는 9개다. 화면에 나오는 나머지 자산(예: AAPL, SK Hynix, ETH-USD)은 `demo_market_data.py`의 결정적 mock 값이다.
- `/api/market/prices` 응답에는 mock 표시가 없다. `_coerce_normalized_payload`가 `provider_meta`를 버린다. 프론트도 출처를 읽지 않는다.
- 새 티커를 추가하고 live 목록을 고치지 않으면 그럴듯한 가짜 가격이 나간다.
- 관련 문제: F-01, M-04.

### 7.4 사용자 요청은 리포트를 만들지 않는다

- 리포트는 `generate_daily_reports` 잡만 만든다. `POST /api/ai/generate/{ticker}`는 항상 403이다.
- 챗봇과 자산 상세는 `ai_reports`를 SELECT만 한다. 리포트가 없으면 404나 "아직 없음" 안내를 낸다.
- 새 기능에서 요청 경로로 `generate_report_for_ticker`나 `graph_app`을 부르지 않는다. 한 번에 LLM 호출이 여러 번 일어난다.
- 관련 문제: C-11. 저장된 리포트의 품질 표시는 R-01을 본다.

### 7.5 `ENVIRONMENT` 기본값은 이제 `production`이다

- `config.py:83`의 기본값이 `"production"`이다. 로컬에서 `.env`에 `ENVIRONMENT=development`가 없으면 `SECRET_KEY`가 없을 때 기동이 실패한다. localhost CORS도 빠진다.
- 반대로 `ENABLE_DB_SCHEMA_BOOTSTRAP` 기본값은 여전히 `True`다. 운영에서 마이그레이션만 쓰려면 이 값을 명시적으로 끈다.
- `settings`는 import 시점에 검증한다. 테스트는 import 전에 `DATABASE_URL` 같은 환경 변수를 설정한다(`test_favorites_api.py:10`).
- 관련 문제: C-01, C-16.

### 7.6 `PAYMENT_PROVIDER`는 명시해야 한다

- `resolve_payment_provider_name`은 `toss`와 `mock`만 받는다. 비었거나 오타면 `disabled`이고 checkout과 웹훅이 503이다.
- `mock`은 결제 없이 PLUS·PRO를 30일 연다. 데모 환경에서만 쓴다.
- `toss`는 빌링 인증 페이지까지만 동작한다. `/api/billing/toss/billing-key`는 항상 501이라 구독이 활성화되지 않는다.
- 관련 문제: B-01, B-06.

### 7.7 그 밖의 함정

- 알림의 가격·뉴스·리포트 평가는 스케줄러에 없다. 자동으로 만들어지는 이벤트는 다이제스트뿐이다(N-07).
- 동기 `urllib` 발송과 동기 Google 토큰 검증이 async 함수 안에 있다. 외부 서비스가 느리면 서버 전체가 멈춘다(N-03, C-02).
- 리포트 노드는 동기 함수이고 그 안에서 `_run_async`로 이벤트 루프를 새로 만든다(R-13). 노드 안에서 `await`를 쓸 수 없다.
- `/api/reports/{ticker}`는 티커 대소문자를 바꾸지 않는다. `nvda`는 404다(C-17).
- 프론트 `apiClient`에는 인터셉터가 없다. 401을 받아도 자동 로그아웃이 없다.
