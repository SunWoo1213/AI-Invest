# AI-Invest 리포트 작성·검수 파이프라인 전체 점검 (2026-12-22)

목표: 리포트를 쓰고 검사하는 파이프라인 전체(편집장 게이트 바깥)가 "투자 판단 보조" 리포트를, 주인이 정한 조건(자산·데이터 날짜당 한 편, 영업일만, 기본 리포트 + 하루 노트, 서버에서 작성, 저장된 장 마감 관측값 + 공식 공시가 입력, 편집장 미통과 시 미발행)에 맞게 만들 수 있는 구조인지 근거로 판정한다. 재설계안이 아니다. 저장소 파일 변경 없음, git 조작 없음, LLM·키 필요한 공급자 호출 없음.

게이트 자체(형식·숫자·정성·LLM 편집장·폴백)는 `(임시 폴더)/FINDINGS-editor.md`를 따른다. 여기서는 다시 하지 않는다.

경로는 `backend/` 기준. 라벨: (실행) 이번에 돌림, (읽음) 코드를 읽음, (기록) 저장소 기록에서 옮김, (추론) 근거에서 끌어낸 판단, (유도) 코드에서 계산한 값.

실행 산출물(이 폴더):
- `proto.py` — 실제 컴파일된 그래프를 가짜 LLM·가짜 DuckDuckGo·가짜 공급자로 돌린다. 시나리오: shape, happy, researcher_fails, worst_format, worst_evaluator, research_never_stops, kr_stock. 결과 `out-*.json`.
- `proto_sched.py` — 실제 `generate_daily_reports`를 SQLite로 두 번 돌려 쿨다운을 본다(TZ=UTC, TZ=Asia/Seoul). 결과 `out-sched.json`.
- 백엔드 전체 테스트: `317 passed, 1 skipped` (실행, 15초).

---

## A. 흐름 지도

```
APScheduler interval 6h, 기동 60초 뒤 1회 (main.py:212-221; coalesce, max_instances=1 — 프로세스 하나 안에서만)
 └ generate_daily_reports (ai_service.py:936)
    ├ cooldown_cutoff = datetime.now() - 6h   ← 로컬 naive 시각 (:943)
    ├ ensure_scheduled_report_assets: REPORT_SCHEDULER_TARGET_TICKERS (config.py:137, 기본 5자산)
    └ 자산마다 순서대로 (:949-1006), 회당 최대 5편, 성공 뒤 sleep 10초
       ├ 쿨다운: created_at >= cutoff 인 AIReport가 있으면 건너뜀 (:959-969)  ← created_at은 UTC naive (models.py:127, clock.py)
       └ generate_report_for_ticker (:770)
          ├ market_cache(프로세스 전역 dict) 에서 가격·뉴스 (:778-786), 없으면 그 자리에서 1회 수집
          ├ fetch_latest_asset_context (market_service.py:190) — TTL 캐시, 없으면 뉴스 공급자 + Finnhub 실적일정, 8초 제한
          │     뉴스 경로: 미국주=Finnhub 회사뉴스, 한국주=네이버 검색화면 스크래핑(발행시각 없음, price_providers.py:1220-1252), 그 외=Finnhub general/crypto
          ├ previous_report = 그 자산의 가장 최근 저장본 (날짜 무관, :791-798)
          ├ _build_report_facts (:489-607) — 결정적. valuation/financials/macro/risks는 항상 [] (:596-601)
          │     price.as_of = 캐시 전체의 마지막 갱신시각 (:496), 뉴스 as_of = published_at 없으면 수집시각 (:550)
          ├ _grade_report_readiness (:440-486) — 가격 없으면 blocked → ReportReadinessError (저장 안 함)
          └ graph_app.ainvoke(initial_state)  (:873) — config 없음: 타임아웃·재시도·체크포인터·콜백 없음
             START ─┬─ financial_agent ─┐   (ReAct, LLM + search_tool/calculator_tool; STOCK_US는 FMP 1회; INDEX/BOND/COMMODITY/CRYPTO는 LLM 없이 조기 종료)
                    ├─ news_agent ──────┤   (ReAct; STOCK_US는 Finnhub 뉴스 1회)
                    └─ macro_agent ─────┘   (ReAct; CRYPTO는 CoinGecko 1회)
                          │ 세 결과는 "마지막 메시지 텍스트"만 상태에 남음 (nodes.py:174)
                    synthesizer_node (LLM, StructuredFacts, function_calling) → structured_facts
                    ┌──────┼──────┐
                  bull    bear   risk_officer   (결정적, structured_facts 재배열)
                    └──────┼──────┘
                    research_packet_node (결정적)
                    writer_node (LLM, 자유 Markdown) ◄────────────────┐
                    [1] 형식 → [2] 숫자 → [3] 정성 → [4] 편집장(LLM)  │ 실패 시 revision+1, <7이면 writer로
                          (ENABLE_REPORT_EVALUATOR=false면 [4] 대신 bypass)
                    END
          ├ is_pass 아니면 숫자 정제 폴백 (:725-767) 또는 ReportQualityError → rollback, 로그만
          └ AIReport 1행 INSERT + commit (:898-931). metadata_json = 게이트 결과·fact_matrix·research_packet·role_outputs
 API GET /api/reports/{ticker} (main.py:483-509): 최신 1편, metadata는 {} (:475-480), 본문 redact_secrets
 화면 ReportCard.jsx:89 ReactMarkdown + remarkGfm (raw HTML 플러그인 없음)
 알림 notification_service.py:912-967: 최신 report.id가 바뀌면 이벤트, dedupe_key=report:{ticker}:{id}
```

