# B3. Report formats for rates/bonds, gold/commodities and crypto, plus Bitcoin metric definitions

Fetched on 2026-12-22. Every item below comes from a page fetched that day with WebFetch, WebSearch or curl (User-Agent `research-client/1.0`). Headings are quoted as they appear on the page. "Secondary" means the page is a copy or summary of the primary document. "Not fetched" means the request failed or was blocked; that page is not used as evidence.

---

## 1. Rates and bonds

### 1-1. FOMC meeting materials (Federal Reserve)
- URL: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm (fetched)
- Each 2026 meeting lists: "Statement", "Implementation Note", "Press Conference", "Minutes". Four meetings (March, June, September, December) also list "Projection Materials", marked "Meeting associated with a Summary of Economic Projections." Minutes come out about three weeks later (for example, minutes of Jan 27-28 were released February 18, 2026).
- 2026 meetings: Jan 27-28, Mar 17-18*, Apr 28-29, Jun 16-17*, Jul 28-29, Sep 15-16*, Oct 27-28, Dec 8-9*.

### 1-2. FOMC statement, Dec 9, 2026
- URL: https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm (fetched)
- Paragraph structure:
  1. Vote: "The Federal Open Market Committee approved the following statement for release by a 12-0 vote:"
  2. Decision and balance sheet: "The Committee decided to raise the target range for the federal funds rate by 1/4 percentage point..." / "The Committee is continuing its policy of maintaining ample reserves in the banking system."
  3. Activity and labor: "Economic activity is expanding at a strong pace." (spending, productivity, capital investment, job gains, unemployment rate, geopolitical uncertainty)
  4. Inflation and goal: "Inflation remains elevated." ... "The Committee will deliver price stability."
- Attachment: Implementation Note (monetary20261209a1.htm).
- This statement has no separate forward-guidance paragraph.

### 1-3. Summary of Economic Projections (SEP), Dec 9, 2026
- URL: https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20261209.htm (fetched)
- Table 1: "Economic projections of Federal Reserve Board members and Federal Reserve Bank presidents..."
  - Rows: Change in real GDP; Unemployment rate; PCE inflation; Core PCE inflation; "Memo: Projected appropriate policy path" (federal funds rate). Each has a "September projection" row for comparison.
  - Columns: Median / Central Tendency / Range × 2026, 2027, 2028, 2029, Longer run.
- Figure 1: "Medians, central tendencies, and ranges of economic projections, 2026–29 and over the longer run"
- Figure 2 (dot plot): "FOMC participants' assessments of appropriate monetary policy: Midpoint of target range or target level for the federal funds rate"
- Figures 3.A–3.E: distribution histograms for each variable.
- Figures 4.A–4.C: "Uncertainty and risks in projections of GDP growth / the unemployment rate / PCE inflation"; 4.D "Diffusion indexes of participants' uncertainty assessments"; 4.E "Diffusion indexes of participants' risk weightings"; Figure 5: "Uncertainty and risks in projections of the federal funds rate" (fan chart)
- Table 2: "Average Historical Projection Error Ranges"; box: "Forecast Uncertainty"

### 1-4. Bank of Korea monetary policy decision (통화정책방향 결정문)
- Official list page: https://www.bok.or.kr/portal/singl/crncyPolicyDrcMtg/listYear.do?menuNo=200755 (fetched, but the 2026 table rows did not render). Column headings: "회의일자 | 결정문 | 기자간담회 | 의사록 | 금융·경제 이슈". Footnote: "금융·경제 이슈" is posted D+7. "의사록" is posted on the first Tuesday two weeks after the meeting.
- Decision text from May 28, 2026 (secondary, a full-text copy): https://www.newsis.com/view/NISX20260528_0003647051 (fetched). Seven paragraphs:
  1. Rate decision: "금융통화위원회는 다음 통화정책방향 결정시까지"
  2. World economy: "세계경제는 AI 관련 투자 확대에도" (growth, prices, international financial markets: bond yields, dollar)
  3. Korean economy: "국내경제는 반도체를 중심으로 한" (exports, investment, jobs, growth forecast)
  4. Prices: "국내 물가를 보면, 4월 중" (CPI, core, inflation forecast)
  5. Financial markets: "금융·외환시장에서는 주요 가격변수의" (government bond yields, KRW/USD, stocks, house prices)
  6. Policy outlook: "금융통화위원회는 앞으로 성장세를"
  7. Vote: "이번 기준금리 결정에 대해" (how members voted and who dissented)
