# 자산 자료의 출처 조사 (2026-12-21)

- 상태: 조사 기록이다. 설계서가 아니다. 사용자 결정(4절)까지 적었고, 남은 결정(5절)은 열려 있다.
- 조사 방법: 조사 에이전트 넷이 각 제공자의 페이지를 2026-12-21에 가져와 읽었다. 키가 필요 없는 곳은 실제로 요청해 보았다. 키를 쓰거나 가입하지 않았다. 저장소는 바꾸지 않았다.
- 한계: 약관의 법적 해석은 하지 않았다. 아래는 페이지에 적힌 문장이다. "확인 못 함"은 페이지를 못 가져왔거나 페이지에 없다는 뜻이다.

## 1. 문제

모델 측정 도구의 입력 저장을 설계하다가 "yfinance로 받으면 공급자 키가 줄어든다"는 사용자의 지적이 나왔다. 확인해 보니 키 개수의 문제가 아니라 출처의 이용 조건 문제였다. 계획했던 yfinance도, 지금 쓰는 출처도 조건에 맞지 않는 곳이 있었다.

## 2. 지금 쓰는 출처

리포트 대상 다섯 자산(DGS10, XAU, BTC-USD, NVDA, 005930.KS)이 쓰는 키는 다섯 개다: FRED, FMP, Finnhub, CoinGecko, 공공데이터포털. 한국은행(ECOS)은 이 다섯 자산의 경로에 없다.

| 출처 | 쓰는 곳 | 무료 한도 | 페이지의 문장 | 지금 코드 |
|---|---|---|---|---|
| FRED | DGS10 | "Up to 120 requests per minute" | 고지문 필요: "This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis." | 고지문 없음. 캐시 없이 5분마다 호출(하루 약 288회, 추정) |
| FMP | XAU, NVDA | "250 Calls / Day" | "solely for your own personal, non-business and non-commercial purposes", "Displaying or redistributing data sourced from FMP requires a specific Data Display and Licensing Agreement" | 조건에 맞지 않음. `/api/v3/profile`은 2025-08-27부터 제한된 옛 경로이고 호출 예산 계산을 건너뛴다(`external_api_service.py:53`) |
| Finnhub | NVDA, 뉴스 | 분당 60회(검색 결과로만 확인) | "Personal plan can't be used by any business even internally without a written approval", "agree to not redistribute or share access to data or derived results" | 조건에 맞지 않음 |
| CoinGecko Demo | BTC | 월 1만 회, 분당 100회 | "Attribution required", 표기는 "Powered by Coingecko" | 표기 없음. 한 달 약 8,640회로 한도에 가깝다(추정) |
| 공공데이터포털(금융위) | 005930.KS | 개발계정 하루 10,000 | "공공저작물 : 출처표시 (제 1유형)". 공공누리 1유형: "이 저작물은 영리 목적으로 이용할 수 있습니다" | 표기 없음. **코드의 주소가 폐기됐다**(아래) |
| 네이버 뉴스 검색 | 005930.KS 뉴스 | 해당 없음 | robots.txt `User-agent: * Disallow: /` | 브라우저 User-Agent로 긁는다 |
| open.er-api | KRW=X | 429로 제한 | 출처 링크 필요, 재배포 금지 | 링크 없음 |
| DuckDuckGo(ddgs) | 조사 에이전트의 검색 도구 | 확인 못 함 | 여러 검색 엔진의 HTML을 긁는다 | — |

**폐기된 주소 (실행으로 확인).** `price_providers.py:23`의 경로로 요청하면 `NO_OPENAPI_SERVICE_ERROR`("해당 오픈API 서비스가 없거나 폐기됨")가 온다. 포털이 안내하는 `GetStockSecuritiesInfoService_V3/getStockPriceInfo_V3`는 `SERVICE_KEY_IS_NULL`을 돌려준다(경로는 살아 있다). 키 없이 보낸 요청이므로, 키가 있을 때 옛 경로가 어떻게 답하는지는 확인하지 못했다.