그래프 모양(실행, `out-shape.json`): 노드 14개 + START/END. 무조건 간선 12개, 조건 간선 4곳(형식·숫자·정성·편집장 뒤). 병렬은 두 군데: 조사 3개, 역할 3개.

### 상태 필드: 누가 쓰고 누가 읽나 (읽음)

| 필드 | 쓰는 곳 | 읽는 곳 | 비고 |
|---|---|---|---|
| price_data, news_data, latest_context | ai_service 초기값 | 조사 에이전트 질의문에 `str(dict)`로 통째로 | 출처·시각 구분 없이 문자열화 |
| report_facts | ai_service | synthesizer, 게이트, risk_officer, packet, metadata | 결정적 입력의 유일한 묶음 |
| financial/news/macro_context | 조사 에이전트 | synthesizer만 | **도구 결과(검색 링크 포함)는 버려지고 모델의 마지막 요약만 남는다** (nodes.py:174) |
| financial/news/macro_facts | 조사 노드(공급자 dict) | synthesizer, 숫자·정성 게이트, packet | |
| structured_facts | synthesizer(LLM) | 역할 3개, packet, writer, 게이트 전부, 편집장, data_as_of | **DB에 저장되지 않음** (`_build_generation_metadata`에 없음, ai_service.py:673-722) |
| bull/bear/risk | 역할 노드 | packet, writer, 정성 게이트 증거, metadata | |
| research_packet | packet | writer, metadata | prior_report_delta는 항상 빈 값 (nodes.py:890-895) |
| draft_report / analysis_result / final_report | writer (같은 값 셋) | 게이트, ai_service | 같은 문자열 3벌 |
| *_check_feedback | 게이트 | metadata만 | |
| feedback, revision_count | 게이트·편집장 | writer, 라우터 | 편집장은 덮어씀(기록) |

## A2. 리포트 한 편당 호출 수 (유도, 일부 실행으로 확인)

