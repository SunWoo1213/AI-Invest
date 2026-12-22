# Can US large-cap daily closes be shown free on a public site within providers' terms?

Fetched 2026-12-22. Goal: try to disprove "US stocks were left out because of cost and public-display limits."

Evidence grades used below:
- **[V]** verbatim, extracted by me from the downloaded page/PDF text (files in `dl/` next to this file).
- **[F]** fragment returned by the fetch tool's summariser (it caps quotes at ~125 characters). Wording is very likely exact but I did not re-extract it. Re-check before quoting in public.
- **[L]** lead only (search snippet, memory, inference).

## 1. Verdict on the sentence

"US stocks cannot be shown for free on a public site within the providers' terms" is **true only in part**.

- **False as a blanket statement about display.** TradingView's embeddable widgets show US stock quotes on any website at no charge, in writing.
- **True for what this project needs** (numbers fetched by a program, stored, shown in its own UI and fed to an LLM report). I found no free source whose own terms permit public display of programmatically retrieved US closes. Every free API tier checked either prohibits it in writing or does not address it.
- **The limit is display rights first, cost second.** The data is free to receive in many places. The right to show it to the public is what the paid tiers sell. The cheapest tier found that grants that right in writing is USD 149/month (USD 124/month billed annually).
- **Not an exchange-fee problem for end-of-day data.** The UTP plan (Nasdaq-listed names such as NVDA, AAPL, MSFT) states end-of-day redistribution is "Not Fee Liable". The barrier sits in each vendor's contract, not in an exchange fee for EOD.

## 2. Exchange and tape-plan level

### UTP Plan (Nasdaq-listed securities) — UTP Data Policies, "Published October 2026"
URL: https://www.utpplan.com/DOC/Datapolicies.pdf  [V]

- "External End-of-Day Redistributor — Not Fee Liable — End-of-Day Usage is not currently fee liable."
- "End-of-Day Subscriber — Not Fee Liable — End-of-Day Usage is not currently fee liable."
- "End-of-Day Information: Information from the current day that is disseminated both after that market session has closed for the current day and after the Delay Interval."
- "Vendors that provide End-of-Day Information on Uncontrolled Products are not fee liable and are not required to obtain a Vendor Agreement from such Recipients. The waiver of the Vendor Agreement requirements does not limit the Vendor's indemnification obligations as per the Vendor Agreement."
- Delayed (15 min): "External Delayed Redistributor $250/month per firm"; "Annual Administrative Fee - Delayed $250/year per firm"; "Delayed Subscriber Usage is not currently fee liable."
- "Vendors are permitted to delay UTP Information and there is no charge for UTP Delayed Information distributed on Controlled Products, if delayed for the appropriate timeframe."

What it covers: the plan charges nothing for end-of-day use and does not require an agreement from a recipient of an end-of-day feed.
What it leaves unsaid: it does not hand anyone the data. A recipient still gets it from a Vendor, and that Vendor's own terms control what the recipient may do. It also covers only Nasdaq-listed securities.
Verdict: no fee at plan level for EOD; **not a route by itself**.

### CTA/CQ Plans (NYSE- and other-listed) — "Delayed Market Data (Network A and Network B) Policy", February 2016
URL: https://ctaplan.com/publicdocs/ctaplan/Policy_Delayed_Market_Data.pdf  [V]

- "Persons who receive access to market data, whether real-time or delayed, for the purpose of redistributing it to others, whether in the form of indirect access, interrogation or ticker display services or otherwise, are required to enter into the Agreement with NYSE."
- "Vendors and any other parties that receive indirect access to Delayed Information are not required to pay the indirect access fee."
- "At present, display unit fees do not apply in respect of a Delayed Information interrogation or ticker display service".
- "the passage of time does not alter the Participants' proprietary interest in last sale, quotation or index information that has been delayed."
- "The delay period ... is 15 minutes".
- Newspapers exception: "The Participants do not require newspapers or press associations that receive indirect access to Delayed Information solely to create stock tables for publication in newspapers ... to enter into the Agreement with NYSE."

What it covers: delayed data carries no display fee, but redistributing it requires a signed agreement with NYSE.
What it leaves unsaid: no end-of-day category and no "free after midnight" rule in this document. The document is dated 2016; I did not fetch the current CTA fee schedule (the URL I tried returned 404).
Verdict: **CONDITIONAL** (agreement with NYSE required); current fees NOT ESTABLISHED.