**코드에서 함께 드러난 빈 곳 (`ai_service.py:350-486`).**
- `valuation_or_beta`와 선택 항목 전부에 채우는 분기가 없다. 늘 "없음"이다. NVDA는 "ready"가 될 수 없다.
- 거래량을 모으지 않는다. BTC의 `volume_or_liquidity`는 늘 "없음"이다.
- 맥락 항목들은 뉴스나 일정이 하나라도 있으면 모두 "있음"이 된다(`:372-382`).
- 리포트를 막는 것은 가격이 없을 때, 그리고 CRYPTO·COMMODITY에서 필수 항목 셋 이상이 없을 때다(`:454-471`).

## 3. 대신 쓸 수 있는 출처

### 3.1 yfinance (계획했던 대체)

- 다섯 자산 모두 실제로 받아졌다(두 번, 약 55건, 막힘 없음). 응답을 저장했다가 네트워크 없이 재생하는 것도 됐다(내부 값 `_cookie`, `_crumb`을 미리 넣어야 한다).
- yfinance 안내문: "the Yahoo! finance API is intended for personal use only."
- 야후 약관: "access or collect data … using any automated means" 에 "express, prior permission"이 필요하다. "you may not access or reuse the Services … for any commercial purpose".
- `^TNX`와 FRED DGS10은 다른 지표다(2026-12-17에 4.971과 4.99).

### 3.2 공식·1차 출처

| 자료 | 출처 | 키 | 확인한 것 |
|---|---|---|---|
| 미 10년물 금리 | 재무부 XML `home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value_month=YYYYMM`, 필드 `d:BC_10YEAR` | 없음 | 실행: 2026-12-18 = 4.98. 재사용 문구와 공개 시각은 확인 못 함 |
| 미 10년물 금리 | 연준 H.15 내려받기, 열 `RIFLGFCY10_N.B` | 없음 | 실행: 2026-12-17 = 4.99(재무부보다 하루 늦다). "information on Board's website is in the public domain… Please cite to the Board as the source" |
| NVDA 재무 | SEC `data.sec.gov` companyfacts. `us-gaap:Revenues`, `NetIncomeLoss`, `EarningsPerShareDiluted`, `dei:EntityCommonStockSharesOutstanding` | 없음 | 실행. "public information and may be copied or further distributed". "Please declare your user agent in request headers", 초당 10회 |
| 005930 주가 | 공공데이터포털 `GetStockSecuritiesInfoService_V3/getStockPriceInfo_V3` (`clpr`, `fltRt`, `mrktTotAmt`, `trqu`) | 있음(지금 쓰는 키) | 영업일 하루 뒤 13시 이후 갱신. 공공누리 1유형 |
| 005930 재무·공시 | DART `opendart.fss.or.kr/api/fnlttSinglAcntAll.json` | 무료 키 | "서비스는 원칙적으로 무료". 하루 약 2만 건. 공시 목록 경로는 확인 못 함 |
| 금(원화) | 공공데이터포털 `GetGeneralProductInfoService_V3/getGoldPriceInfo_V3` (KRX 금시장) | 있음 | 매일, 영업일 하루 뒤. 공공누리 1유형. 단위는 확인 못 함 |
| 뉴스 | GDELT DOC API | 없음 | "unlimited and unrestricted use for any academic, commercial, or governmental use", 출처 표기와 링크 필요. 본문은 없고 제목·주소·도메인·언어·시각만 준다. **한국어 기사는 확인하지 못했다**(7번 중 6번이 429) |
| 뉴스 | 연준 보도자료 RSS | 없음 | 실행: 20건 |

### 3.3 공식 출처가 없는 것

