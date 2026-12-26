# 리포트 양식의 참고 자료와 더 받아야 할 자료 (2026-12-22)

사용자의 요청: 투자 자산의 리포트를 쓰는 참고 자료가 어떤 항목으로 쓰였는지 조사하고, 지금 받는 자료 말고 더 받아야 할 항목과 받아 오는 방법을 문서로 남긴다.

리포트의 목적(사용자, 2026-12-22): 투자의 선택에 필요한 정보를 정리해, 독자가 투자를 할지 말지 정하는 것을 돕는 보조 수단이다. 재무제표처럼 주기가 긴 자료만으로 매일 쓰지 않는다. 그날의 소식과 발표가 들어가야 한다. 주말과 공휴일은 건너뛴다.

읽는 순서: 1부는 지금 리포트, 2부는 참고 양식의 항목 비교, 3부는 더 받아야 할 자료와 받는 방법, 4부는 양식 후보, 5부는 거부와 재시도의 실제 동작, 6부는 그날의 소식을 받을 출처, 7부는 정할 것이다.

조사 방법: 참고 자료와 출처의 문장은 2026-12-22에 가져온 페이지에서 옮겼다. 주소와 인용은 `evidence/report-format-2026-12-22/`의 네 파일(`b1-regulations.md`, `b2-equity-fund-formats.md`, `b3-rates-gold-crypto-formats.md`, `c-data-sources.md`)에 있다. 코드에 대한 사실은 읽거나, LLM과 공급자를 부르지 않고 돌려서 확인했다. 조사는 에이전트 셋이 따로 했다. 약관과 법령의 해석은 하지 않았고 문장만 옮겼다.

이전 조사: `report-format-research-2026-12-21.md`(양식), `data-sources-research-2026-12-21.md`(출처), `pr-daily-collection-design-2026-12-21.md`(수집 설계와 검토).

## 바로잡음 (2026-12-22)

이 문서의 본문은 그대로 두었다. 아래 표의 문장은 뒤의 조사에서 틀렸거나 모자랐다고 확인됐다. 본문과 표가 어긋나면 표를 따른다. 근거 칸의 `evidence/`는 이 폴더의 `evidence/`다.

| 틀린 문장의 자리 | 바른 문장 | 근거 |
|---|---|---|
| 6.2 표의 "BLS, CFTC, 정책브리핑, 금융위" 줄의 "CFTC RSS 중단" | CFTC의 RSS는 중단이 아니라 일시 중지다. 페이지에 "temporarily disabled"와 "will be re-enabled at a later date"가 있다 | `evidence/review-2026-12-22/sources-quotes.md` CFTC RSS 항목, `pipeline-editor-sources-review-2026-12-22.md` 3.2 표의 "사라졌거나 막힘"과 3.4 |
| 6.3 표의 "네이버 검색 API" 줄의 "신규 가입 중단(2026-07-30)" | 개발자센터의 신규 신청이 2026-07-31에 멈추고 NAVER API HUB로 옮겨졌다. 날짜와 경로 모두 검색 결과에서 왔고 원문은 가져오지 못했다 | `evidence/review-2026-12-22/sources-quotes.md` Naver 항목, `evidence/review-2026-12-22/sources.md` Naver search API 줄, `pipeline-editor-sources-review-2026-12-22.md` 3.4 |
| 3부 C3(미국 10년 금리) 표의 "CPI·고용 발표 일정" 줄(BLS `bls.ics`에 403), "확인하지 못한 것 (1~4부)"의 "BLS `.ics`(일반 User-Agent에 403)", 6.2 표의 "BLS 403" | BLS의 RSS와 `bls.ics`는 다른 User-Agent에 200을 주었다(`bls.ics`는 2026년 말까지의 일정). 앞의 403과 뒤의 200이 갈린 원인은 모르고, 매일 받아지는지는 확인하지 못했다. BLS의 글은 public domain이고 출처를 밝힌다 | `evidence/rebuild-plan-2026-12-22/global-news.md` BLS 항목, US BLS 줄, BLS news release schedule 줄, "BLS earlier 403 vs today's 200" 항목. public domain은 `report-pipeline-rebuild-plan-2026-12-22.md` 13절(검토자가 원문으로 확인), 출처 표시는 같은 문서 3.2 표 |
| 6.2 표의 "한국은행 보도 RSS" 줄, 8.1 표의 "연준·한국은행·ECB의 발표" 줄(한국은행의 조건을 "출처, 가공했으면 그 사실"로 적음) | 한국은행 보도자료는 제목과 링크만 쓴다. 전체 약관 2항은 공공데이터 목록 밖의 정보를 직접 링크나 심층 링크로만 쓰게 하고, 3항은 그 밖의 이용에 사전 승인을 요구한다 | `evidence/rebuild-plan-2026-12-22/global-news.md` 한국은행 항목, `report-pipeline-rebuild-plan-2026-12-22.md` 3.2 표의 한국은행 보도자료 줄과 12절 표 |
| 8.1 끝의 "돈을 내야 하는 것"의 Twelve Data Venture | Venture의 요금표는 공개 표시를 허용하지만, 약관(2026-11-28 개정) 2.2(e)는 외부 표시에 "Redistribution Rights Add-On"을 요구한다. 둘이 어긋나므로 Venture만으로 표시 권리가 있다고 볼 수 없다 | `evidence/review-2026-12-22/sources-quotes.md` Twelve Data business와 Twelve Data terms 항목, `pipeline-editor-sources-review-2026-12-22.md` 3.1 |

# 1부. 지금 리포트의 모양 (2026-12-22, 코드 읽기 + LLM·공급자 호출 없는 실행)

경로는 저장소 루트 기준.

## A1. 파이프라인과 출력

| 단계 | 하는 일 | 위치 |
|---|---|---|
| 입력 | 가격 스냅숏(값, 변동률, 시가총액), 뉴스 최대 12건, latest_context(뉴스, 이벤트) | `backend/app/services/ai_service.py:489-606` |
| 조사 노드 3개 | financial(NVDA만 FMP profile: 산업·섹터·베타·시총·현재가·평균거래량·설명), news(NVDA만 Finnhub), macro(BTC만 CoinGecko simple/price: 가격·24h 거래량·24h 변동). 셋 다 DuckDuckGo 검색 ReAct 에이전트로 "원문"을 더 모은다 | `nodes.py:487-579`, `external_api_service.py:49-100,181-225`, `graph/tools.py` |
| 취합 | LLM이 `StructuredFacts`로 병합 | `nodes.py:33-52`, `:582-619` |
| 역할 노드 | bull/bear/risk는 LLM 없이 구조화 팩트에서 목록을 뽑는다. bear가 비면 `data_limitations`로 채운다 | `nodes.py:664-735` (`:694`) |
| 연구 묶음 | base/bull/bear/risk/catalysts/watchlist/source_table/prior_report_delta. `prior_report_delta`는 항상 비어 있다("not yet deterministic") | `nodes.py:835-898` (`:890-895`) |
| 작성 | LLM 한 번, 마크다운 10개 고정 섹션 | `nodes.py:901-961` |
| 검사 | 형식(섹션 제목·자산군 주제) → 숫자(허용 목록) → 정성 주장(6개 규칙) → LLM 편집장(5개 기준). 실패하면 작성으로 돌아가 최대 7번 | `nodes.py:964-1138`, `graph.py:23-60`, `config.py:142` |
| 저장 | `AIReport` 한 줄. 통과 못 하면 저장하지 않는다(숫자만 걸리면 숫자를 "(수치 미확인)"으로 바꿔 저장) | `ai_service.py:873-931` |
| 화면 | `final_content` 마크다운 한 덩어리 | `frontend/src/components/ReportCard.jsx:72-95` |