### Nasdaq proprietary — "US Equities and Options Data Policies", Version 2.6, © 2022
URL: https://www.nasdaqtrader.com/content/AdministrationSupport/Policy/USEquitiesandOptionsDataPolicies.pdf  [V]

- "Currently, if a data product is eligible for delayed pricing, and the data is delayed as per the Delayed Data Policy, there may not be a charge for the usage of the delayed data, depending upon the product selected."
- "Typically, Distributors that provide End-of-Day Information, held until after the Delay Interval, if applicable, on an Uncontrolled Product are not currently required to obtain a Nasdaq Global Data Agreement from such Data feed Recipients."
- Delay intervals: Nasdaq Basic 15 minutes; Nasdaq Last Sale 15 minutes.
- "the Administration Fee varies based on which data sets are received by the Distributor, and whether the data is received on a real-time or delayed basis."

Leaves unsaid: the amount of the delayed administration fee (price list not fetched); whether a newer version than 2.6 exists.
Verdict: **CONDITIONAL**; same structure as UTP. Not a route by itself.

### NYSE proprietary — "Comprehensive Market Data Policies", © 2022, section 7
URL: https://www.nyse.com/publicdocs/nyse/data/NYSE_Proprietary_Market_Data_Comprehensive_Policy_Package.pdf  [V]

- "Data recipients that use Delayed Information may do so solely in accordance with the terms and conditions set forth in their market data license agreement."
- "DELAYED TIME FRAME: MIDNIGHT EST — Data disseminated after Midnight EST. Prior approval and license agreement required for datafeeds."
- "Redistributors who are licensed to redistribute Delayed Information via digital media, e.g. public websites or TV broadcast, are not required to report such use on a monthly basis."
- NYSE Trades delay interval: 15 minutes.

Verdict: **CONDITIONAL** (licence agreement required). No free, agreement-less end-of-day category in this document.

### IEX Exchange — SEC Release 34-106597 (2026)
URL: https://www.sec.gov/files/rules/sro/iex/2026/34-106597.pdf  [V]

- "'Delayed IEX Market Data' is IEX Market Data that is accessed, used or distributed at least fifteen (15) minutes after it was made available by the Exchange."
- "IEX provides only Real-Time IEX market data to Data Subscribers."
- "the Delayed data feeds that the Exchange makes available through third-parties."
- "The Exchange does not charge for Delayed access to DEEP or DEEP+ or for non-display use of TOPS."
- IEX's own HIST download page (https://iextrading.com/trading/market-data/) [F]: "Historical PCAP data is not currently available for direct download."

What it covers: IEX charges nothing for delayed data.
What it leaves unsaid: delayed IEX data reaches you only through a third party, whose terms then apply. IEX prices are IEX-venue trades, not the listing exchange's official close. IEX's Market Data Policies page (iex.io) returned 403 to my fetch, so the redistribution conditions for delayed data are NOT ESTABLISHED.

### Cboe, MEMX
NOT ESTABLISHED. The Cboe market-data page fetched has no policy text; MEMX results were SEC fee filings for depth feeds only.

## 3. Embeddable widget — the strongest counterexample

### TradingView widgets — CLEAN for display, PROHIBITED for data use
- https://www.tradingview.com/widget/  [V]: "Copy and paste your way to a stunning financial UX with our free widgets." / "Visualize any symbol, on any website." / "Here's a free and powerful chart for you to easily embed onto any website." / "We provide widgets as a technology piece for FREE with default TradingView branding."
- Same page [V]: "We don't have an API that gives access to data." / "To get real-time data on your website, contact the exchange directly."
- https://www.tradingview.com/widget-docs/faq/data/ [F]: "we are only allowed to stream delayed data." / "It is not possible to download or export data from TradingView at this time."
- https://www.tradingview.com/policies/ [V]: "The use of any TradingView products outside the TradingView website, without a proper attribution of TradingView, is not allowed. This extends to any tools (such as widgets) obtained on the TradingView website and utilized on the outside resources, where attribution should remain as was originally designed and intended."
- Same [V]: "Except as otherwise expressly permitted by separate agreement, we do not permit commercial usage of any of our services or APIs."
- Same [V]: licence excludes "use any robot, spider, scraper, crawler, data mining tool, or other automated means ... to access, monitor, copy, collect, or extract any content, data, or market data from TradingView or our services".
- Section 3 heading [V]: "Ownership of information; license to use TradingView; redistribution of data; non-display usage"; [F] the licence "explicitly prohibits any form of non-display usage."