| 경우 | LLM 호출 | 외부 호출(LLM 제외) | 근거 |
|---|---|---|---|
| 최선(미국주, 조사 에이전트가 검색 없이 바로 답, 첫 초안 통과) | 3 + 1 + 1 + 1 = **6** | FMP 1, Finnhub 뉴스 1, (캐시 비었으면 가격 1 + 뉴스 1 + 실적일정 1) | (유도) |
| 최선(BOND/COMMODITY/CRYPTO/INDEX) | 2 + 1 + 1 + 1 = **5** (financial_agent 조기 종료) | CRYPTO는 CoinGecko 1 | (유도) nodes.py:492 |
| 조사 에이전트가 검색 1번씩 | **9** (조사 6 + 정리 1 + writer 1 + 편집장 1) | DuckDuckGo 3 | (실행) out-happy.json |
| 7회 재작성 모두 실패(형식에서) | 6 + 1 + **7** = 14 | 같음 | (실행) out-worst_format.json |
| 7회 모두 편집장 실패 | 6 + 1 + 7 + **7** = 21 | 같음 | (실행) out-worst_evaluator.json |
| 조사 에이전트가 멈추지 않는 경우 | 에이전트당 (한도+1)/2 → 기본 한도 10007에서 **약 5,004 × 3 = 약 15,000** 호출, DuckDuckGo 약 15,000번 뒤 GraphRecursionError로 리포트 전체 실패 | | (실행) 한도 101→에이전트당 51회, 401→201회. 기본 한도로는 110초 안에 끝나지 않아 끊음. 15,000은 외삽 |
| 기록된 실측 | 14~15회, 약 $0.012 | | (기록) 2026-09-19 |

추가: 각 LLM 호출은 openai 기본값 timeout read=600초, max_retries=2 (실행: `openai._constants`), `get_llm()`은 둘 다 넘기지 않는다(graph/llm.py:9-14, llm_factory.py:21-36). 최악의 한 호출 대기는 약 30분이다(유도). 토큰 사용량·비용은 앱에서 기록하지 않는다(`llm_usage.py`는 scripts에서만 쓰임, 읽음).

---

## B. 단계별 판정

