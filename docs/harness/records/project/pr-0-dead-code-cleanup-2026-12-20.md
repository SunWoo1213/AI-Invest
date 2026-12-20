# PR-0 죽은 코드 정리 기록 (2026-12-20)

- 브랜치: `pr-0/dead-code-cleanup` (커밋 전, 검토 대기)
- 계획: [issue-remediation-plan-2026-12-19.md](issue-remediation-plan-2026-12-19.md) 4절 PR-0
- 문제 근거: [FUNCTION_LEVEL_ANALYSIS.md](../../../architecture/FUNCTION_LEVEL_ANALYSIS.md)
- 결과: 코드와 테스트 19개 파일, +51 / −741줄. 동작 변화는 기본 설정 기준으로 없다.

## 왜 PR-0을 먼저 하나

**먼저 지우면 무엇을 막나.**
PR-1부터 PR-7은 `price_providers.py`, `market_service.py`, `ai_service.py`, `nodes.py`, `payment_service.py`를 고친다.
이 파일들에 도달하지 않는 분기가 섞여 있으면 고치는 사람이 그 분기까지 맞춰 고친다.
PR-1의 "가격 0이면 직전 값 유지" 규칙은 Stooq 폴백 세 군데에도 들어가야 할 것처럼 보였다.
그런데 그 세 군데는 기본 설정에서 한 번도 실행되지 않는다. 지우지 않으면 PR-1이 죽은 코드에 규칙을 심는다.
리뷰어도 같은 비용을 낸다. 변경이 실제 경로에 닿는지 휴면 경로에 닿는지 매번 따져야 한다.

**대안은 무엇이었나.**
대안은 각 PR이 자기 파일을 고칠 때 근처의 죽은 코드를 같이 지우는 방식이었다.
택하지 않았다. 이유는 둘이다.
- 한 PR에 "동작을 바꾸는 수정"과 "동작을 바꾸지 않는 삭제"가 섞인다. 테스트가 깨졌을 때 어느 쪽 탓인지 가르기 어렵다.
- PR-1~PR-7은 서로 독립으로 나눴다. 같은 죽은 코드를 두 PR이 따로 지우면 충돌이 난다.

삭제만 모은 PR은 검증 기준이 하나다. "전과 같게 동작하는가"만 보면 된다.

**동작이 그대로인지 어떻게 확인했나.**
- 지우기 전에 기호마다 저장소 전체(backend, frontend, tests, docs, compose, `.github`)를 grep했다. 살아 있는 호출자가 있으면 지우지 않았다.
- 기존 252개 테스트를 돌렸다. 지운 기능을 직접 검사하던 14개만 지웠고 나머지 238개는 그대로 통과한다.
- 지우기 전 코드(HEAD를 임시 worktree로 꺼냄)와 지운 뒤 코드를 같은 설정으로 띄웠다. `/health`, `/api/market/prices`, `/api/market/history/^GSPC` 응답을 비교했다. 키 278개와 값이 모두 같았다.
- 프론트는 `npm run lint`, `npm run build`가 통과한다.

## 항목별 기록

### R-09 `MemorySaver` 체크포인터