### 작성 프롬프트의 요구 (`nodes.py:906-929`)
- 화자: "시간의 흐름을 추적하는 수석 애널리스트". 이전 리포트가 있으면 "무엇이 달라졌는지(Delta)"를 맨 앞에 "강렬하게". 예시 문장 "6시간 전과 비교하여 시장 센티먼트가 긍정적으로 전환되었습니다."
- 고정 섹션 10개(`:912-914`, 검사 목록 `nodes.py:127-138`): 1 핵심 요약, 2 데이터 기준 시각과 한계, 3 가격과 시장 반응, 4 Bull 시나리오, 5 Bear 시나리오, 6 핵심 촉매, 7 주요 리스크, 8 자산군별 분석, 9 균형 결론, 10 투자 유의사항.
- 8번 안에 자산군 주제 5개를 모두 쓰고 "근거 또는 데이터 한계 문장"을 붙인다(`:915-918`).
- "확인된 사실과 해석을 구분하고, 직접적인 매수/매도 권고는 피하라"(`:920`).
- 숫자 규율: 허용 목록의 숫자, 0~10 정수, 연도만(`:923-927`, 허용 목록 상한 150 `:71`).
- 언어: "완벽하고 전문적인 한국어"(`:26-30`).
- **분량 상한 없음. 독자 수준 지시 없음. 출처 표기·인용 형식 지시 없음. AI 작성 고지 없음.** 투자 유의사항의 문구는 모델이 매번 쓴다(고정 문구 없음).

### 자산군별 주제(8번 섹션) — `ai_service.py:113-219`
| 자산군 | 필수 주제 5개 |
|---|---|
| STOCK_US | 가격과 최근 성과 / 밸류에이션과 시가총액 / 실적, 마진, 가이던스 / 회사 뉴스와 경영진 코멘트 / 금리와 달러 환경 |
| STOCK_KR | 가격과 최근 성과 / 업종과 국내 시장 맥락 / 기업 뉴스 / 환율 민감도 / 금리 민감도 |
| BOND_US | 수익률 레벨 / 수익률 곡선 / 연준 정책 / CPI와 실질금리 / 가격 수익률과 수익률 변동 구분 |
| COMMODITY | 현물 또는 선물 가격 / 달러와 실질금리 / 재고와 공급망 / 지정학 리스크 / 계절성 |
| CRYPTO | 가격과 거래량 / 유동성 환경 / ETF와 규제 뉴스 / 리스크온/오프 심리 / 온체인 또는 거래소 데이터 한계 |

### 사실 행렬 (`ai_service.py:52-80`, 판정 `:350-383`, 등급 `:440-486`)
| 자산군 | 필수 | 선택 |
|---|---|---|
| STOCK_US | price, recent_performance, market_cap, company_news, valuation_or_beta | revenue, earnings, margins, guidance, earnings_date, management_commentary |
| STOCK_KR | price, recent_performance, sector_or_local_context, company_news | fx_sensitivity, rate_sensitivity, financial_statement_context |
| BOND_US | yield_level, curve_context, central_bank_policy, inflation_context | real_rate_context, price_return_context |
| COMMODITY | spot_or_futures_price, dollar_context, real_rates, supply_demand_driver | inventory_context, geopolitical_context, seasonality |
| CRYPTO | price, volume_or_liquidity, regulatory_or_etf_news, liquidity_backdrop | onchain_data, exchange_data |

실행 결과(일회용 스크립트, 가짜 가격 입력, LLM·공급자 호출 없음):

| 자산 | 뉴스 0건 | 아무 뉴스 1건 |
|---|---|---|
| NVDA | limited (company_news, valuation_or_beta 없음) | limited (valuation_or_beta는 채우는 코드가 없어 늘 없음) |
| 005930 | limited | limited, 필수 모두 "있음" |
| DGS10 | limited (곡선·정책·물가 없음) | limited, **곡선·연준·물가가 모두 "있음"** |
| XAU | **blocked** | limited, 달러·실질금리·수급이 모두 "있음" |
| BTC | **blocked** | limited (거래량은 늘 없음) |

뜻: 거시 주제는 뉴스 제목 하나로 "있음"이 된다. 실제 곡선·실질금리·달러 숫자를 받는 코드는 없다. `report_facts`의 `valuation`, `financials`, `macro`, `risks`는 늘 빈 목록이다(`ai_service.py:594-599`). 선택 항목은 판정 분기가 없어 늘 "없음"이다.

뉴스의 출처(`price_providers.py:1255-1327`): NVDA = Finnhub 회사 뉴스, 005930 = 네이버 금융 긁기, BTC = Finnhub "crypto" 범주, DGS10·XAU = Finnhub **"general" 범주**(자산과 무관할 수 있음). 이벤트 = Finnhub 실적 일정, NVDA만, **지난 30일**(`:1283-1292`, 다가올 일정이 아님).

### 평가자 기준 (`nodes.py:1103-1119`)
최신성(기준 시각), 팩트 무결성, 한국어 품질, 데이터 한계 표기, 근거 없는 숫자/주장. 독자 수준·균형·권유 표현·출처 표기 기준은 없다.

### 저장되는 것 (`models.py:103-130`)
`bull_summary`, `bear_summary`, `final_content`(마크다운), `quality_status`, `quality_feedback`, 게이트 통과 여부 3개, `revision_count`, `data_as_of`(모델 문자열 또는 캐시 시각), `source_summary`(JSON), `risk_summary`, `analysis_framework`(JSON), `metadata_json`(연구 묶음·source_table 포함), `created_at`. 자료 날짜 키 없음.

### API와 화면
- `GET /api/reports/{ticker}`(`main.py:483-509`)는 `bull_summary`, `bear_summary`, `final_content`, `created_at`, `metadata: {}`만 준다. `report_metadata_payload`가 메타데이터를 일부러 비운다(`main.py:475-480`). 그래서 `source_table`, `data_as_of`, 사실 행렬은 화면에 가지 않는다.
- `ReportCard.jsx`는 `final_content`만 그린다(`:89-91`). 제목 "AI Research Report", 배지 "Complete"(영어, `:75-80`). `created_at`도 보여 주지 않는다. 출처·기준일·AI 작성 고지 없음.

## A2. 저장된 예시 (실제 1건)

저장소에 리포트 본문 텍스트 표본은 없다(`docs/harness/records/` 검색, `docs/study/` 제외). 화면 캡처 1장이 있다: `docs/images/report.png`(XAU, 2026-09-19 로컬 실행, 기록 `docs/harness/records/ai-report/local-report-run-trace-and-search-tool-fix-2026-09-19.md`, revision 7회 후 숫자 정제 폴백으로 저장).

보이는 모양: 제목 "투자 리포트" → "무엇이 달라졌는지(Delta)" 한 줄 → "1) 핵심 요약" 한 문단 → "2) 데이터 기준 시각과 한계" 목록 → "3) 가격과 시장 반응" → "4) Bull 시나리오" 목록 → "5) Bear 시나리오" 목록 → (캡처 밖).

캡처에서 읽히는 문제:
- Delta 문장이 프롬프트 예시와 거의 같다: "6시간 전과 비교하여 금 시장의 센티먼트가 긍정적으로 전환되었습니다." 비교 근거가 없다(연구 묶음의 `prior_report_delta`는 늘 빈 값).
- Bull에 "4600, 4800, 5000, 5400의 강세 목표가 설정되어 있습니다" — 검색 결과에서 온 가격 목표치. 목표가와 같은 성격이다.
- 기준 시각이 "2026-09-19 04:19:(수치 미확인) (UTC)" — 뒤에 고친 버그.
- 본문에 출처 이름도, 날짜가 붙은 뉴스도 없다.
- "연준의 금리 인상에 대한 긍정적인 반응" 같은 해석이 사실처럼 쓰였다.

# 2부. 참고 양식 비교표 (2026-12-22)

근거 파일(모두 `evidence/report-format-2026-12-22/`, 2026-12-22에 가져온 페이지의 URL과 인용이 들어 있다):
- `b1-regulations.md` — CFA V(A)·V(B), FINRA 2241, Reg AC, 금투협 영업규정 2-25~2-33조, MAR 20조·2016/958(영국판), FCA COBS 인용, ESMA·IOSCO·FINRA/SEC AI 경고, 과기정통부 AI기본법 안내, 금융위 2024-08-13 유사투자자문, 15 USC 80b-2·Lowe v. SEC
- `b2-equity-fund-formats.md` — Morningstar 방법론, CFRA STARS 안내, Value Line 읽는 법, 국내 증권사 삼성전자 리포트 3건 + 미래에셋 주간, SEC "Analyzing Analyst Recommendations", UCITS KIID(583/2010), Form N-1A 2~8항, 삼성자산운용 간이투자설명서 2건, Investor.gov Stocks FAQ, data.go.kr 주식시세 명세
- `b3-rates-gold-crypto-formats.md` — FOMC 일정·성명·SEP, 한은 통화정책방향(뉴시스 전문 사본), Schwab 2027 채권 전망, BlackRock 주간, 재무부 refunding 성명, WGC Gold Demand Trends·Gold Market Commentary·GRAM, 세계은행 CMO, Messari Diligence, Coinbase Institutional 월간, Binance Research 주간, MiCA 2023/1114 부속서 I, 비트코인 지표 정의 페이지
- 이전 조사(다시 하지 않음): `docs/harness/records/project/report-format-research-2026-12-21.md` 3절(CFA RC 지침, 2016/958, PRIIPs KID, Form CRS, 감독규정 13조, KOFIA, 쉬운 글 기준)

