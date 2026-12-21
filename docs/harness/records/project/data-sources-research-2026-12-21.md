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