| 단계 | 목적 | 하는 일 | 판정 | 근거 |
|---|---|---|---|---|
| 트리거 | 자산·데이터 날짜당 한 번 | 6시간 간격, 주말 포함, 쿨다운 6시간 | **결함** | (읽음) main.py:212-221, 영업일·데이터 날짜 개념 없음. (실행) TZ=Asia/Seoul에서 쿨다운 안에 두 번 돌리면 **2편 저장**, TZ=UTC는 1편 (`out-sched.json`). cutoff가 로컬 naive, created_at이 UTC naive라서. 여러 인스턴스면 각자 스케줄러가 돈다(추론, DB 잠금·유일키 없음) |
| 대상 선택 | 어떤 자산을 쓸지 | 설정 문자열 + 카탈로그 | 건전 | 단순하고 테스트 있음 |
| 입력 조립 | 저장된 날짜별 관측값을 입력으로 | 프로세스 메모리 캐시 + 그 자리 수집 | **결함(목적과 다름)** | 저장된 관측 테이블이 아니다. as_of가 캐시 전체 갱신시각(:496), 네이버 뉴스는 발행시각 없음 → 수집시각이 as_of로 들어감(:550). 뉴스 날짜 필터 없음(기록 6.1). 재시작하면 같은 리포트를 다시 만들 입력이 없다 |
| 준비 검사 | 자료 없으면 쓰지 않기 | fact_matrix → blocked/limited/ready | 개념 건전, 판정 느슨 | 가격만 차단. 뉴스 1건이 거시 항목 전부를 채운 것으로 셈(기록 6.1, ai_service.py:370-382) |
| 조사 에이전트 3개 | 자료 수집 | ReAct + DuckDuckGo 웹검색 | **현재는 결함, 주인 결정 기준으로는 불필요** | 아래 E 참고. 검색 결과는 snippet/title/link만 있고 날짜 없음(읽음: langchain_community DuckDuckGoSearchResults backend="text"). 결과 원문은 버리고 모델 요약만 남김. source_table에 웹 출처 항목 없음(nodes.py:738-814). 턴 상한 없음(실행) |
| synthesizer | 자료를 하나의 사실 묶음으로 | LLM이 StructuredFacts를 씀 | **결함(구조적)** | 모델 출력이 이후 모든 단계의 "근거"가 된다. (실행) 정리 단계가 `key_numbers=["9999"]`를 쓰면 writer의 allowed_numbers에 들어가고 숫자 게이트가 `목표가는 9999달러`를 통과시킴(`unsupported=[]`). 저장되는 `data_as_of`도 이 모델이 쓴 값이 1순위(ai_service.py:681-685) |
| bull/bear/risk | 양쪽 논거 분리 | structured_facts 필드를 다시 자름, LLM 없음 | 불필요(별도 노드로서) | 분석을 더하지 않음. 상승/하락 판단은 정리 LLM이 이미 했다. bear가 비면 "데이터 없음"으로 채움(편집장 조사 A3.6) |
| research_packet | 근거 ID로 묶은 작성 지침 | 섹션별 items + evidence_ids + source_table | 개념 건전, 구현은 겉모양 | 섹션마다 evidence_ids가 **사용 가능한 모든 ID 목록**이다(`... and default_evidence`, nodes.py:865-884). 항목과 근거가 짝지어지지 않는다. writer에게는 "packet 밖 분석 금지"라 하지만 아무도 ID 사용을 검사하지 않는다 |
| writer | 리포트 작성 | 같은 사실을 structured_facts, packet, bull/bear/risk로 세 번 받음 + previous_report | 결함 | 프롬프트 모순(편집장 조사 A3). (실행) 가짜 뉴스 제목이 **정리 모델과 무관하게** packet.source_table 라벨로 writer 프롬프트에 그대로 들어감. 지시문과 같은 메시지 안, 데이터 구분 표시 없음 |
| 게이트·재작성·폴백 | 품질 관문 | | 편집장 조사 참고 | |
| 오류 처리 | 한 부분 실패가 전체를 버리지 않기 | 없음 | **결함** | (실행) macro_agent에서 예외 → ainvoke 전체 예외, 이미 끝난 조사 2개(LLM 4회, 검색 2회)의 결과도 사라짐. 스케줄러는 `except Exception`으로 로그만(:1004-1006). 같은 실행 안 재시도 없음 |
| 저장 | 발행본과 그 근거 | AIReport INSERT, metadata_json | 결함 | 유일키 없음(asset, 데이터 날짜, 종류). 저장 안 되는 것: structured_facts, 조사 텍스트, 검색 결과, 프롬프트, 모델 이름, 온도, 코드 버전, 토큰·비용, previous_report 참조, 거부된 초안 |
| API | 독자에게 전달 | 최신 1편, metadata 비움 | 보안상 건전, 판단 보조로는 부족 | 출처·기준시각·폴백 여부를 독자가 못 봄(기록) |
| 화면 | 렌더 | ReactMarkdown, raw HTML 없음 | 건전 | 주입된 HTML이 실행되지 않는다(읽음) |
| 알림 | 새 리포트 알림 | report.id 비교 + dedupe_key | 건전 | 발송 모델은 TLA+ 스킬이 따로 있다(이번에 돌리지 않음) |

### 그 밖의 관찰