## 열 약어

| 약어 | 참고 | 성격 |
|---|---|---|
| CFA | CFA Research Challenge 작성 지침 + Standards V(A)/V(B) | 전문가 주식 리포트 기준 |
| FINRA/EU | FINRA 2241 + EU 2016/958 + 금투협 2장 | 리서치 공시 규정 |
| MS | Morningstar 방법론·표본 | 개인 투자자용 리서치 |
| CFRA | CFRA STARS 리포트 | 증권사 고객용 한 장 리포트 |
| VL | Value Line 한 장 | 개인 투자자용 |
| KR | 국내 증권사 삼성전자 리포트 | 국내 실무 |
| KID | PRIIPs KID / UCITS KIID / N-1A / 간이투자설명서 | 법정 개인 투자자 결정 문서 |
| CB | FOMC 성명·SEP, 한은 통화정책방향 | 금리 1차 자료 |
| RT | Schwab 채권 전망, BlackRock 주간 | 금리 시황 |
| WGC | WGC Gold Demand Trends, Gold Market Commentary, GRAM | 금 |
| CX | Coinbase Institutional 월간, Binance Research 주간, Messari | 코인 리서치 |
| MiCA | MiCA 백서 부속서 I | 코인 법정 설명 |
| 지금 | 이 앱의 현재 리포트(Part A) | |

Y = 있음, p = 일부, - = 없음, ? = 확인 못 함. 지금 열: Y/약함/없음.

## 비교표

| 항목 | CFA | FINRA/EU | MS | CFRA | VL | KR | KID | CB | RT | WGC | CX | MiCA | 지금 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 맨 앞 요약·논지 | Y | - | Y | Y (Analyst View) | Y (Commentary) | Y (헤드라인) | p (목적) | Y | Y (Key takeaways) | Y (Highlights) | Y (Summary) | Y (6(7) 요약) | Y (핵심 요약) |
| 2 이 자산은 무엇인가 | Y (사업 설명) | - | Y | Y (Business Summary) | ? | p | Y | - | - | - | Y (General Information) | Y (project, technology) | 없음 |
| 3 가격·최근 성과 + 기준 시각 | p | Y (가격 시각) | Y | Y (Date of Report, Price Chart) | Y | Y (현재주가와 날짜) | Y (과거 성과) | - | Y (수준·변화) | Y ("in review") | Y (주간·연초 대비 표) | - | 약함 (값·변동률만, 기준일은 캐시 시각) |
| 4 비교 기준(지수·동종) | Y (산업·경쟁) | - | p | Y (Peer Group) | Y (Relative Price Strength) | p (Consensus) | Y (비교지수) | - | p | - | Y (Intermarket) | - | 없음 |
| 5 지난 리포트 이후 달라진 것 | - | Y (2016/958 4(1)(h)) | Y (분석 노트) | Y (Research Notes) | - | Y (투자의견 변동 내역) | - | p | Y (Week ahead/backdrop) | Y | Y | - | 약함 (프롬프트 "Delta", 비교 데이터 없음) |
| 6 날짜가 붙은 촉매·뉴스·발표 | p | - | Y | Y (catalysts) | p | Y | - | Y | Y | Y | Y | - | 약함 (핵심 촉매, 날짜·출처 없음) |
| 7 재무·실적 | Y | - | Y | Y (Financial Highlights, 재무 3표) | Y (Statistical Array) | Y (재무제표 페이지) | - | - | - | - | p (Token Economics) | - | 없음 |
| 8 밸류에이션 | Y | p | Y (Fair Value) | Y | Y (P/E) | Y (Valuation 지표) | - | - | Y ("yields attractive") | - | p | - | 없음 (주제만 강제) |
| 9 등급·목표가 | Y | 조건부 묶음 | Y (Stars) | Y (STARS, 12M Target) | Y (Ranks, Target Range) | Y | - | - | p (views table) | - | - | **금지** (6(4) 미래 가치 단정) | 없음 (단, 저장된 XAU 예시에 "강세 목표" 숫자가 섞임) |
| 10 좋게 보는 이유 / 조심할 이유 | p | Y (균형, COBS 4.5) | Y (Bulls/Bears Say) | p | - | p | - | - | Y (상·하방 시나리오 표) | p | p | - | Y (Bull/Bear) |
| 11 자산 고유의 위험 | Y | Y | Y | Y (Qualitative Risk) | Y (Safety) | p (본문 속) | Y | p | Y | p | p | Y (Part I risks) | 약함 (데이터 부족 문장으로 채워짐) |
| 12 위험 크기 지표(변동성·등급) | - | - | Y (Uncertainty) | Y | Y (Beta, Price Stability) | - | Y (1~7, 6등급) | - | - | - | - | - | 없음 |
| 13 시나리오·불확실성 범위 | p | Y (예측은 예측이라 표시) | Y (bull/bear 25%) | - | Y (3~5년 범위) | - | Y (성과 시나리오, KID) | Y (SEP 범위·fan chart) | Y | p | p | - | 없음 |
| 14 다가올 일정 | - | Y (갱신 주기 4(1)(f)) | - | p | - | - | - | Y (FOMC 일정) | Y (Week ahead) | Y (Looking ahead) | Y (Week ahead) | - | 없음 (이벤트는 지난 30일 실적만) |
| 15 수급·포지션·흐름 | - | - | - | - | Y (Technical) | p | - | - | p | Y (ETF flows, COMEX) | Y (거래소 순포지션, 파생) | - | 없음 |
| 16 숫자마다 출처·시각 | - | Y (3(1)(b)(e)) | p | p | p | Y | Y ("accurate as at") | - | p | Y | Y ("Source:") | - | 약함 (source_table은 메타데이터에만, API가 비움) |
| 17 만든 방법·갱신 주기 | Y (방법) | Y (4(1)(b)(f)) | Y | Y (Definitions) | Y | Y (등급 정의) | Y (12개월 검토) | - | - | Y (Notes and Definitions) | - | Y | 없음 |
| 18 고지(이해관계, AI 작성, 조언 아님, 손실 가능) | - | Y | p | Y | ? | Y (Compliance Notice) | Y ("loss of money") | - | p | - | Y (Disclaimer) | Y (6(5) 경고) | 약함 (모델이 매번 쓰는 "투자 유의사항", AI 고지 없음) |
| 19 용어 정의 | - | Y (등급 의미) | Y | Y (Definitions) | Y | Y | Y (전문용어 금지) | - | - | Y | - | - | 없음 |
| 20 분량 상한·쉬운 글 | ? | - | - | Y (한 장) | Y (한 장) | - | Y (2~3쪽, plain English) | - | - | - | - | Y (6(7) "brief and non-technical" 요약) | 없음 |

## 비교표에서 읽히는 것

1. **모든 참고가 갖고 지금 없는 것**: 2(이 자산은 무엇인가), 4(비교 기준), 16(숫자마다 출처·시각), 17(만든 방법). 앞의 둘은 모델이 아니라 저장된 문장과 계산으로 채울 수 있다.
2. **"매일 쓰는" 문서의 공통 뼈대**: RT·CX·WGC 같은 정기 시황은 "지난 기간 요약 → 동인별 설명 → 다가올 일정 → 요약"이고, 등급·목표가가 없다. FINRA 2241(a)(11)(A)는 시황 해설(market commentary)을 리서치 리포트와 다른 것으로 본다(b1 24행). 이 앱의 하루 한 번 리포트에 가장 가까운 형태다.
3. **등급·목표가**는 전문가 리포트(CFA·MS·CFRA·VL·KR)의 머리지만, 쓰면 정의·분포·2년 이력·차트·괴리율이 한 묶음으로 따라오고(FINRA (c)(2)(3), 금투협 2-33조③), 국내에서는 자문업 경계 문제가 생긴다. 빼는 것이 이전 조사와 같은 결론이다.
4. **위험 크기를 숫자로 보이는 것**(12)은 법정 개인 투자자 문서(KID 1~7, 간이 6등급) 모두에 있다. 이 앱은 가격 이력이 쌓이면 결정적으로 계산할 수 있다(일별 변동성, 최대 낙폭, 하루 ±3% 넘은 날 수).
5. **일정(14)과 흐름(15)**은 금리·금·코인 시황에서 거의 빠지지 않는다. 공식 무료 출처가 있는 것이 많다(Part C).