- **NVDA 주가.** 무료 공식 일별 주가를 찾지 못했다. 확인한 업체는 모두 무료 요금제의 공개 표시를 막는다: Alpha Vantage("for personal, non-commercial use"), Twelve Data(외부 표시는 별도 권리 필요, 사업자 요금제 월 $149부터), FMP, Finnhub.
- **금(달러).** 공식 일별 달러 금 가격은 없다. LBMA는 "A licence from IBA is required". FRED는 2022-01-31에 LBMA 계열을 내렸다. gold-api.com은 상업 이용을 허용하지만 운영자와 원출처가 불분명하다.
- **비트코인.** 공식 기관이 없다. CoinMarketCap 무료 요금제는 "Data provided by CoinMarketCap.com" 표기와 링크를 요구하고, 최종 이용자가 "personal, non-commercial purposes"여야 한다. CoinGecko는 표기 필수. Coinbase는 제3자 표시를 금지한다.
- **한국어 뉴스.** 네이버 공식 검색 API는 이용자에게 대가를 받는 서비스와 검색 결과에 다른 내용을 섞는 것을 막는다(API HUB 약관 7.1③, 특약 2.1).

### 3.4 자산별 요약

| 자산 | 주가·수준 | 재무 | 뉴스 |
|---|---|---|---|
| DGS10 | 있음 | 해당 없음 | 일부(연준 RSS) |
| XAU | 일부(원화, 하루 늦음) | 해당 없음 | 없음 |
| BTC-USD | 없음 | 해당 없음 | 없음 |
| NVDA | 없음 | 있음(SEC) | 일부(공시) |
| 005930.KS | 있음(하루 늦음) | 있음(DART) | 일부(공시) |

## 4. 사용자의 결정 (2026-12-21)

- 이 앱은 포트폴리오용이다.
- 자료 출처는 공식 출처 우선으로 간다.

이 결정으로 `ARCHITECTURE_PLAN_2026-12-20.md` 1.5절과 `ARCHITECTURE_DECISION_2026-12-19.md`의 "리포트는 yfinance로"는 다시 써야 한다.

## 5. 남은 결정

공식 출처가 없는 넷(NVDA 주가, 달러 금, 비트코인, 한국어 뉴스)을 어떻게 할지. 선택지는 수집기 설계서에서 올린다.

## 6. 확인하지 못한 것

재무부의 재사용 문구와 공개 시각, KRX 금의 단위, 분데스방크·IMF·세계은행·WGC의 금, CoinGecko Demo의 허용 범위, 업비트·빗썸·코빗·Bitstamp·Gemini의 약관, Tiingo·Marketstack의 약관, GDELT의 한국어 결과, DART 공시 목록 경로, SEC·재무부·정책브리핑 RSS, AWS IP에서의 차단 여부.

법적 해석이 필요한 것: 공개 페이지가 각 약관의 "상업적 이용"이나 "제3자 제공"에 드는지, AI가 쓴 요약이 "표시"나 "2차 저작물"에 드는지, 공공누리 표기를 AI 리포트에 어떻게 적용하는지.

## 7. 두 번째 조사: 화면의 시세 전체와 하루 한 번 리포트 (2026-12-21)

4절의 결정 뒤에 사용자가 조건을 더했다. 화면의 주가는 서비스의 핵심이라 빼지 않는다. 실시간은 포기한다. 대신 자산마다 하루에 한 번은 리포트를 쓸 수 있어야 한다. 그래서 조사 범위를 리포트 대상 다섯에서 화면에 나오는 자산 전체로 넓혔다. 조사는 두 에이전트가 따로 했다. 하나는 코드를 읽고 돌렸고(공급자 호출 없음), 하나는 제공자의 페이지를 그날 가져와 인용했다.

### 7.1 지금 코드의 상태 (코드를 읽고 돌려 확인)

- 자산 목록은 DB가 아니라 `backend/app/services/market_service.py:32-94`에 적혀 있다. 34개다. 진짜 자료를 받는 것은 `MARKET_LIVE_TICKERS`(`config.py:108`, 기본값 `demo_market_data.py:8`)의 9개이고 나머지 25개는 만들어 낸 값이다. 배포 환경의 값은 확인하지 못했다.

