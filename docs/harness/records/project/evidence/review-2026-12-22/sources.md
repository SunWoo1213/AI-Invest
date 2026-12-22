# Data sources for AI-Invest: third research pass (2026-12-22)

Scope: where each piece of data can come from before the owner gets any key. Builds on, does not repeat:
`docs/harness/records/project/data-sources-research-2026-12-21.md` (§7-9) and
`docs/harness/records/project/report-format-and-inputs-research-2026-12-22.md` (parts 3, 6, 8) with
`evidence/report-format-2026-12-22/c-data-sources.md`. Rows marked "prior" come from those files.

Method. Pages fetched 2026-12-22 (KST) with the web-fetch tool; quotes are the page's words as returned by
that tool (it summarises long pages, so a quote is "as returned", not a byte-exact copy). PDFs were
downloaded by the fetch tool and read locally with `pdftotext` (UTP data policies, CTA delayed-data policy,
Alpha Vantage terms): those quotes are byte-exact. "search" = web-search summary only, unverified.
Keyless requests: 17 (budget 45), User-Agent `research-client/1.0`, 30-40 s timeouts, no personal data.
Raw responses: `raw/` next to this file. Vendor-published demo access was used twice (Twelve Data
`apikey=demo`, marketdata.app keyless AAPL) and ECOS's published sample key `sample` four times; none is the
owner's key. No SEC data.sec.gov or /Archives request. No legal reading: the owner decides.

Evidence quotes: `EVIDENCE-quotes.md` (same folder).

Owner priorities (coordinator, 2026-12-22): 1) US stock prices, 2) free and clean news, then the rest.

---

## A. US stocks: daily close, change %, volume, market cap for 10 large caps (+ S&P 500 / Nasdaq levels)

Listing venue matters for exchange rules: AAPL MSFT NVDA GOOGL AMZN META AVGO TSLA are Nasdaq-listed (UTP
Plan); BRK-B and LLY are NYSE-listed (CTA Plan). SPY trades on NYSE Arca (CTA), QQQ on Nasdaq (UTP).

### A1. Exchange / plan rules (the layer above every vendor)

| source | official? | what it says about EOD or delayed display | verified how | URL |
|---|---|---|---|---|
| UTP Plan Data Policies (Nasdaq-listed stocks) | official (SIP plan) | Fee table: "End-of-Day Usage is not currently fee liable." "Vendors that provide End-of-Day Information on Uncontrolled Products are not fee liable and are not required to obtain a Vendor Agreement from such Recipients." EOD defined as "Information from the current day that is disseminated both after that market session has closed for the current day and after the Delay Interval." Delay message required, e.g. "Data Delayed End-of-Day". External delayed (15-min) redistributor: "$250/month per firm". Footer "UTP Data Policies Published October 2026" | PDF read locally | https://utpplan.com/DOC/Datapolicies.pdf |
| CTA Delayed Market Data Policy (NYSE-listed) | official (SIP plan) | "Persons who receive access to market data, whether real-time or delayed, for the purpose of redistributing it to others ... are required to enter into the Agreement with NYSE." "display unit fees do not apply in respect of a Delayed Information interrogation or ticker display service". Subscribers of delayed data need no subscriber agreement. End-of-day is not mentioned. Dated February 2016 | PDF read locally | https://www.nyse.com/publicdocs/ctaplan/Policy_Delayed_Market_Data.pdf |
| CTA pricing page | official | no EOD text; points to a 2015 Schedule of Market Data Charges (not read) | page | https://www.ctaplan.com/pricing |
| Cboe DataShop SIP fees | exchange | UTP: "$250 Annual Admin Fee plus $250 per month for the Delayed Redistributor Fee" for external delayed use; no EOD text | page | https://datashop.cboe.com/sip-fees |
| Nasdaq Global Data policy | official | prior: "Distributors that provide End-of-Day Information... are not currently required to obtain a Nasdaq Global Data Agreement from such Data feed Recipients" | prior | (prior file §7.3) |
| IEX HIST (free IEX-only historical files) | exchange | "Historical PCAP data is not currently available for direct download." The old `iextrading.com/api/1.0/hist` index returned HTTP 403 | page + run (`raw/05_*`) | https://iextrading.com/trading/market-data/ |
| SEC / FINRA | official | no stock price series. SEC gives shares outstanding (see A4) | prior + docs | — |

