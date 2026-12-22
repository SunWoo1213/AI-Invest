# Stage 1 (foundation) code and document map — 2026-12-22

Labels: [read] = read in source, [ran] = executed in scratch, [inferred] = reasoning from read code, not executed.
All paths relative to (로컬 경로) unless absolute. No repository file was changed.
Scratch copies: $TMPDIR/stage1-map/{base,mod,tgt}/ (backend + .claude/skills/verify-ai-invest). Edit script: tools/edit_step.py, FK probe: tools/fk_probe.py.

Today: 34 assets in code (4 indices, 1 FX, 2 US bonds, 3 KR bonds, 2 commodities, 2 crypto, 10 US, 10 KR). Removing 13 (10 US, ^GSPC, ^IXIC, XAG) leaves 21:
^KS11, ^KQ11, KRW=X, DGS3MO, DGS10, KTB_1Y, KTB_10Y, KTB_30Y, XAU, BTC-USD, ETH-USD, 10 x .KS.

## 1. Where the asset catalogue lives

### Backend
| file:line | holds | read by |
|---|---|---|
| backend/app/services/market_service.py:32-94 | INDICES (^GSPC,^IXIC,^KS11,^KQ11), BONDS (DGS3MO,DGS10), KR_BONDS (KTB_1Y/10Y/30Y), COMMODITIES (XAU,XAG), COMMODITIES_NEWS_SYMBOLS (XAU->GC=F, XAG->SI=F), FX (USDKRW->KRW=X), CRYPTOS, US_TOP10, KR_TOP10. Keys are English display labels, values tickers | same file (groups :153-164, PRICE_CACHE_ASSET_GROUPS :229-236, update_prices_task :341-352, update_news_task :355-365); ai_service.py:21-30; chat_tools.py:8-16 [read] |
| market_service.py:153-164 | *_ASSETS groups with cache-category strings INDEX, FX, STOCK_US, STOCK_KR, US_BOND, KR_BOND, COMMODITY, CRYPTO (note US_BOND/KR_BOND differ from enum BOND_US/BOND_KR) | fetch_asset_data :133-146 routing [read] |
| backend/app/services/ai_service.py:35-41 | SCHEDULED_REPORT_ASSET_CATALOG: DGS10, XAU, BTC-USD, NVDA ("NVDA"/STOCK_US), 005930.KS | _scheduled_report_asset_spec :270-274 -> ensure_scheduled_report_assets :277-297 [read] |
| ai_service.py:43-50 | SCHEDULED_REPORT_TICKER_ALIASES (GC=F/GOLD->XAU, BTC, SAMSUNG, 005930) | _configured_scheduled_report_tickers :254-267 [read] |
| ai_service.py:238-251 | get_asset_category from market_service dicts. Fallback STOCK_US. FX is not checked, so KRW=X -> STOCK_US; after removal ^GSPC -> STOCK_US | generate_report_for_ticker :800, _scheduled_report_asset_spec :274 [read] |
| ai_service.py:53-82 | ASSET_FACT_REQUIREMENTS per AssetCategory (COMMODITY requires dollar_context, real_rates) | readiness grading [read] |
| backend/app/api/community.py:30-41 | _category_from_cache_group: cache group name -> AssetCategory, fallback STOCK_US; "macro" -> INDEX (so KRW=X becomes INDEX) | _resolve_or_create_asset_for_comment :57-78 [read] |
| backend/app/services/chat_tools.py:34-65 | CATEGORY_ROUTES incl. us_top10 route /category/us_top10 | chatbot actions [read] |
| chat_tools.py:288-298 | _static_assets built from all market_service dicts | find_asset_candidates [read] |
| chat_tools.py:301-338 | alias table (^GSPC, ^IXIC, TSLA, AAPL, MSFT, NVDA, GOOGL, AMZN, META, BRK-B, LLY, AVGO, XAG "은", ...) | same [read] |
| chat_tools.py:362-394 | _kr_name/_bond_name/_commodity_name ("Silver"->"은")/_crypto_name: Korean names, keyed by the English labels | same [read] |
| chat_tools.py ~FINANCIAL_KEYWORDS | "테슬라", "나스닥", "s&p", "nasdaq" | is_financial_query [read] |
| backend/app/core/config.py:108 | MARKET_LIVE_TICKERS default "DGS10,XAU,BTC-USD,NVDA,005930.KS,^GSPC,^IXIC,KRW=X,^KS11" | demo_market_data._configured_live_tickers :33-37 [read] |
| config.py:137 | REPORT_SCHEDULER_TARGET_TICKERS default "DGS10,XAU,BTC-USD,NVDA,005930.KS" | ai_service.py:255 only [read, grep] |
| backend/app/services/demo_market_data.py:8 | DEFAULT_LIVE_TICKERS (same string as config :108; a test asserts they are equal) | :34, :132 [read] |
| demo_market_data.py:11-26 | _BASE_VALUES fake prices incl. ^GSPC, ^IXIC, XAG | mock generator [read] |
| backend/app/services/price_providers.py:43-46 | COINGECKO_TICKER_MAP | [read] |
| price_providers.py:52 | FRED_INDEX_SYMBOLS {^IXIC: NASDAQCOM} | snapshot :1081-1083, history :1119-1122 [read] |
| price_providers.py:54-60 | FMP_SYMBOL_CANDIDATES ^GSPC, XAU (GCUSD/XAUUSD), GC=F, XAG, SI=F | _fmp_symbol_candidates :264 [read] |
| price_providers.py:62-73 | US_STOCK_SYMBOLS (10 US) | routing :1071, :1123, :1263 [read] |
| price_providers.py:78-81 | KR_INDEX_NAMES ^KS11 코스피, ^KQ11 코스닥 | data.go.kr index :1077-1078, :1133 [read] |
| price_providers.py:228-241 | _is_kr_stock (".KS" + 6 digits), _is_commodity {XAU,XAG,GC=F,SI=F} | routing [read] |
| price_providers.py:1060-1109 | fetch_market_snapshot routing: STOCK_US->Finnhub, CRYPTO->CoinGecko, FX->open.er-api (:697-728, change always 0), STOCK_KR & KR index->data.go.kr, ^IXIC->FRED, other INDEX & COMMODITY->FMP | market_service.fetch_asset_data [read] |
| price_providers.py:1255-1276 | news routing: US stock->Finnhub company, .KS->Naver scrape, crypto/forex/general Finnhub categories | market_service._collect_news_group [read] |
| backend/app/services/macro_service.py:17-25 | ECOS 817Y002 item codes KTB_1Y..KTB_30Y | KR bond fetch/history [read] |
| backend/app/main.py:398-405, :428 | hardcoded KTB_* and DGS* lists in /api/market/history | route [read] |
| backend/app/models.py:28-36 | AssetCategory enum: INDEX, BOND_US, BOND_KR, STOCK_US, STOCK_KR, COMMODITY, CRYPTO (no FX, no composite) | Asset.category [read] |
| backend/alembic/versions/20260601_0001_...py:14-24, :42-51 | Postgres enum "assetcategory" with the same 7 values; creates assets. No migration seeds rows [read, grep] |