# 3부. 빈 항목과 받아 오는 방법

근거: `c-data-sources.md`(2026-12-22에 페이지를 가져오고 키 없는 경로 24번을 실제로 호출했다. 원본 응답은 저장소에 넣지 않았다), 그리고 이전 조사 `docs/harness/records/project/data-sources-research-2026-12-21.md`(아래 "이전" 표시)와 `pr-daily-collection-design-2026-12-21.md` 2절.
표기: **공식** = 정부·중앙은행·거래소·발행사. "실행" = 오늘 호출해 값을 받음. "문서" = 안내 페이지만 읽음. "표시 불가" = 약관이 공개 화면 표시나 재배포를 막음.

## C0. 모든 자산에 공통 (비교표의 2·3·5·12·16·17행)

| 항목 | 필요한 자료 | 방법 | 모델/결정적 |
|---|---|---|---|
| 기준일과 출처를 숫자마다 | 관측 표의 `observed_on`, `source` | 수집 설계(`pr-daily-collection-design` 3.2)의 관측 표가 이미 이 열을 가진다. 화면·리포트로 내려보내기만 하면 됨 | 결정적 |
| 지난 리포트 이후 달라진 것 | 어제와 오늘의 관측값, 지난 리포트 이후 새로 들어온 뉴스·공시 목록 | 관측 표 두 줄의 차이 + 문서 `published_at > 지난 리포트의 자료 날짜` | 결정적 (해석만 모델) |
| 기간 수익률 (1주·1개월·연초·1년)과 52주 범위 | 일별 종가 이력 | 관측 표가 쌓이면 계산. 과거분 채우기: 재무부 XML은 한 해씩(이전), data.go.kr 주가는 `basDt` 범위, 금리 H.15 내려받기(이전). NVDA·BTC는 출처 결정 대기(이전 9절) | 결정적 |
| 위험 크기 (변동성, 최대 낙폭, 하루 ±N% 넘은 날 수) | 같은 이력 | 계산 | 결정적 |
| 이 자산은 무엇인가 | 고정 설명 | 자산마다 한 번 써서 저장(사람이 검토). 매일 모델이 쓰지 않는다 | 저장된 문장 |

## C1. 미국 주식 (NVDA)

| 항목 | 출처·경로 | 키 | 주기 | 이용 조건 | 확인 | 공식 |
|---|---|---|---|---|---|---|
| 매출·순이익·EPS·주식수 | SEC `data.sec.gov/api/xbrl/companyfacts` (이전) | 없음, 연락처 User-Agent 필요 | 분기 | "public information and may be copied or further distributed" (이전) | 이전 실행 | 공식 |
| 배당·영업현금흐름·매출총이익 | 같은 API의 다른 개념 | 같음 | 분기 | 같음 | **개념 이름 미확인** | 공식 |
| 공시 목록(8-K, 10-Q, Form 4) | SEC submissions API `data.sec.gov/submissions/CIK0001045810.json`(문서, 호출 안 함) / NVIDIA IR RSS `investor.nvidia.com/rss/SECFiling.aspx?Exchange=CIK&Symbol=0001045810` | 없음 | 수시 | SEC: "may be copied or further distributed … without the SEC's permission" | RSS 실행, SEC 문서 | 공식 |
| 회사 발표(실적 보도자료 등) | NVIDIA 보도자료 RSS `nvidianews.nvidia.com/cats/press_release.xml` | 없음 | 수시 | 약관 미확인 | 실행(20건) | 발행사 |
| 다음 실적 발표일 | 공식 기계 판독 경로 없음(이벤트 RSS가 비어 있었다). 보도자료로 공지되면 RSS에서 잡힘 | — | — | — | 실행(빈 응답) | — |
| PER 등 배수 | 가격 ÷ SEC EPS로 계산 가능. 가격 출처가 정해져야 함 | — | — | 가격 출처 약관을 따름 | 추론 | 계산값 |
| 거래량·52주 범위 | 일별 가격 이력. 미국 주가의 공식 무료 출처 없음(이전 3.3) | — | — | — | — | **없음** |
| 동종 비교 | 같은 SEC 경로로 동종 기업 몇 곳 | 없음 | 분기 | 같음 | 추론 | 공식 |
| 애널리스트 컨센서스·목표가 | **공식·무료 출처 없음** | — | — | 유료 업체만 | — | **없음** |

## C2. 한국 주식 (005930)

| 항목 | 출처·경로 | 키 | 주기 | 이용 조건 | 확인 | 공식 |
|---|---|---|---|---|---|---|
| 종가·등락률·거래량·시가총액·상장주식수 | data.go.kr `GetStockSecuritiesInfoService_V3/getStockPriceInfo_V3` (이전) | 있음 | 영업일 다음 날 13시 이후 | 공공누리 1유형(이전) | 이전 | 공식 |
| 재무제표 | DART `fnlttSinglAcntAll.json` (이전) | DART 키 | 분기 | 이전 | 이전 | 공식 |
| 공시 목록(오늘 새로 나온 공시) | DART `list.json`, `pblntf_ty` A~J. `corp_code` 없이는 검색 기간 3개월 | DART 키 | 수시 | 이전(무료) | 문서 | 공식 |
| 주요사항보고서 | DART DS005 36개 API | DART 키 | 수시 | 같음 | 문서 | 공식 |
| 5% 대량보유·임원 지분 | DART `majorstock.json`, `elestock.json` | DART 키 | 수시 | 같음 | 문서 | 공식 |
| 배당 | DART `alotMatter.json`(2015년부터) | DART 키 | 연 | 같음 | 문서 | 공식 |
| 투자자별(외국인·기관) 순매수, 외국인 보유율 | **data.go.kr에서 찾지 못함.** KRX OPEN API는 비상업 전용이고 **2027-01-29에 종료**("2026.12.25.부터 인증키 신규 발급 … 중단") | — | — | — | 문서 | **쓸 수 있는 공식 출처 없음** |
| 공매도 | 가장 가까운 것은 data.go.kr `금융위원회_주식대차정보`(대차잔고, 공매도와 다름). **공공누리 2유형, 상업 이용 금지** | 있음 | 영업일 다음 날 13시 이후 | "commercial use prohibited" | 문서 | 공식, 조건 제한 |
| 기준금리·결정일 | 한은 통화정책 보도자료 RSS `bok.or.kr/portal/bbs/P0000559/news.rss?menuNo=200690`; 기준금리 2026-11-26 → 3.25 | 없음 | 수시 | 미확인 | 실행(100건) | 공식 |
| 원/달러 | ECOS 731Y001 (이전) | ECOS 키 | 매일 | 미확인(이전) | 이전 실행 | 공식 |

## C3. 미국 10년 금리 (DGS10)