- **숨은 결합**: `market_cache` 전역 dict(가격·뉴스·latest_context), `settings` 값을 라우팅 시점에 읽음(graph.py:28,37), `graph_app`은 import 시 컴파일, `_ddg_search` 전역. 테스트가 `settings`를 바꿔 끼우는 것도 이 때문(읽음).
- **시간**: 조사 에이전트 날짜는 로컬 `datetime.now()`(nodes.py:157), 편집장은 UTC(nodes.py:1093), FMP as_of는 로컬 수집시각(external_api_service.py), API created_at은 시간대 없는 isoformat(main.py:507).
- **모델 배치**: 모든 LLM 역할이 `get_llm()` 하나, `REPORT_LLM_MODEL`(기본 gpt-4o-mini), 온도 0.2, max_tokens 없음(읽음). 기록 W1~W12(pr-model-role-placement-plan-2026-12-21.md:90-105)와 일치.
- **구조화 출력**: synthesizer는 `dict[str, Any]` 필드가 많은 느슨한 스키마, 편집장은 bool+문자열, writer는 자유 Markdown을 게이트가 정규식으로 다시 해석. 단계 사이 경계가 대부분 자유 텍스트다.
- **프롬프트 관리**: 프롬프트는 코드 안 문자열. 버전은 git 커밋뿐이고 리포트에 커밋이 기록되지 않아 어떤 프롬프트가 썼는지 알 수 없다.
- **관측**: 노드 시작/끝 info 로그와 실패 사유 로그. 추적(Langfuse 등) 미연결(편집장 조사 A5). 리포트별 실행 ID 없음.
- **비밀값**: 공급자 래퍼는 `error_label`로 예외를 줄인다. 전역 로그 필터는 없고 스케줄러는 `exc_info=True`로 트레이스백을 남긴다(읽음). 실제 새는 경로는 확인하지 못함.
- **LangGraph 기능**: 설치된 1.2.11의 `add_node`는 `retry_policy`, `error_handler`, `timeout`, `cache_policy`를 받는다(실행: signature). 하나도 쓰지 않는다. 체크포인터 없음.
- **테스트 범위**(실행·읽음): 317 통과. 실제 컴파일 그래프를 끝까지 돌리는 테스트는 없다(`ai_service.graph_app`을 가짜로 바꿔 끼움, test_ai_report_quality_gate.py:163,217,255,278,310). 테스트 없는 단계: 조사 에이전트 3개, synthesizer, research_packet_node, writer 프롬프트 조립, 스케줄러 루프·쿨다운(꺼짐 플래그만 테스트), previous_report 선택.

## C. 프로토타입 결과 요약 (실행)

| 질문 | 결과 | 파일 |
|---|---|---|
| 노드·간선 | 14노드, 조건 간선 4곳, 병렬 2구간 | out-shape.json |
| 통과 경로의 노드 순서와 호출 | 조사 3 → 정리 → 역할 3 → packet → writer → 게이트 3 → 편집장. LLM 9, DuckDuckGo 3, FMP 1, Finnhub 1 | out-happy.json |
| 주입 문장 전달 | 뉴스 제목 → 정리 프롬프트 ✔, writer 프롬프트 ✔(packet.source_table 경유, 결정적), 편집장 프롬프트 ✔(가짜 정리 모델이 옮겼을 때). 검색 결과 문장 → 정리 프롬프트 ✔ | out-happy.json |
| 모델이 만든 숫자 | structured_facts.key_numbers의 9999가 writer 허용 목록에 들어가고 숫자 게이트 통과 | out-happy.json, out-sched.json |
| 조사 하나 실패 | 리포트 전체 예외, 끝난 형제 노드 결과도 없음 | out-researcher_fails.json |
| 최악 재작성 | writer 7회 / writer 7 + 편집장 7 | out-worst_*.json |
| 멈추지 않는 조사 | 에이전트당 (한도+1)/2 LLM 호출 | out-research_never_stops_limit*.json |
| 한국 주식 | financial_agent가 공급자 없이 웹검색만으로 재무를 찾음(DuckDuckGo 3, 공급자 0) | out-kr_stock.json |
| 쿨다운 | TZ=UTC 1편, TZ=Asia/Seoul 2편 | out-sched.json |

한계: 가짜 모델은 받은 텍스트를 옮기도록 짰다. 실제 모델이 주입 문장을 따르는지, 실제로 끝없이 검색하는지는 확인하지 않았다. 확인한 것은 "구조가 그것을 막지 않는다"까지다.

---

## D. 지침과 비교 (2026-12-22에 가져옴)

