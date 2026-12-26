# 발견 문제 해결 계획 (P1~P4) — 2026-12-19 (독립 검토 반영판)

- 근거: [FUNCTION_LEVEL_ANALYSIS.md](../../../architecture/FUNCTION_LEVEL_ANALYSIS.md) (115건: 높음 23 · 중간 52 · 낮음 40)
- 선행: P0 보안 수정 완료 — [계획](p0-security-hotfix-plan-2026-12-18.md) · [구현](p0-security-hotfix-implementation-2026-12-18.md)
- 독립 검토: [issue-remediation-plan-review-2026-12-19.md](issue-remediation-plan-review-2026-12-19.md) — 검토자 2명이 찾은 결함 16건을 이 판에 반영했다.
- 상태: **계획만. 코드는 바꾸지 않았다.** 실행은 사용자가 6절 승인 표에 답한 뒤 PR 단위로 시작한다.
- 사용자 요청이 AI 리포트를 생성하는 경로: **어느 PR도 만들지 않는다.** 리포트는 사용자 요청이 아니라 정해진 생성기만 만든다. 지금은 스케줄러, 4-1절 이후에는 로컬 yfinance 생성기다. (**2026-12-22 개정:** 로컬 yfinance 생성기는 만들지 않는다. 리포트는 서버의 작업 프로세스에서 스케줄로만 만든다. 근거: 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절.)

**2026-12-22 개정.** 아래 표의 절은 뒤의 결정으로 바뀌었다. 바뀐 문장 끝에 "2026-12-22 개정"을 달았다. 원래 문장은 지우지 않았다. 리포트와 시세 수집에 대해서는 오른쪽 칸의 결정이 이 문서보다 앞선다. 약칭: 재구축 계획 = [report-pipeline-rebuild-plan-2026-12-22.md](report-pipeline-rebuild-plan-2026-12-22.md), 수집 설계 = [pr-daily-collection-design-2026-12-21.md](pr-daily-collection-design-2026-12-21.md), 단계 1 설계서 = [stage1-foundation-design-2026-12-22.md](stage1-foundation-design-2026-12-22.md), 점검 기록 = [pipeline-editor-sources-review-2026-12-22.md](pipeline-editor-sources-review-2026-12-22.md).

| 이 문서의 절 | 바뀐 것 | 바꾼 결정의 자리 |
|---|---|---|
| 머리의 생성 경로, 4-1, 4-4, 6절 승인 #1·#9 | 리포트는 서버의 작업 프로세스에서 스케줄로만 만든다. 로컬 yfinance 생성기와 리포트 ingest API를 쓰지 않는다 | 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절. 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다) |
| PR-5a | 가짜 값(`demo_mock`)과 "예시 데이터" 배지 대신 "자료 없음"을 보인다 | 단계 1 설계서 3.4의 셋째 방향, 수집 설계 12절 |
| 5절 C-08 줄 | 시세의 표는 `market_quotes`가 아니라 `market_observations`이고, 수집 기록은 `collection_runs`다. `market_news` 대신 발표와 공시를 저장하고 그 표의 이름은 단계 2의 설계서에서 정한다 | 수집 설계 10.6과 11.4의 D1, 재구축 계획 3.2와 5절 |

## 1. 무엇이 바뀌나

분석에서 나온 문제 115건 중 P0에서 끝낸 13건을 뺀 나머지를 하나도 빠뜨리지 않고 셋 중 하나로 정한다. 지금 고칠 것(A)은 PR 9개로 나눠, 위험이 낮고 다른 PR의 전제가 되는 것부터 처리한다.

## 2. 분류 기준

목표 구조는 Spring Boot API + Python/LangGraph 배치 워커 + Postgres 하나를 접점으로 쓰는 구조다. **다만 이전 시점이 정해지지 않았다.** 그래서 A로 넣는 조건은 "지금 사용자 피해가 있다" 또는 "작고 이전 뒤에도 남는다"로 제한했다. 이전이 곧 시작되면 PR-6·PR-7은 건너뛰고 B로 넘긴다.

| 구분 | 기준 |
|---|---|
| **A. 지금 고친다** | 구조와 상관없이 남는 문제(게이트 설계, 프론트 상태, 챗봇 판정, 정확성 버그), 또는 지금 사용자 피해가 나는 문제의 최소 수정 |
| **B. 이전할 때 고친다** | 해결책이 곧 목표 구조인 것(스케줄러·캐시 분리, 작업 테이블, outbox, Spring Security, 스키마 단일 소스, Toss 정기결제). 이전 설계서의 요구사항으로 옮긴다 |
| **C. 지운다** | 죽은 코드·쓰이지 않는 설정. **고치기 전에 먼저 지운다**(Subtract Before You Add). 승인이 필요 없는 코드 삭제는 PR-0, API 계약·파일·테이블 삭제는 승인 뒤 PR-8 |

## 3. PR 순서와 의존

```
PR-0 (코드 삭제) ──┬─> PR-1 (시세 정확성)
                   ├─> PR-2 (알림·결제·인증 정확성)
                   ├─> PR-3 (챗봇·커뮤니티 입력)
                   ├─> PR-4 (리포트 게이트) ──> PR-5b (리포트 품질 배지)
                   ├─> PR-5a (출처 표시) ───────┘
                   ├─> PR-6 (프론트 상태·오류) ──> PR-5b
                   └─> PR-7 (알림 발송 동시성·블로킹)   [PR-2 다음]
PR-8 (승인 필요 삭제·계약 변경) — 6절 답을 받은 뒤, 다른 PR과 독립
```

- PR-1·PR-2·PR-3·PR-4·PR-5a·PR-6은 PR-0 뒤에 서로 독립이다(만지는 파일이 겹치지 않게 나눴다).
- PR-4는 PR-1 뒤에 픽스처를 뜬다. 시세 0 고착이 고쳐진 입력으로 게이트를 비교해야 하기 때문이다.
- PR-5b는 PR-4(`sanitized_unreviewed` 값), PR-5a(리포트 `metadata` 노출), PR-6(오류 처리)이 끝난 뒤다.
- PR-7은 PR-2의 N-05·N-10(발송 대상·권한 규칙)이 먼저 있어야 한다.
- **사용자 검토 후 병합**: PR-4, PR-5b, PR-6, PR-8. 사용자가 보는 화면이나 리포트 판정이 바뀐다.

## 4. PR별 계획