| 항목 | 출처·경로 | 키 | 주기 | 이용 조건 | 확인 | 공식 |
|---|---|---|---|---|---|---|
| 명목 곡선(3M, 2Y, 10Y, 30Y) → 2s10s, 3m10y | 재무부 XML `daily_treasury_yield_curve` (이전, 설계 C1) | 없음 | 영업일 | 재사용 문구 미확인 | 이전 실행 | 공식 |
| 실질금리(10년 TIPS) | 재무부 XML `daily_treasury_real_yield_curve`, `TC_5YEAR`~`TC_30YEAR` / FRED `DFII10` "Public Domain: Citation Requested" | 없음 / FRED 키 | 영업일 | 같음 | 실행(에이전트 보고: 12-21 10년 2.87. 저장된 원본은 4KB에서 잘려 12-03까지만 보인다) | 공식 |
| 기대인플레이션(10년 BEI) | 명목 − 실질로 계산(FRED 방법과 같은지 미확인). FRED `T10YIE`는 "Copyrighted: Citation Required" | 없음 | 영업일 | 계산값은 재무부 조건 | 추론 | 계산값 |
| 정책금리·목표 범위 | 뉴욕연준 `markets.newyorkfed.org/api/rates/unsecured/effr/last/1.json` (2026-12-18 = 4.14, 범위 4.00~4.25) | 없음 | 영업일 오전 9시경(전 영업일 값) | "use, copy, and distribute … for your personal or business purposes", 출처 고지 유지 | 실행 | 공식 |
| FOMC 일정 | federalreserve.gov `fomccalendars.htm`(HTML만). 한 해 8회라 코드의 고정 표로 충분 | 없음 | 연 1회 | 연준 페이지 공공 영역(이전 H.15 문구) | 문서 | 공식 |
| 지표 발표 일정(GDP, PCE) | BEA `apps.bea.gov/API/signup/release_dates.json` (12-23 13:30 UTC GDP·PCE) | 없음 | 수시 | 미확인 | 실행 | 공식 |
| CPI·고용 발표 일정 | BLS `bls.ics` — 일반 User-Agent에 403 | — | — | — | 실패 | 공식 |
| 국채 입찰 일정 | Fiscal Data "Upcoming Auctions" — API의 최신 레코드가 2026-10-16이라 페이지와 어긋남 | 없음 | — | — | 실행(의심) | 공식 |
| 연준 발표·연설 | Fed RSS `press_monetary.xml`, `speeches.xml`, `h15.xml` | 없음 | 수시 | — | 이전 + 문서 | 공식 |
| 달러 지수 | FRED `DTWEXBGS` Public Domain, **주간 묶음 공개**(다음 12-28). ICE DXY는 FRED에 없음 | FRED 키 | 주간 | 공공 영역 | 문서 | 공식, 매일 아님 |

## C4. 금 (XAU)

| 항목 | 출처·경로 | 키 | 주기 | 이용 조건 | 확인 | 공식 |
|---|---|---|---|---|---|---|
| 가격 | 원화: data.go.kr KRX 금시장 `getGoldPriceInfo_V3`(이전). 달러 일별 공식 출처 없음(이전) | 있음 | 영업일 다음 날 | 공공누리 1유형 | 이전 | 공식(원화만) |
| 실질금리·달러 | C3의 재무부 실질 곡선, `DTWEXBGS`(주간) | — | — | — | — | 공식 |
| 투기 포지션(COMEX 관리자금 순매수) | CFTC `publicreporting.cftc.gov/resource/72hh-3qpy.json`, `cftc_contract_market_code='088691'` (2026-12-16 롱 131,231 / 숏 24,321) | 없음 | **주간**, 금요일 15:30 ET(화요일 기준) | 미확인 | 실행 | 공식 |
| ETF 보유량 | SPDR GLD 내려받기(12-18 1039.2톤) — **"Reproduction or redistribution … expressly prohibited"**. WGC 전체 ETF 흐름 — "personal, non-commercial use" | 없음 | 매일 / 주·월 | **표시 불가** | 실행 / 문서 | 발행사 / 업계 단체 |
| 중앙은행 매입 | WGC(분기) — 비상업 전용 | — | 분기 | **표시 불가** | 문서 | 업계 단체 |

## C5. 비트코인 (BTC-USD)

공식 기관이 없다. 아래는 모두 "공식 아님"이다.

| 항목 | 출처·경로 | 키 | 주기 | 이용 조건 | 확인 |
|---|---|---|---|---|---|
| 해시레이트·난이도 조정 | mempool.space `/api/v1/mining/hashrate/3d`, `/api/v1/difficulty-adjustment` (−3.89%, 12-26경) | 없음 | 블록마다 | **약관 미확인** | 실행 |
| 반감기까지 남은 블록 | mempool.space `/api/blocks/tip/height` = 981108 → 1,050,000까지 68,892블록(프로토콜 산술, 210,000블록마다: developer.bitcoin.org) | 없음 | 블록마다 | 약관 미확인 | 실행 |
| 공급량·사상 최고가·1년 변화·도미넌스 | CoinGecko `/coins/bitcoin`, `/global` `market_cap_percentage.btc`(53.03) | 키 없이 응답함. 문서는 Demo/Pro 키만 언급 | 수시 | "Powered by Coingecko" 표기(이전) | 실행 |
| 블록체인 통계 | Blockchair — 상업 프로젝트는 양에 상관없이 키 필요, 무료 분당 30회 | — | — | 문서 | 실행 |
| (쓰지 않음) blockchain.com stats | 8일 묵은 값(12-13) | — | — | — | 실행 |
| 현물 ETF 보유량 | iShares IBIT CSV(700,746 BTC, 12-18) — **"solely for your personal, non-commercial use"**. 공식 합계 흐름 없음 | 없음 | 영업일 | **표시 불가** | 실행 |
| 펀딩비·미결제약정 | Binance `/fapi/v1/premiumIndex`, `/fapi/v1/openInterest` | 없음 | 8시간 / 수시 | **표시 허락 찾지 못함** | 실행 |
| 공포·탐욕 지수 | alternative.me `/fng/` (14, Extreme Fear, 12-21) | 없음 | 매일 | "Commercial use is allowed as long as the attribution is given right next to the display" | 실행 |
| 주말 | 현물은 매일 거래(Kraken: "Always open — including weekends and public holidays"). 미국 현물 ETF는 영업일만(IBIT 투자설명서의 "Business Day") | — | — | — | 문서 |

## C6. 뉴스와 발표 ("오늘 무엇이 새로 나왔나")

| 자산 | 공식 1차 출처 | 상태 |
|---|---|---|
| NVDA | NVIDIA 보도자료 RSS, NVIDIA SEC 공시 RSS, SEC submissions | 실행/문서 |
| 005930 | DART `list.json` | 문서(키) |
| DGS10 | Fed RSS(통화정책·연설·H.15), BEA 일정, FOMC 일정 | 실행/문서 |
| XAU | 공식 뉴스 출처 없음. Fed·한은 발표를 동인으로 연결 | — |
| BTC | 공식 뉴스 출처 없음. 규제 발표(SEC 보도자료 등)는 미조사 | — |
| 일반 뉴스 | GDELT(이전: 제목·주소·시각만, 한국어 미확인, 429 잦음) | 이전 |


# 4부. 리포트 틀 후보

공통 표시: **[결]** = 데이터에서 코드가 만든다(모델이 쓰지 않는다). **[모]** = 모델이 쓴다(근거 ID를 붙인다). **[저]** = 한 번 쓰고 저장해 다시 쓴다. 출처는 Part C의 행.

## 후보 1. 하루 브리핑형 (정기 시황을 본뜸: Schwab·BlackRock·Binance Research·WGC Commentary)

근거: 매일 쓰는 참고 문서는 모두 "지난 기간 → 동인 → 다가올 일정 → 요약"이고 등급이 없다(비교표 5·6·14행). FINRA 2241(a)(11)(A)는 이런 시황 해설을 리서치 리포트로 보지 않는다.

| # | 블록 | 내용 | 종류 | 출처 |
|---|---|---|---|---|
| 0 | 머리 | 자산 이름, 가격·변동, 기준일(KST), 출처, "AI가 작성", 작성 시각 | [결] | 관측 표 |
| 1 | 오늘 달라진 것 | 어제 대비 숫자 3~5개 + 새 문서(뉴스·공시·발표) 목록, 문서마다 날짜·출처 | [결] 목록 + [모] 한두 문장 해석 | C0, C6 |
| 2 | 왜 움직였나 | 동인별 2~3개, 사실과 해석 구분, 근거 ID | [모] | C1~C5 |
| 3 | 좋게 보는 이유 / 조심할 이유 | 같은 개수 | [모] | — |
| 4 | 자산별 지표 표 | 아래 자산 블록 | [결] | C1~C5 |
| 5 | 다가올 일정 | 확정된 일정만 | [결] | C3 일정, DART, 보도자료 |
| 6 | 이 리포트가 모르는 것 | 빠진 자료와 이유 | [결] 목록 + [모] 한 문장 | 관측 표 상태 |
| 7 | 출처와 작성 방식 | 출처 목록·표기 문구, 갱신 주기("영업일마다, 새 자료가 없으면 건너뜀"), AI 작성, 개별 조언 아님, 원금 손실 가능 | [결] 고정 문구 | b1 체크리스트 1·10·12·17·19 |