No startup/seed code fills `assets` (main.py lifespan :164-314 does not touch it) [read].

### Frontend
| file:line | holds |
|---|---|
| frontend/src/utils/constants.js:1-91 | ASSET_NAMES: every ticker + label incl. 10 US, ^GSPC, ^IXIC, XAG/SI=F/Silver, also tickers not in backend (SOL-USD, CL=F, ^TNX, ^IRX...) |
| frontend/src/utils/assetCategories.js:1-12 | getUiCategory(group key, symbol): kr_top10->KR_STOCK, cryptos, bonds (KTB_ -> KR_BOND), commodities, macro+KRW=X->FX, macro+^KS11->KR_STOCK, everything else US_STOCK (incl. ^KQ11) |
| frontend/src/utils/formatters.js:10-12 | COMMODITY -> "$" + 2 decimals |
| frontend/src/App.jsx:22-34 | CategoryWrapper map of 6 group keys (us_top10 "US TOP 10" ...) |
| frontend/src/components/Header.jsx:13-17 | nav links incl. "미국 주식" -> /category/us_top10 |
| frontend/src/pages/Home.jsx:51-56 | 4 hardcoded cards read from data.macro by English label: "S&P 500", "Nasdaq100", "USDKRW", "KOSPI"; a missing label renders nothing (:66-67) |
| frontend/src/pages/MarketSnapshot.jsx:9-34 | SNAPSHOT_META for ^GSPC/^IXIC (-> /category/us_top10), KRW=X, ^KS11 |
| frontend/src/pages/AssetDetail.jsx:35 | default assetGroup "us_top10"; :289 KRW=X special case; :357 saves categoryKey=group into favorites |
| frontend/src/pages/CategoryView.jsx:55 | KRW=X special case |
| frontend/src/pages/MyPage.jsx:41-62 | favorite search options from /api/market/prices; fallback list = all of ASSET_NAMES |