What it covers: a visitor's browser shows TradingView's own iframe with a US quote, change, and chart, free, with TradingView branding kept.
What it leaves unsaid or blocks: the site owner never holds the numbers. They cannot be stored, put in the site's own table, or given to the report-writing LLM. Whether every specific symbol is available in widgets was not tested ("we are not allowed to show that symbol" exists as an FAQ case). "Commercial usage" is not defined on the page fetched.

## 4. Vendors' free and cheapest tiers

| Vendor | Verdict | Deciding text | URL |
|---|---|---|---|
| Alpha Vantage (free key) | PROHIBITED for a public site | [V] licence is "for personal, non-commercial use"; commercial use applies if "You intend to use the Alpha Vantage Platform for any purpose that goes beyond investment analysis, research, testing, monitoring, and any other activities that are private and individual in nature". Commercial terms: "please contact us at: premium@alphavantage.co" (no public price for display). | https://www.alphavantage.co/terms_of_service/ |
| Twelve Data Basic (free) | PROHIBITED | [V] "Data may be used internally for testing, evaluation, or development purposes only. The data cannot be displayed to users, shared externally, or used in production systems." [V] "If the data is shown to customers, clients, users of your app or website or the public, or is part of a product or service you offer, you need a business plan". | https://twelvedata.com/pricing |
| Twelve Data Venture | PAID, USD 149/month (USD 124/month annual) | [V] business plans "are licensed for commercial use, including showing the data to customers, clients, users of your app or website or the public, subject to exchange licensing." [V] "External display data access — Display the data to end users in external applications, websites, or client-facing products. Redistribution via raw data feeds or APIs is not permitted unless explicitly licensed." | https://twelvedata.com/pricing-business |
| Finnhub | PROHIBITED without written approval | [F] "All plan listed on Finnhub website is strictly for personal use unless explicitly stated otherwise." [F] "You hereby agree to not redistribute or share access to data or derived results from the data obtained from Finnhub with anyone or any 3rd party without written approval from Finnhub." | https://finnhub.io/terms-of-service |
| Tiingo free / Power | PROHIBITED | [F] "Internal use means you may only use the data for your own personal use ... you may not display or share the data with another person or organization". | https://www.tiingo.com/about/pricing |
| Tiingo redistribution | PAID, USD 250/month | [F] "$250/Month for Start-ups" and "$500/Month for Enterprise"; table lists "Display Redistribution". | https://www.tiingo.com/products/end-of-day-stock-price-data |
| EODHD (personal plans, free sandbox) | PROHIBITED | [F] non-professional users "are prohibited from: ... Selling, reselling, retransmitting, redistributing, displaying, or granting access to the Information or Services, whether in its original or repackaged form." Commercial price NOT ESTABLISHED (page 404). | https://eodhd.com/financial-apis/terms-conditions |
| Massive (formerly Polygon) individual plans | PROHIBITED | [F] licence "solely for your own personal, non-business and non-commercial use"; prohibited: "Share, redistribute, publish, sell, sublicense or rebrand Information"; "This license does not permit you to share Information with anyone else." | https://massive.com/legal/market-data-terms-of-service |
| Marketstack free | SILENT | [F] free plan lists "End-of-Day Data", "100 Requests / mo", "Non-Commercial Use". FAQ: US data "is licensed and sourced from Tiingo, Inc." The linked terms (APILayer marketplace terms) do not mention display or redistribution and defer to "Vendor Terms". Nothing in writing permits public display. | https://marketstack.com/product , https://marketstack.com/faq |
| Marketstack Basic | PAID USD 9.99/month, display SILENT | [F] lists "Commercial Use". No sentence found that grants public display. Upstream source (Tiingo) forbids display for its own internal-use customers. | same |
| Intrinio Startup | PAID, USD 333/month to start | [F] Individual "$150/mo", "Personal use only"; Startup "$333/mo to start ... 6 months at $333/mo, 6 months at $666/mo, then $999/mo", includes "Commercial use & display rights." | https://intrinio.com/pricing |
| Databento | PAID / per-dataset | [F] "for each dataset, we have to pass through the licensing restrictions from the original publisher." Licence tiers "$1,750" and "$4,500" per month. US-equities distribution terms NOT ESTABLISHED. | https://databento.com/pricing |
| Alpaca (free IEX feed) | NOT ESTABLISHED | Docs page describes the free "Basic" plan but has no redistribution sentence; terms PDF not readable by the fetch tool. [L] Alpaca data is tied to a brokerage account and is generally not redistributable. | https://docs.alpaca.markets/docs/about-market-data-api |
| Financial Modeling Prep | NOT ESTABLISHED | Terms and pricing pages returned HTTP 403 to automated fetch; not worked around. | — |
| Stooq | NOT ESTABLISHED | The CSV endpoint and the terms page answered automated requests with a JavaScript proof-of-work challenge, no data and no terms text. Stopped there. | https://stooq.com/q/d/l/?s=aapl.us&i=d |