새 자료가 없는 날에는 쓰지 않는다(사용자 결정). 2016/958 4조①(f)와 금투협 2-30조③이 갱신 주기와 중단 사유를 알리라고 하므로 7번에 적는다.

## 후보 2. 두 층 리서치 노트형 (Morningstar·CFRA를 본뜨되 등급·목표가 없음)

이전 조사의 두 층 안(`report-format-research-2026-12-21.md` 5.1)에 이번 비교표의 빈 항목을 더한 것.

| 층 | 블록 | 종류 |
|---|---|---|
| 1층 | 머리 [결] / 이 자산은 무엇인가 [저] / 지금 무슨 일이 있나 [모] / 좋게 보는 이유·조심할 이유 [모] / 얼마나 출렁이나(변동성·최대 낙폭·±3% 날 수) [결] / 이 리포트가 모르는 것 [결]+[모] | |
| 2층(접힘) | 가격과 기간 수익률, 비교 기준 대비 [결] / 뉴스·공시 타임라인 [결] / 자산별 지표 표 [결] / 기본 자료(재무·배당 등, 분기마다 바뀜) [결] / 시나리오 표: "이런 조건이면 이런 방향" 조건문, 확률·목표 수준 없이 [모] / 앞으로 볼 일 [결] / 지난 리포트와 달라진 점 [결] / 용어 풀이 [저] / 출처와 작성 방식 [결] | |

분기 자료(재무)는 바뀐 날에만 2층의 해당 블록이 갱신되고, 매일의 글은 1층이 맡는다. 사용자가 말한 "재무제표만으로 매일 쓰는 것은 옳지 않다"에 맞춘 구조다.

## 후보 3. 기본 리포트 + 하루 추가 노트형 (Messari "Key Developments Since Report", 국내 증권사 "투자의견 변동 내역", CFRA "Research Notes"를 본뜸)

- **기본 리포트**: 분기 자료가 바뀔 때(실적·공시) 또는 한 달에 한 번 쓴다. 후보 2의 전체 구성.
- **하루 노트**: 영업일마다 새 자료가 있을 때만. "기본 리포트 이후 달라진 것"만 쓴다: 숫자 변화 [결], 새 문서 목록 [결], 그것이 기본 리포트의 좋게 보는 이유·조심할 이유 중 어디에 닿는지 [모]. 기본 리포트에 링크.
- 장점: 매일 쓰는 글이 짧아 모델 호출과 실패 재시도가 준다(가짜 자료를 넣게 만든 원인, 사용자 설명). 단점: 저장 단위가 둘이 되어 표와 화면이 늘어난다.
- 비트코인: 현물이 주말에도 거래되므로 주말에 큰 변화나 새 문서가 있으면 하루 노트만 쓰는 선택지가 있다. 사용자의 "영업일마다" 결정과 부딪히므로 묻는다.

## 자산별 블록 (세 후보 공통, 4번 "자산별 지표 표")

| 자산 | [결] 지표 | 출처 | 빠지는 것 |
|---|---|---|---|
| NVDA | 종가·기간 수익률·52주 범위(가격 출처 결정 뒤), 최근 4분기 매출·순이익·EPS, 주식수, 최근 공시 3건, 다음 일정(공지된 경우) | SEC, NVIDIA RSS | 컨센서스·목표가(출처 없음, 써서도 안 됨), 거래량(출처 결정 대기) |
| 005930 | 종가·등락률·거래량·시가총액, 최근 공시, 최근 분기 실적, 배당, 지분 변동 | data.go.kr, DART | 투자자별 순매수·외국인 보유율(공식 출처 없음), 공매도(대차잔고는 상업 금지) |
| DGS10 | 10년 수준과 bp 변화, 2s10s·3m10y, 10년 실질금리, 10년 BEI(계산), EFFR와 목표 범위, 다음 FOMC·CPI·고용·GDP 일정 | 재무부, 뉴욕연준, 연준, BEA | 달러 지수는 주간, CPI 일정 기계 판독은 실패 |
| XAU | 원화 금 가격, 10년 실질금리, 달러(주간), COMEX 관리자금 순포지션(주간) | data.go.kr, 재무부, FRED, CFTC | 달러 금 가격, ETF 보유량·중앙은행 매입(표시 불가) |
| BTC | 가격·24h 거래량, 공급량·2100만 상한, 반감기까지 블록, 해시레이트·난이도 조정, 도미넌스 | CoinGecko, mempool.space | ETF 흐름(표시 불가), 펀딩비·미결제약정(허락 미확인), 공식 출처 전체 |

## 참고를 흉내 내면 안 되는 곳

| 참고의 항목 | 왜 빼나 (가져온 문장) |
|---|---|
| 투자의견·등급(매수/매도, STARS, 별점) | 쓰면 등급 정의·분포·2년 이력·차트·괴리율이 함께 따라온다: 금투협 2-33조③ "투자등급의 의미와 공표일부터 과거 2년간 … 투자등급 및 목표가격 변동추이", FINRA 2241(c)(2)(3) |
| 목표주가·적정가치·"강세 목표" 숫자 | 같은 조항. MiCA 6(4) "shall not contain any assertions as regards the future value". 저장된 XAU 예시에 이미 섞였다(Part A2) |
| "~한 분께 적합" | 자본시장법 7조③ "개별 투자자를 상정하지 아니하고"(이전 조사), Lowe v. SEC "do not offer individualized advice" |
| 위험 등급 1~7 같은 법정 척도 흉내 | 법정 문서의 척도이므로 같은 이름을 쓰지 않는다. 대신 계산한 변동성 숫자를 그대로 보인다(이전 조사 권고와 같음) |
| 컨센서스 수치 | 공식·무료 출처가 없다(C1) |
| ETF 보유량·WGC 수치 | 약관이 표시를 막는다(C4, C5) |


# 확인하지 못한 것 (1~4부)

- 참고: Morningstar "Bulls Say/Bears Say" 정의 페이지(403), CFRA 주석 표본, 국내 증권사의 개시(initiation) 리포트(본 것은 실적 노트 3건이라 "투자포인트/리스크" 제목이 없었다), 한경컨센서스(robots 금지), 간이투자설명서의 법정 항목 조문, PIMCO·Vanguard, 한은 통화신용정책보고서 목차, Kaiko·CoinDesk, CME 24/7 페이지, EUR-Lex MAR·2016/958 원문(영국판으로 대체), FCA COBS 원문(인용 페이지로 대체), ESMA MAR Q&A, IOSCO 최종 보고서(2025년 3월 의견수렴판만), AI기본법 시행령 원문, 금융분야 AI 가이드라인 본문, 2026년 리서치 관행 개선 공식 문서.
- 자료: 재무부 XML의 재사용 문구와 공개 시각, BLS `.ics`(일반 User-Agent에 403), Fiscal Data 입찰 일정이 최신인지, SEC companyfacts의 배당·현금흐름·매출총이익 개념 이름, ECOS 기준금리 표 코드(722Y001 미확인), 2027년 금통위 일정(공식 페이지에서 못 읽음), mempool.space·Binance·blockchain.com 약관, CoinGecko 키 없는 접근의 정책, 주말의 코인 경로 동작(월요일에만 실행), 미국 주가와 거래량의 출처(이전 조사부터 열려 있음), 국내 투자자별 매매·외국인 보유율의 공식 무료 출처.
- 실제 리포트 본문 텍스트 표본: 저장소에 없다. 화면 캡처 1장뿐이다(Part A2).
- 이 비교표가 실제 독자에게 더 잘 읽히는지: 시험하지 않았다.


# 법률 판단이 필요한 것 (1~4부, 인용만)