### Tests and verify skill
Test files naming removed tickers: test_ai_report_generation_switch, test_ai_report_quality_gate, test_chat_grounding, test_chat_service, test_favorites_api, test_log_sanitizer, test_market_history_route, test_market_warmup_timeout, test_notification_service, test_notifications_api, test_p0_security_hotfix, test_price_providers, test_probe_llm_model, test_profile_api, test_report_access_api [grep]. Most use them as fixture data and do not depend on the catalogue (section 8 lists the ones that fail).
Verify skill:
- scripts/seed.py:60-61 inserts Asset NVDA (STOCK_US) and XAU (COMMODITY); :31 report body "VERIFY-SEED NVDA..."; :76-77.
- scripts/launch.sh:80 and scripts/doctor.sh:26 wait for '"NVDA"' in /api/market/prices.
- scripts/env.sh:38 MARKET_LIVE_TICKERS=VERIFY_NONE; hermetic.py:49 equals("VERIFY_NONE"); hermetic.py:61 REPORT_SCHEDULER_TARGET_TICKERS: DEFAULT.
- SKILL.md:36, :50, :67-69; features/README.md:9; asset-report.md:10,15,23,29-33,38-39 (":39 Gold shows about $490.68"); favorites.md:7,9,10,30-33,40; comments.md:21,28-31; billing.md:9,32.
- .github/workflows/ci.yml:131-157 job verify-skill runs launch + `goto /detail/NVDA` + expect-api GET /api/reports/NVDA 200.

## 2. What depends on a removed asset existing

| table.column | FK? | on delete | note |
|---|---|---|---|
| ai_reports.asset_id | FK assets.id, NOT NULL, no ondelete | ORM: Asset.reports cascade "all, delete-orphan" (models.py:98) | |
| comments.asset_id | FK, NOT NULL, no ondelete | ORM cascade delete-orphan (models.py:99); likes/reports cascade from Comment | |
| user_favorite_assets.asset_id | FK, nullable | ORM nulls it (relationship without cascade, models.py:100) | asset_id is set only if an Asset row existed when the favorite was added (favorite_service.py:54) |
| user_favorite_assets.ticker, category_key | plain strings | none | category_key stores the cache group key (us_top10, commodities...) |
| notification_rules.ticker | string, no FK | none | API accepts any ticker (api/notifications.py:253) |
| notification_events.ticker | string, no FK | none | |
| asset_notification_snapshots.ticker (PK) | string; last_report_id FK ai_reports.id, no ondelete | blocks deleting reports | |