- 통화신용정책보고서 table of contents: not fetched.

### 1-5. Schwab, "2027 Outlook: Treasury and Fixed Income" (Dec 4, 2026)
- URL: https://www.schwab.com/learn/story/fixed-income-outlook. WebFetch was refused with an authorization page. Fetched with curl (200); headings extracted from the HTML.
- H2/H3 headings:
  - "Key takeaways"
  - "Bonds appear attractive as we enter 2027": "The average yield of the Bloomberg Intermediate US Aggregate Bond Index is currently above 5%", "High starting yields have generally been followed by higher average returns over time"
  - "Federal Reserve policy outlook: two additional hikes expected": "Inflation is moving in the wrong direction", "Financial conditions have been tightening, but are still considered accommodative", "Fed expectations"
  - "Treasury yields and maturity positioning": "What could push Treasury yields higher or lower", "The yield curve is positively sloped", "TIPS yields are high"
  - "Credit: solid fundamentals, limited margin for error" → "Investment-grade corporate bonds" → "Preferred securities" → "High-yield corporate bonds and bank loans"
  - "What to consider now"
- The scenario table "What could push Treasury yields higher or lower" has two columns:
  - "Upside risks (yields move higher)": "Stickier inflation", "Large deficits and heavy Treasury issuance", "Strong economic growth"
  - "Downside risks (yields move lower)": "Slower economic growth", "Sustained equity market selloff", "Geopolitical shock"
- Note: https://www.schwab.com/learn/story/2027-market-outlook-fixed-income is a podcast page with no report headings.

### 1-6. BlackRock Investment Institute weekly commentary (Dec 14, 2026, "The next phase of the AI revolution")
- URL: https://www.blackrock.com/institutions/en-us/insights/thought-leadership/weekly-commentary (fetched)
- Recurring template: summary blocks ("Market Backdrop", "Week Ahead"), then the body (this issue: "Spending ramps up", "Buildout constraints in focus", "Our bottom line"), then "Market backdrop", "Week ahead" (calendar) and an asset-performance chart, then "Intersecting mega forces", "From drivers to portfolio expressions", "Asset class implications", then tables: "Our highest conviction views, December 2026" and "Six- to 12-month tactical positioning, December 2026", then "Meet the authors" and disclosures.

### 1-7. US Treasury Quarterly Refunding Statement (Nov 4, 2026)
- URL: https://home.treasury.gov/news/press-releases/sb0678 (fetched)
- Headings: "NOMINAL COUPON AND FRN FINANCING", "TIPS FINANCING", "BILL ISSUANCE", "CONVERSION OF 7-YEAR NOTE TO QUARTERLY NEW ISSUE", "CASH BALANCE", "BUYBACKS"
- Supporting PDFs: "TreasuryPresentationToTBACQ42026.pdf" and "TBACRecommendedFinancingTableByRefundingQuarter-11042026.pdf". They appeared in search results only and were not fetched.

### 1-8. Not fetched
- PIMCO outlooks (search results only), Vanguard, the BOK 통화신용정책보고서 table of contents.