- **무엇이었나.** 리포트 그래프를 `workflow.compile(checkpointer=MemorySaver())`로 컴파일했다. 실행할 때 `thread_id=ticker`를 넘겼다.
- **왜 죽었나.** 체크포인트를 읽는 코드가 없다. `get_state`, `get_state_history` grep 결과 0건이다. 실행마다 `initial_state`에 모든 필드를 새로 넣으므로 이전 체크포인트가 필요 없다.
- **어떻게 죽게 됐나.** 첫 그래프 구현 a792f83(2026-03-19)에서 들어왔다. 읽는 코드가 생긴 적이 없다. 넣은 이유를 적은 기록은 없다.
- **무엇을 지웠나.** `MemorySaver` import와 인스턴스, `ai_service.py`의 `config={"configurable": {"thread_id": ticker}}`. 이제 `workflow.compile()`이다. 기동 확인에서 `graph_app.checkpointer`가 `None`이다.
- **배울 점.** 체크포인터는 "멈췄다가 이어서 실행", "사람 승인 뒤 재개", "같은 대화 이어 가기"에 쓴다. 이 그래프는 매번 처음부터 끝까지 한 번에 돈다. 그래서 체크포인터는 쓰기만 하는 저장소가 된다. 장기 실행 프로세스에서 6시간마다 티커별 상태(직전 리포트 전문 포함)가 메모리에 쌓인다. 또 같은 `thread_id`로 다시 실행하면 이전 실행의 상태 위에 입력이 덧씌워진다 [추정: LangGraph 체크포인터 동작]. 지금은 모든 필드를 넣어서 문제가 드러나지 않았다. 누군가 `initial_state`에서 필드 하나를 빼면 직전 실행의 값이 조용히 새어 들어온다. 쓰지 않는 기능은 비용만이 아니라 숨은 결합도 만든다.

### R-16 쓰기만 하는 State 필드와 설정

- **무엇이었나.**
  - State 필드 `retry_count`, `asset_category`, `generation_metadata`
  - 설정 `REPORT_CRITIC_MODE`, `ENABLE_LLM_REPORT_CRITICS`, `REPORT_SCHEDULER_COVERAGE`
- **왜 죽었나.**
  - `retry_count`: 노드 네 곳에서 +1만 한다. 라우터는 `revision_count`를 본다. grep 결과 앱 코드에서 읽는 곳 0건이다.
  - `asset_category`, `generation_metadata`(State 필드): 초기값만 넣고 어떤 노드도 읽지 않는다. 같은 이름의 값은 `report_facts["asset_category"]`와 반환값 `result["generation_metadata"]`에 따로 있고 그쪽은 쓰인다.
  - `REPORT_CRITIC_MODE`, `ENABLE_LLM_REPORT_CRITICS`: `metadata_json`에 값을 적기만 한다. 분기하는 코드가 없다. `true`로 바꿔도 LLM critic은 돌지 않는다.
  - `REPORT_SCHEDULER_COVERAGE`: `conservative`가 아니면 경고 로그만 남긴다. 동작은 같다.
- **어떻게 죽게 됐나.**
  - `retry_count`: a792f83(2026-03-19)에서 처음부터 라우터가 `revision_count`를 봤다. `retry_count`는 시작부터 쓰기 전용이었다.
  - 세 설정: 2e8d35f(2026-05-31 "리포트 퀄리티 + 챗봇 도입")에서 추가됐다. 처음부터 동작에 연결되지 않았다.
  - `asset_category`, `generation_metadata` State 필드: 확인 안 됨.
- **무엇을 지웠나.** State 필드 3개와 노드의 `retry_count` 증가 4줄, 초기 상태의 세 키, 메타데이터의 `critic_mode`·`llm_report_critics_enabled` 키, 설정 3개, 커버리지 경고 블록. 테스트 입력 dict의 `"retry_count": ...` 줄도 뺐다.
- **배울 점.** 쓰기만 하는 필드는 해롭다. 읽는 사람은 이름을 보고 "재시도 횟수로 무언가를 제어하겠지"라고 믿는다. 실제 제어는 `revision_count`가 한다. 두 이름이 같은 일을 하는 것처럼 보여서 루프 상한을 고칠 때 엉뚱한 값을 고칠 수 있다. 설정은 더 해롭다. 운영자가 `ENABLE_LLM_REPORT_CRITICS=true`로 바꾸고 기능이 켜졌다고 믿는다. 메타데이터에도 `true`가 찍히니 확인해도 속는다. 설정은 동작을 약속한다. 약속을 지키지 않는 설정은 지운다.

### R-17 코드와 맞지 않는 주석·이름