### PR-0. 승인이 필요 없는 코드 삭제
- [x] 의존: 없음
- [x] 파일: `services/graph/graph.py`, `services/graph/nodes.py`, `services/graph/tools.py`, `services/ai_service.py`, `services/price_providers.py`, `services/market_service.py`, `services/macro_service.py`, `services/notification_service.py`, `services/payment_service.py`, `core/config.py`, `frontend/src/store/*.js`
- [x] 변경:
  - R-09 `MemorySaver` 제거(`workflow.compile()`)
  - R-16 쓰기만 하는 State 필드와 플래그(`REPORT_CRITIC_MODE`, `ENABLE_LLM_REPORT_CRITICS`, `REPORT_SCHEDULER_COVERAGE`)
  - R-17·H-15 코드와 맞지 않는 주석·이름
  - M-12 기본 설정에서 도달하지 않는 Stooq 경로
  - M-13 세 번 반복된 live 판정을 하나로
  - M-16 `LEGACY_KR_BOND_CODES`
  - ~~N-07 `evaluate_notifications` 삭제~~ → **취소(2026-12-20).** 가격·뉴스 알림을 완성하기로 해서 PR-9에서 스케줄러에 연결한다
  - B-11 호출자 없는 mock checkout 세션과 `PAYMENT_MOCK_CHECKOUT_BASE_URL`
  - C-12 쓰이지 않는 billing 설정(`API_V1_STR`은 PR-8)
  - F-15 `token ||` 이중 읽기
  - F-16 쓰이지 않는 스토어 필드와 MyPage의 중복 `setStatusMessage`
- [x] 결과: 동작 변화 없이 코드가 준다. 줄 수 감소를 기록에 남긴다.
- [x] 단위: 기존 252 테스트 통과. 지우는 테스트가 있으면 목록을 기록에 적는다.
- [x] 실기동: `uvicorn` 기동 후 `/health`, `/api/market/prices`가 기동 전과 같은 키를 돌려준다.
- [x] 프론트: `npm run lint`, `npm run build`.

결과 기록: [pr-0-dead-code-cleanup-2026-12-20.md](pr-0-dead-code-cleanup-2026-12-20.md). 건너뛴 항목과 이유도 거기 있다.

M-08(`external_api_service.py` 삭제)은 리포트 입력이 바뀌므로 여기서 하지 않고 PR-4의 첫 단계에 둔다.

### PR-1. 시세 정확성 (M-02, M-05, M-07, M-11, C-17 일부)
- [ ] 의존: PR-0
- [ ] 파일: `services/market_service.py`, `services/price_providers.py`, `services/macro_service.py`, `main.py`
- [ ] 변경:
  - **판정 위치를 `_collect_prices_group`의 개별 수집 한 곳으로 옮긴다.** `currentPrice`가 0이거나 비면 직전 값을 유지한다.
    - 지금은 `fetch_asset_data`가 예외 없이 0을 돌려준다(`market_service.py:159-172`, 재확인함). 그래서 직전 값 유지(`:376-381`)가 걸리지 않는다.
    - 원자재의 `DEFAULT_RESPONSE`(`macro_service.py:136-140`)와 채권 0도 같은 길로 막힌다.
  - 캐시 규칙 "0·빈 결과는 저장하지 않고 쿨다운만"은 **스냅숏·history 캐시에만** 둔다. FMP 12시간, CoinGecko·data.go.kr history 빈 결과가 대상이다.
    - `_cache_set` 공통 규칙으로 두지 않는다. market_cap처럼 정상값이 0일 수 있는 캐시와, 의도된 stale 재저장(`price_providers.py:1340`)이 오작동한다.
  - M-11: KRW=X 등락은 0 대신 `null`. 프론트 4곳의 하드코딩 숨김은 `null` 처리로 바꾼다.
  - C-17 일부: `/api/reports/{ticker}`와 커뮤니티 경로에서 티커를 대문자로 정규화한다. 인덱스는 B로 미룬다.
- [ ] 결과: 공급자 하나가 0을 돌려줘도 홈 카드와 리포트 입력은 직전 정상값을 유지한다.
- [ ] 단위: 공급자가 0을 돌려주는 가짜로 `update_prices_task`를 두 번 돌린다. 직전 값이 유지되고, FMP 스냅숏 캐시에 0 항목이 없어야 한다.
- [ ] 실기동: `MARKET_LIVE_TICKERS`의 한 티커에 대해 공급자 키를 일부러 비우고 기동한다. 그 카드가 0이 아니라 "직전 값" 또는 "데이터 없음"으로 보여야 한다.