[ran] tools/fk_probe.py on SQLite with PRAGMA foreign_keys=ON, one asset with report, comment+like, favorite, snapshot pointing at the report, rule, event:
- Raw `DELETE FROM assets`: IntegrityError (FK).
- ORM session.delete(asset): IntegrityError, because cascading the report delete violates asset_notification_snapshots.last_report_id.
- After nulling the snapshot FK, ORM delete succeeds: assets 0, ai_reports 0, comments 0, comment_likes 0; favorites kept with asset_id NULL; snapshot, rule, event rows keep the ticker string (dangling).
Inferred: if the 13 tickers only leave the code catalogue (rows not deleted), nothing breaks at the DB level; favorites/rules/events/snapshots keep pointing at tickers that no longer have prices. Digest emails then print "확인 중" for them (notification_service.py:233-234). AssetDetail for /detail/NVDA finds no price (matched=null).

## 3. How `assets` is used today

Not authoritative anywhere. The code dicts are authoritative; the table is a lazy mirror [read]:
- Rows are created only by ensure_scheduled_report_assets (ai_service.py:277-297, overwrites name and category from code every run), generate_report_for_ticker (:898-902, name = cached symbol), and comment posting (community.py:57-78, name = ticker, category from cache group).
- Readers join on Asset.ticker: main.py:489-495 (/api/reports/{ticker}), ai_service.py:791-797, chat_service.py:506-512, notification_service.py:919-924, favorite_service.py:54, community.py:16-27 (also accepts a numeric id).
- Columns: id, category (enum), ticker (unique), name. Nothing about source, display, report target.
- AIReport.asset_id is NOT NULL, so a report target that is not an Asset (Korea market note) cannot be stored in ai_reports as is [read].
Prod could differ from code [inferred]: rows exist only for past report targets and assets someone commented on; old deployment docs set REPORT_SCHEDULER_TARGET_TICKERS=NVDA in the environment (render-standard-market-provider-timeout-remediation-2026-06-07.md:68, demo-nvda-report-live-market-remediation-plan-2026-06-09.md:31). ENABLE_DB_SCHEMA_BOOTSTRAP defaults True (config.py:90), so a deployed schema may come from create_all, not alembic.

## 4. Gold unit/currency

USD is assumed at [read]: price_providers.py:56-57 (FMP GCUSD/XAUUSD), :199 (_history_payload unit default "USD"), main.py:445 (default unit USD), demo_market_data.py:113-119 (_history_unit -> USD for XAU), market_service.py:57 (news symbol GC=F), chat_grounding.py:47 (group "commodities" -> USD), notification_service.py:244-245 ("commodity" -> "$"), frontend formatters.js:10-12 ("$"), ai_service.py:74-76 (COMMODITY needs dollar_context, real_rates), verify asset-report.md:39.
No backend test asserts XAU in USD [grep]; frontend has no tests (package.json scripts: dev, build, lint).
No KRX gold code exists in app or scripts/probe_data_go.py [grep].
Research: data-sources-research-2026-12-21.md:52 "금(원화) | getGoldPriceInfo_V3 (KRX 금시장) ... 단위는 확인 못 함"; :86 and :175 list "KRX 금의 단위" unconfirmed; evidence/review-2026-12-22/sources.md:162 "KRW; per-gram unit not stated on page"; evidence/rebuild-plan-2026-12-22/assets-timing.md:72 "per-gram unit not stated"; pr-daily-collection-design :34 "금의 단위는 문서에 없다"; report-format-and-inputs-research :219, :459.

## 5. Documents to fix

Convention already used: improvement-roadmap:3 "8절이 본문보다 우선한다"; issue-remediation-plan:349 "이 절이 우선한다"; collection design :236 "이 절이 1~8절보다 앞선다", :323 "아래 표의 고침이 10절보다 앞선다". ARCHITECTURE_DECISION and ARCHITECTURE_PLAN have no superseded marker (status lines :4 and :6 only). Rebuild plan :526 records a correction to an evidence file inside the plan instead of editing the original ("조사 원본이라 고치지 않고 여기에 적는다").

