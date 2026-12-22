# Evidence: quotes and requests (fetched 2026-12-22 KST)

Labels: PDF = read locally from the downloaded PDF (byte-exact text in `pdf-text/`); PAGE = web-fetch tool output
(the tool may condense long pages); SEARCH = search summary only, unverified; RUN = keyless request, file in `raw/`.

## US stock prices

- PDF UTP Data Policies ("Published October 2026"), https://utpplan.com/DOC/Datapolicies.pdf
  - "External End-of-Day Redistributor ... Not Fee Liable ... End-of-Day Usage is not currently fee liable."
  - "Information from the current day that is disseminated both after that market session has closed for the current day and after the Delay Interval." (definition of End-of-Day Information)
  - "Vendors that provide End-of-Day Information on Uncontrolled Products are not fee liable and are not required to obtain a Vendor Agreement from such Recipients."
  - "External Delayed Redistributor $250/month per firm"
  - Delay messages: "Data Delayed 15 minutes", "Data Delayed End-of-Day", "Delayed Data", "Del-15"
  - "Display of information in the public internet, online news, television broadcast and/or any other mode of transmission and information services does not qualify as a bona fide news story, unless specifically approved."
- PDF CTA "Delayed Market Data (Network A and Network B) Policy", February 2016, https://www.nyse.com/publicdocs/ctaplan/Policy_Delayed_Market_Data.pdf
  - "Persons who receive access to market data, whether real-time or delayed, for the purpose of redistributing it to others, whether in the form of indirect access, interrogation or ticker display services or otherwise, are required to enter into the Agreement with NYSE."
  - "At present, display unit fees do not apply in respect of a Delayed Information interrogation or ticker display service"
  - "Vendors may provide Delayed Information interrogation, ticker display and limited access services to subscribers without requiring the subscriber to execute a subscriber agreement"
  - "The Participants do not afford special treatment to index information."
  - "Nasdaq policies and practices regarding delayed data related to securities listed on Nasdaq data are separate"