### PR-2. 알림·결제·인증 정확성 (N-05, N-08, N-10, N-11, B-03, B-04, B-05, B-08, C-03, C-09 일부, C-15, C-18)
- [ ] 의존: PR-0
- [ ] 파일: `services/notification_service.py`, `api/notifications.py`, `services/payment_service.py`, `api/billing.py`, `api/auth.py`, `services/profile_service.py`, `api/profile.py`, `main.py`
- [ ] 변경:
  - N-08: digest 생성 조건에 `daily_digest_enabled`를 넣는다.
  - N-05: `/test`는 요청한 사용자의 이벤트만 보낸다.
  - N-10: 발송 직전 권한을 다시 본다. **단 `event_type="welcome"`은 제외한다.** 환영 메일은 FREE 사용자에게도 가야 한다(검토 결함 1).
  - N-11: `exclude_unset` 기준으로 `None`도 반영한다.
  - B-03: `failed` 웹훅 재전송은 조건부 갱신으로 집는다. `UPDATE billing_events SET processed_status='processing' WHERE id=:id AND processed_status='failed'`의 rowcount가 1일 때만 처리하고, `payload_hash`가 같은지도 본다. 동시 재전송 두 건이 둘 다 처리되지 않는다.
  - B-04: `IntegrityError`가 나면 예외 메시지가 아니라 `find_billing_event`로 다시 조회해 중복인지 판정한다. SQLite에서도 같은 방식으로 판정된다.
  - B-05: provider가 `toss`가 아니거나 서명 검증 수단이 없으면 웹훅 본문을 `billing_events`에 저장하지 않고 로그만 남긴다. 인증 없는 요청으로 행이 무한히 늘던 것을 막는다.
  - B-08: `success_url`·`cancel_url`은 `FRONTEND_BASE_URL`과 origin이 같을 때만 받는다.
  - C-03(승인 #2): 기존 `google_sub`가 있고 다르면 409.
  - C-09 일부: 닉네임 경합 시 `IntegrityError` → 409. 인덱스는 승인 #4.
  - C-15: 스케줄러 잡은 `async with AsyncSessionLocal()`을 직접 쓴다.
  - C-18: `GET /api/profile/me`는 설정 행을 만들지 않고 기본값을 돌려준다.
- [ ] 단위:
  - FREE 사용자 환영 이벤트 발송
  - 다른 사용자 이벤트를 `/test`가 보내지 않음
  - 같은 failed 웹훅 동시 2건 → 구독 전이 1회
  - 다른 `google_sub` 409
  - digest 끔 → 이벤트 0건
- [ ] 실기동: mock 결제 사용자로 checkout(`success_url`을 다른 origin으로) → 서버 설정 URL로 돌아온다.

### PR-3. 챗봇·커뮤니티 입력 (H-05, H-06, H-07, H-08, H-09, H-10, H-11, H-13, H-04 일부)
- [ ] 의존: PR-0
- [ ] 파일: `schemas.py`, `services/chat_tools.py`, `services/chat_service.py`, `services/chat_llm.py`, `services/chat_grounding.py`, `api/community.py`, `api/chat.py`
- [ ] 변경:
  - 의도 판정을 "우선순위가 적힌 규칙 표 + 단어 경계 매칭"으로 바꾼다(Model the Domain).
    - 1글자 별칭은 단독 토큰일 때만 인정한다.
    - 티커는 알려진 목록과 교차 확인한다.
    - `context.ticker`도 알려진 목록에 있을 때만 쓴다.
  - 수치 가드는 프롬프트에 준 것과 같은 포맷의 문자열과 비교한다.
  - LLM 경로 앞에 비금융 규칙 필터를 둔다.
  - 기존 API 범위 안의 입력 제한:
    - `role`은 `Literal["user","assistant"]`
    - 댓글은 1~1000자(Pydantic)
    - 커뮤니티 자산 경로는 ticker로만 해석
  - H-04 일부: 사용자별 챗봇 LLM 호출 일일 상한 30회(4-2절). 다중 프로세스 rate limit은 B로 미룬다. **LLM 과금 노출이라 A로 올렸다**(검토 결함 7).
- [ ] 단위: 대표 질문 세트를 표로 고정한다. "오늘 시장 요약"은 market_summary, "지금 금융 뉴스"는 금(XAU)이 아니어야 하고, "삼성전자 리포트", "금 시세", "MS 주가"도 포함한다. 상한 초과 시 LLM을 부르지 않는다.
- [ ] 실기동: LLM 끈 상태로 대표 질문 5개를 `/api/chat`에 보낸다. 의도와 엔티티가 표와 같아야 한다.

### PR-4. 리포트 품질 게이트 (M-08, R-01, R-02, R-03, R-07, R-08, R-12, R-14, R-15, R-18) — 승인 #1
- [ ] 의존: PR-0, PR-1
- [ ] 파일: `services/graph/nodes.py`, `services/ai_service.py`, `services/external_api_service.py`(삭제), `services/price_providers.py`
- [ ] 단계 (각 단계 뒤 픽스처 비교):
  1. **기준선**: 지금 코드로 픽스처 비교 도구(`backend/scripts/gate_replay.py`)를 만든다(Build the Lever). 저장된 리포트의 `report_facts`·초안을 떠서 게이트를 순수 함수로 다시 돌리고, 자산군별(미국 주식·국내 주식·지수·원자재·채권·코인) 통과/차단 표를 낸다.
     - **한계**: 저장에 성공한 리포트만 있다(R-11, 실패는 기록되지 않음). 그래서 재시도·비용 증가는 이 표로 추정할 수 없다. 기록에 이 생존 편향을 적는다.
  2. M-08: 리포트 노드가 `external_api_service.py` 대신 `price_providers` 한 벌을 쓰게 하고 파일을 지운다. 기준선과 비교한다.
  3. R-03: 숫자 허용 집합에서 `structured_facts`를 뺀다.
     - **같은 PR에서 writer·fact_checker 프롬프트의 "structured_facts의 숫자를 쓰라" 지시(`nodes.py:911, 922, 1016`)도 고친다.** 안 고치면 재시도만 는다(검토 결함 5).
     - 미국 주식이 아닌 자산은 provider 구조화 값이 비어 거시 숫자가 모두 미지원이 된다. 자산군별 표에서 차단이 늘면, 이미 수집 중인 결정적 거시값(DGS10, 환율 등)을 `report_facts`에 넣는 것을 먼저 한다.
  4. R-02: 정성 근거에서 risk 노드 문구, limitation 문구, `bull_thesis`·`bear_thesis`·`risk_review`(LLM 출력에서 만들어짐, `nodes.py:452-454, 664-721`)를 뺀다.
  5. R-01: 루프 소진 후 정제·재검증으로 저장한 리포트는 `quality_status="sanitized_unreviewed"`.
     - 폴백 뒤 `_build_generation_metadata`가 `"pass"`로 덮으므로(`ai_service.py:689, 875`) 그 뒤에 설정한다.
     - 화면 배지는 PR-5b, 챗봇·digest 표기도 PR-5b에서 한다.
  6. R-12·R-15: 외부 텍스트를 데이터 블록으로 구분한다. 직전 리포트는 결정적 팩트만 넘긴다.
  7. R-07·R-08·R-14:
     - `revision_count`는 실패 회차만 센다.
     - `data_as_of`는 `report_facts.price.as_of`만 쓴다.
     - 편집장 피드백은 **최근 실패 1회분만** 넘긴다. 누적하면 프롬프트 토큰이 는다.
  8. R-18: 기준은 그대로 두고 의도만 docstring에 적는다.
- [ ] 결과: 자산군별 통과/차단 표 4벌(기준선, M-08 후, R-03 후, R-02 후)을 기록에 남긴다. 사용자가 그 표를 보고 병합을 정한다.
- [ ] 단위:
  - "누락된 필수 팩트: regulatory_or_etf_news"만으로 통과하던 사례가 실패해야 한다.
  - `structured_facts`에만 있는 숫자가 실패해야 한다.
  - 폴백 저장본의 `quality_status`가 `sanitized_unreviewed`여야 한다.
- [ ] 실기동: 실제 LLM은 부르지 않는다. 스케줄러를 끈 상태로 기동해 리포트 조회가 기존 저장본을 그대로 돌려주는지 확인한다.

### PR-5a. 데이터 출처 표시 (F-01, M-04, M-10 나머지, F-12 백엔드)
- [ ] 의존: PR-0 (`as_of`가 의미 있으려면 PR-1 권장)
- [ ] 파일: `services/market_service.py`, `main.py`, `schemas.py`, `frontend/src/pages/*`, `components/ReportCard.jsx`
- [ ] 변경:
  - `/api/market/prices`·스냅숏 응답에 `source`(provider 이름 또는 `demo_mock`)와 `as_of`를 싣는다. (**2026-12-22 개정:** 가짜 값(`demo_mock`)으로 채우지 않는다. 값이 없으면 "자료 없음"이다. 근거: 단계 1 설계서 3.4의 셋째 방향, 수집 설계 12절.)
  - latest-context `source_status`는 `fresh`/`stale`/`unavailable` enum으로 바꾸고, 실패 시 직전 성공 payload를 유지한다.
  - 리포트 `metadata`는 **화이트리스트 2개만** 담는다: `quality_status`, `data_as_of`. 지금 `{}`인 것은 provider 예외·URL 유출을 막으려는 의도적 결정이다(`main.py:490-495`, 재확인함). 다른 필드는 계속 내보내지 않는다(승인 #9).
  - 프론트:
    - `demo_mock`이면 "예시 데이터" 배지를 붙이고, `as_of`는 "기준 시각"으로 보여준다. (**2026-12-22 개정:** 가짜 값(`demo_mock`)으로 채우지 않는다. 값이 없으면 "자료 없음"이다. 근거: 단계 1 설계서 3.4의 셋째 방향, 수집 설계 12절.)
    - ReportCard의 가짜 객체 분기(`AssetDetail.jsx:129` `scheduled_pending` 등)를 enum 분기로 바꾼다.
  - `force_refresh` 처리는 승인 #10 결과를 따른다.
- [ ] 단위: 응답 계약 테스트를 둔다. `source`·`as_of`가 있어야 하고, `metadata` 키는 정확히 두 개, enum 밖의 값은 없어야 한다.
- [ ] 실기동: live 목록 밖 티커 상세 화면에 "예시 데이터" 배지가 보이고, live 티커에는 보이지 않는다. (**2026-12-22 개정:** 가짜 값(`demo_mock`)으로 채우지 않는다. 값이 없으면 "자료 없음"이다. 근거: 단계 1 설계서 3.4의 셋째 방향, 수집 설계 12절.)

### PR-5b. 리포트 품질 배지 (R-01 표시)
- [ ] 의존: PR-4, PR-5a, PR-6
- [ ] 변경: `sanitized_unreviewed`를 ReportCard는 "자동 검증만 통과" 배지로 보여준다. 챗봇 리포트 답변(`chat_service.py:507-519`)과 digest(`notification_service.py:921-924`)는 같은 문구를 한 줄 붙인다.
- [ ] 실기동: 해당 상태의 리포트 1건을 시드한다. 화면, 챗봇 답변, digest 본문 세 곳에서 문구가 보여야 한다.

### PR-6. 프론트 상태·오류 처리 (F-02, F-03, F-04 일부, F-06, F-08, F-09, F-10, F-11, F-14, F-18, F-19)
- [ ] 의존: PR-0
- [ ] 파일: `App.jsx`, `pages/AssetDetail.jsx`, `pages/MyPage.jsx`, `pages/Login.jsx`, `utils/apiClient.js`, `store/*.js`
- [ ] 변경:
  - F-02·F-08:
    - 상세 라우트에 `key={ticker}`를 준다. `CategoryWrapper`가 이미 이렇게 한다(`App.jsx:33`). 그러면 리포트뿐 아니라 댓글, 편집 상태, latestContext, isLoading이 함께 초기화된다.
    - `reportRequestCacheRef`는 지운다.
    - deps 7개짜리 effect를 가격·리포트·댓글로 나누고 각각 `AbortController`를 둔다. 안 나누면 리포트 요청이 부팅 때 최대 3번 나간다.
  - F-03: 오류 메시지 정규화는 **`apiClient` 응답 인터셉터 한 곳에서만** 한다.
    - 422 배열과 객체를 문자열로 만든다.
    - 사용처 23곳(두 페이지 13곳, 스토어·결제·로그인 10곳)은 고치지 않는다. `AssetDetail.jsx:51-55`의 `getApiDetailMessage`는 지운다.
    - `Login.jsx:112`의 `String(backendMessage)`는 그대로 문자열이 되어 해결된다.
  - F-04 일부(401), **F-18과 같은 커밋**:
    - `Authorization` 헤더를 보낸 요청의 401만 처리한다. `/api/auth/google`의 401은 건드리지 않는다.
    - 부팅 시 인증 요청 3개가 동시에 401을 받아도 logout·이동은 한 번만 일어나게 한다.
    - 순환 import(`authStore → favoriteStore → apiClient → authStore`)를 피하려고 `apiClient`는 `setUnauthorizedHandler(fn)`만 내보내고, `App.jsx`가 등록한다.
    - 이동은 `window.location.assign('/login?next=…')`이다. 전체 새로고침이 되는 것은 감수한다.
    - `Login.jsx`는 `navigate("/")` 대신 검증된 `next`로 간다.
  - F-11: 401·403이면 FREE로 초기화하고, 네트워크 오류·5xx면 직전 상태를 유지하면서 `error`를 표시한다.
  - F-10: 로그아웃 시 `chatStore.clear()`를 부르고, `lastRequest`에서 token을 뺀다.
  - F-09: 로그인 상태에서는 서버 목록을 기준으로 한다. `import-local`은 비로그인→로그인 전환 때 한 번만 하고, 낙관적 갱신이 실패하면 되돌린다.
  - F-14: `next`는 `/`로 시작하고, `//`와 `/\`로 시작하지 않을 때만 받는다. `*` 404 라우트를 추가한다.
  - F-06: 승인 #3 결과에 따라 사유를 보내거나 사유 선택 UI를 "신고" 버튼 하나로 줄인다.
  - F-19(승인 #7): Vitest를 넣고 다음을 테스트한다.
    - 오류 정규화
    - `next` 검증
    - 401 핸들러 1회 호출
    - `favoriteStore.syncWithServer`
    - `subscriptionStore` 401/5xx 분기
- [ ] 실기동 시나리오 (브라우저로 직접):
  1. 자산 A → B → A로 이동한다. A 화면에 A의 리포트와 댓글만 보여야 한다.
  2. 만료된 토큰을 localStorage에 넣고 새로고침한다. `/login?next=…`로 **한 번** 이동하고 루프가 없어야 한다.
  3. `/mypage?next=//evil.example`과 `/mypage?next=/\evil.example`에서 링크가 `/`여야 한다.
  4. 닉네임을 빈 값으로 저장한다. 422 메시지가 문장으로 보이고 화면이 비지 않아야 한다.
  5. Google 로그인 후 `next`로 돌아와야 한다.
- [ ] 정적: `npm run lint`, `npm run build`, `npx vitest run`.

### PR-7. 알림 발송 동시성·블로킹 (N-04 최소, N-09, N-12, H-01, H-12, C-10, H-03 일부, C-02, N-03, R-13)
- [ ] 의존: PR-2
- [ ] 파일: `services/notification_service.py`, `services/favorite_service.py`, `api/community.py`, `api/auth.py`, `db/upsert.py`(신규, 작게)
- [ ] 변경:
  - N-04: **한 번에 한 건씩** 집는다.
    1. `SELECT … FOR UPDATE SKIP LOCKED LIMIT 1`로 한 건을 잡는다.
    2. `status='sending'`, `next_attempt_at=now+2분`(건당 최악 16초보다 충분히 김), `attempts+=1`로 바꾸고 커밋한다.
    3. 발송한 뒤 결과를 커밋한다.
    4. 임대가 지난 `sending`은 다시 집되, `attempts`가 5 이상이면 `failed`로 둔다(지금 코드는 3, 5로 바꾼다).
    5. **결과를 쓸 때 조건을 건다**: `UPDATE … WHERE id=:id AND status='sending' AND attempts=:my_attempt`. 임대가 끝나 다른 발송자가 다시 잡은 행을, 늦게 끝난 발송자가 덮어쓰지 못하게 한다. 정형 검증(`.claude/skills/verify-notification-delivery`)이 이 조건 없이는 `sent`가 되돌아갈 수 있음을 보였다.
    - 완료 조건: 정형 검증 스킬의 `pr7-*` 검사가 모두 통과하고, 실제 구현이 모델과 맞는지 스킬의 대응표로 확인한다.
    - 의미는 **최소 한 번 발송**이다. 발송 직후 프로세스가 죽으면 한 번 중복될 수 있다(검토 결함 3).
    - 이 방식은 B의 outbox로 그대로 옮겨진다. 상태값만 같으면 된다.
  - C-02:
    - 가입 환영 메일은 요청 안에서 보내지 않고, `event_type="welcome"` 이벤트로 넣는다. 이때 **수신 주소를 `payload_json.destination`에 싣는다.**
    - 발송기는 welcome 이벤트를 채널 인증 확인에서 제외하고, 그 주소로 보낸다(검토 결함 1). 지연은 최대 1분이다(승인 #11).
    - Google ID 토큰 검증은 `run_in_threadpool`로 돌린다.
  - N-03: 동기 `urlopen` 3곳을 `httpx.AsyncClient`로 바꾸고, Gmail access token을 만료 전까지 캐시한다.
  - R-13: `_run_async`에서 이미 소비된 코루틴을 다시 돌리는 폴백 분기를 지운다.
  - 동시 INSERT 경합을 `ON CONFLICT`로 처리한다:
    - H-01 좋아요·신고
    - C-10 즐겨찾기
    - H-12 Asset 생성
    - N-09 알림 이벤트
    - N-12 알림 설정
  - H-01 좋아요의 토글을 PUT/DELETE로 바꾸는 것은 승인 #8 결과를 따른다. 승인이 없으면 토글을 유지하되 경합만 막는다.
  - H-03 일부: likes×reports 이중 outer join을 카운트 서브쿼리로 바꾼다. 응답 모양은 그대로다.
- [ ] 단위:
  - FREE 사용자 가입 → welcome 이벤트 → 발송기가 계정 주소로 보낸다.
  - 같은 좋아요 동시 2건 → 500 없음
- [ ] Postgres(`docker compose up -d db`, 마커 `-m postgres`):
  - 발송 태스크 2개를 동시에 돌린다. 이벤트 20건 각각 정확히 1회 발송되어야 한다.
  - 임대가 지난 sending을 다시 집으면 attempts가 증가해야 한다.
  - ~~CI에 Postgres 서비스 job을 추가한다.~~ PR-CI에서 추가했다(`.github/workflows/ci.yml`의 `backend-postgres`). 여기서는 `@pytest.mark.postgres` 동시성 테스트만 더한다. `postgres_url` 픽스처는 `tests/conftest.py`에 있다.
- [ ] 성능: 기준은 **지금 코드에서** 먼저 잰다.
  - 지표: Gmail 응답을 8초 늦추는 가짜 서버를 둔 상태로 `/test`를 호출하는 동안, `/health` p95 응답시간.
  - 기준선: 지금 코드는 수 초 [추정].
  - 실패 기준: 수정 후 `/health` p95가 100ms를 넘으면 실패.

### PR-8. 승인이 필요한 삭제·계약 변경 (6절 답을 받은 뒤)
- [ ] 의존: 6절 승인
- [ ] 변경 후보:
  - `backend/package.json`(`@supabase/*`만 있고 Python 백엔드가 쓰지 않음). 2026-12-20 승인
  - C-11 `POST /api/ai/generate/{ticker}` 라우트와 함수
  - H-14·F-17 `get_optional_current_user`, 챗봇 비로그인 분기, 스키마 필드 `context.authenticated`·`conversation_id`·`client_message_id`
  - H-17 공개 응답의 `reports_count`
  - F-13 라우팅되지 않는 파일들(`NotificationsSettings.jsx` 등). ~~`recharts` 의존성~~ → 가격 차트를 만들기로 해서 유지(4-4절)
  - C-12 `API_V1_STR`. `extra="ignore"`라(`config.py:196`, 재확인함) 배포 env에 값이 남아도 기동은 된다. 테스트 8곳과 CI env, 가이드에서 함께 지운다.
  - N-13·C-13 모델과 테이블 drop(Alembic)
  - M-09 네이버 스크래핑 처리
  - H-02 소프트 숨김·신고 사유 컬럼, C-09 `lower(nickname)` 유니크 인덱스(Alembic)
- [ ] **스키마를 바꾸면 `main.py:57-116`의 `REQUIRED_*` 검사 목록과 런타임 ALTER 목록도 같이 고친다.** 스키마 소스가 4곳이라(C-05) 하나만 고치면 기동 검사가 틀린다.
- [ ] 단위·실기동: 승인된 항목별로 정한다. 마이그레이션은 버릴 수 있는 Postgres에서 `alembic upgrade head` → `downgrade -1` → `upgrade head`를 돌린다.

## 4-1. 결정: 리포트 생성 데이터는 로컬 yfinance (2026-12-19)

(**2026-12-22 개정:** 이 절의 결정은 바뀌었다. 리포트는 서버에서 만들고, 입력은 공식 출처에서 하루 한 번 받아 저장한 값이다. 근거: 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절. 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다).)

사용자 결정: 배포 환경에서 유료·쿼터 API를 끌어오는 비용을 피하려고, **리포트 생성은 로컬에서 yfinance 데이터로 돌린다.** 배포된 사이트는 지금처럼 DB에 저장된 리포트만 읽는다. 목표 구조의 "Python 워커가 스케줄로 돌고 Postgres에 쓴다"와 같은 방향이다. 워커가 사는 곳만 로컬로 정한 것이다.

계획에 주는 영향:
- PR-4 단계 3의 위험(미국 주식이 아닌 자산은 구조화 숫자가 비어 거시 수치가 모두 미지원이 됨)을 yfinance가 메운다. 지수(`^GSPC`, `^KS11`), 금리(`^TNX`), 원자재(`GC=F`), 환율(`KRW=X`), 코인(`BTC-USD`), 국내 주식(`005930.KS`)의 가격·기간 수익률·재무 요약을 **결정적 `report_facts`**로 넣을 수 있다. 그러면 `structured_facts`(LLM 요약)를 근거 집합에서 빼도 숫자 근거가 남는다.
- 새 단계 PR-4 단계 0: `report_facts` 수집기를 provider 인터페이스 뒤에 두고, `REPORT_DATA_PROVIDER=yfinance|live` 설정으로 고른다. 로컬 기본은 `yfinance`이고, 배포 API 서버는 리포트를 생성하지 않는다. (**2026-12-22 개정:** 리포트는 서버에서 만든다. R3는 뒤집혔다. 근거: 재구축 계획 1절 8번.)
- 로컬 실행 경로: `python -m app.jobs.generate_reports --tickers NVDA,^GSPC` 같은 일회성 명령(스케줄러와 같은 함수 사용). **결정(2026-12-19): 로컬에서 생성해 배포 서버에 저장한다.** 저장 방식은 **인증된 멱등 ingest API**로 정했다(2026-12-20, 4-4절). 처음에 적은 "배포 DB URL을 환경변수로 넘긴다"는 취소한다. 배포 API 서버는 읽기만 한다. 리포트에는 해석·요약과 출처 표기("데이터: Yahoo Finance via yfinance", 기준 시각)만 싣고, 원시 시계열은 저장·노출하지 않는다.
- 비용: 시세 데이터 비용은 0이 된다. **LLM(OpenAI) 호출 비용은 그대로 남는다.**

주의(확인된 사실 + 추정):
- yfinance는 Yahoo Finance의 비공식 클라이언트다. Yahoo 약관은 개인 용도를 전제로 한다. 로컬 개인 실행은 괜찮지만, 그 데이터를 공개 사이트에 그대로 재배포하는 것은 약관 위반 소지가 있다 [추정: 법률 검토 아님]. 리포트에는 요약·해석과 출처 표기만 싣고 원시 시계열은 싣지 않는다.
- 요청 제한과 응답 형식이 예고 없이 바뀐다. 수집 실패는 리포트 차단(blocked)으로 이어지게 두고, 0이나 빈 값으로 통과시키지 않는다(PR-1과 같은 규칙).

## 4-2. 결정: 신고 컬럼과 챗봇 상한 (2026-12-19)

- **PR-3b(신고 처리, H-02·F-06·H-17 일부)**: Alembic 마이그레이션으로 다음을 추가한다.
  - `comments.hidden_at`(nullable timestamptz)
  - `comment_reports.reason`(enum 문자열: `spam`, `abuse`, `misinformation`, `other`)
  - `comment_reports.created_at`
  - 신고 100건이면 하드 삭제 대신 `hidden_at`을 채운다. 목록에서는 숨기고 신고 기록은 남긴다.
  - 프론트 사유 버튼 3개가 실제 사유를 보낸다.
  - `main.py`의 `REQUIRED_*` 검사 목록도 같이 고친다.
  - 관리자 검토 큐는 범위 밖이다(B).
- **챗봇 상한**: `CHATBOT_DAILY_LLM_LIMIT`(기본 30)을 설정값으로 둔다.
  - "사용량을 보고 수정"하려면 재시작해도 남는 기록이 필요하다. 그래서 메모리 카운터 대신 `chat_usage_daily(user_id, usage_date, llm_calls)` 테이블을 두고 `INSERT … ON CONFLICT DO UPDATE SET llm_calls = llm_calls + 1`로 센다. **스키마 추가다.** PR-3b 마이그레이션에 같이 넣는다.
  - 상한을 넘으면 LLM 없이 규칙 기반 답과 "오늘 AI 답변 한도(30회)를 모두 썼습니다" 안내를 낸다.
  - 사용량은 `SELECT usage_date, count(*), avg(llm_calls), max(llm_calls) FROM chat_usage_daily GROUP BY usage_date`로 본다.

## 4-3. 결정: 인프라는 뒤로, 알림은 완성 (2026-12-20)

사용자 결정:
- AWS 인프라(Terraform, EC2 배포, ingest API 방식 결정)는 뒤로 미룬다. 아키텍처 방향은 `docs/architecture/ARCHITECTURE_DECISION_2026-12-19.md`를 따른다.
  - 그 문서에서 정한 것: DB는 EC2 컨테이너 + S3 백업, 리전은 서울, 프론트는 같은 EC2의 Caddy + 도메인.
- 가격 변동·뉴스 알림은 **완성한다**. N-07 삭제를 취소한다.
- 앱 내 **알림함을 만든다**.

인프라 전 순서:

| 단계 | 내용 | 엔터프라이즈 항목 |
|---|---|---|
| 1 | PR-0 코드 정리 → **PR-CI** GitHub Actions(백엔드 pytest, 프론트 lint·build, Postgres 서비스 컨테이너, Python은 배포 이미지와 같은 버전) | 테스트·CI |
| 2 | PR-1 시세, PR-2 알림·결제·인증 정확성, PR-3 챗봇·커뮤니티, PR-3b 신고 컬럼·챗봇 사용량 테이블과 **일일 상한**(테이블이 PR-3b에 있으므로 상한도 여기로) | 정확성 |
| 3 | PR-4 리포트 게이트 + yfinance, PR-5a 출처, PR-5b 품질 배지 | AI 품질 |
| 4 | PR-6 프론트 상태·오류 + Vitest, 구독 해지 UI, **자산 상세 가격 차트(recharts)**, UI/UX 상위 추천 | 프론트 품질 |
| 5 | PR-7 발송 동시성 → **PR-9** 가격·뉴스 알림 완성 → **PR-10** 알림함 | 기능 완성 |
| 6 | **PR-11** refresh 토큰(HttpOnly 쿠키, 회전), rate limit | 보안·인증 |
| 6.5 | **PR-8** 승인된 삭제·계약 변경(빠져 있던 단계, 2026-12-20 추가). 옮길 코드를 줄이려고 PR-12 앞에 둔다 | 정리 |
| 7 | **PR-12** 로컬 docker compose에서 API·워커 분리, 캐시를 Postgres로, 구조화 로그·메트릭 | 구조·관측 |
| 이후 | 인프라(AWS, Terraform, 배포 파이프라인), Spring 전환 여부 | 인프라 |

기능 점검(`docs/architecture/FEATURE_AUDIT_2026-12-19.md`)에서 새로 나온 문제의 처리 위치:

| 문제 | 들어갈 PR |
|---|---|
| 일일 요약 OFF·조용한 시간이 발송을 막지 않음 | PR-2 |
| `quiet_hours`·`timezone` 값 검증 없음 | PR-2 |
| `POST /api/notifications/test`가 모든 사용자의 대기 알림을 보냄 | PR-2 |
| 챗봇이 사이트 안내 질문(알림 설정, 구독 해지, 이 페이지 설명)을 거절, 안내 문구가 현재 동작과 다름 | PR-3 |
| latest-context가 공급자 실패에도 `source_status: fresh` | PR-5a |
| 구독 해지 UI 없음 | PR-6 |
| 댓글 신고 사유가 전송되지 않음, `already_reported` 미표시 | PR-3b |
| 가격·뉴스 알림이 스케줄되지 않음 | PR-9 |
| 앱 내 알림 표시 화면 없음 | PR-10 |

## 4-4. 결정: 문서 충돌 정리 (2026-12-20)

아키텍처 계획서(`docs/architecture/ARCHITECTURE_PLAN_2026-12-20.md` 10절)가 찾은 문서 간 충돌을 이렇게 정리했다.

| 주제 | 결정 | 이유 |
|---|---|---|
| 리포트 적재 경로 | **인증된 멱등 ingest API** (사용자 결정) | DB 포트를 열지 않는다. 스키마 결합을 API 계약이 막는다. 노트북에 운영 DB 쓰기 자격 증명을 두지 않는다 (**2026-12-22 개정:** 리포트를 서버에서 만들므로 로컬 생성기도 이 적재 경로도 쓰이지 않는다. 근거: 재구축 계획 1절 8번.) |
| refresh 토큰 시점 | **PR-11에서 FastAPI로** (사용자 결정) | 7일 JWT를 폐기할 수 없는 상태를 오래 두지 않는다. 로컬은 Vite 프록시로 같은 출처를 만든다. B로 가면 같은 설계를 Spring Security로 다시 구현한다 |
| 자산 상세 가격 차트 | **만든다, `recharts` 유지** (사용자 결정). PR-6 | 투자 앱 상세 화면의 기본 요소다. `/api/market/history`도 유지한다 |
| 리포트 `metadata` 공개 범위 | `quality_status`, `data_as_of`, 출처 이름 `sources` (사용자 결정) | 신뢰 표시의 핵심이다. URL·예외는 계속 숨긴다 |
| `/api/notifications/history` | 지우지 않는다 | 알림함(PR-10)의 출발점이다. 경로 이름은 PR-10에서 정한다 |
| `asset_notification_snapshots` | 지우지 않는다 | 가격 알림(PR-9)이 쓴다 |
| 발송 시도 상한 | 5 | PR-7 정형 모델이 5로 검증됐다. 임대 만료 재집기도 시도로 센다 |
| 결과 쓰기 조건 | PR-7에 `WHERE status='sending' AND attempts=:my_attempt` 추가 | 정형 검증 반례: 늦은 커밋이 `failed`를 `sent`로 되돌린다 |
| 챗봇 일일 상한 | PR-3b | 사용량 테이블이 PR-3b 마이그레이션에 있다 |
| Postgres CI 작업 | PR-CI | 동시성 테스트(PR-7)보다 먼저 있어야 한다 |
| PR-8 위치 | PR-12 앞 | 4-3절 표에 빠져 있었다 |
| CI Python 버전 | 배포 이미지와 같게 | 측정 이미지 3.12, 지금 테스트 venv 3.13이 다르다. PR-CI에서 맞춘다 |
| 뉴스 알림 두 번째 사용자 누락 의심(`notification_service.py:872`) | PR-9에서 테스트로 확인 후 수정 | 코드로 확인되지 않았다 |

PR-CI 진행(2026-12-20): 계획 `pr-ci-plan-2026-12-20.md`, 기록 `pr-ci-ci-pipeline-2026-12-20.md`. 로컬 검증 완료, GitHub 실행은 push 뒤. 배포는 AWS로 가고 Render는 쓰지 않는다(사용자 결정). 이후 병합은 GitHub PR로 하고 `main`에 필수 검사를 건다(사용자 승인).

9절 표는 2026-12-19 기준이다. 그 뒤 바뀐 처리 위치는 4-3절과 이 절이 우선한다.

## 5. 이전할 때 고치는 것 (B)

| ID | 이전 설계에 넣을 요구사항 |
|---|---|
| C-08, M-15, M-03(완전판), M-06, M-14 | 수집은 Python 워커가 `market_quotes`/`market_news`에 쓰고, API는 읽기만 한다. 공급자별 갱신 주기 표(`data_sources`)를 둔다 (**2026-12-22 개정:** 시세의 표는 `market_observations`이고 수집 기록은 `collection_runs`다. 뉴스 대신 발표와 공시를 저장하고 그 표의 이름은 단계 2의 설계서에서 정한다. 근거: 수집 설계 10.6과 11.4의 D1, 재구축 계획 3.2와 5절.) |
| R-06, R-11 | `report_jobs`(asset, slot) 유니크 + `SKIP LOCKED`. 실패 사유·비용을 기록하고, 연속 실패 시 백오프한다. **지금은 worker 1개 + `max_instances=1`이라 중복 생성 피해가 없다.** 처음 계획의 advisory lock은 R-10과 충돌해서 뺐다(검토 결함 2) |
| R-10, R-13(완전판), R-19, H-16 | 워커에서 노드를 `async def`로 바꾸고, 짧은 세션을 쓰고, LLM 설정을 외부화한다. 엔티티 해석은 한 번만(`ResolvedQuery`) |
| N-04(완전판) | 알림 outbox `pending → sending → sent/failed` (PR-7과 같은 상태값) |
| C-04, F-04(완전판) | Spring Security: 짧은 access 토큰 + refresh 토큰(HttpOnly 쿠키), 폐기 가능 |
| C-05, C-14(컬럼), C-17(인덱스) | 스키마 소유자를 하나로 두고, 시각은 모두 `timestamptz` UTC, `(asset_id, created_at)` 인덱스 |
| H-02(승인 없을 때), H-03(페이지네이션), H-04(다중 프로세스), F-07 | 커뮤니티 도메인과 단건 자산 API |
| B-02, B-06, B-07, B-09, B-10, B-12 | 구독 상태 기계, 정기결제, `billing_intents`, 만료 확정, 요금제 단일 테이블 |

R-05·R-20(`datetime.now()` → `utcnow()`)은 한 줄 수정이라 PR-4 단계 7에 함께 넣는다.

## 6. 사용자 승인이 필요한 결정

| # | 결정 | 이유 | 제안 |
|---|---|---|---|
| 1 | PR-4 게이트 엄격화 | 리포트 판정이 바뀌고, 재시도가 늘어 LLM 비용이 늘 수 있다 | **승인(2026-12-19).** 리포트 생성 데이터는 로컬 yfinance로 (4-1절) (**2026-12-22 개정:** 로컬 리포트 생성기와 yfinance는 쓰지 않는다. 리포트는 서버에서 공식 출처의 저장된 값으로 만든다. 근거: 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다).) |
| 2 | C-03 다른 `google_sub` 연결 거부 | 인증 동작 변경 | **승인(2026-12-19).** |
| 3 | H-02 소프트 숨김 + 신고 사유 컬럼 | 스키마 변경 | **승인(2026-12-19).** PR-8에서 PR-3 뒤로 앞당겨 별도 PR(PR-3b)로 |
| 4 | C-09 `lower(nickname)` 유니크 인덱스 | 스키마 변경. 대소문자만 다른 기존 중복이 있으면 실패한다 | 중복 조회 후 결정 |
| 5 | PR-8 삭제 목록(라우트, 스키마 필드, 파일, `recharts`, `API_V1_STR`, 테이블) | API 계약, 파일, 테이블 삭제 | **승인(2026-12-19).** 코드·파일·의존성·설정 삭제는 진행, 테이블 drop은 이전 때로 |
| 6 | M-09 네이버 스크래핑 | 외부 API 교체 또는 기능 축소 | **승인(2026-12-19).** |
| 7 | F-19 Vitest 추가 | 새 개발 의존성 | **승인(2026-12-19).** |
| 8 | H-01 좋아요 토글 → PUT/DELETE | 공개 API 계약 | **승인(2026-12-19).** |
| 9 | 리포트 `metadata`에 `quality_status`·`data_as_of` 노출 | 의도적으로 비운 응답을 다시 채운다 | **승인(2026-12-19).** 2026-12-20 확장: 허용 목록의 **출처 이름**(`sources`, 예: "Yahoo Finance via yfinance", "FRED")도 공개. URL·예외 메시지는 계속 숨긴다 (**2026-12-22 개정:** yfinance는 쓰지 않으므로 출처 이름의 예에서 빠진다. 출처는 공식 기관이 먼저다. 근거: 재구축 계획 1절 16번, 8절 단계 2.) |
| 10 | latest-context `force_refresh` | 공개 API 계약, 프론트가 쓴다(`AssetDetail.jsx:74`) | **승인(2026-12-19).** |
| 11 | 가입 환영 메일 최대 1분 지연 | 사용자가 보는 동작 변경 | **승인(2026-12-19).** |
| 12 | H-04 챗봇 일일 LLM 호출 상한 값 | 사용자 경험과 비용 사이의 정책 | **승인(2026-12-19): 초안 30회.** 설정값 `CHATBOT_DAILY_LLM_LIMIT=30`으로 두고, 사용량을 보고 바꾼다 (4-2절) |

## 7. 검증 공통

- 백엔드: `backend/`에서 CI와 같은 환경변수로 `python -m pytest -q -p no:cacheprovider`. 기준은 현재 252 passed.
- Postgres 테스트: `-m postgres`. CI job은 PR-7에서 추가한다.
- 프론트: `npm run lint`, `npm run build`, (승인 시) `npx vitest run`, 각 PR의 브라우저 시나리오.
- 실행하지 않을 것: 실제 OpenAI·Gmail·Telegram·Toss 호출, 운영 DB 마이그레이션.

## 8. 갱신할 문서

- PR마다 `docs/harness/records/<영역>/`에 구현 기록 1개.
- 기능 문서:
  - `market-data.md`(PR-1, 5a)
  - `asset-detail-ai-community.md`(PR-4, 5a, 5b, 7)
  - `chatbot-assistant.md`(PR-3, 5b)
  - `favorite-asset-notifications.md`(PR-2, 5b, 7)
  - `subscription-billing.md`(PR-2)
  - `authentication.md`(PR-2, 6, 7)
  - `favorites.md`(PR-6, 7)
  - `mypage-profile.md`(PR-2, 6)
  - `frontend-routing-shell.md`(PR-6, 8)
  - `deployment-runtime.md`(PR-0, 8)
- `feature-index.md`: 이 계획, 검토 기록, 각 구현 기록.
- `CODE_UNDERSTANDING.md`: 응답 필드(`source`·`as_of`·`metadata`), 좋아요 계약, 삭제된 라우트·테이블, 알림 발송 상태.
- `FUNCTION_LEVEL_ANALYSIS.md`: 해결한 ID에 기록 링크.

## 9. 모든 ID의 처리 (누락 확인용)

| 처리 | ID |
|---|---|
| P0 완료 | C-01, C-06, C-07, C-16, M-01, M-10(redact), R-04, N-01, N-02, N-06, B-01, F-05 |
| PR-0 | R-09, R-16, R-17, H-15, M-12, M-13, M-16, N-07, B-11, C-12(일부), F-15, F-16 |
| PR-1 | M-02, M-05, M-07, M-11, C-17(정규화) |
| PR-2 | N-05, N-08, N-10, N-11, B-03, B-04, B-05, B-08, C-03, C-09(409), C-15, C-18 |
| PR-3 | H-04(일일 상한), H-05, H-06, H-07, H-08, H-09, H-10, H-11, H-13 |
| PR-4 | M-08, R-01, R-02, R-03, R-05, R-07, R-08, R-12, R-14, R-15, R-18, R-20 |
| PR-5a | F-01, M-04, M-10(enum), F-12 |
| PR-5b | R-01(표시) |
| PR-6 | F-02, F-03, F-04(401), F-06, F-08, F-09, F-10, F-11, F-14, F-18, F-19 |
| PR-7 | N-03, N-04(최소), N-09, N-12, H-01, H-03(조인), H-12, C-02, C-10, R-13(분기) |
| PR-8 | C-11, C-12(`API_V1_STR`), C-13, H-02, H-14, H-17, F-13, F-17, M-09, N-13, C-09(인덱스) |
| B | C-04, C-05, C-08, C-14, M-03(완전판), M-06, M-14, M-15, R-06, R-10, R-11, R-19, H-16, B-02, B-06, B-07, B-09, B-10, B-12, F-07 |