| 분류 | 자산 | 진짜 자료(기본값) |
|---|---|---|
| 지수·환율 5 | ^GSPC, ^IXIC, ^KS11, ^KQ11, KRW=X | 4 (^KQ11 제외) |
| 미국 주식 10 | AAPL MSFT NVDA GOOGL AMZN META BRK-B LLY AVGO TSLA | 1 (NVDA) |
| 한국 주식 10 | 005930 000660 373220 207940 005380 000270 068270 005490 035420 105560 | 1 (005930) |
| 채권 5 | DGS3MO, DGS10, KTB_1Y/10Y/30Y | 1 (DGS10) |
| 원자재 2 | XAU, XAG | 1 (XAU) |
| 코인 2 | BTC-USD, ETH-USD | 1 (BTC-USD) |

- 가짜 자료를 둔 이유(사용자 설명, 2026-12-21): 예전 출처의 무료 한도가 리포트가 실패해 다시 쓰는 횟수까지 감당하지 못했다.
- 화면에는 차트가 없다. 커밋 6ad7a75(2026-06-08)에서 지웠다. `/api/market/history`(`main.py:389`)와 `SparklineChart.jsx`, `PriceCard.jsx`, `TickerChips.jsx`는 부르는 곳이 없다. 화면이 보여 주는 것은 가격, 등락률, 시가총액이고 접속할 때 한 번 받는다. 거래량은 가격 경로 어디에도 없다.
- `provider_meta`(출처, 기준 시각, `freshness`, mock 여부)는 `_coerce_normalized_payload`(`market_service.py:96`)에서 버려진다. 그래서 `/api/market/prices`와 화면에는 출처도, 기준일도, 가짜 표시도 없다. `frontend/src`에 출처 표기 문구는 하나도 없다.
- 진짜 자산의 출처가 실패하면 처음 켠 상태에서는 0.00과 0.00%가 오류 표시 없이 나온다(네트워크를 끊고 실행: 9개 모두 0). 마지막 정상 값은 메모리에만 있다(`price_providers.py:1099`, `market_service.py:278`).
- 가짜 한국 주식 9개 중 8개가 47,500~48,500원 사이였고 207940과 068270은 값이 같았다(실행). 챗봇과 가격 알림은 이 값을 진짜로 쓴다.
- 이력 조회가 한 번 실패하면 빈 결과가 12시간 캐시된다(`price_providers.py:1157`, `:950`, `:1057`). DGS10 이력은 캐시 없이 FRED를 부르고 실패하면 500이다(`main.py:429`, 실행).
- `getStockMarketIndex`(`price_providers.py:24`)는 3.2절에서 폐기를 확인한 주가 경로와 같은 꼴(`_V3` 없음)이다. 확인하지 못했다.

### 7.2 리포트 생성 구조 (하루 한 번 요건에 비추어)

- 생성은 `REPORT_SCHEDULER_INTERVAL_HOURS=6`의 간격 작업이다(`main.py:212-221`, `config.py:130`). 시각이 정해져 있지 않고 재시작하면 주기가 다시 시작된다. `ai_reports`에는 날짜나 슬롯 키가 없다(`models.py:103-127`). 빈도를 막는 것은 6시간 대기 검사뿐이다(`ai_service.py:943-966`).
- 대기 검사의 버그(실행): `datetime.now()`(서버 현지 시각, `:943`)와 `created_at = utcnow()`(UTC, `models.py:127`)를 비교한다. `TZ=UTC`에서는 1시간 전 리포트가 걸리고 `TZ=Asia/Seoul`에서는 걸리지 않는다. 배포 서버의 시간대는 확인하지 못했다.
- 자료의 나이를 기준과 비교하는 검사는 없다. `stale_after_hours`(`ai_service.py:415`)는 기록만 되고 읽는 곳이 없다.
- 리포트를 막는 조건(`ai_service.py:440-478`): 가격이 0이거나 없음, CRYPTO·COMMODITY에서 필수 항목 3개 이상 없음. 가격이 아닌 항목은 뉴스나 일정이 하나라도 있으면 채워진 것으로 센다(`:370-382`). 그래서 뉴스가 없으면 XAU와 BTC가 막힌다.
- 탈락하거나 막힌 리포트는 저장하지 않고 로그만 남긴다(`:804-833`, `:887-892`). 하루 동안 리포트가 없는 자산을 알리는 것이 없다.
- 새 자료인지 비교하지 않는다. 주말에도 같은 자료로 다시 쓴다(읽어서 추정).
- `AIReport.data_as_of`는 모델이 쓴 문자열이거나 캐시를 채운 시각이다(`ai_service.py:681-699`, `:496`). 출처의 관측일(FRED `as_of`, data.go.kr `basDt` 등)은 리포트까지 오지 않는다. 편집장의 최신성 판단은 이 값을 쓴다(`nodes.py:1085-1110`).
- 가격 알림의 중복 방지 키는 오늘 날짜를 쓴다(`notification_service.py:841`). 하루 한 번 바뀌는 값이면 같은 변동을 날마다 다시 알릴 수 있다(읽어서 추정).