### Items common to the rates references
| Item | Where it appears |
|---|---|
| Level and change (policy rate, yields) | FOMC statement ¶2, BOK ¶1, Schwab "Bonds appear attractive" |
| Curve shape | Schwab "The yield curve is positively sloped", "TIPS yields are high" |
| Drivers: inflation, jobs, growth | FOMC ¶3–4, SEP Table 1, BOK ¶2–4, Schwab "Inflation is moving in the wrong direction" |
| Policy path | SEP dot plot (Fig. 2), Schwab "Fed expectations", BOK ¶6 |
| Supply and auctions | Treasury refunding statement (sections above), Schwab "Large deficits and heavy Treasury issuance" |
| Financial conditions and markets | BOK ¶5, Schwab "Financial conditions..." |
| Upcoming events | BlackRock "Week ahead", FOMC calendar |
| Scenarios and risks | Schwab two-column up/down table, SEP Figures 4–5 (uncertainty and risk weightings) |
| Vote and dissent | FOMC ¶1, BOK ¶7 |

---

## 2. Gold and commodities

### 2-1. WGC "Gold Demand Trends: Q3 2026" (3 November 2026)
- URL: https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-q3-2026 (fetched)
- Sections (tabs): "Executive summary", "Outlook", "Jewellery", "Investment", "Central Banks", "Technology", "Supply", "Chart Gallery", "Notes and Definitions", "GDT Explained", "Methodology note"
- Highlights: "The LBMA (PM) gold price averaged US$4,262/oz in Q3", "Gold mine production was up 3% y/y to 1,071t – a third quarter record.", "Outlook: demand for ETFs, bars and coins to remain resilient, albeit caught in competing crosswinds."
- Table 1 categories:
  - Supply: Mine Production, Net Producer Hedging, Recycled Gold, Total Supply
  - Jewellery: Fabrication, Consumption, Inventory
  - Technology: Electronics, Other Industrial, Dentistry
  - Investment: Total Bar and Coin (Bars, Official Coins, Medals Imitation Coins); ETFs and Similar Products
  - Central Bank and Other Institutions
  - Totals: Gold Demand, OTC and other, Total Demand
  - Price: LBMA Gold Price (US$/oz)

### 2-2. WGC "Gold Market Commentary: Where floor art thou?" (5 November 2026, October edition, Johan Palmberg)
- URL: https://www.gold.org/goldhub/research/gold-market-commentary-october-2026 (fetched; the body is partly behind "Login or register to keep reading...", but the headings were visible)
- Headings: "Highlights" → "October in review" → "Looking ahead" → "When the leverage breaks" → "Where floor art thou?" → "Are we there yet?" → "Indicators are useful, but context matters more" → "Other technicals tell a similar story" → "In summary" → "Footnotes"
- Charts and tables: "Chart 1: Gold fell on a rotation into bonds and outflows from North American ETFs and COMEX futures positions", "Table 1: October returns were negative in all major currencies", "Table 2: The floor is yours", "Figure 1: Two out of three ain't bad", "Table 3: 2011 parallel is misplaced; now vs then.", "Figure 2: Approaching attractive levels"
- Drivers discussed: real yields (10-year TIPS), the US dollar (real effective exchange rate), ETF flows, COMEX managed-money net positions, central-bank net buying, the geopolitical risk (GPR) index, and GRAM attribution and momentum.
- GRAM definition (verbatim): "Our Gold Return Attribution Model (GRAM) is a multiple regression model of monthly gold price returns"; categories: "economic expansion, risk & uncertainty, opportunity cost, and momentum"

### 2-3. WGC GRAM drivers
- https://www.gold.org/goldhub/tools/gold-return-attribution-model (fetched; using the tool requires login: "Please Sign in or Register to use the GRAM tool")
  - Drivers: "Economic Expansion", "Risk & Uncertainty", "Opportunity Cost (FX)", "Opportunity Cost (Interest Rates)", "Momentum & Trends"
- https://www.gold.org/goldhub/data/short-term-gold-price-drivers (fetched): the same five drivers. A "Gold Return Attribution Model Methodology" PDF (0.31 MB) exists; I did not download it.
- https://www.gold.org/goldhub/gold-focus/2023/07/the-drivers-behind-golds-june-and-h1-performance (fetched): labels "ECON = economic expansion, RISK = Risk and uncertainty, OCFX = Opportunity cost (FX), OCIR = Opportunity cost (Rates), MOMPOS = Momentum and trends." Dollar index note: "use equal weights for EUR, JPY, CNY and AUD". Per the article, RISK uses implied volatility, OCIR uses US Treasury yields, and MOMPOS covers price momentum and ETF flows.