| 지침 | 인용과 출처 | 따르나 |
|---|---|---|
| 가장 단순한 해법부터 | "we recommend finding the simplest solution possible, and only increasing complexity when needed." — Anthropic, Building effective agents, https://www.anthropic.com/engineering/building-effective-agents | **아님.** 단계가 미리 정해진 일(자료 → 정리 → 작성 → 검사)에 자율 ReAct 에이전트 3개를 둔다 |
| 워크플로와 에이전트의 구분 | "Workflows are systems where LLMs and tools are orchestrated through predefined code paths." / agents "dynamically direct their own processes and tool usage." (같은 글) · "Workflows have predetermined code paths and are designed to operate in a certain order." — LangGraph, https://docs.langchain.com/oss/python/langgraph/workflows-agents | 바깥은 워크플로(맞음), 안쪽 조사는 에이전트(목적에 비해 과함) |
| 에이전트의 비용·오류 누적, 정지 조건 | "The autonomous nature of agents means higher costs, and the potential for compounding errors." · "it's also common to include stopping conditions" (Anthropic 같은 글) | **아님.** 조사 에이전트에 턴 상한 없음(실행) |
| 중간 단계의 프로그램 검사 | "You can add programmatic checks" on intermediate steps (Anthropic 같은 글) | 작성 뒤에만 있음. 조사·정리 출력에는 검사가 없다 |
| 평가-개선 루프의 조건 | "particularly effective when we have clear evaluation criteria, and when iterative refinement provides measurable value." (Anthropic) | 일부. 편집장 조사 B10 |
| 근거는 원문 인용으로, 못 찾으면 철회 | "have Claude verify each claim by finding a supporting quote ... If it can’t find a quote, it must retract the claim." · "Explicitly instruct Claude to only use information from provided documents" — https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations | **아님.** 근거가 원문이 아니라 정리 모델의 출력이다. 웹검색이 "제공된 문서" 범위를 열어 둔다 |
| 상태 리듀서 | "With no reducer, updates overwrite the previous value." — https://docs.langchain.com/oss/python/langgraph/graph-api | 해당 없음(병렬 노드가 서로 다른 키를 씀). 문제 없음 |
| 재시도·타임아웃 | "A retry policy automatically re-runs a failed node attempt based on exception type and backoff settings." · run_timeout "is a hard wall-clock cap on a single attempt." · "Sync nodes with a `timeout` are rejected at compile time." — https://docs.langchain.com/oss/python/langgraph/fault-tolerance | **아님.** 모든 노드가 동기 함수라 지금 구조로는 노드 timeout도 못 붙인다 |
| 부작용의 멱등성 | "It does not make external side effects happen exactly once." · "Application code must make those effects idempotent." (같은 페이지) | **아님.** 리포트 INSERT에 유일키·멱등 키 없음(실행: 2편) |
| 체크포인트로 실패에서 재개 | Checkpointers are listed for "fault tolerance"; persistence matters to "recover from a failure" — https://docs.langchain.com/oss/python/langgraph/durable-execution | **아님.** 체크포인터 없음. 실패하면 처음부터(다음 6시간 실행) |
| 재귀 한도 | "Starting in version 1.1.4, the default is 10,007 super-steps." (graph-api) | 기본값 그대로. 조사 에이전트가 이 한도를 물려받는다(실행) |
| 간접 프롬프트 주입 | "Indirect prompt injections occur when an LLM accepts input from external sources, such as websites or files." · "Separate and clearly denote untrusted content" · "deterministic code to validate adherence to these formats" · "Restrict the model’s access privileges to the minimum necessary" — OWASP LLM01:2025, https://genai.owasp.org/llmrisk/llm01-prompt-injection/ | 구분 표시 **없음**(실행). 출력 형식 결정적 검사 **있음**(게이트). 최소 권한: writer·편집장은 도구 없음 **있음**, 조사 에이전트는 웹검색 가능 |
| 주입 영향 제한 | 위험은 "combining untrusted external content with an action"; "design agents and systems so that the impact of manipulation is constrained" — OpenAI, https://openai.com/index/designing-agents-to-resist-prompt-injection/ | 대체로 **있음.** 행동(송신·도구 실행)이 없어 영향은 "글 내용 오염"에 한정된다(LLM09 Misinformation 쪽). 알림 본문에는 리포트 본문이 들어가지 않는다(읽음, notification_service.py:249-263 제목 문구) |
| 무제한 소비 | "Set timeouts and throttle processing for resource-intensive operations" · "Continuously monitor resource usage" — OWASP LLM10:2025, https://genai.owasp.org/llmrisk/llm102025-unbounded-consumption/ | **아님.** LLM 타임아웃 600초 기본, 턴 상한 없음, 사용량·비용 기록 없음. 있는 것: 회당 5편, 재작성 7회, 10초 간격 |
| 평가·추적 | 편집장 조사 B2, B11 (사람 라벨·평가 세트) | 아님 |