## 5. Public bodies and open data

- **SEC Fails-to-Deliver data** — public body, has a price field, but not a daily feed. [F] fields "SETTLEMENT DATE, CUSIP, SYMBOL, QUANTITY (FAILS), DESCRIPTION, and PRICE"; price is the "closing price of the security on the previous day"; "The first half of a given month is available at the end of the month." "The second half of a given month is available at about the 15th of the next month." "We cannot guarantee the accuracy of the data." A security appears only on days it has fails. Two to six weeks late. URL: https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data . Verdict: free and from a public body, but **does not meet "daily close, one day late"**. Not requested programmatically (sec.gov data endpoints were out of bounds).
- **Other SEC datasets** (https://www.sec.gov/data-research/sec-markets-data, first 20 of 38 listed) — none described as daily closing prices [F]. Items 21–38 not reviewed.
- **FINRA, US Treasury/Fed, data.gov, Library of Congress** — NOT ESTABLISHED; not fetched. [L] none is known to publish daily closes of individual stocks.
- **Kaggle / Hugging Face dumps, Wikipedia/Wikidata** — not fetched. [L] dumps are static snapshots uploaded by third parties, not a daily feed, and the uploader's licence tag is not the rights holder's grant; Wikidata does not carry daily prices.

## 6. Platforms confirmed as non-routes

- **Google Finance** [F] https://www.google.com/intl/en/googlefinance/disclaimer/ : "You agree not to copy, modify, reformat, download, store, reproduce, reprocess, transmit or redistribute any data"; "Any redistribution of such information is strictly prohibited." PROHIBITED.
- **Yahoo** [F] https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html : "you must not reproduce, modify, rent, lease, sell, trade, distribute, transmit, broadcast, publicly perform,"; no automated access "for any purpose without our express, prior permission." PROHIBITED.
- **MSN** — not fetched.

## 7. Korean routes

- **data.go.kr 금융위원회_증권상품시세정보 (ETF/ETN/ELW daily prices)** [V] https://www.data.go.kr/data/15094806/openapi.do : "비용부과유무 무료", "업데이트 주기 일간", "이용허락범위 공공저작물 : 출처표시 (제 1유형)". "데이터 갱신은 기준일자로부터 영업일 하루 뒤 오후 1시 이후에 업데이트됩니다." Includes "시가, 종가, 고가, 저가, 거래량, 변동률".
  Verdict: **CLEAN as a proxy only**. It gives KRW prices of KRX-listed ETFs, some of which track US indices. It does not give NVDA/AAPL/MSFT closes. Not checked: which US-tracking ETFs are in the feed (needs a key), and whether showing an ETF name that contains "S&P500" or "나스닥100" raises a trademark point (unsaid on the page).
- **KIS Developers (한국투자증권)** — NOT ESTABLISHED. The terms open in a script popup that the fetch tool cannot read. [L] search snippet from the portal's partner pages: serving third parties requires a corporate partnership, and market-data APIs require confirming information-use contracts with KRX and overseas exchanges.
- **Kiwoom, SEIBro, 한국은행 ECOS** — NOT ESTABLISHED (ECOS terms page is script-rendered; others not fetched).

## 8. Indices

- **S&P 500 via FRED** [F] https://fred.stlouisfed.org/series/SP500 : "Reproduction of S&P 500 in any form is prohibited except with the prior written permission of S&P Dow Jones Indices LLC". FRED API terms [F] https://fred.stlouisfed.org/docs/api/terms_of_use.html : "Before using data series owned by third parties for anything other than your own personal use ... you must contact the data owner to obtain permission". PROHIBITED without written permission. (S&P's own licensing page returned 403.)
- **Nasdaq Composite via FRED** [F] https://fred.stlouisfed.org/series/NASDAQCOM : tag "Copyrighted: Pre-Approval Required"; "Data in this graph are copyrighted. Please review the copyright information in the series notes before sharing." PROHIBITED without pre-approval. Nasdaq's index data policy URL redirected to a 404, so Nasdaq's own wording is NOT ESTABLISHED.
- **CTA policy on index data** [V]: "The Participants do not afford special treatment to index information. The same contract requirements that apply in respect of real-time index information also apply when such information has been delayed."
- **Display-only**: TradingView widgets (section 3). **Proxy**: KRX-listed index ETFs via data.go.kr (section 7).

## 9. Keyless data checks made

1. `https://stooq.com/q/d/l/?s=aapl.us&i=d` (fetch tool, then one curl) — returned a JavaScript challenge, no CSV. Not retried.
2. `https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500` (one curl) — connection reset by server. Not retried.
No data arrival was confirmed for any US-stock route. No keyed call was made.

## 10. Direct answers

- **Is the sentence true?** In part. Display-only is free and permitted through TradingView's widget. Programmatic data with a public-display right is not free anywhere I could verify.
- **Strongest counterexample:** TradingView widgets. Solid on the points quoted (free, any website, attribution kept). It does not give the project the numbers, and TradingView's terms prohibit extracting them and prohibit non-display use.
- **Cheapest fully-permitted programmatic route found in writing:** Twelve Data Venture, USD 149/month or USD 124/month billed annually, "subject to exchange licensing". Next: Tiingo redistribution USD 250/month; Intrinio Startup from USD 333/month. Marketstack Basic at USD 9.99/month says "Commercial Use" but nothing grants public display, so I do not count it.
- **Cost or display rights?** Both, in that order of cause. Free tiers exist and deliver the data. Their terms withhold public display. The cost is the price of the display right.

## 11. Wording the owner can truthfully use

> 미국 개별 종목 시세는 넣지 않았다. 무료 요금제로 종가를 받아 올 수 있는 곳은 여러 곳이지만, 확인한 곳(Alpha Vantage, Twelve Data, Finnhub, Tiingo, EODHD, Massive)은 약관에서 개인·내부 용도로 한정하거나 외부 표시를 금지했다. 공개 사이트에 표시할 권리를 문서로 주는 가장 싼 요금제는 조사 시점(2026-12-22)에 월 149달러(Twelve Data Venture, 연 결제 시 월 124달러)였다. TradingView 위젯은 무료로 공개 사이트에 붙일 수 있지만 숫자를 프로그램으로 가져올 수 없어 리포트 생성에는 쓸 수 없다. 거래소 규정(UTP)상 종가 자체에는 수수료가 없으므로, 한계는 거래소 수수료가 아니라 자료를 주는 업체의 표시 권리 조건과 그 값이다.

Shorter: "무료로 받을 수는 있지만 공개 표시 권리가 없고, 그 권리는 월 149달러부터였다."

Do not write: "미국 주식은 무료로 공개할 방법이 없다" (the widget disproves it) or "거래소가 종가에 요금을 매긴다" (UTP says end-of-day use is not fee liable).

## 12. Unverified — do not overclaim

- Not every vendor was checked. FMP, Alpaca terms, Stooq, Kiwoom, KIS terms, SEIBro, ECOS, MSN, Cboe, MEMX, Nasdaq Data Link, Stock Analysis, FINRA, Treasury, data.gov, Kaggle/HF, Wikidata are NOT ESTABLISHED.
- "No free route exists" is not proven. Only "none found among those checked".
- Rows marked [F] are summariser fragments, not my own extraction.
- CTA document is from 2016, Nasdaq policy v2.6 from 2022, NYSE package from 2022. Current CTA fees and any newer versions were not fetched.
- Whether Twelve Data's "subject to exchange licensing" adds an exchange agreement or fee for delayed/EOD public display was not confirmed. Its Terms define external display as needing express authorisation "by a Redistribution Rights Add-On" in one clause [F], which may conflict with the pricing page; ask Twelve Data before buying.
- Whether a non-revenue portfolio counts as "commercial" under each vendor's terms is a matter of their reading. I quoted the sentences and did not interpret them.
- Asking a vendor or S&P/Nasdaq for written permission for a non-commercial portfolio was not tried. Several terms say "unless agreed in writing" or "without written approval", so a free written grant is possible and untested.
- No keyless request confirmed actual data arrival.
- Prices are list prices seen on 2026-12-22.