### 2-4. World Bank Commodity Markets Outlook, October 2026 (press release, 2026-10-28)
- URL: https://www.worldbank.org/en/news/press-release/2026/10/28/commodity-markets-outlook-october-2026 (fetched)
- Structure: headline forecast for all commodities, then Energy, Agriculture (food), Fertilizers, Metals and Precious metals in turn. Each group gets a price forecast, drivers and risks. Then an adverse scenario and a "special focus" (how price volatility in one market is linked to others).
- Precious metals: "Precious metals prices are forecast to increase by 40% in 2026 as demand for safe-haven assets remains elevated"
- Full report table of contents: not fetched.

### 2-5. EIA STEO: not fetched (not attempted).

### Items common to the gold references
| Item | Where it appears |
|---|---|
| Price level and return in several currencies | GMC Table 1 "returns ... in all major currencies", GDT "LBMA (PM) gold price averaged" |
| Opportunity cost: real yields and USD | GRAM OCIR/OCFX, GMC Table 3 (10Y TIPS, USD REER) |
| ETF flows and holdings | GDT "ETFs and Similar Products", GMC Chart 1, GRAM MOMPOS |
| Central-bank buying | GDT "Central Banks" tab, GMC Table 3 |
| Futures positioning (COMEX) | GMC Chart 1, "managed money net positions" |
| Physical demand and supply | GDT Table 1 (jewellery, bar and coin, technology, mine, recycling) |
| Risk and uncertainty (GPR, VIX) | GRAM RISK, GMC Table 3 |
| Outlook and scenarios | GDT "Outlook", World Bank adverse scenario |

---

## 3. Crypto

### 3-1. Messari
- https://docs.messari.io/user-guides/messari-features/diligence-reports.md (fetched). "Diligence Report Contents" has four parts: "General Information", "Token Usage and Economics", "Technology", "Legal and Regulatory". A separate section is "Key Developments Since Report". Access depends on the account; the page does not name a tier.
- https://docs.messari.io/docs/project-page: not fetched (404).

### 3-2. Coinbase Institutional Monthly Outlook
- WebFetch got 403. Fetched with curl (200); headings extracted from the HTML.
- "Monthly Outlook: Blowin' in the Wind" (March 3, 2026): https://www.coinbase.com/institutional/research-insights/research/monthly-outlook/monthly-outlook-blowin-in-the-wind
  - Headings: "Summary" → "The Times They Are A-Changin'" → "Like a Rolling Stone" → "Don't Think Twice" → "Conclusions". Section titles are themed song names, not fixed labels.
  - Metrics in the body: entity-adjusted net unrealized profit/loss, average miner production cost, mining difficulty, net exchange position, US breakeven inflation, Fed "higher-for-longer" pricing, options gamma positioning, pivot support/resistance, DeFi yields vs Treasury yields, stablecoin velocity.
- "Monthly Outlook: Replacing Variance with Fear in Crypto Valuation" (May 6, 2026): "Executive Summary" → "Won't Be Fooled Again" → "Why Neoclassical Risk Paradigms Fail" → "Proposing a Better Optimization Ratio" → "Conclusions"
- I found no edition after May 2026 in search.