Later decisions cited below: R3 reversed = collection design :245, pipeline-editor-sources-review :17, rebuild plan :29 (리포트는 서버에서); report + collection in one worker = rebuild plan :447; no mock = rebuild plan :430 (stage 1 d), audit :36; Korea focus = rebuild plan :23; free official announcements, no news articles = rebuild plan :28, :127.

ARCHITECTURE_DECISION_2026-12-19.md
- :39 W7 "지금은 서버 스케줄러. **결정: 로컬 실행**(4-1절) ... 시세 데이터는 yfinance라 0원" — contradicts R3 reversal.
- :47 "R3. 배포 서버는 리포트를 만들지 않는다." — reversed.
- :127 "워커는 ... 리포트 생성은 맡지 않는다(R3)." — rebuild :447.
- :139 "정기 실행은 워커 안의 APScheduler가 한다. 워커는 1개라 중복이 없다." — consistent; the worker now also runs reports and collection.
- Also local-generator assumptions at :193-211 (2.8 ingest), :330, :363, :377, :418, :463; table names :149, :461 `market_quotes`/`market_news` vs collection design `market_observations`/`collection_runs`.

ARCHITECTURE_PLAN_2026-12-20.md
- :53 "로컬 리포트 생성기는 개발자 노트북에서 yfinance + OpenAI로" ; 1.5 :169-197 whole section; :186 yfinance tickers ^GSPC...; :300, :318, :324 diagram; :350 local generator owns assets/ai_reports; :383-419 ingest API; :452 "live 밖 티커는 demo_market_data로 채우며 source=demo_mock" (contradicts no-mock); :534 "수집: 로컬 yfinance".

issue-remediation-plan-2026-12-19.md
- :7 "4-1절 이후에는 로컬 yfinance 생성기다."
- :262-273 section 4-1 (local yfinance, `--tickers NVDA,^GSPC`, :268 "배포 API 서버는 리포트를 생성하지 않는다").
- :333 ingest API for local generator.
- :370 approval #1 "리포트 생성 데이터는 로컬 yfinance로".
- :378 approval #9 sources example "Yahoo Finance via yfinance".
- Also :156, :160, :164 (PR-5a demo_mock badge) vs no-mock.

improvement-roadmap-2026-12-21.md
- :103 "PR-4 | 리포트 게이트 + yfinance".
- :199 "PR-4 0단계 | 데이터 provider 인터페이스와 생성 CLI"; :244 "실행 환경 | 로컬에서 CLI로 통제 실행"; :88 local controlled run with "티커 5개".
- The audit cites :201; that line ("PR-4 | 리포트 게이트. 3단계에 자산·거시 관계표") does not mention yfinance. :199 and :244 are the yfinance/local rows.

report-format-and-inputs-research-2026-12-22.md (audit §3.4, pipeline-editor-sources-review:138)
- 8.1 :470 Twelve Data; the audit says the display wording is gone and the terms add an add-on clause.
- 6.2 :409 "CFTC RSS 중단" -> "일시 중지".
- 6.3 :415 Naver "신규 가입 중단" -> application route moved.
- BOK: :403 and :465 say "출처, 가공했으면 그 사실" (no link-only limit).

pipeline-editor-sources-review-2026-12-22.md
- :126 "한국은행 RSS(출처, 고쳤으면 그 사실)" -> "제목과 링크만" (global-news.md:14 quotes clauses 2 and 3; rebuild plan :124, :540).

CLAUDE.md
- :41 doc map points "단계 순서와 PR별 계획" at issue-remediation-plan + improvement-roadmap; the rebuild plan now sets the report stages.
- :24 rule 3 "생성은 스케줄러만 한다" still holds.
CODE_UNDERSTANDING.md (:5 "문서와 코드가 충돌하면 현재 코드가 우선")
- :23 deploy Render/Supabase (AWS decided); :144-150 scheduler table (6h reports, 5-min prices); :187 and :284-286 market_cache data flow; :290-293 report flow. These describe current code; they go stale when stage-1 code changes land.

## 6. Read side today