### A2. Vendors whose own pages grant public display (cheapest first)

| source | official? | cost (vendor's page) | key/sign-up | limits | freshness | display terms quoted | LLM-input terms | attribution | verified how | URL |
|---|---|---|---|---|---|---|---|---|---|---|
| Twelve Data Venture | no (vendor) | $149/mo, $124/mo annual (610 credits/min) | account + key | no daily cap on paid plans | demo run 2026-12-22 KST: AAPL `datetime` 2026-12-21, `close` 342.01, `volume`, `previous_close`, `percent_change`, `fifty_two_week` present | Business page: licensed for "showing the data to customers, clients, users of your app or website or the public", "subject to exchange licensing"; "Redistribution needs a separate agreement". Terms (updated 2026-11-28) §2.2(e): "Redistribute or provide external display of Data only if and as expressly authorized by a Redistribution Rights Add-On" (tension with the pricing page: get it in writing) | terms have no AI clause; §2.2(c) allows "Derived Data that cannot be reverse-engineered"; §17.1(g) bars "derivative works for redistribution" | terms mention "attribution requirements" without wording. The phrase "Data provided by Twelve Data" was **not found today** | page + demo run (`raw/06_*`) | https://twelvedata.com/pricing-business , https://twelvedata.com/terms |
| Intrinio Startup | no | $333/mo (quarterly) for months 1-6, then $666, then $999 | account | not read | EOD "5 years of history" | "Commercial use & display rights"; exchange fees "None"; help page: "No resale or redistribution of raw Intrinio data" | not addressed | not stated | page | https://intrinio.com/pricing , https://help.intrinio.com/what-products-are-included-in-my-intrinio-plan |
| marketdata.app Commercial | no | $333/mo months 1-6, $666 months 7-12, $999 after | account | — | free keyless AAPL run: last daily candle 2026-12-18 on 12-22 KST (free tier is 24h delayed) | "Use the data across your business and display it to the users of your app, dashboard, or product"; "There are no exchange fees and no per-user fees"; self-service plans: "Public Display to Your Users" not included | not addressed | not stated | page + run (`raw/07_*`) | https://www.marketdata.app/docs/account/plans/commercial/ |
| Massive (ex-Polygon) Stocks Business | no | $2,499/mo; "Full Market Delayed expansion" $499/mo | account | — | — | display not addressed on page; "No Exchange Fees or Approvals". Individual plans: "Individual use only" | — | — | page | https://massive.com/business |
| Finage US stocks | no | $999/mo | account | — | — | "Redistribution of the information displayed on or provided by Finage is strictly prohibited." | — | — | page | https://finage.co.uk/pricing |
| Tiingo redistribution | no | "flat rate", price not on the readable page (prior: from $250/mo) | email | "substantially higher usage limits" | EOD time not stated | docs: Basic/Power "data is for internal and personal use only. You may not redistribute the data in any form." | — | — | page (pricing-redistribution page rendered empty) | https://www.tiingo.com/documentation/general/overview |
| FMP display agreement | no | price not found | — | — | — | ToS 2.2.2 (search): "Without a specific agreement with FMP, customers are prohibited from showcasing FMP Services or Data on platforms including ... websites"; FMP help: a free public page "can therefore require a display agreement even when the developer earns no revenue" | — | "A citation is not a substitute for permission" | search (pricing page 403) | https://site.financialmodelingprep.com/insights/platform/can-you-use-fmp-data-in-a-public-app-website-or-client-dashboard |
| Marketstack Basic | no | $9.99/mo ($8.99 annual), 10,000 req/mo | account | — | EOD | plan text only "Commercial Use"; display/redistribution **not stated**; FAQ: "Stock market data from United States exchanges is licensed and sourced from Tiingo". APILayer marketplace terms defer to "Vendor Terms for each API" | none | none | page | https://marketstack.com/pricing , https://www.ideracorp.com/Legal/APILayer/Marketplace-Terms-of-Use |
| EODHD commercial | no | commercial plan price not read | — | — | — | Non-Professional users may not engage in "Selling, reselling, retransmitting, redistributing, displaying, or granting access to the Information" | not mentioned | none | page | https://eodhd.com/financial-apis/terms-conditions |

### A3. Free tiers and what they say about public display

| source | free limits | display / public use text | verified |
|---|---|---|---|
| Twelve Data Basic | 8/min, 800/day | Basic "not licensed for commercial use"; showing to "the public" needs a business plan; terms §2.3(l) "Use Free Tier data for commercial purposes" (prohibited) | page |
| Alpha Vantage free | — | licence "for personal, non-commercial use"; "commercial use" includes "You plan to use or provide information accessed through the Alpha Vantage Platform as part of any type of commercial activity that allows individuals or entities other than User to access information directly or indirectly" | terms PDF read locally |
| Finnhub free | prior: 60/min | "All plan listed on Finnhub website is strictly for personal use unless explicitly stated otherwise"; "You hereby agree to not redistribute or share access to data or derived results from the data" | page |
| Tiingo Starter | 50/h, 1,000/day, 500 symbols/mo | "you may not display or share the data with another person or organization" | page |
| EODHD free | 20 calls/day | Non-Professional: no "displaying" | page |
| Marketstack Free | 100 req/mo | "Non-Commercial Use"; display not stated | page |
| Massive Basic | — | "Individual use only" on listed plans | page |
| marketdata.app Free | 100 credits/day, 24h delay | display column not shown for Free; paid self-service plans have no public display | page + run |
| Alpaca Basic (IEX) | 200 calls/min, historical "latest 15 minutes" restricted; needs account keys | support: "Unfortunately, you cannot redistribute Alpaca API data." | page |
| Stooq | — | automated request answered with a JavaScript proof-of-work page ("This site requires JavaScript to verify your browser"); not worked around | run (`raw/01_*`) |
| Nasdaq Data Link | — | free WIKI US prices stopped updating in 2018 (search, vendor sources); current US EOD is premium (QuoteMedia) | search only |
| FMP free | — | see A2: display needs an agreement | search |

### A4. Korean brokerage open APIs, widgets, derived routes

| route | facts | verified |
|---|---|---|
| 한국투자증권 KIS Developers | overseas daily bars exist (`/uapi/overseas-price/v1/quotations/dailyprice`, tr_id `HHDFS76240000`, search). Account required: official repo README step 1 "한국투자증권 **계좌 개설 및 ID 연결**"; portal: "계좌의 Appkey, App secret으로 토큰을 발급받고". Rate-limit notice exists ("API 호출 유량 안내 (REST, 웹소켓) (2026.04.20 기준)") but its body was not readable. Display to third parties: a search result cites a KIS partner page saying a 제휴사 needs a prior 코스콤 정보이용계약 to show quotes in its own app; **not read on the page** | page + gh + search |
| 키움 REST API | US-stock category reported by a third-party blog only; terms body not found | search only |
| TradingView widget | prior: embeddable with attribution kept; site cannot read the numbers; LLM cannot use them | prior |
| Market cap = close × shares | SEC companyfacts `dei:EntityCommonStockSharesOutstanding` (prior) gives shares as of the cover date; multi-class issuers (GOOGL A/B/C, BRK A/B) need each class and each class's price | docs + inference |
| Index proxy via ETF | SPY (NYSE Arca, CTA rules) and QQQ (Nasdaq, UTP rules) are equities; Twelve Data Venture lists "EOD global equities and ETFs". Index levels themselves: Twelve Data indices page says "Coming soon" (search); FRED SP500/NASDAQCOM copyrighted (prior); Cboe "Index External Distribution ... $1,500" | page + search |
| ECOS 902Y002 "국제 주요국 주가지수" | monthly, source OECD, unit "2015=100" per country (USA monthly through 202611). Not S&P 500 or Nasdaq levels and not daily | run (`raw/02_*`, `03_*`) |

Ranking for US stocks
1. Best paid: Twelve Data Venture ($124-149/mo). Explicit "website or the public" wording; demo response has every field the screen needs. Open: the terms' "Redistribution Rights Add-On" clause, "subject to exchange licensing" (CTA side for BRK-B, LLY, SPY), no index levels, no AI clause.
2. Paid alternatives with "no exchange fees" stated: Intrinio Startup or marketdata.app Commercial ($333 rising to $999/mo).
3. Cheapest unresolved: Marketstack Basic $9.99 if Marketstack confirms display in writing (upstream is Tiingo, whose own terms forbid redistribution without a licence).
4. Best free: none clean. Every free tier read today forbids or does not grant public display. Least-bad free arrangement: free tier (Twelve Data Basic or marketdata.app free) on an owner-only page, TradingView widget on the public page, and the LLM report fed only from official data.

---

## B. SEC EDGAR for an individual

| item | quote / fact | URL |
|---|---|---|
| who | "Anyone can access and download this information for free." | https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data |
| keys | "These APIs do not require any authentication or API keys to access." | https://www.sec.gov/search-filings/edgar-application-programming-interfaces |
| User-Agent | "Please declare your user agent in request headers", sample "Sample Company Name AdminContact@<sample company domain>.com" | accessing-edgar-data |
| rate | "Current max request rate: 10 requests/second"; developer page: "limit each user to a total of no more than 10 requests per second" "regardless of the number of machines"; "we reserve the right to block IP addresses that submit excessive requests" | https://www.sec.gov/about/developer-resources |
| endpoints | `data.sec.gov/submissions/CIK##########.json`, `/api/xbrl/companyconcept/CIK##########/us-gaap/<tag>.json`, `/api/xbrl/companyfacts/CIK##########.json`, `/api/xbrl/frames/us-gaap/<tag>/USD/CY2019Q1I.json`; bulk `companyfacts.zip`, `submission.zip` "updated and republished nightly at approximately 3:00 a.m. ET"; submissions delay "less than a second", XBRL "under a minute" | edgar-application-programming-interfaces |
| reuse | prior: "public information and may be copied or further distributed by users of the web site without the SEC's permission" | prior |
| RSS | press `https://www.sec.gov/news/pressreleases.rss`, statements, litigation, admin proceedings, trading suspensions, `browse-edgar?action=getcurrent...&output=atom` | https://www.sec.gov/about/rss-feeds |
| individuals do this | `dgunning/edgartools` MIT, 2,989 stars, README: "EDGAR requires a contact email on every request. There is no key, signup or rate-limit tier." example `set_identity("your.name@example.com")`; `jadchaar/sec-edgar-downloader` MIT, 732 stars, `Downloader("MyCompanyName", "my.email@domain.com")`; `sec-edgar/sec-edgar` Apache-2.0, 1,430 stars | gh api 2026-12-22 |
| observed | `www.sec.gov/news/pressreleases.rss` answered a generic UA with HTTP 200, 25 items (2026-11-10..12-21) | run (`raw/08_*`) |

---

## C. News and announcements: clean = (a) automated retrieval allowed or not forbidden, (b) LLM input not forbidden, (c) public AI summary + title + link not forbidden

| source | covers | class | cost/key | items | text | lang | quoted terms | attribution | verified | URL |
|---|---|---|---|---|---|---|---|---|---|---|
| Federal Reserve RSS (press_all, monetary, speeches, h15) | DGS10, gold, BTC (macro) | clean with conditions | free, none | prior: 4+3 in 7 days | title+summary | en | "is in the public domain and may be copied and distributed without permission" (prior) | "Please cite to the Board" | prior run | federalreserve.gov/feeds |
| SEC press RSS | BTC (crypto actions), NVDA (market rules) | clean with conditions | free; SEC asks for a declared UA | 25 in 6 weeks (~4/week); 3 crypto items | title+description | en | "may be copied or further distributed ... without the SEC's permission" (prior) | "consider appropriate citation" (prior) | run | https://www.sec.gov/news/pressreleases.rss |
| SEC filings (8-K incl. Ex-99.1 earnings releases, Form 4) for NVDA, AAPL, MSFT... | NVDA and US stocks | clean with conditions | free; declared UA with contact | per filing | full text | en | as above | as above | docs | data.sec.gov submissions |
| BLS releases | DGS10 | clean with conditions; access blocked to generic UA (403, prior) | free | monthly schedule | full | en | "everything that we publish ... is in the public domain"; "You are free to use our public domain material without specific permission" | "cite the Bureau of Labor Statistics as the source" | page | https://www.bls.gov/opub/copyright-information.htm |
| BEA RSS + release_dates.json | DGS10 | clean with conditions | free | prior: 1/week | title+desc | en | "Citations are appreciated" (prior) | cite | prior run | apps.bea.gov |
| NY Fed | DGS10 | clean with conditions (terms) but RSS page "temporarily unavailable" today | free | — | — | en | prior: "use, copy, and distribute Content for your personal or business purposes" | keep notices | page | https://www.newyorkfed.org/rss |
| US Treasury press | DGS10 | not established | free, HTML + GovDelivery email | ~10/week (prior) | full | en | site-policies page has no copyright/reuse text | — | page | home.treasury.gov |
| CFTC press RSS | gold, BTC | not available | — | — | — | en | "the CFTC has temporarily disabled all RSS feeds" | — | page | https://www.cftc.gov/RSS/index.htm |
| CFTC COT (weekly data) | gold | clean data, weekly (prior) | free | 1/week | data | — | no licence text (prior) | — | prior | publicreporting.cftc.gov |
| Bank of Korea RSS | Samsung (macro), DGS10 | clean with conditions | free | prior: 9/week | title+link | ko | "출처가 한국은행임을 반드시 밝혀야", "수정, 변경, 가공할 경우에도 이를 분명히 밝혀야" (prior) | 출처 + 가공 사실 | prior run | bok.or.kr |
| DART today RSS (keyless) | Samsung and all KR stocks | clean with conditions? terms silent on reuse | free, no key | 14 items by 08:50 KST on 12-22; only today's filings | title+link | ko | OpenDART terms: "서비스는 원칙적으로 무료"; "약관에 명시되지 않은 저작권과 관련된 사항은 저작권법 및 공공데이터법에 따릅니다." robots.txt disallows `/report/viewer.do` (the document viewer) | none stated | run (`raw/12_*`, `13_*`) | https://dart.fss.or.kr/api/todayRSS.xml |
| OpenDART list.json / document APIs | Samsung | same; key | free key | per filing | full | ko | as above; Art. 10(4) limits posted on homepage | — | page | https://opendart.fss.or.kr/intro/terms.do |
| KRX KIND | KR stocks | not usable automatically | — | — | — | ko | robots.txt request answered "The request / response that are contrary to the Web firewall security policies have been blocked." | — | run (`raw/14_*`) | kind.krx.co.kr |
| 금융감독원 보도자료 | KR market (indirect) | not established | free, no RSS | ~2-3/day | full (HTML/HWP) | ko | footer "© Copyright financial supervisory service. All rights reserved."; no KOGL mark on list; robots.txt blocks only Yeti on some paths | — | page + robots | fss.or.kr |
| 금융위원회 보도자료 | KR market | not established | free | — | — | ko | robots.txt "Allow: /"; list page did not load in 30 s | — | robots only | fsc.go.kr |
| 정책브리핑 korea.kr | KR macro | clean with conditions only for items carrying KOGL type 1; press releases' status unclear | free, RSS ended 2026-07-01 (prior), page reading | — | full | ko | "공공누리 ... 제1유형"을 부착하여 개방; "저작물의 출처를 구체적으로 표시하여야"; photos belong to "정부기관 및 연합뉴스 등"; 보도자료 are "각 부·처·기관으로부터 연계로 자동유입되는 자료"; robots.txt `User-Agent: * Allow: /` | 출처 | page + robots | https://www.korea.kr/guide/copyRight.do |
| Samsung newsroom | Samsung | clean with conditions (no modification) | free RSS | prior: 12/week | full | ko | "누구나 자유롭게 사용", "변형, 임의 가공 후 배포는 허용되지 않습니다" (prior) | source | prior | news.samsung.com/kr/feed |
| SK hynix newsroom | SK hynix | not clean | — | — | — | ko | "변형이나 임의 가공을 금지합니다"; "상업적인 목적으로 사용이 불가합니다"; own content "출처(SK하이닉스 뉴스룸)만 표기하면 누구나 자유롭게 배포하고 인용 및 공유" | source | page | https://news.skhynix.co.kr/guideline/ |
| NVIDIA newsroom/IR RSS | NVDA | not clean | — | prior | — | en | "for your personal, non-commercial internal use only", scraper ban (prior) | — | prior | — |
| Apple newsroom | AAPL | not clean | — | — | — | en | "use such information only for your personal, non-commercial informational purpose"; no "page-scrape", "robot", "spider" | — | page | https://www.apple.com/legal/internet-services/terms/site.html |
| Microsoft news | MSFT | not clean | — | — | — | en | "Unless otherwise specified, the Services are for your personal and non-commercial use." | — | page | https://www.microsoft.com/en-us/legal/terms-of-use |
| Bitcoin Core releases (GitHub) | BTC | clean (MIT) | free | v31.3, v30.5 on 2026-11-20; v32.1 on 10-28 | full notes | en | repo licence MIT | keep notice | gh api | github.com/bitcoin/bitcoin |
| Bitcoin Optech newsletter | BTC | clean with conditions (repo MIT; site licence footer not read) | free | weekly (#435 on 12-11) | full | en | repo `bitcoinops/bitcoinops.github.io` licence MIT | keep notice | gh api + page | bitcoinops.org |
| GDELT DOC API | all (headlines) | clean with conditions but unreliable | free | — | title/url only | multi | prior: "unlimited and unrestricted use"; today first request HTTP 429: "Please limit requests to one every 5 seconds" | citation + link | run (`raw/11_*`) | api.gdeltproject.org |
| VOA | general/economy | licence clean, feed dead | free | economy feed newest item 2025-03-14 | full | en | "All text, audio and video material produced exclusively by the Voice of America is in the public domain"; AP/Reuters/AFP excluded | "Credit ... voanews.com, Voice of America, or VOA" | page + run (`raw/09_*`) | https://www.voanews.com/p/5338.html |
| Wikinews | — | gone | — | — | — | — | closed 2026-05-04, read-only (search: heise, alternativeto, Meta) | — | search | meta.wikimedia.org |
| The Conversation | macro commentary | clean with conditions (CC BY-ND 4.0) | free | — | full | en | "You can't edit our material"; extracts allowed with "Read the full article on The Conversation" link; summarising not addressed; AI policy page not read | authors, institution, link, page counter | page | https://theconversation.com/us/republishing-guidelines |
| Kakao/Daum search API | KR news | not clean for LLM | free key | — | snippet | ko | DevTalk answer 2026-09-07 (tim.l, relaying 다음 검색 API 담당자): "검색 데이터를 외부 LLM API 로 전송하여 활용하는 것은 제한되어 있습니다." Web/video/image/blog/book/cafe search: new use stops 2027-01-02, service ends 2027-04-02 (third-party article citing DevTalk notice 152877); news search not mentioned | — | page + search | https://devtalk.kakao.com/t/api-llm/151458 |
| Naver search API | KR news | not clean for LLM | key (API HUB) | — | snippet | ko | press reports: 특약 from 2026-09-07 bars use for "AI 학습·답변 생성·재판매", requires source + original link, no mixing; developer-center new applications stopped 2026-07-31 (moved to NAVER API HUB). Original 특약 text **not fetched** | source + link | search only | — |
| 빅카인즈 API / 언론재단 licensing | KR news | not established | unknown | — | — | ko | API page 404; search: API used by "공공기관과 연구단체 마흔여덟 곳"; AI-training news product launched, price schedule postponed | — | search | bigkinds.or.kr |
| NewsAPI | all | not clean free | Business $449/mo | 100/day | no full text | multi | Developer: "development and testing in a development environment only", "cannot be used in a staging or production environment"; "Articles have a 24 hour delay" | — | page | https://newsapi.org/pricing |
| GNews | all | not clean free; paid not established for display | Essential $49/mo | free 100/day, 12-h delay | free cut to 250 chars; paid full | multi | free "For trying the API and for non-commercial projects"; terms: news content "are the property of their respective copyright holders"; no AI clause | "appreciated but not required" | page | https://gnews.io/pricing , https://gnews.io/terms |
| Marketaux / TheNewsAPI | all | not established | free 25/day, 3 articles | — | — | — | pricing pages silent; terms URLs 404 | — | page | — |
| Mediastack | all | not clean free | free 100/mo | delayed | — | 13 langs | "Non-Commercial Use" | — | page | https://mediastack.com/pricing |
| NewsData.io | all | not established | free 200 credits/day | "Data delayed by 12 hours" | — | — | page silent on commercial/display | — | page | https://newsdata.io/pricing |
| Finnhub / Alpha Vantage / FMP / Massive / Tiingo news | US | not clean free | — | — | — | en | same licences as section A3 (personal / non-commercial / no derived results / internal) | — | page | — |
| Brave Search API | all | not established | card required; $5 per 1,000 with $5 monthly credit (search) | — | snippets | multi | AI-use rights not confirmed | — | search | — |
| PR Newswire / GlobeNewswire | US companies | not established | free RSS | — | full | en | PRN RSS page links terms not read; GlobeNewswire RSS page 403 | — | page | — |

Cleanest free set per report target (same-day material on a business day)
- US 10-year yield: Fed RSS + BEA + SEC press + Treasury XML data (prior). Has material most days.
- Gold: no gold-specific clean news. Fed/BEA/BOK macro items, weekly CFTC COT (Friday). Most days: indirect only.
- Bitcoin: SEC press (crypto items ~1 every two weeks), Bitcoin Core releases (rare), Optech (weekly). Most days: nothing.
- NVIDIA: SEC filings for NVIDIA (8-K, Form 4; earnings release as 8-K exhibit). Most days: nothing new.
- Samsung Electronics: DART today RSS / OpenDART (filings), Samsung newsroom (no modification clause), BOK RSS. Most days: something, but often newsroom only.

---

## D. Gold and silver

| source | official? | cost/key | freshness | unit/currency | terms | verified |
|---|---|---|---|---|---|---|
| data.go.kr 금융위원회_일반상품시세정보 (KRX 금시장) | official | key | "데이터 갱신주기는 일 1회", after 13:00 next business day | KRW; per-gram unit **not stated on page** | page today: "출처표시 (제 1유형)". A search summary still says "공공누리 Type 4": stale | page https://www.data.go.kr/data/15094805/openapi.do |
| ECOS 902Y003 "국제상품가격" | official (source IMF) | sample/own key | monthly ("CYCLE":"M") | not read | ECOS terms unverified | run (`raw/02_*`) |
| LBMA Gold/Silver Price (IBA) | benchmark admin | licence | daily auctions | USD/oz | "a licence from IBA is required in order to obtain, use or redistribute real-time or historical benchmark data" (search); history moved to Members' Portal (non-commercial/educational declared) | search |
| FRED gold | — | — | LBMA series removed 2022-01-31 (prior) | — | — | prior |
| World Bank / IMF | official | free | monthly (prior) | USD | — | prior |
| Silver daily (any official) | — | — | none found | — | — | — |

## E. Fundamentals and calendars (additions only)

| item | route | note |
|---|---|---|
| KR index levels, daily | ECOS 802Y001 "1.5.1.1. 주식시장(일)", CYCLE D, source 한국거래소 | new official alternative to data.go.kr for KOSPI/KOSDAQ; items not listed (run) |
| OpenDART limits | terms Art. 10(4): "이용횟수에 허용량 제한이 있으며, 이를 홈페이지에 게시" (prior: ~20,000/day) | page |
| OpenDART eligibility | "신청구분(개인용/기업용)"; "회원은 ID 및 인증키를 2개 이상 발급 받을 수 없습니다." | page |
| FRED API terms | "Before using third-party data for anything other than your own personal use, you must contact the data owner"; required notice "This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis."; no AI clause | page https://fred.stlouisfed.org/docs/api/terms_of_use.html |
| FOMC, BEA, BLS, BOK calendars | prior (FOMC HTML only; BEA JSON works; BLS 403; BOK dynamic page) | prior |

## Not verified today

ECOS terms of use; KRX gold per-gram unit; KIS/키움 terms on third-party display; CTA rule for end-of-day (2016 policy is silent); Nasdaq Data Link catalogue (page rendered empty); Tiingo redistribution price; FMP display price; Marketstack display rights; Twelve Data index coverage beyond "Coming soon" (search); Naver 특약 original text; 빅카인즈 API page; PR wire RSS terms; Marketaux/TheNewsAPI terms; NY Fed RSS (down); FSC list page (timeout); Bitcoin Optech site licence footer; The Conversation AI policy.