### 3-3. Binance Research
- Weekly, Nov 28, 2025 (fetched): https://www.binance.com/ar-AE/research/analysis/weekly-market-commentary-2025-11-28
  - "Summary" → "Market Overview" ("1. Digital Assets", "2. Global Markets", "3. Intermarket View") → "Macro Outlook: Rate-Cut Expectations Reprice Sharply" → "The Week Ahead"
  - Figures: "Weekly and YTD Performance – Crypto and Global Market Assets"; "YTD Indexed Performance – Major Digital Assets"; "79 out of the top 100 tokens are >50% below their ATHs"; "Market liquidity indicators across stablecoins, ETFs, and DATs..."; "Spot altcoin ETFs have posted steady net inflows..."; "Multi-Asset Performance – Equities, FX, Commodities, Bonds, Volatility"; "BTC 2M Correlation Matrix (vs ETH, S&P 500, Gold, DXY, US 10Y)"; "Markets are now pricing in ~85% probability for a 25bps rate cut in December"; "Key Macro and Crypto Events for the Week of ..."
- Weekly, Dec 2026, "No Surprises, Still a Sell-Off" (secondary, a press-release copy dated 17 Dec 2026): https://www.analyticsinsight.net/press-release/binance-research-weekly-no-surprises-still-a-sell-off
  - "Key Summary" → "Market View: A Sell-Off Without a Macro Surprise" → "Market Alpha: What's Priced In, What Expires Next" → "Hawkish Dots..." → "Bank of Japan..." → "Year-End Expiries..." → "Equity Fund Flow on Binance" → "Looking Ahead" → "GENERAL DISCLOSURE" / "Disclaimer"
  - Every figure has a "Source:" line (TradingView, Federal Reserve, CME Group, Deribit, and others).
- Monthly Market Insights, March 2026 (fetched): https://www.binance.com/en/research/analysis/monthly-market-insights-2026-03. The only body heading is "Macro and Market Insights".
- The 2026-11 monthly URL redirected to the homepage: not fetched.

### 3-4. Kaiko: not fetched. research.kaiko.com/insights redirects (301) to app.kaiko.com, which requires login.
### 3-5. CoinDesk Indices: not fetched (not attempted).

### 3-6. EU MiCA, Regulation (EU) 2023/1114
- URL: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1114 (fetched with curl, 200)
- Art. 6(1): "A crypto-asset white paper shall contain all of the following information, as further specified in Annex I:" (a) offeror or person seeking admission to trading; (b) issuer, if different; (c) operator of the trading platform; (d) "information about the crypto-asset project"; (e) offer to the public or admission to trading; (f) "information about the crypto-asset"; (g) "information on the rights and obligations attached to the crypto-asset"; (h) "information on the underlying technology"; (i) "information on the risks"; (j) "information on the principal adverse impacts on the climate and other environment-related adverse impacts of the consensus mechanism used to issue the crypto-asset."
- Annex I, "DISCLOSURE ITEMS FOR THE CRYPTO-ASSET WHITE PAPER FOR CRYPTO-ASSETS OTHER THAN ASSET-REFERENCED TOKENS OR E-MONEY TOKENS":
  - "Part A: Information about the offeror or the person seeking admission to trading"
  - "Part B: Information about the issuer, if different from the offeror or person seeking admission to trading"
  - "Part C: Information about the operator of the trading platform in cases where it draws up the crypto-asset white paper"
  - "Part D: Information about the crypto-asset project"
  - "Part E: Information about the offer to the public of crypto-assets or their admission to trading"
  - "Part F: Information about the crypto-assets"
  - "Part G: Information on the rights and obligations attached to the crypto-assets", including "Where the crypto-assets have protocols for the increase or decrease of their supply in response to changes in demand, a description of the functioning of such protocols"
  - "Part H: Information on the underlying technology": technology/DLT/protocols; "The consensus mechanism, where applicable"; "Incentive mechanisms to secure transactions and any fees applicable"; audit outcome
  - "Part I: Information on the risks": risks of the offer or admission, the issuer, the crypto-assets, project implementation, and the technology plus mitigations
  - In the HTML I fetched, Annex I ends at Part I. The sustainability item exists as Art. 6(1)(j) and Art. 6(12), with the RTS mandate going to ESMA.