- **무엇이었나.**
  - `bull_agent_node`, `bear_agent_node`: LLM을 부르지 않는 순수 코드인데 이름이 "agent"다.
  - `state.py`의 "Backward compatibility fields" 주석: 비호환 필드가 없다.
  - 쿨다운 건너뜀 로그 "오늘 리포트 이미 존재": 실제 기준은 6시간 쿨다운이다.
  - 리포트 생성 시작·종료 로그가 `main.py` 래퍼와 `generate_daily_reports` 양쪽에서 찍혔다.
- **왜 죽었나.** 이름과 주석이 코드 동작과 다르다. 래퍼 `run_daily_reports_job`은 로그 두 줄과 `try/except`뿐이었다. `generate_daily_reports`가 같은 로그를 찍고 모든 예외를 이미 잡는다.
- **어떻게 죽게 됐나.** 노드 이름은 2e8d35f(2026-05-31)에서 "새 LLM 호출 없이" 만든 노드에 agent 이름을 붙였다. 로그 중복의 시작 시점은 확인 안 됨.
- **무엇을 지웠나.** 이름을 `bull_thesis_node`, `bear_thesis_node`로 바꿨다(테스트 import 포함). 주석을 "Final outputs read by ai_service"로, 로그를 "쿨다운 안에 리포트가 있어 건너뜀"으로 고쳤다. 래퍼를 지우고 스케줄러에 `generate_daily_reports`를 직접 등록했다. 잡 id `generate_daily_reports`는 그대로다.
- **배울 점.** 이름은 비용 판단에 쓰인다. "agent"라는 이름을 보면 LLM 호출 비용을 의심하게 된다. 로그가 두 번 찍히면 grep으로 실행 횟수를 셀 때 두 배로 센다.
- `tools.py`의 "for the clone scope" 주석은 P0 수정(5cfcaee)에서 계산기를 바꿀 때 이미 없어졌다.

### H-15 챗봇 주석

- **무엇이었나.** `chat_grounding.py` 모듈 설명이 "performs no new network calls"라고 했다. `config.py` 주석은 챗봇 LLM 경로를 "tool-grounded"라고 했다.
- **왜 틀렸나.** 모듈 자체는 네트워크를 부르지 않는다. 그러나 같은 흐름의 `chat_service._market_summary_response`가 `fetch_latest_asset_context`를 부르고, 캐시가 TTL보다 오래되면 외부 공급자를 부른다. 챗봇 LLM은 `with_structured_output` 하나만 쓴다. 에이전트 도구가 없다.
- **어떻게 틀리게 됐나.** 확인 안 됨.
- **무엇을 고쳤나.** 모듈 설명에 "이 모듈은 부르지 않지만 호출자가 TTL이 지나면 공급자를 부른다"를 적었다. config 주석은 "assembled grounding data (it has no agent tools)"로 고쳤다.
- **배울 점.** "네트워크 호출 없음" 같은 주석은 비용·지연을 판단할 때 그대로 믿는다. 주석은 모듈 경계 안의 사실만 말하고, 경계 밖에서 일어나는 일은 따로 적는다.

### M-12 기본 설정에서 도달하지 않는 경로 (Stooq와 미사용 기호)

- **무엇이었나.**
  - Stooq 폴백 전체: PoW 챌린지 풀이(`_parse_stooq_challenge`, `_solve_stooq_challenge`, `_get_stooq_text`), CSV 파서, `fetch_stooq_history`, `_fetch_stooq_snapshot`, 심볼 표, 쿠키 캐시, 설정 3개(`STOOQ_API_KEY`, `ENABLE_STOOQ_FALLBACK`, `STOOQ_FETCH_TIMEOUT_SECONDS`)
  - 빈 집합 `STOOQ_PRIMARY_SYMBOLS`, `STOOQ_FX_SYMBOLS`와 그 분기
  - `^NDX` 매핑
  - `market_service`의 `_normalize_payload`, `ALL_ASSETS`, `NEWS_ASSETS`
  - `macro_service`의 `ALPHA_VANTAGE_API_KEY`와 설정, `fetch_kr_bond_data` 안의 쓰지 않는 `url` 변수
  - `main.py`의 `fetch_kr_bond_data`, `fetch_us_bond_data` import