### 7.3 하루 늦은 시세를 화면에 보여 줄 수 있는 출처 (그날 가져온 페이지)

한국과 공식 출처:

| 출처 | 주는 것 | 조건 | 새 자료가 나오는 때 |
|---|---|---|---|
| 공공데이터포털 `GetStockSecuritiesInfoService_V3`, `GetMarketIndexInfoService_V3`, `GetSecuritiesProductInfoService_V3`, `GetGeneralProductInfoService_V3` | 주식, 코스피·코스닥 지수, ETF·ETN, KRX 금 | "공공저작물 : 출처표시 (제 1유형)", "제3자 권리 포함 : 저작권 표시, 동일조건 변경허락" | "영업일 하루 뒤 오후 1시 이후", "금요일 데이터는 차주 월요일에 제공됩니다" |
| 한국은행 ECOS 817Y002, 731Y001 | 국고채 금리, 원/달러 매매기준율 (견본 키로 2026-12-16 값 3.573, 1335.7 확인) | 이용 조건을 가져오지 못함 | 매일. 시각은 적혀 있지 않음 |
| ECB 기준환율 | 원·달러 포함 | "the ECB must be cited as the source" | "around 16:00 CET every working day" |
| 미국 재무부, FRED DGS10 | 미국 금리 | DGS10은 "Public Domain: Citation Requested" | 영업일. DGS10은 12-17 값이 12-18 15:16 CST에 올라옴 |
| 연준 H.10 | 환율 | | 주간. 하루 한 번 요건에 맞지 않음 |

공공데이터포털에 국고채 금리 서비스는 찾지 못했다. 검색 결과에는 이 서비스들이 "공공누리 4유형"이라는 옛 문구가 보였는데 그날 페이지는 1유형이다.

미국 주식의 유료 출처(공개 화면 표시를 허용하는 가장 싼 요금제):

| 출처 | 요금제와 값 | 약관 문장 |
|---|---|---|
| Marketstack | Basic 월 $9.99 | "Commercial Use"만 있고 표시는 적혀 있지 않음 |
| Twelve Data | Venture 월 $149 (연 결제 $124) | "Prices or charts on a public website" → "You need Venture or Enterprise", 표기 "Data provided by Twelve Data". 지수 언급 없음, 종가 공개 시각 없음 |
| Tiingo | Redistribution 월 $250부터 | "Internal use means… you may not display or share the data" |
| Intrinio | Startup 월 $333부터 | "Commercial use & display rights" |
| EODHD, Finage, Massive | 월 $499 이상 | 내부용 요금제는 표시 금지 |

거래소와 지수: 나스닥 정책은 종가 자료에 대해 "Distributors that provide End-of-Day Information… are not currently required to obtain a Nasdaq Global Data Agreement from such Data feed Recipients"라고 적는다. NYSE(CTA)는 지연 자료에 표시 단위 요금이 없다고 하면서도 재배포하려면 계약을 요구한다. FRED의 SP500은 "Reproduction of S&P 500 in any form is prohibited except with the prior written permission", NASDAQCOM도 "Copyrighted: Pre-Approval Required"다. 지금 코드는 ^IXIC을 FRED NASDAQCOM에서 받아 화면에 보여 준다.