- Required warnings, Art. 6(5): "(a) the crypto-asset may lose its value in part or in full; (b) the crypto-asset may not always be transferable; (c) the crypto-asset may not be liquid; ... (e) ... not covered by the investor compensation schemes ... (f) ... not covered by the deposit guarantee schemes"
- Art. 6(4): "The crypto-asset white paper shall not contain any assertions as regards the future value of the crypto-asset, other than the statement referred to in paragraph 5."
- Art. 6(7): a summary "in brief and non-technical language".
- Assets with no issuer, like Bitcoin:
  - Recital 22: "Where crypto-assets have no identifiable issuer, they should not fall within the scope of Title II, III or IV of this Regulation. Crypto-asset service providers providing services in respect of such crypto-assets should, however, be covered by this Regulation."
  - Art. 4(3): "This Title shall not apply to offers to the public of crypto-assets ... where ... (b) the crypto-asset is automatically created as a reward for the maintenance of the distributed ledger or the validation of transactions"
  - Art. 5(1): admission to trading still requires the person seeking admission to draw up a white paper. Art. 5(2): when an asset is admitted on the operator's own initiative and no white paper exists, the platform operator must comply.
  - Art. 66(5): service providers must publish the climate and environmental adverse-impact information "of the consensus mechanism used to issue each crypto-asset in relation to which they provide services."

---

## 4. Bitcoin metrics and the pages that define them

| Metric | Defining page (fetch status) | Quote |
|---|---|---|
| 21M cap | https://bitcoin.org/en/halving (fetched); https://bitcoin.org/en/faq (fetched) | "Bitcoin has a fixed supply: there will never be more than 21 million bitcoins." / FAQ: "only 21 million bitcoins will ever be created." |
| Issuance / halving | https://developer.bitcoin.org/reference/block_chain.html ("Serialized Blocks", fetched); bitcoin.org/en/halving | "The block subsidy started at 50 bitcoins and is being halved every 210,000 blocks—approximately once every four years." Halving table: 2012-11-28 (210,000, 25 BTC) / 2016-07-09 (420,000, 12.5) / 2020-05-11 (630,000, 6.25) / 2024-04-20 (840,000, 3.125) / 2028 est. (1,050,000, 1.5625) |
| Difficulty retarget | https://developer.bitcoin.org/devguide/block_chain.html ("Proof Of Work", fetched) | "Every 2,016 blocks, the network uses timestamps stored in each block header to calculate the number of seconds elapsed" / "The ideal value is 1,209,600 seconds (two weeks)." |
| Hash rate | https://www.blockchain.com/explorer/charts/hash-rate (fetched) | "The hashing power is estimated from the number of blocks being mined in the last 24h and the current block difficulty." Formula "H = D × 2^32 / T" |
| Difficulty | https://www.blockchain.com/explorer/charts/difficulty (fetched) | "The difficulty is a measure of how difficult it is to mine a Bitcoin block, or in more technical terms, to find a hash below a given target." |
| Active addresses | Coin Metrics AdrActCnt: https://kb.talostrading.com/coinmetrics/network-data/network-data-overview/addresses/active-addresses (redirected from docs.coinmetrics.io, fetched) | "The sum count of unique addresses that were active in the network (either as a recipient or originator of a ledger change)" (interval 1 Day) |
| Unique addresses (alternative) | https://www.blockchain.com/explorer/charts/n-unique-addresses (fetched) | "The number of unique addresses used each day is a common measure of activity on the Bitcoin network." |
| Exchange flows | Coin Metrics Net Flows: https://kb.talostrading.com/coinmetrics/network-data/network-data-overview/exchange/net-flows (fetched) | "The net unit value sent or withdrawn to/from an exchange in that interval." (FlowNet{Exchange}Ntv, 1 day). The deposits definition appeared only in a search snippet: "Native units are considered as sent to an exchange if they are sent to an address we identify as being owned by an exchange." |
| Spot ETF holdings and flows | iShares IBIT: https://www.ishares.com/us/products/333011/ishares-bitcoin-trust-etf (fetched) | "The value shown for "quantity" represents total number of bitcoins held by the iShares Bitcoin Trust ETF." Fields: NAV, Shares Outstanding, Premium/Discount, Basket Bitcoin Amount, Daily Volume. Benchmark "CME CF Bitcoin Reference Rate - New York Variant". No page defines "flow" directly. Deriving it from the daily change in holdings or shares outstanding is my inference. |
| Funding rate | https://www.binance.com/en/support/faq/introduction-to-binance-futures-funding-rates-360033525031 (fetched); API https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History (`GET /fapi/v1/fundingRate`, fetched) | "Funding rates are periodic payments transferred between holders of long and short positions in Perpetual Contracts." / "The default funding interval is every 8 hours at 00:00 (UTC), 08:00 (UTC), and 16:00 (UTC)." |
| Open interest | https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest (fetched) | `/fapi/v1/openInterest`: "Get present open interest of a specific symbol." |
| BTC dominance | CoinGecko `/global` (Demo API): https://docs.coingecko.com/v3.0.1/reference/crypto-global (fetched) | `market_cap_percentage`: "Market cap percentage by coin". Demo server `https://api.coingecko.com/api/v3`, header `x-cg-demo-api-key`. The update interval is blank ("Cache / Update Frequency:" with no value). |