- PAGE Cboe DataShop https://datashop.cboe.com/sip-fees: "If your subscription includes Nasdaq-listed securities, it is subject to approval and fees by UTP."; external delayed UTP: "$250 Annual Admin Fee plus $250 per month for the Delayed Redistributor Fee"; "Index External Distribution: Real-Time & Delayed $1,500".
- PAGE IEX https://iextrading.com/trading/market-data/: "Historical PCAP data is not currently available for direct download."
- RUN `raw/05_iex_hist.*`: `https://iextrading.com/api/1.0/hist?date=20261218` → HTTP 403.
- RUN `raw/01_stooq*`: `https://stooq.com/q/d/l/?s=nvda.us&i=d` → HTML "This site requires JavaScript to verify your browser." (proof-of-work). Stopped.
- PAGE Twelve Data business https://twelvedata.com/pricing-business: Venture $149/mo ($124 annual); "including showing the data to customers, clients, users of your app or website or the public" "subject to exchange licensing"; "Redistribution needs a separate agreement with Twelve Data."; "Price data for regions outside the United States needs additional approval for commercial use."
- PAGE Twelve Data terms (last updated November 28, 2026) https://twelvedata.com/terms: §2.2(e) "Redistribute or provide external display of Data only if and as expressly authorized by a Redistribution Rights Add-On"; §2.3(l) "Use Free Tier data for commercial purposes" (prohibited); §2.2(c) "Create Derived Data that cannot be reverse-engineered to recreate the original Data"; no AI/LLM text; "Data provided by Twelve Data" not present.
- PAGE Twelve Data individual https://twelvedata.com/pricing: Basic 8/min, 800/day, "not licensed for commercial use"; individual plans: "the data stays with you or your own company or institution".
- SEARCH Twelve Data indices page title "Coming soon" (https://twelvedata.com/indices).
- RUN `raw/06_twelvedata_quote_demo.json` (`apikey=demo`, AAPL): `datetime` "2026-12-21", `close` "342.010010", `volume` "35373260", `previous_close` "337.76001", `percent_change` "1.25829", `fifty_two_week` range; `last_quote_at` 1797886740 (= 2026-12-21 20:59 UTC).
- PAGE Intrinio https://intrinio.com/pricing: Individual $150/mo "Personal use only"; Startup $333/mo (quarterly) → $666 → $999, "Commercial use & display rights", exchange fees "None"; Business $1,099/mo.
- PAGE Intrinio help: Individual "No redistribution or external display"; Startup "Commercial display rights", "No resale or redistribution of raw Intrinio data".
- PAGE marketdata.app commercial https://www.marketdata.app/docs/account/plans/commercial/: "Use the data across your business and display it to the users of your app, dashboard, or product."; "There are no exchange fees and no per-user fees"; "$333/month to start, billed quarterly"; self-service: "Public Display to Your Users" ❌.
- RUN `raw/07_marketdata_candles.json` (keyless AAPL daily): last `t` 1797570000 (2026-12-18), so free data lags about one business day.
- PAGE Marketstack https://marketstack.com/pricing: Free "Non-Commercial Use", 100 req/mo; Basic "$9.99 per month or $8.99 if billed yearly", "Commercial Use"; "Stock market data from United States exchanges is licensed and sourced from Tiingo, Inc."
- PAGE APILayer marketplace terms (effective May 31, 2022): "usage of APIs is subject to the license or subscription terms"; "Vendor Terms are typically included on the API's listing page or presented through the Order process."
- PAGE Tiingo pricing: "Internal use means you may only use the data for your own personal use"; "you may not display or share the data with another person or organization". Docs: "For Basic and Power accounts, data is for internal and personal use only. You may not redistribute the data in any form."; "For Commercial accounts, data is licensed for internal commercial usage."
- PAGE Massive https://massive.com/pricing: "Individual use only". https://massive.com/business: Stocks Business $2,499/mo, "No Exchange Fees or Approvals"; Full Market Delayed expansion $499/mo.
- PAGE Finage: "Redistribution of the information displayed on or provided by Finage is strictly prohibited."
- PAGE EODHD terms: Non-Professional users may not engage in "Selling, reselling, retransmitting, redistributing, displaying, or granting access to the Information or Services"; free "20 free API calls per day".
- PAGE Finnhub terms: "All plan listed on Finnhub website is strictly for personal use unless explicitly stated otherwise."; "You hereby agree to not redistribute or share access to data or derived results from the data".
- PDF Alpha Vantage terms (`pdf-text/alphavantage-terms.txt`): "for personal, non-commercial use"; commercial use includes "You plan to use or provide information accessed through the Alpha Vantage Platform as part of any type of commercial activity that allows individuals or entities other than User to access information directly or indirectly even if the scope of such activity falls outside of the securities industry."
- PAGE Alpaca market data docs: Basic "only includes limited real-time data", "200 historical API calls per minute", historical "latest 15 minutes" restricted; "all market data endpoints require authentication". PAGE Alpaca support (Nov 2022): "Unfortunately, you cannot redistribute Alpaca API data."
- SEARCH FMP: ToS 2.2.2 "Without a specific agreement with FMP, customers are prohibited from showcasing FMP Services or Data on platforms including but not limited to websites, blogs, software products, or applications"; help: "A free stock chart, public company profile, or open website can therefore require a display agreement even when the developer earns no revenue from the page." (pricing page returned 403)
- SEARCH Nasdaq Data Link: free WIKI prices stopped updating in 2018 (vendor sources); EOD US prices listed as Premium in Nasdaq docs.
- PAGE KIS https://apiportal.koreainvestment.com/provider-doc1: "계좌의 Appkey, App secret으로 토큰을 발급받고, 이것을 이용하여 REST API를 호출합니다."; notice title "API 호출 유량 안내 (REST, 웹소켓) (2026.04.20 기준)". gh: `koreainvestment/open-trading-api` README "한국투자증권 **계좌 개설 및 ID 연결**" (no licence on repo).
- SEARCH KIS partner page (not read): a 제휴사 was told that without a prior 코스콤 정보이용계약 it cannot show quotes in its own branded app.
- RUN ECOS (sample key) `raw/02_*`, `03_*`, `04_*`: 902Y002 "9.1.6.2. 국제 주요국 주가지수", CYCLE M, ORG OECD, items KOR/USA/CHN/JPN..., unit "2015=100", USA monthly to 202611; 902Y003 "9.1.6.3. 국제상품가격", CYCLE M, ORG IMF; 802Y001 "1.5.1.1. 주식시장(일)", CYCLE D, ORG 한국거래소.

## SEC EDGAR

- PAGE https://www.sec.gov/search-filings/edgar-application-programming-interfaces: "These APIs do not require any authentication or API keys to access."; "updated throughout the day, in real time"; submissions "less than a second", XBRL "under a minute"; bulk ZIPs "updated and republished nightly at approximately 3:00 a.m. ET".
- PAGE https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data: "Anyone can access and download this information for free."; "Please declare your user agent in request headers"; "Sample Company Name AdminContact@<sample company domain>.com"; "Current max request rate: 10 requests/second."
- PAGE https://www.sec.gov/about/developer-resources: "limit each user to a total of no more than 10 requests per second" "regardless of the number of machines used"; "we reserve the right to block IP addresses that submit excessive requests".
- gh 2026-12-22: dgunning/edgartools MIT 2,989★ ("EDGAR requires a contact email on every request. There is no key, signup or rate-limit tier."); jadchaar/sec-edgar-downloader MIT 732★; sec-edgar/sec-edgar Apache-2.0 1,430★.
- RUN `raw/08_sec_press.*`: pressreleases.rss HTTP/2 200 to generic UA, 25 items 2026-11-10..12-21, 3 crypto-related titles.

## News

- PAGE BLS https://www.bls.gov/opub/copyright-information.htm: "everything that we publish, both in hard copy and electronically, is in the public domain"; "You are free to use our public domain material without specific permission."; "cite the Bureau of Labor Statistics as the source".
- PAGE Treasury site policies: no copyright/reuse text; press via GovDelivery.
- PAGE CFTC RSS: "the CFTC has temporarily disabled all RSS feeds for the below topics"; "will be re-enabled at a later date".
- PAGE NY Fed RSS: "The page you are looking for is temporarily unavailable".
- PAGE SEC RSS list: press, speeches-statements, testimony, statements, litigation, administrative proceedings, trading suspensions, getcurrent Atom.
- RUN `raw/12_dart_today.rss`: https://dart.fss.or.kr/api/todayRSS.xml HTTP 200, 14 items 07:30-08:50 KST 12-22, links `https://dart.fss.or.kr/api/link.jsp?rcpNo=...`. `raw/13_robots_dart.txt`: "Disallow: /report/viewer.do", "/report/download.do", "/pdf/download/".
- PAGE OpenDART terms (시행 2020-01-21): "금융감독원이 제공하는 서비스는 원칙적으로 무료입니다."; "오픈API 서비스는 이용횟수에 허용량 제한이 있으며, 이를 홈페이지에 게시합니다."; "약관에 명시되지 않은 저작권과 관련된 사항은 저작권법 및 공공데이터법에 따릅니다."; "신청구분(개인용/기업용)"; "회원은 ID 및 인증키를 2개 이상 발급 받을 수 없습니다."
- RUN `raw/14_robots_kind.txt`: KIND robots.txt → "The request / response that are contrary to the Web firewall security policies have been blocked." Stopped.
- PAGE FSS list: newest 2026-12-22; footer "© Copyright financial supervisory service. All rights reserved."; no RSS; no KOGL mark. RUN robots: korea.kr "User-Agent: * Allow: /" (except two /fcatalog paths); fsc.go.kr "User-agent: * Allow: /"; fss.or.kr only Yeti rules shown.
- PAGE korea.kr copyright: "'공공저작물 자유이용허락 표시 기준(공공누리, KOGL) 제1유형'을 부착하여 개방"; "저작물의 출처를 구체적으로 표시하여야 합니다"; photos "정부기관 및 연합뉴스 등에 저작권이 있으며"; "브리핑룸 보도자료는 각 부·처·기관으로부터 연계로 자동유입되는 자료".
- PAGE SK hynix https://news.skhynix.co.kr/guideline/: "뉴스룸이 직접 제작한 콘텐츠와 이미지는 출처(SK하이닉스 뉴스룸)만 표기하면 누구나 자유롭게 배포하고 인용 및 공유할 수 있습니다."; "변형이나 임의 가공을 금지합니다."; "상업적인 목적으로 사용이 불가합니다."
- PAGE Apple site terms: "use such information only for your personal, non-commercial informational purpose"; "no part of the Site and no Content may be copied, reproduced, republished, uploaded, posted, publicly displayed"; "You may not use any "deep-link", "page-scrape", "robot", "spider" or other automatic device".
- PAGE Microsoft terms (updated Feb 7, 2022): "Unless otherwise specified, the Services are for your personal and non-commercial use."
- gh: bitcoin/bitcoin MIT, releases v31.3 and v30.5 (2026-11-20), v32.1 (2026-10-28); bitcoinops/bitcoinops.github.io MIT. PAGE Optech: weekly, #435 on 2026-12-11.
- RUN `raw/11_gdelt_kor.json`: HTTP 429 "Please limit requests to one every 5 seconds or contact ... All high-traffic users should switch to our ngrams dataset".
- PAGE VOA https://www.voanews.com/p/5338.html: "All text, audio and video material produced exclusively by the Voice of America is in the public domain."; AP/Reuters/AFP material excluded; "Credit for any use of VOA material should be given to voanews.com, Voice of America, or VOA." RUN `raw/09_voa_economy.rss`: 20 items, newest "Fri, 14 Mar 2025".
- SEARCH Wikinews closed 2026-05-04, read-only.
- PAGE The Conversation: CC BY-ND 4.0; "You can't edit our material, except to reflect relative changes in time, location and editorial style."; "You can't systematically republish all of our articles".
- PAGE Kakao DevTalk https://devtalk.kakao.com/t/api-llm/151458: 2026-09-07 "현재는 내부 보안 및 데이터 이용 정책 기준상 검색 데이터를 외부 LLM API 로 전송하여 활용하는 것은 제한되어 있습니다."; 2026-09-03 "카카오디벨로퍼스에서는 응답 결과에 출처 표기를 제한하고 있지는 않습니다."
- PAGE thecheck.co.kr (third party, cites DevTalk 152877): six Daum search APIs (웹문서·동영상·이미지·블로그·책·카페) new use stops 2027-01-02 00:00 KST, service ends 2027-04-02.
- SEARCH Naver: 검색 API 특약 개정 from 2026-09-07 (AI 학습·답변 생성·재판매 restricted; source + original link required; 서버 보관 최대 21일); developer-center new applications stopped 2026-07-31, moved to NAVER API HUB. Original not fetched.
- PAGE NewsAPI pricing: "development and testing in a development environment only"; "cannot be used in a staging or production environment (including internally)"; "Articles have a 24 hour delay"; Business $449/mo; "we cannot provide the full content".
- PAGE GNews pricing/terms: free "For trying the API and for non-commercial projects", "12-hour delay", "Content cut to 250 characters"; terms: news content "are the property of their respective copyright holders"; "Attribution to GNews API is appreciated but not required".
- PAGE Mediastack: free "100 Calls / mo", "Delayed News Data", "Non-Commercial Use". PAGE NewsData.io: free "200 API credits per day", "Data delayed by 12 hours". Marketaux and TheNewsAPI terms URLs: 404.
- SEARCH Brave Search API: free tier replaced by metered $5/1,000 with $5 monthly credit, card required (third-party sources).

## Gold

- PAGE data.go.kr 15094805: "데이터 갱신주기는 일 1회입니다."; "출처표시 (제 1유형)"; unit not stated.
- SEARCH LBMA: "a licence from IBA is required in order to obtain, use or redistribute real-time or historical benchmark data"; history moved to Members' Portal for licensed or "non-commercial or educational" users.
- PAGE FRED API terms: "Data series available through the FRED® API, may be owned by third parties and subject to copyright restrictions."; notice "This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis."

## Request log (17 keyless)

1 Stooq CSV (refused) · 2-5 ECOS sample key (902Y002, 902Y003, items 902Y002, 802Y001) · 6 IEX hist (403) · 7 Twelve Data demo quote · 8 marketdata.app AAPL candles · 9 SEC press RSS · 10 VOA economy RSS · 11-13 robots korea.kr, fsc.go.kr, fss.or.kr · 14 GDELT (429) · 15 DART today RSS · 16 DART robots · 17 KIND robots (blocked).
Fetches that did not answer: FSC 보도자료 list (30 s timeout), Samsung newsroom terms (30 s timeout), Interactive Brokers FAQ (403), FMP pricing (403), GlobeNewswire RSS (403).