- **왜 죽었나.**
  - `ENABLE_STOOQ_FALLBACK` 기본값이 `False`다. 빈 집합 두 개는 어떤 설정으로도 분기에 들어가지 않는다.
  - 켜도 소용이 없었다. [STOOQ_APIKEY_GUIDE.md](../../../guides/STOOQ_APIKEY_GUIDE.md) 2026-06-10 기록에 "새 키로도 모든 심볼이 빈 200 응답, PoW는 성공"이라고 적혀 있다.
  - `^NDX`는 자산 목록(`INDICES`)에 없다. 나스닥 카드는 `^IXIC`(FRED)를 쓴다.
  - 나머지 기호는 grep 결과 앱·테스트·프론트에서 읽는 곳 0건이다.
- **어떻게 죽게 됐나.**
  - Stooq: 6ad6973·ae36d24·d495f70(2026-06-09)에서 나스닥·환율용으로 들어왔다. 다음 날 ce8c0eb(2026-06-10 "나스닥 지수 API 수정")에서 Stooq 무료 CSV가 막혀 나스닥을 FRED로 옮겼다. 그때 두 집합을 비우고 코드는 "휴면 폴백"으로 남겼다. 기능 교체 뒤에 남은 흔적이다.
  - `ALL_ASSETS`, `NEWS_ASSETS`, `ALPHA_VANTAGE_API_KEY`: a792f83(2026-03-19)에서 정의됐다. 이후 읽는 코드가 생긴 적이 없다.
  - `_normalize_payload`: 20308fe(2026-06-03 "API 변경")에서 마지막 호출이 사라졌다.
  - `main.py`의 두 import: 확인 안 됨.
- **무엇을 지웠나.** 위 목록 전부. `price_providers.py`에서만 246줄이 줄었다. 쓰지 않게 된 `csv`, `hashlib`, `io` import도 지웠다.
- **배울 점.** "기본값 false로 꺼 둔 폴백"은 살아 있는 코드처럼 보인다. 이 경우 켜도 빈 응답만 오는 상태였다. 휴면 코드에는 유지비가 든다. 이 PR 전까지 Stooq 테스트가 12개 돌았고, PR-1은 가격 0 규칙을 그 경로에도 넣어야 할 뻔했다. 또 PoW 풀이는 상대 사이트의 봇 차단을 우회하는 코드다. 쓰지 않는데 남겨 둘 이유가 없다.

### M-13 세 번 반복된 live 판정과 복붙 함수

- **무엇이었나.**
  - 비-live면 mock을 쓰는 판정이 `fetch_asset_data`, `ensure_price_cache_for_ticker`, `_collect_prices_group` 세 곳에 있었다.
  - `_is_latest_context_fresh`와 `_is_latest_context_force_refresh_cooldown`은 기준 초만 다른 같은 함수였다.
  - `_resolve_provider_news_symbol`은 `COMMODITIES_NEWS_SYMBOLS`와 같은 매핑(XAU→GC=F, XAG→SI=F)을 if문으로 다시 적었다.