참고: OpenAI의 Agent Builder 안전 페이지(https://developers.openai.com/api/docs/guides/agent-builder-safety)는 오늘 가져왔을 때 "Check how each handoff handles untrusted input, what data each tool receives" 정도만 있었다. 검색 요약에 나온 "structured outputs between nodes" 문장은 원문에서 확인하지 못해 근거로 쓰지 않았다.

---

## E. 무엇을 남기고, 무엇이 구조적으로 틀렸고, 무엇이 필요 없나

### 구조적 문제 (순위)

1. **근거가 원으로 돈다.** 입력의 상당 부분(웹검색 요약, 정리 모델의 structured_facts)이 모델 출력인데, 숫자 게이트·정성 게이트·편집장·저장되는 data_as_of가 그것을 "사실"로 쓴다. (실행: 9999 통과.) 주인이 정한 입력(저장된 장 마감 관측값 + 공식 공시)과 정반대 방향이다.
2. **리포트를 입력으로 되짚을 수 없다.** structured_facts, 조사 텍스트, 검색 결과, 프롬프트 버전, 모델, 토큰·비용, 거부된 초안이 저장되지 않고 추적도 없다. 입력이 메모리 캐시라 재시작 뒤 재현도 불가능하다.
3. **"자산·데이터 날짜당 한 편"을 표현할 자리가 없다.** 리포트에 데이터 날짜 키가 없고(data_as_of는 모델이 쓴 값이 1순위), 유일키가 없고, 6시간 간격·주말 포함이며, 쿨다운은 서버 시간대가 UTC가 아니면 깨진다(실행).
4. **실행에 상한과 복구가 없다.** LLM 타임아웃 기본 600초×3회, 조사 턴 상한 없음(최악 약 15,000 호출, 유도), 예산·사용량 기록 없음, 노드 하나의 예외가 리포트 전체를 버림(실행). LangGraph에 있는 retry_policy·timeout·error_handler·체크포인터를 쓰지 않음.
5. **신뢰할 수 없는 텍스트가 지시문과 같은 자리에 들어간다.** 뉴스 제목·검색 문장이 구분 표시 없이 writer 프롬프트까지 간다(실행). 행동이 없어 영향은 글 오염으로 한정.
6. **근거 연결이 겉모양뿐이다.** research_packet의 evidence_ids는 모든 ID 목록이고, 웹 출처는 ID가 없고, prior_report_delta는 늘 비어 있다. writer는 같은 사실을 세 벌 받는다.
7. **실제 그래프를 끝까지 도는 테스트가 없다.** 조사·정리·packet·writer 조립·스케줄러 루프에 테스트가 없다.

### 조사 에이전트(멀티 에이전트 ReAct)는 정당한가

남길 근거:
- 지금은 4개 자산의 밸류에이션·재무·거시 자료가 코드에 없다(report_facts의 valuation/financials/macro/risks는 항상 빈 목록, ai_service.py:596-601). 웹검색이 8번 섹션 필수 주제를 채우는 사실상 유일한 길이다. 한국 주식은 공급자 0, 검색만(실행).
- 빼고 자료를 채우지 않으면 리포트가 비거나 형식 게이트에서 떨어진다(편집장 조사 A3.4).

뺄 근거:
- 주인 결정의 입력은 저장된 관측값과 공식 공시다. 이 자료는 미리 정해진 질의로 가져올 수 있고 단계가 고정되어 있다. 워크플로가 맞는 경우다(Anthropic, LangGraph 정의).
- 검색 결과에 날짜가 없고, 결과 원문은 버려지고, 출처 ID가 없다. 같은 입력으로 다시 돌려도 결과가 다르다.
- 비용과 위험이 가장 큰 곳이다. 통과 경로의 LLM 9회 중 6회가 조사다(실행). 턴 상한이 없다.
- 외부 텍스트가 들어오는 주 입구라 주입 표면이 가장 넓다.

판단(추론): 저장된 관측값과 공시가 갖춰진 뒤에는 고정 워크플로로 충분하고, 조사 에이전트는 필요 없다. 그 전까지는 에이전트가 자료 공백을 가리는 역할을 하고 있으며, 바로 그 점이 1번 문제의 원인이다.

### 남길 것

- 생성은 스케줄러만, 사용자 요청으로는 안 만든다(main.py:460-472).
- 결정적 게이트를 모델 판정보다 먼저 두는 순서. 준비 검사와 fact_matrix라는 개념.
- 역할·packet을 LLM 없이 코드로 만드는 방침(분리할 노드 수는 줄여도 됨).
- 통과 못 하면 저장하지 않는 기본 경로(폴백 제외).
- 공급자 래퍼가 예외를 dict로 바꾸는 방식, search_tool 실패 처리, 안전한 계산기.
- API가 metadata를 내보내지 않고 본문을 redact하는 것, 화면이 raw HTML을 렌더하지 않는 것.
- 알림의 report.id 기반 중복 방지.
- metadata_json에 판정 결과를 남기는 틀(담을 것이 모자랄 뿐).

### 필요 없는 것

- 별도 노드로서의 bull/bear/risk 세 개(재배열뿐).
- draft_report/analysis_result/final_report 세 벌.
- writer에게 같은 사실을 세 번 주는 것.
- 저장 자료가 갖춰진 뒤의 조사 에이전트 세 개.
- (편집장 조사) 숫자 정제 폴백 — 주인 결정과 충돌.

---

## F. 주인만 정할 수 있는 것

1. 웹검색을 입력으로 남길지. 남긴다면 "확인 안 된 배경"으로 표시하고 숫자·주장의 근거에서 뺄지.
2. 리포트의 신원: (자산, 데이터 날짜, 기본/하루 노트) 한 쌍에 한 편인지. 같은 날 다시 돌리면 덮어쓸지, 첫 편을 지킬지, 판을 올릴지.
3. 자산별 영업일 달력(KRX, NYSE, 암호화폐는 매일?)과 "데이터 날짜"의 정의(장 마감 시각, 시간대).
4. 하루가 실패했을 때: 같은 날 몇 번까지 다시 시도할지, "오늘 리포트 없음"을 독자에게 알릴지.
5. 예산 상한: 리포트당·하루당 금액, 호출 타임아웃, 조사 턴 상한.
6. 출처 기록 범위와 보관 기간: 입력 스냅숏, 프롬프트 버전, 모델, 거부된 초안, 회차별 판정.
7. 모델이 쓴 요약(정리 단계)을 게이트의 근거로 인정할지.
8. 이전 리포트와의 차이(Delta)를 저장된 관측값으로 계산할지, 없앨지.
9. 독자에게 출처·기준 시각·폴백 여부를 보여 줄지.
10. 운영 인스턴스 수와 서버 시간대(스케줄러 중복과 쿨다운에 직접 영향).
(편집장 쪽 결정은 FINDINGS-editor.md C절.)

## G. 확인하지 못한 것

- 실제 모델이 주입 문장을 따르는지, 실제로 검색을 몇 번 하는지(LLM 호출 금지). 기록상 리포트당 14~15회.
- 오늘의 DuckDuckGo 실제 응답, FMP v3 엔드포인트가 지금도 열려 있는지.
- AWS 배포의 인스턴스 수와 시간대.
- 화면이 시간대 없는 created_at을 어떻게 해석하는지.
- 트레이스백에 비밀값이 실제로 섞이는 경로.
- 네이버 검색 화면 스크래핑의 약관 문제(이번 범위 밖).
- 15,000 호출 수치는 낮은 한도 두 번의 실행에서 외삽한 값이다.