위젯: TradingView는 표기를 지우지 않는 조건으로 끼워 넣을 수 있고 미국 주식은 지연 시세다. KRX와 미국 지수는 목록에 없다. 페이지는 위젯의 숫자를 읽지 못한다. 약관 3조는 "we do not permit commercial usage of any of our services or APIs"라고 하고 4조는 위젯 표기를 정한다. 둘의 관계는 해석이 필요하다. Investing.com은 허가 없는 표시를 금지한다.

코인과 금: CoinGecko 약관은 "You are entitled to charge for your services and products that incorporate… our Coingecko API", 표기 "Powered by Coingecko". Demo 요금제의 상업적 범위는 적혀 있지 않고 Basic(월 $35)에는 상업 라이선스가 있다. CoinMarketCap 요금 페이지는 무료 요금제에도 상업적 이용권이 있다고 적는데 3.3절의 기록과 어긋나고 약관 페이지는 404였다. 업비트는 무단 사용을 금지한다. 세계은행과 IMF의 금 가격은 월간이라 요건에 맞지 않는다. WGC는 개인·비상업용이다. 달러 금의 일별 공식 출처는 찾지 못했다.

### 7.4 자산별 정리

| 묶음 | 자산 | 수 |
|---|---|---|
| 공식 출처로 진짜 자료가 되는 것 | 한국 주식 10, ^KS11, ^KQ11, DGS3MO, DGS10, KTB 3종(ECOS), KRW=X(ECB 또는 ECOS), XAU(원화, KRX 금시장) | 19 |
| 선택이 필요한 것 | 미국 주식 10, ^GSPC, ^IXIC, BTC-USD, ETH-USD | 14 |
| 일별 공식 출처를 찾지 못한 것 | XAG | 1 |

## 8. 사용자의 결정 (2026-12-21, 두 번째)

- 실시간은 포기한다. 하루 늦은 종가를 허용한다. 화면의 주가는 유지한다.
- 자산마다 하루에 한 번은 리포트를 쓸 수 있는 구조여야 한다.
- 리포트는 영업일마다 쓰고, 새 자료가 없으면 건너뛴다.
- 가짜 자료는 진짜로 바꿀 수 있는 것부터 바꾼다.

## 9. 남은 결정과 확인하지 못한 것 (두 번째 조사)

남은 결정: 미국 주식과 미국 지수(유료 출처, 위젯, 화면에서 빼기), 코인(CoinGecko 무료 유지 또는 유료), 달러 금과 은, 한국어 뉴스, 끝까지 진짜 자료가 없는 자산을 뺄지 표시하고 둘지.

확인하지 못한 것: 배포 환경의 `MARKET_LIVE_TICKERS`와 서버 시간대, 키를 넣었을 때의 data.go.kr 옛 경로, 공공데이터포털이 한 번의 요청으로 그날의 여러 종목을 주는지, KRX 금의 단위, ECOS와 수출입은행의 이용 조건, Marketstack의 표시 권리, Twelve Data와 Tiingo의 종가 공개 시각, CoinGecko Demo의 상업적 범위, CoinMarketCap 약관 본문, 분데스방크와 CME의 금, FMP·Stooq·Nasdaq Data Link·Databento, S&P DJI 라이선스 페이지.

법적 해석이 필요한 것: 결제 기능은 있고 실제 매출은 없는 공개 사이트가 각 약관의 "commercial"에 드는지, 출처의 라이선스로 지연 자료를 보여 주는 사이트가 NYSE와 따로 계약해야 하는지, 지수 대신 ETF 가격을 보여 주는 것이 지수 라이선스를 피하는지, 공공누리의 "동일조건 변경허락"이 KRX 숫자를 인용한 AI 글에 미치는지.