- **왜 중복이었나.** 두 호출자는 판정 뒤에 결국 `fetch_asset_data`를 부른다. `fetch_asset_data`가 이미 같은 판정을 한다. mock 경로 결과도 같다(`_coerce_normalized_payload(mock_price_payload(...))`).
- **어떻게 생겼나.** 두 신선도 함수는 20308fe(2026-06-03)에서 하나를 복사해 만들었다. live 판정 중복의 시작 시점은 확인 안 됨.
- **무엇을 바꿨나.** 호출자 두 곳의 판정을 지우고 `fetch_asset_data` 한 곳에 남겼다. 두 신선도 함수를 `_fetched_within(payload, now, seconds)` 하나로 합쳤다. 심볼 변환은 `COMMODITIES_NEWS_SYMBOLS.get(...)`으로 바꿨다.
- **배울 점.** 같은 규칙이 세 곳에 있으면 바꿀 때 세 곳을 다 찾아야 한다. 하나를 놓치면 화면과 리포트가 다른 가격을 본다. 규칙은 그 결정을 책임지는 함수 한 곳에 둔다.
- 테스트 하나를 고쳤다. `test_market_price_collection_mocks_non_live_tickers`는 "비-live 티커는 `fetch_asset_data`를 부르지 않는다"를 검사했다. 이것은 구현 세부다. 지키려던 행동은 "비-live 티커는 공급자를 부르지 않는다"이다. 그래서 가짜를 `fetch_market_snapshot`(공급자 입구)으로 옮겼다. 테스트는 행동을 검사해야 내부를 바꿔도 깨지지 않는다.
- 테스트 이름 `test_fx_snapshot_falls_back_when_stooq_empty`는 지운 동작을 가리켰다. Stooq를 빼면 바로 아래 `..._keeps_open_rate_without_stooq_fallback`과 같은 테스트가 되어 지웠다. 남은 쪽은 `test_fx_snapshot_keeps_open_rate_without_change`로 이름을 바꿨다.

### M-16 `LEGACY_KR_BOND_CODES`

- **무엇이었나.** `"0101500"`, `"0102000"`을 ECOS 항목 코드로 그대로 통과시키는 호환 경로. history 라우트의 국채 티커 목록에도 두 값이 있었다.
- **왜 죽었나.** 지금 ECOS 코드는 9자리(`010190000` 등)다. 7자리 옛 코드는 ECOS에서 빈 결과를 낸다. 두 값은 기본 `MARKET_LIVE_TICKERS`에 없어서 라우트에서 mock으로 빠진다. 앱·프론트 호출자 0건이다.
- **어떻게 죽게 됐나.** a792f83(2026-03-19)에서 "legacy caller" 호환으로 들어왔다. 그 호출자가 무엇이었는지는 확인 안 됨.
- **무엇을 지웠나.** 상수, `_normalize_kr_bond_item_code`의 호환 분기, 라우트 목록의 두 값. 라우트 자체는 PR-8 대상이라 그대로 뒀다.
- **배울 점.** "하위 호환" 코드는 누가 아직 쓰는지 적어 두지 않으면 지울 수 없게 된다. 호환 경로를 넣을 때는 대상과 제거 조건을 함께 적는다.

### B-11 호출자 없는 checkout 세션

- **무엇이었나.** `PaymentProvider.create_checkout_session`과 mock·Toss 구현, 설정 `PAYMENT_MOCK_CHECKOUT_BASE_URL`, 라우터의 `else` 분기.
- **왜 죽었나.** `get_payment_provider`는 mock 아니면 toss만 돌려준다. 라우터는 mock이면 `activate_mock_subscription`으로 바로 끝내고, toss면 `create_toss_billing_auth_session`을 부른다. `else`에 올 공급자가 없다. Toss 구현은 항상 예외만 던졌다.
- **어떻게 죽게 됐나.** 2026-06-08에 두 갈래로 우회됐다. 8a1530e("토스 페이먼츠 도입")가 toss 분기를, 4c46c2e가 mock 즉시 활성화 분기를 라우터에 넣었다. 그 뒤로 원래 인터페이스는 부르는 곳이 없다. 설계 변경 뒤에 남은 흔적이다.
- **무엇을 지웠나.** 세 메서드, 설정 하나, 라우터 `else`. 라우터는 mock 조기 반환 뒤 Toss 세션을 바로 만든다. `CheckoutSession` 데이터클래스는 Toss 세션이 쓰므로 남겼다.
- **배울 점.** 인터페이스를 우회하는 분기를 넣으면 인터페이스가 거짓말을 시작한다. 새 경로를 만들면 옛 인터페이스를 같은 변경에서 지운다.

### C-12 쓰이지 않는 billing 설정