### Weekend trading
- Spot Bitcoin trades 24/7. Source: https://www.kraken.com/learn/what-makes-crypto-24-7-365 (fetched): "Always open — including weekends and public holidays." / "Anyone can buy, sell, send and receive cryptocurrencies 24 hours a day, every day of the week." bitcoin.org/en/faq: "No bank holidays." (this line is about payments).
- US spot Bitcoin ETFs trade only on exchange business days. Source: the iShares Bitcoin Trust prospectus (Supplement dated Nov 21, 2025 to the prospectus dated July 31, 2025), https://www.blackrock.com/us/individual/literature/prospectus/p-ishares-bitcoin-trust-12-31.pdf (fetched with curl, then pdftotext):
  - "“Business Day” — Any day other than: (1) a Saturday or a Sunday, or (2) a day on which NASDAQ is closed for regular trading." NAV is calculated on Business Days.
  - "NASDAQ is open for trading in the Shares for a limited period each day, but the digital asset market is a 24-hour marketplace."
  - "developments in bitcoin markets (which operate around the clock) ... that occur outside of NASDAQ trading hours will not be reflected in trading prices of the Shares until trading on the NASDAQ opens."
  - Weekend price moves can cause a "gap" at the next open.
- Exchange calendar: https://www.nyse.com/markets/hours-calendars (fetched). "Core Trading Session: 9:30 a.m. to 4:00 p.m. ET". Remaining 2026 holiday: Friday Dec 25. 2027 holidays: Jan 1, Jan 18, Feb 15, Mar 26, May 31, Jun 18, Jul 5, Sep 6, Nov 25, Dec 24. Early close Thursday, December 24, 2026.
- CME 24/7 crypto futures: both page fetches timed out (not fetched). In search snippets only, CME announced a May 29, 2026 start. I did not confirm that it launched.
- SEC investor bulletin on spot bitcoin and ether ETPs (fetched with curl). It describes the products as "exchange-traded commodity trusts" that are "not registered as investment companies under the Investment Company Act of 1940". It has no trading-hours wording.

---

## 5. Daily market wrap
- No exchange daily-summary page was fetched. The closest structures I fetched:
  - BlackRock: "Market backdrop" + "Week ahead"
  - Binance weekly: "Weekly and YTD Performance – Crypto and Global Market Assets" + "The Week Ahead" / "Looking Ahead"

## Pages not fetched (summary)
PIMCO, Vanguard, BOK 통화신용정책보고서 table of contents, the BOK official decision original (a secondary copy was used), TBAC PDFs, EIA STEO, the full World Bank CMO report, the WGC GRAM methodology PDF, the Messari project-page doc (404), Binance monthly 2026-11 (redirected), Kaiko (login), CoinDesk Indices, CME 24/7 pages (timeout), the Schwab podcast page (no report headings).