market_cache shape: core/cache.py:1-10 {prices, news, latest_context, last_updated}. Price payload = {symbol, price, change_pct, history_prices, marketCap, currentPrice, changePercent} (market_service.py:121-130). No volume, no date, no source: provider_meta is dropped by _coerce_normalized_payload (:96-118) [read].

Readers of market_cache:
| file:line | fields | sync/async |
|---|---|---|
| main.py:371-373 GET /api/market/prices | whole prices dict | async |
| main.py:376-378 GET /api/market/news | whole news dict | async |
| market_service.py:190-226 fetch_latest_asset_context (GET /api/market/latest-context, main.py:381-386) | latest_context bucket | async |
| market_service.py:239-275 ensure_price_cache_for_ticker | prices[group][label] | async |
| ai_service.py:778-786 | find_cached_payload(prices/news): price, change_pct, symbol, history_prices (:358), marketCap (:367), volume (:369, never present) | async caller, sync helper :304-309 |
| ai_service.py:496-505 | last_updated.prices/news | sync |
| chat_grounding.py:25-36, :55-89, :121-138 | prices: symbol, price/close/currentPrice, changePercent/change_pct, label; last_updated.prices; macro group first 4 labels | sync |
| chat_tools.py:341-359 | prices: symbol, label, group | sync |
| community.py:44-54 | prices: label, symbol, group | sync (inside async route) |
| notification_service.py:161-170 | prices: symbol -> currentPrice/price, source | sync |
| notification_service.py:369-383 | latest_context.news, news groups | sync |

Mock generator callers: market_service.py:134-135 (prices), :199-202 (latest context), :321-322 (news); main.py:394-395 (history). is_live_market_ticker gates all four.

Endpoints returning prices: /api/market/prices, /api/market/history/{ticker} (main.py:389-457; frontend never calls it [grep]), chatbot answers (chat_service.py:216, :223, :480), digest notifications.
Frontend fields: Home.jsx:66-88 (data.macro[label].price, change_pct), CategoryView.jsx:22-30, 52-89 (price, changePercent/change_pct, marketCap, symbol), AssetDetail.jsx:95-108, 286-346 (symbol match, price, changePercent, marketCap; group key), MarketSnapshot.jsx:61, 88, 111, MyPage.jsx:96 (symbol, label, group). history_prices and volume are not used by any rendered component. PriceCard.jsx and SparklineChart.jsx are imported nowhere [grep].
Scheduler and startup: main.py:164-314 lifespan: warm-up task (:168-183) runs update_prices_task + update_news_task; scheduler (:186-298) adds prices interval, news interval, generate_daily_reports (:207-221, gated), notification digest cron + delivery interval.
Worker process: ARCHITECTURE_DECISION :127, :139, :297-298, :460 "워커 진입점 `python -m app.worker`. API는 `ENABLE_SCHEDULER=false`로 고정". Nothing exists: no Procfile, no Dockerfile, no app/worker module; docker-compose.yml has only `db` [read, find].

## 7. Old pipeline report-target setting

REPORT_SCHEDULER_TARGET_TICKERS, default "DGS10,XAU,BTC-USD,NVDA,005930.KS" (config.py:137), read only at ai_service.py:255. Paired catalogue entry ai_service.py:39. hermetic.py:61 rule DEFAULT (compares to the config default, so changing the default needs no hermetic edit; removing the field does).
[ran] Removing NVDA from this default and from SCHEDULED_REPORT_ASSET_CATALOG fails no test; in run B (section 8) the single failure comes from the MARKET_LIVE_TICKERS/DEFAULT_LIVE_TICKERS change. The verify skill does not depend on the report-target setting (seed.py inserts the NVDA report directly). A deployed environment value overrides the default (see section 3).

## 8. Tests that fail