- **무엇이었나.** `ENABLE_BILLING_SCHEDULER`, `BILLING_RENEWAL_INTERVAL_MINUTES`, `BILLING_RETRY_LIMIT`, `BILLING_RETRY_BACKOFF_HOURS`와 검증기 2개.
- **왜 죽었나.** 정기 결제 스케줄러가 없다. 네 값을 읽는 코드가 0건이다. 기본값(`False`, 60, 3, 24)이 무엇이든 동작이 같다.
- **어떻게 죽게 됐나.** 8a1530e(2026-06-08)에서 만들지 않은 스케줄러를 위해 설정부터 넣었다.
- **무엇을 지웠나.** 설정 4개와 검증기 2개.
- **배울 점.** 문서에는 "실제 돈을 청구할 수 있어 기본 비활성"이라고 적혀 있었다. 읽는 사람은 스케줄러가 있다고 믿는다. 설정은 기능이 생길 때 같이 넣는다.

### F-15 `token ||` 이중 읽기

- **무엇이었나.** `AssetDetail.jsx`의 `const authToken = token || localStorage.getItem("token")`.
- **왜 중복이었나.** `authStore`는 `localStorage`의 토큰으로 초기화한다. `login`과 `logout`이 `localStorage`와 스토어를 같이 바꾼다. 토큰을 `localStorage`에 쓰는 곳은 `authStore`뿐이다(grep). 두 값은 한 탭 안에서 항상 같다.
- **어떻게 생겼나.** 두 코드 모두 a792f83(2026-03-19)에서 들어왔다. 처음부터 중복이었다.
- **무엇을 바꿨나.** `const authToken = token;`
- **배울 점.** 진실 소스가 둘이면 둘이 달라지는 순간이 버그다. 스토어가 있으면 스토어만 읽는다.

### F-16 쓰이지 않는 스토어 필드

- **무엇이었나.** `subscriptionStore`의 `currentPeriodStart`, `currentPeriodEnd`, `cancelAtPeriodEnd`. `chatStore` 메시지의 `intent`, `requiresAuth`.
- **왜 죽었나.** `frontend/src` 전체 grep에서 읽는 곳 0건이다.
- **어떻게 죽게 됐나.** 구독 필드는 2c92693(2026-06-01), 챗봇 필드는 2e8d35f(2026-05-31)에서 들어왔다. 둘 다 읽는 화면이 생긴 적이 없다.
- **무엇을 지웠나.** 다섯 필드의 저장 코드.
- **배울 점.** 서버 응답을 "혹시 몰라" 전부 스토어에 옮기면 어떤 값이 화면 계약인지 알 수 없게 된다. 화면이 읽는 값만 담는다.
- MyPage의 `setStatusMessage` 3연속 호출은 P0 수정(5cfcaee)에서 이미 한 번으로 줄었다.

## 건너뛴 항목