1. 유료 리포트 + 챗봇이 투자자문업 경계에 닿는가. 금융위 2024-08-13(fsc.go.kr/no010101/82887): "유사투자자문업자는 단방향 채널*을 이용해 불특정다수에게 개별성 없는 조언을 제공하는 영업만 허용되며 SNS·오픈채팅방 등 온라인 양방향 채널을 통해 유료 회원제로 영업하는 방식은 유사투자자문업자가 아닌 투자자문업자로 규율된다." 자본시장법 101조①(이전 조사): 다수인 대상 일방 조언을 "대가를 받고" 업으로 하면 신고 대상.
2. AI 작성 표시. 과기정통부 2026-01-21(korea.kr newsId=148958380): "해당 인공지능 활용 사실을 사전에 이용자에게 고지", "알림창이나 UI 등을 통해 생성형AI 결과물을 안내", "최소 1년 이상 규제를 유예". 시행령 원문은 열지 못했다.
3. 등급·목표가를 낼 수 있는 주체와 그에 따르는 공시. 금투협 2-33조③(b1), FINRA 2241(c). 둘 다 금융투자회사·브로커딜러 대상이라 이 앱에 직접 걸리는지는 해석이 필요하다.
4. 미국 publisher 제외: 15 U.S.C. 80b-2(a)(11)(D) "the publisher of any bona fide newspaper, news magazine or business or financial publication of general and regular circulation"; Lowe v. SEC "do not offer individualized advice attuned to any specific portfolio". 챗봇의 개인화 답변이 경계.
5. 출처 약관: "non-commercial"(IBIT, WGC, KRX OPEN API), "redistribution … prohibited"(GLD), 공공누리 2유형(대차정보)이 결제 기능은 있고 매출은 없는 포트폴리오 사이트에 걸리는지. 이전 조사 9절의 같은 질문과 이어진다.

# 5부. 거부와 재시도의 실제 동작

사용자의 질문: 리포트가 써지지 않는 것은 거부 때문이라고 판단했는데 맞는지.

답: 맞다. 재시도는 일어나지만 지난 실패에서 아무것도 넘겨받지 않는다.

## 5.1 지금 일어나는 일 (읽음)

- 초안은 검사 넷을 거친다. 형식(`nodes.py:964-1000`), 숫자(`:1003-1033`), 정성 주장(`:1036-1065`)은 코드가 하고, 마지막은 LLM 편집장이다(`:1099-1138`).
- 하나라도 떨어지면 다시 쓴다. `REPORT_MAX_REVISIONS=7`에서 끝난다(`graph.py:23-60`). 다시 쓸 때 작성 노드는 직전 초안을 받지 않고 지적과 지난 저장본만 받는다(`nodes.py:945-958`).
- 통과하지 못하면 저장하지 않는다. 되돌리고 로그만 남긴다(`ai_service.py:978-1006`).
- 숫자 검사에서만 떨어졌으면 근거 없는 숫자를 `(수치 미확인)`으로 바꿔 저장한다(`ai_service.py:725-767`). 편집장을 다시 거치지 않고 `quality_status="pass"`로 저장한다. 화면의 배지도 같다(`ReportCard.jsx:33,78`). 편집장이나 형식에서 떨어진 초안에는 이 길이 없다(실행).
- 대기 검사는 저장된 리포트만 센다. 거부된 자산은 다음 6시간 실행에서 처음부터 다시 쓴다. 같은 실행 안의 재시도는 없다.

## 5.2 측정된 결과 (2026-09-19의 기록, `gpt-4o-mini`, 자산당 4회)

| 자산 | 첫 측정 | 둘째 측정(지금 코드) |
|---|---|---|
| XAU | 거부 4 | 통과 4 |
| BTC-USD | 대체 저장 3, 거부 1 | 대체 저장 4 |
| DGS10 | 대체 저장 1, 거부 3 | 통과 1, 거부 3 |
| NVDA | 대체 저장 1, 거부 3 | 대체 저장 1, 거부 3 |
| 005930.KS | 거부 4 | 거부 4 |
| 합 | 통과 0, 대체 5, 거부 15 | 통과 5, 대체 5, 거부 10 |

원문: `docs/harness/records/ai-report/report-generation-measurement-2026-09-19.md`, `report-evaluator-date-context-2026-09-19.md`. 시도당 약 $0.012, LLM 호출 14~15회다. 두 측정 모두 준비 검사에서 막힌 것과 예외는 0건이었다. 거부는 모두 품질 거부다.

둘째 측정의 마지막 거부 사유는 편집장 6, 숫자 3, 형식 1이다. 편집장 6건 중 5건이 "'6시간 전' 표현이 모호하다"였다. 작성 프롬프트가 그 표현을 예시로 준다(`nodes.py:909`).

## 5.3 원인의 종류 (추정)

| 원인 | 종류 | 날짜가 있는 관측 표로 없어지나 |
|---|---|---|
| 재시작 뒤 가격 0 | 자료 | 예 |
| 기준 시각이 캐시 시각 | 자료 | 예 |
| 작성 프롬프트와 편집장의 모순("6시간 전") | 프롬프트 | 아니오 |
| 편집장은 `structured_facts`만 보고 숫자 검사는 묶음 다섯을 인정 | 코드 | 아니오 |
| 필수 주제를 채울 자료가 없음(삼성전자의 다섯 주제, 계절성) | 자료와 양식 | 아니오. 3부의 자료와 4부의 양식이 필요 |
| 뉴스가 비었음, 밸류에이션 없음 | 자료 | 아니오. 6부의 출처가 필요 |

## 5.4 하루 한 편이 지켜질 가능성 (거친 산수)

둘째 측정의 비율로 1−(1−p)^k를 계산한다. 시도가 서로 독립이라고 가정한다. 표본이 자산당 4개이고 원인이 구조적이라 실제는 이보다 나쁠 것이다.

| p | 하루 1번 | 하루 3번 |
|---|---|---|
| 전체 0.50 | 50% | 88% |
| DGS10, NVDA 0.25 | 25% | 58% |
| 005930 0 | 거의 0 | 거의 0 |

시도 횟수를 늘리는 것으로는 풀리지 않는다.

## 5.5 확인하지 못한 것

편집장의 거부가 옳았는지(사람이 판정한 표본이 없다), 배포 환경의 비율, 다른 모델에서의 비율, 같은 날 시도들의 상관.

# 6부. 그날의 소식을 받을 출처

## 6.1 지금 코드가 뉴스를 쓰는 방식 (읽음, 실행)

- 자산별 경로(`price_providers.py:1255-1276`): 미국 주식은 Finnhub 회사 뉴스, 한국 주식은 네이버 검색 화면을 긁고 발행 시각을 비운다(`:1220-1252`), DGS10·XAU·지수는 Finnhub "general"이다.
- 합칠 때 날짜로 거르지 않는다(`ai_service.py:312-322`).
- 뉴스나 일정이 하나라도 있으면 가격이 아닌 필수 항목이 모두 채워진 것으로 센다(`:370-382`). 2019년의 무관한 제목 하나로 DGS10, XAU, 005930의 빠진 항목이 0이 됐다(실행).
- 뉴스를 담는 표가 없다. 리포트의 `metadata_json.source_table`에만 남고, API는 메타데이터를 비워서 보낸다(`main.py:475-480`). 독자는 리포트가 쓴 소식의 출처와 시각을 볼 수 없다.
- "지난 리포트 뒤에 새 소식이 없음"을 알아채는 장치가 없다. 알림에는 뉴스 지문으로 중복을 거르는 틀이 있다(`notification_service.py:860-878`).

## 6.2 공식 출처 (2026-12-22에 가져옴, 12-15~22의 건수)

| 출처 | 주는 것 | 조건(인용) | 7일 / 주말 |
|---|---|---|---|
| 연준 `feeds/press_all.xml`, `speeches.xml` | 제목, 요약, 시각, 링크 | "is in the public domain and may be copied and distributed without permission", "Please cite to the Board" | 4 / 0, 3 / 0 |
| BEA `apps.bea.gov/rss/rss.xml`, `release_dates.json` | 제목, 설명, 다음 발표일 | "Citations are appreciated" | 1 / 0 |
| ECB 보도 RSS | 제목, 링크, 날짜 | "the ECB must be cited as the source" | 7 / 0 |
| 한국은행 보도 RSS | 제목, 링크, 시각 | "출처가 한국은행임을 반드시 밝혀야", "수정, 변경, 가공할 경우에도 이를 분명히 밝혀야" | 9 / 0 |
| DART `list.json` (키) | 공시 제목, 접수일, 제출인 | 하루 20,000건. 재사용 조항 없음 | 부르지 않음 |
| 삼성 뉴스룸 `/kr/feed` | 제목, 본문, 시각 | "누구나 자유롭게 사용", "변형, 임의 가공 후 배포는 허용되지 않습니다" | 12 / 1 |
| NVIDIA 보도자료·공시 RSS | 제목, 본문, 날짜 | "for your personal, non-commercial internal use only", "robot, spider, scraper" 금지 | 0, 1 / 0 |
| SEC EDGAR | 공시 | 연락처가 든 User-Agent를 요구한다. 부르지 않았다 | — |
| 재무부 보도 | HTML만 | 재사용 문구를 찾지 못함 | 약 10 / 0 |
| BLS, CFTC, 정책브리핑, 금융위 | — | BLS 403, CFTC RSS 중단, 정책브리핑 RSS 2026-07-01 중단, 금융위 점검 중 | — |