Baseline [ran]: 317 passed, 1 skipped.
A. Catalogue removal (market_service dicts minus 13, US_TOP10 = {}, price_providers US_STOCK_SYMBOLS empty, ^GSPC/XAG/SI=F out of FMP map, FRED_INDEX_SYMBOLS empty) [ran]: 8 failed
- test_chat_service.py::test_chat_service_guides_unauthenticated_report_to_login (테슬라 -> /detail/TSLA)
- test_chat_service.py::test_chat_service_resolves_expanded_aliases[브로드컴 상세-/detail/AVGO]
- test_chat_service.py::test_chat_service_resolves_expanded_aliases[일라이릴리 보여줘-/detail/LLY]
- test_chat_service.py::test_chat_service_routes_nasdaq_market_snapshot
- test_price_providers.py::test_ixic_history_uses_fred
- test_price_providers.py::test_ixic_snapshot_change_is_latest_vs_prev
- test_price_providers.py::test_ixic_carries_forward_missing_value
- test_price_providers.py::test_market_history_uses_ticker_period_cache (uses AAPL via FMP)
B. Report target + live tickers (NVDA,^GSPC,^IXIC out of MARKET_LIVE_TICKERS/DEFAULT_LIVE_TICKERS; NVDA out of REPORT_SCHEDULER_TARGET_TICKERS and catalogue), alone [ran]: 1 failed
- test_price_providers.py::test_demo_default_live_tickers_include_dashboard_only_not_all (asserts ^GSPC, ^IXIC, NVDA live)
A+B [ran]: 9 failed, 308 passed, 1 skipped. test_verify_skill_contract passes in both.
C. Gold currency: no backend test asserts XAU's currency [grep]; nothing to run.
Not runnable here: CI verify-skill job (would wait forever for '"NVDA"' in prices after A) [inferred].

## 9. Surprises

1. CI job verify-skill (ci.yml:131-157; roadmap :240 says it is made a required check) opens /detail/NVDA and launch.sh:80 / doctor.sh:26 wait for NVDA in the price cache. Removing NVDA from the catalogue breaks that check unless the skill is moved to a Korean ticker in the same PR.
2. A report target that is not an asset cannot be stored: ai_reports.asset_id NOT NULL FK; /api/reports/{ticker} joins Asset.ticker; frontend fetches reports per asset detail page.
3. AssetCategory is a Postgres enum (alembic 20260601_0001:14-24). No FX value: KRW=X is stored as INDEX via comments and computed as STOCK_US by get_asset_category. New categories need an enum migration; CI runs `alembic check` (ci.yml:102).
4. Five category vocabularies: enum (BOND_US), cache strings (US_BOND, FX), cache group keys (us_top10, macro), frontend UI categories (US_STOCK, KR_STOCK, FX), favorites.category_key (stored group key, used by notification formatting via substring "kr"/"commodity"/"bond", notification_service.py:236-245).
5. The UI keys prices by English label (Home.jsx:52-55 "S&P 500", "USDKRW"); chat Korean names are keyed by the same labels (chat_tools.py:362-394). Renaming labels breaks both.
6. evaluate_notifications (incl. _evaluate_report, notification_service.py:785-809, :912-935) has no caller in app/ [grep]; rebuild plan 7a lists :912-935 as a live reader.
7. "단계 1" is used for both pipeline step 1 (§3.3) and build stage 1 (§8). Rebuild plan :472 and :498 assign "필요한 입력" and per-target calendars to "단계 1"; it is unclear which.
8. Today's USD/KRW comes from open.er-api.com with change fixed at 0 (price_providers.py:697-728), and DGS10 from FRED (key). The market note's planned sources (ECOS 731Y001, ECOS 817Y002 for KTB_10Y, which already exists in macro_service) differ for USD/KRW.
9. Delete vs hide: deleting an Asset row is blocked by the snapshot FK and, once unblocked, cascades away comments and stored reports (ran). "Off screen" as a data flag avoids that.
10. Table naming drift between ARCHITECTURE_DECISION (`market_quotes`, `market_news`, `worker_heartbeats`) and the collection design (`market_observations`, `collection_runs`).