| 항목 | 이유 |
|---|---|
| R-16 fact matrix의 `stale_after_hours`, `ui_note`, `collector_source`, `display_label` | `report_facts`가 합성 노드 프롬프트에 그대로 들어간다(`nodes.py` synthesizer `report_facts:\n{report_facts}`). 지우면 LLM 입력이 바뀐다. 픽스처 비교가 있는 PR-4로 넘긴다 |
| R-16 `prior_report_delta` | 리서치 패킷의 한 섹션으로 writer에게 간다. 지우면 프롬프트가 바뀐다. R-15와 함께 PR-4 |
| R-16 `StructuredFacts.asset_category` | LLM 구조화 출력 스키마다. 지우면 LLM 출력 형식이 바뀐다. State 필드만 지웠다 |
| R-17 `analysis_result`·`final_report`·`draft_report` 통합 | 이름 정리가 아니라 상태 흐름과 저장값 변경이다. PR-4 |
| H-15 `chat_tools` 모듈 이름 | PR-3이 이 파일을 크게 고친다. 이름은 PR-3에서 바꾼다 |
| H-15 신고 사유 UI | 사유를 저장하려면 컬럼이 필요하다. PR-3b(4-2절) |
| M-12 `/api/market/history` 라우트 | 라우트 삭제는 PR-8 |
| M-12 `external_api_service.py`의 미사용 함수 | 파일 전체를 PR-4 1단계에서 지운다(M-08) |
| M-13 `provider_meta.license_scope` | `/api/market/history` 응답 본문에 나간다. 지우면 응답이 바뀐다. 출처 표시를 다루는 PR-5a에서 정한다. Stooq 쪽 값은 Stooq와 함께 사라졌다 |
| C-12 `NOTIFICATION_EVALUATION_INTERVAL_MINUTES` | N-07 취소. PR-9에서 `evaluate_notifications`를 스케줄러에 연결할 때 쓴다 |
| C-12 `API_V1_STR` | PR-8 |
| B-11 `tier_from_plan_id`의 toss 분기 | 없는 분기를 더하는 일이라 삭제가 아니다. 지금은 mock 웹훅만 이 함수를 부른다 |
| F-15 `favoriteStore.getStoredToken` | 고치려면 `authStore`↔`favoriteStore` 순환 import가 생긴다. 계획의 PR-0 문구는 `token ||`만 지목한다. 스토어 구조를 다루는 PR-6에서 정한다 |
| `.env.example` | 이 세션에서 파일 접근 권한이 거부됐다. 아래 키를 사람이 지워야 한다: `ALPHA_VANTAGE_API_KEY`, `STOOQ_API_KEY`, `ENABLE_STOOQ_FALLBACK`, `STOOQ_FETCH_TIMEOUT_SECONDS`, `REPORT_SCHEDULER_COVERAGE`, `ENABLE_LLM_REPORT_CRITICS`, `REPORT_CRITIC_MODE`, `PAYMENT_MOCK_CHECKOUT_BASE_URL`, `ENABLE_BILLING_SCHEDULER`, `BILLING_RENEWAL_INTERVAL_MINUTES`, `BILLING_RETRY_LIMIT`, `BILLING_RETRY_BACKOFF_HOURS` |
| 스냅숏 문서 | `ARCHITECTURE.md`, `CODE_UNDERSTANDING.md`, `FEATURE_AUDIT_2026-12-19.md`, `PROJECT_FUNCTION_DETAIL_SPEC.md`, `docs/harness/features/*`, `feature-index.md`, `docs/deliverables/*`는 특정 시점 기록이라 고치지 않았다. 지운 설정 이름이 남아 있다 |

## 기본 설정이 아닐 때 달라지는 점

기본 설정에서는 동작이 같다. 아래는 기본값이 아닌 설정이나 로그에서만 보이는 차이다.
- `ENABLE_STOOQ_FALLBACK=true`를 넣어도 아무 일이 없다. 설정이 `extra="ignore"`라 기동은 된다. 원래도 Stooq는 빈 응답만 줬다.
- `MARKET_LIVE_TICKERS`에 `^NDX`나 `0101500`을 넣으면 history 라우트가 다른 분기로 간다. 둘 다 자산 목록에 없는 티커다.
- 새로 저장되는 리포트의 `metadata_json`에 `critic_mode`, `llm_report_critics_enabled` 키가 없다. API는 메타데이터를 `{}`로 숨기므로 화면에는 차이가 없다.
- 로그: 리포트 시작·종료 로그가 한 번씩만 찍힌다. APScheduler 잡 함수 이름이 `generate_daily_reports`로 보인다. 노드 로그가 `bull_thesis_node`, `bear_thesis_node`로 찍힌다.

## 지운 테스트 (14개)