## 6.3 일반 뉴스

| 출처 | 상태 |
|---|---|
| 네이버 검색 API | 신규 가입 중단(2026-07-30). 특약에 데이터의 AI 입력을 금지하는 문장이 있다고 한다(조사자가 원문을 직접 다시 확인하지 못했다). 지금 코드는 검색 화면을 긁는다 |
| NewsAPI, GNews, Marketaux, MediaStack, Alpha Vantage | 무료는 개발용이거나 비상업용이다. 12~24시간 늦는 것이 있다 |
| GDELT | 이틀 동안 11번 중 10번이 429였다. 한국어 범위는 확인하지 못했다 |
| CoinDesk, Cointelegraph | 개인·비상업용. Cointelegraph는 "operation of… large language models… is strictly prohibited" |
| WGC | 상업적 이용 금지 |

## 6.4 자산별로 매일 쓸 거리

| 자산 | 공식 소식(7일) | 없는 것 |
|---|---|---|
| 005930 | 공시 1, 뉴스룸 12, 한국은행 9 | 일반 한국어 뉴스 |
| DGS10 | 연준 4+3, BEA 1, ECB 7 | 시장 해설 |
| NVDA | 공시 1(Form 4), 보도자료 0 | 주가가 움직인 이유에 대한 뉴스 |
| XAU | 금 전용 0. 연준과 중앙은행으로 간접 | 금 뉴스 전부 |
| BTC-USD | 0 | 가격 외 전부 |

## 6.5 언제 쓸지의 후보

| 규칙 | 평일 | 문제 |
|---|---|---|
| 가. 새 관측이 있으면 쓴다 | 늘 쓴다 | 소식이 없는 날은 반복이다 |
| 나. 새 관측이 있으면 쓰고, 지난 리포트 뒤의 공식 소식을 모두 붙인다. 없으면 없다고 적는다 | 늘 쓴다 | NVDA, XAU, BTC는 "새 발표 없음"인 날이 많다 |
| 다. 새 관측과 새 소식이 둘 다 있을 때만 쓴다 | 005930과 DGS10은 거의 매일. NVDA는 주 1회쯤 | BTC는 거의 쓰지 못한다 |

# 7부. 정할 것

1. 양식: 4부의 후보 셋 중 어느 것으로 갈지.
2. 언제 쓸지: 6.5의 가, 나, 다.
3. 공개 범위: 사용자는 배포를 "실제 환경에서 시험해 보는 수준"으로 볼 수 있다고 했다(2026-12-22). 남에게 보여 주는 것을 막는 조항은 본인만 보는 화면이면 해당하지 않는 쪽으로 읽히고, 자동 수집이나 AI 입력을 막는 조항은 그대로 남는다. 선택지: 공식 출처의 자료만 공개하고 나머지는 본인에게만 보이기, 사이트 전체를 잠그기, 전부 공개하고 공식 출처만 쓰기.
4. 리포트를 어디서 만들지: "배포 서버는 리포트를 만들지 않는다"는 API 호출 한도 때문에 둔 것이다(사용자 설명). 3부에서 서버가 부를 경로가 정해진 뒤에 정한다.
5. 대체 저장을 통과와 같은 표시로 둘지.
6. SEC에 연락처가 든 User-Agent를 쓸지.
7. 비트코인의 주말.

# 8부. 실제로 배포할 때 쓸 경로와, API가 없을 때의 방법

사용자의 질문(2026-12-22): 배포해서 쓴다면 어떤 API를 써야 하는지, API가 없으면 자료를 어떻게 가져오는지.

## 8.1 공개 화면에 보여도 되는 조건이 확인된 경로

| 무엇을 | 어디서 | 키 | 표기 |
|---|---|---|---|
| 한국 주식의 종가·등락률·거래량·시가총액 | 공공데이터포털 `getStockPriceInfo_V3` | 있음 | 출처 표시(공공누리 1유형) |
| 코스피·코스닥 | 공공데이터포털 `getStockMarketIndex_V3` | 같은 키 | 같음 |
| 금(원화, KRX 금시장) | 공공데이터포털 `getGoldPriceInfo_V3` | 같은 키 | 같음 |
| 미국 금리와 실질금리 | 재무부 XML | 없음 | 재사용 문구를 찾지 못함 |
| 미국 정책금리와 목표 범위 | 뉴욕 연준 API | 없음 | 출처 고지 |
| 한국 국채 금리, 원/달러 | 한국은행 ECOS | 있음 | 이용 조건 미확인 |
| 삼성전자의 재무·공시·배당·지분 | DART | 있음 | 재사용 조항 없음 |
| 엔비디아의 재무·공시 | SEC | 없음. 연락처가 든 User-Agent | "may be copied or further distributed" |
| 연준·한국은행·ECB의 발표 | RSS | 없음 | 출처, 가공했으면 그 사실 |
| 미국 지표 발표 일정 | BEA | 없음 | 인용 권장 |
| 금의 투기 포지션(주간) | CFTC | 없음 | 미확인 |
| 비트코인의 가격·공급량·점유율 | CoinGecko | 무료 키 | "Powered by CoinGecko". 상업 라이선스를 분명히 하려면 Basic 월 $35 |

돈을 내야 하는 것: 미국 주식의 가격과 거래량(Twelve Data Venture 월 $149, 연 결제 $124).

방법을 찾지 못한 것: S&P 500과 나스닥의 값, 달러 금과 은, 일반 뉴스, 코인과 금의 전문 뉴스, 전망치와 목표주가, 투자자별 순매수와 공매도, ETF 보유량.

지금 코드에서 빼야 하는 것: FMP와 Finnhub의 무료 요금제, 네이버 검색 화면 긁기, FRED의 NASDAQCOM, 출처와 시각이 남지 않는 DuckDuckGo 검색 결과.

## 8.2 API가 없을 때

위에서부터 먼저 쓴다.

| 번호 | 방법 | 쓰는 곳 | 대가 |
|---|---|---|---|
| 1 | 가진 자료로 계산 | 2s10s, 기대 인플레이션, PER, 기간 수익률, 52주 범위, 변동성, 반감기까지 남은 블록 | 계산식이 기관의 방식과 같은지 확인이 필요하다 |
| 2 | 기관이 올리는 파일(CSV, XML) | 재무부 금리, 연준 H.15 | 없음. API와 같게 다룬다 |
| 3 | RSS | 보도자료, 공시 | 본문이 없는 것이 많다 |
| 4 | 사람이 적는 고정 표 | FOMC와 금통위 일정, 물가·고용 발표 일정, 자산 설명, 용어 풀이 | 잊으면 낡는다. 출처와 확인한 날짜를 함께 적고, 오래되면 실패하는 테스트를 둔다 |
| 5 | 웹 페이지 읽기 | 재무부 보도자료 목록, 연준 일정 | 약관이 자동 수집을 막지 않고, `robots.txt`가 그 경로를 막지 않고, 재사용이 허용될 때만. 페이지가 바뀌면 깨진다. 깨지면 "자료 없음"으로 간다 |
| 6 | 비슷한 자료로 바꾸고 밝힘 | 달러 금 → 원화 금 | 독자가 기대한 값과 다르다 |
| 7 | 가져오지 않고 넘김 | 제목과 링크만 보여 주기, 위젯, "이 리포트가 모르는 것"에 적기 | 리포트가 그 숫자를 쓰지 못한다 |

방법이 달라도 표에 들어가는 줄의 모양은 같게 한다(값, 관측일, 출처, 받은 방법). 방법을 바꿔도 화면과 리포트가 그대로다.