| 파일 | 테스트 | 이유 |
|---|---|---|
| `test_price_providers.py` | `test_parse_stooq_csv_preserves_provider_dates` | 지운 `_parse_stooq_csv` 검사 |
| | `test_parse_stooq_csv_degrades_when_key_required` | 같음 |
| | `test_parse_stooq_challenge_detects_pow_html` | 지운 PoW 파서 검사 |
| | `test_parse_stooq_challenge_returns_none_for_csv` | 같음 |
| | `test_solve_stooq_challenge_finds_valid_nonce` | 지운 PoW 풀이 검사 |
| | `test_get_stooq_text_solves_pow_then_returns_csv` | 지운 `_get_stooq_text` 검사 |
| | `test_stooq_history_uses_configured_timeout` | 지운 `fetch_stooq_history`·설정 검사 |
| | `test_stooq_history_returns_stale_cache_when_refresh_fails` | 같음 |
| | `test_stooq_history_disabled_by_default` | 같음 |
| | `test_stooq_history_does_not_cache_empty_result` | 같음 |
| | `test_stooq_history_reuses_last_good_when_parse_empties` | 같음 |
| | `test_fx_snapshot_falls_back_when_stooq_empty` | Stooq를 빼면 `test_fx_snapshot_keeps_open_rate_without_change`와 같은 검사 |
| `test_market_warmup_timeout.py` | `test_stooq_fallback_is_disabled_by_default` | 지운 설정의 기본값 검사 |
| `test_macro_service.py` | `test_normalize_kr_bond_item_code_keeps_valid_code` | 지운 옛 코드 통과 경로 검사 |

고친 테스트(지우지 않음):
- `test_ai_report_quality_gate.py`: 입력 dict의 `retry_count` 제거, 노드 이름 변경.
- `test_price_providers.py`: 지운 설정의 `monkeypatch` 줄 제거, `test_market_price_collection_mocks_non_live_tickers`의 가짜 위치 변경(M-13 참고), 남은 Stooq 가짜 이름 정리.
- `test_market_warmup_timeout.py`: `test_fmp_settings_accept_configured_values`에서 `ENABLE_STOOQ_FALLBACK` 인자 제거.

## 검증 결과

| 검사 | 명령 | 결과 |
|---|---|---|
| 백엔드 테스트(전) | `pytest -q -p no:cacheprovider` (SQLite, CI용 env) | 252 passed |
| 백엔드 테스트(후) | 같음 | 238 passed (252 − 지운 14) |
| 프론트 lint | `npm run lint` | 통과 |
| 프론트 build | `npm run build` | 통과. 500 kB 청크 경고는 전부터 있다 |
| 그래프 컴파일 | `graph_app.checkpointer` | `None`. 노드 `bull_thesis_node`, `bear_thesis_node` 확인 |
| 실기동 비교 | HEAD worktree와 작업 트리를 같은 env로 기동(`ENABLE_MARKET_WARMUP=true`, `ENABLE_SCHEDULER=false`, `MARKET_LIVE_TICKERS=NONE`) | `/health` 같음. `/api/market/prices` 키 경로 278개와 값이 같음(`last_updated` 제외). `/api/market/history/^GSPC?period=1mo` 키 같음 |
| 지운 기호 잔존 | `git grep`으로 backend, frontend/src, `.github`, compose, scripts 검색 | 0건 |
| 새로 쓰이지 않게 된 import | 바뀐 파이썬 파일을 HEAD와 AST로 비교 | 0건 |

실기동은 모든 티커를 mock으로 둔 비교다. 외부 공급자를 부르는 live 경로는 단위 테스트로만 확인했다.

작업 중 실수 하나를 diff 검토에서 잡았다. `macro_service.py`의 같은 `url = (...)` 블록이 두 함수에 있었다. 문자열 치환이 두 곳을 다 지워서 `fetch_kr_bond_history`가 깨질 뻔했다. 바로 되살렸다. 문자열 치환으로 지울 때는 일치 횟수가 1인지 먼저 확인한다.

## diff 통계

```
$ git diff --shortstat -- backend/app frontend
 15 files changed, 40 insertions(+), 479 deletions(-)
$ git diff --shortstat -- backend/tests
 4 files changed, 11 insertions(+), 262 deletions(-)
```

코드와 테스트 합계는 19개 파일, +51 / −741이다. 문서 6개를 더한 추적 파일 전체는 `25 files changed, 87 insertions(+), 810 deletions(-)`이다. 새 파일인 이 기록은 이 수치에 들어가지 않는다.
