# B2. Public equity report formats and retail fund decision documents (fetched 2026-12-22)

Goal: list the section headings and fields that reference equity reports and mandated fund documents use, so the AI-Invest report format can be improved. Research only. Every item below comes from a page fetched on 2026-12-22. Anything marked "not fetched" was not read.

Already covered in `docs/harness/records/project/report-format-research-2026-12-21.md` section 3 and not redone here: one Morningstar sample report's sections, the PRIIPs KID, SEC Form CRS, CFA Research Challenge guidelines, KOFIA 조사분석자료 rules.

Fetch method: curl with User-Agent `research-client/1.0`, `--max-time 30`, or WebFetch. PDFs were converted with `pdftotext`.

---

## 1. Morningstar equity research methodology

| URL | Status |
|---|---|
| https://advisor.morningstar.com/Enterprise/VTC/MasterEquityResearchMethodology_Oct2020.pdf ("Morningstar Equity Research Methodology", dated 23 October 2020, page header mentions December 9, 2020) | fetched (PDF, 11 pages) |
| https://advisor.morningstar.com/Enterprise/VTC/UpdatedEquityResearchDefinitions.pdf (definitions sheet: Capital Allocation, Uncertainty, Moat) | fetched (PDF) |
| https://s205.q4cdn.com/437373358/files/doc_downloads/2025/07/Morningstar-Equity-Research-Methodology-2023-06-14.pdf (2023 version) | not fetched (HTTP 403) |
| https://www.morningstar.com/help-center/stocks/morningstar-ratings-for-stocks | not fetched (HTTP 403) |
| https://www.morningstar.com/help-center/reports/company-reports (Bulls Say / Bears Say description) | not fetched (HTTP 403) |
| https://awgmain.morningstar.com/webhelp/glossary_definitions/indexes/stkmorningstaranalysis.html | not fetched (timeout) |

Section headings in the 2020 methodology PDF: "Determining Fair Value", "Discount Rates", "Cost of Equity", "Cost of Debt", "The Uncertainty Rating", "Generating the Star Rating", "Capital Allocation". The cover text says: "Four key components drive the Morningstar rating: our assessment of the firm's economic moat; our estimate of the stock's fair value; our uncertainty around that fair value estimate; and the current market price."

Definitions as written:

| Item | Definition (quoted) | Scale |
|---|---|---|
| Fair value estimate | "At the heart of our valuation system is a detailed projection of a company's future cash flows ... into our globally standardized, proprietary discounted cash flow, or DCF, modeling templates." Multiples are used "as supporting cross-checks". | Price per share |
| Economic moat | "An economic moat is a structural feature that allows a firm to sustain excess profits over a long period of time." Excess profit = ROIC above WACC. Five sources: "intangible assets, switching costs, network effect, cost advantage, and efficient scale." Narrow: "more likely than not to achieve normalized excess returns for at least the next 10 years." Wide: "very high confidence that excess returns will remain for 10 years, with excess returns more likely than not to remain for at least 20 years." | None / Narrow / Wide |
| Moat trend | "positive in cases where we think its sources of competitive advantage are growing stronger; stable where we don't anticipate changes ...; or negative when we see signs of deterioration." | Positive / Stable / Negative |
| Uncertainty rating | "represents the analysts' ability to bound the estimated value of the shares in a company around the Fair Value Estimate". Analysts set a bull and bear case so there is "a 25% probability that the company will perform better than the bull case, and a 25% probability that the company will perform worse than the bear case." Margin of safety by level: Low 5-star at 20% discount / 1-star at 25% premium; Medium 30% / 35%; High 40% / 55%; Very High 50% / 75%; Extreme 75% / 300%. | Low / Medium / High / Very High / Extreme |
| Star rating | "we compare it with the stock's current market price on a daily basis, and the star rating is automatically re-calculated at the market close on every day the market is open." 5 stars: "the current market price represents an excessively pessimistic outlook". 3 stars: "investors are likely to receive a fair risk-adjusted return (approximately cost of equity)". 1 star: "the market is pricing in an excessively optimistic outlook". Also: "Our star ratings are guideposts to a broad audience and individuals must consider their own specific investment goals, risk tolerance, tax situation, time horizon, income needs, and complete investment portfolio". Expected convergence "generally within three years". | 1 to 5 stars |
| Capital allocation (Stewardship) | "our assessment of the quality of management's capital allocation, with particular emphasis on the firm's balance sheet, investments, and shareholder distributions." "While not directly impacting our Star Rating". | Exemplary / Standard / Poor |
| Bulls Say / Bears Say | Not in either PDF. The help-center page that defines it returned 403. Only a search-engine snippet says it lists "the positives and negatives of a company for a balanced perspective". Treat as unverified here; the earlier sample-report read in the 2026-12-21 record is the verified source. | — |

Note for the app: the star rating is recomputed every trading day from a slow-moving fair value and the daily price. This splits the report into a slow layer (moat, fair value, uncertainty) and a fast layer (price vs. value).

---

## 2. CFRA STARS Stock Report and Value Line page

### 2a. CFRA

| URL | Status |
|---|---|
| https://www.schwab.wallst.com/Client/Content/Documents/CFRAStockReportGuide.pdf ("Your Guide to CFRA's STARS Reports", ©2026 CFRA) | fetched (PDF) |
| https://www.juliusbaer.com/fileadmin/legal/cfra-equity-research-methodology.pdf ("CFRA Quantitative and Qualitative Equity Research Methodologies") | fetched (PDF) |
| Annotated CFRA sample report | not found |

Boxes on the report, under the guide's "CFRA STARS Reports – In Detail" pages, in order:
1. "DATE OF REPORT": "updated at least once a week"
2. "SECTOR BREAKDOWN" (GICS sector and sub-industry)
3. "ANALYST VIEW": "The equity analyst's investment rationale for the company, along with important catalysts and risks."
4. "CFRA RECOMMENDATION": "five-level recommendation system, ranging from Strong Sell to Strong Buy"
5. "12-MONTH TARGET PRICE": "based on a combination of intrinsic, relative and private market valuation metrics"
6. "VALUATION"
7. "FINANCIAL HIGHLIGHTS"
8. "QUALITATIVE RISK ASSESSMENT": "reflects risk factors related to a company's operations, as opposed to risk and volatility measures associated with share prices"
9. "BUSINESS SUMMARY"
10. "PRICE CHART": "more than four years of price information ... includes the history of the CFRA recommendation"
11. "EXPANDED RATIO ANALYSIS"
12. "PEER GROUP ANALYSIS"
13. "DIVIDEND DATA"
14. "PER SHARE DATA"
15. "INCOME STATEMENT ANALYSIS"
16. "BALANCE SHEET DATA"
17. "PRIMARY RATIO ANALYSIS" (up to 10 years)
18. "CONSENSUS RECOMMENDATIONS & EARNINGS ESTIMATES"
19. "RESEARCH NOTES & COMPANY NOTES": "updates on company news releases on earnings and other important financials"
20. "DEFINITIONS" glossary (Beta, CAGR, EBITDA, EPS, EV, FCF, P/E, PEG, ROE, ROIC, WACC and others)

STARS scale, quoted: 5-STARS "Total return is expected to outperform the total return of a relevant benchmark by a wide margin over the coming 12 months"; 3-STARS "expected to closely approximate the total return of a relevant benchmark"; 1-STARS "underperform ... by a wide margin ... with shares falling in price on an absolute basis." Benchmark: S&P 500 in North America.

Methodology PDF section headings: "CFRA Qualitative Research Methodology (STARS)", "Top-down Analysis", "Company-specific Analysis", "The Expectations Framework", "Valuation Framework", "Risk Mitigation", "STARS Ratings", "CFRA Quantitative Research Methodology", "Model Architecture", "Quintile Ratings", "Comparison Between Qualitative and Quantitative Methodologies", "Disclosure".

### 2b. Value Line

| URL | Status |
|---|---|
| https://investor.valueline.com/hubfs/Guides/1503516_Reading_VL_Report_WEB_2.7.17.pdf ("How to Read a Value Line Report", ©2017, Disney sample page) | fetched (PDF) |

Numbered items on the one-page report:

| Item | Field | Quoted definition |
|---|---|---|
| 1 | Ranks box: Timeliness, Safety, Technical, Beta | Timeliness: "projection of the expected price performance of a stock for the coming six to 12 months relative to our approximately 1,700 stock universe". Safety: "a measure of the total risk", from Financial Strength and Price Stability. Technical: "short term (three to six months) relative price change". All 1 (Highest) to 5 (Lowest). |
| 2 | Legends box | cash flow multiple, splits, options |
| 3 | "Cash Flow" line ("Value Line") | cash flow per share × analyst multiple, drawn over price |
| 4 | Relative Price Strength line | |
| 5 | Recent price | |
| 6 | P/E ratio | |
| 7 | Trailing P/E, Median P/E | |
| 8 | Relative P/E | |
| 9 | Dividend Yield | |
| 10 | Target Price Range (3 to 5 years) | "The width of the high-low range depends on the stock's Safety rank." |
| 11 | Price chart, monthly volume | |
| 12 | Statistical Array: estimates in bold italics | |
| 13 | Analyst's Commentary | "Many readers think our commentary (item 13) is the most important section of the page." "There are times when the raw numbers don't tell the full story." |
| 14 | Ratings box: Financial Strength (A++ to C), Stock's Price Stability (100 to 5), Price Growth Persistence, Earnings Predictability | |
| 15 | Footnotes | |
| 16 | Quarterly data, dividends | |
| 17 | Annual Rates of change | past 5 and 10 years, projected 3 to 5 years |
| 18 | Statistical Array: history up to 17 years | revenues, cash flow, EPS, dividends, capital spending, book value per share, shares, P/E, relative P/E, yield, sales, operating margin, depreciation, net profit, tax rate, net margin, working capital, long-term debt, equity, return on total capital, return on equity |
| 19 | Projections box (3 to 5 years) | "expected compound annual total returns" |

The sample page also shows "Institutional Decisions", "Options", and a "Current Position" balance-sheet block. The guide's suggested reading order is ranks (1), then commentary (13), then estimates (12), then growth rates (17), then target range (10, 19), then history (18).

---

## 3. Korean brokerage company reports

| URL | Report | Status |
|---|---|---|
| https://stock.pstatic.net/stock-research/company/57/20260708_company_304505000.pdf | 하나증권, 삼성전자, 2026-07-08, "기업분석_Company Memo" | fetched |
| https://stock.pstatic.net/stock-research/company/15/20260626_company_595731000.pdf | 대신증권, 삼성전자, 2026-06-25, "Issue & News" / "기업분석" | fetched |
| https://stock.pstatic.net/stock-research/company/16/20260707_company_593501000.pdf | 한화투자증권, 삼성전자, 2026-07-07, "기업분석" (2Q26 Review) | fetched |
| https://securities.miraeasset.com/bbs/download/2141786.pdf?attachmentId=2141786 | 미래에셋증권 "Mirae Asset Minutes" 2026.1.19, a weekly multi-company note | fetched |
| consensus.hankyung.com | — | not fetched (robots.txt `Disallow: /`) |
| hanaw.com, ls-sec.co.kr | — | not fetched (robots.txt disallows generic bots) |
| daishin.com | — | not fetched (request blocked) |

Robots note. `stock.pstatic.net` is Naver's file host. It is not finance.naver.com, and its robots.txt returns 404, so no rule applies. The PDFs are the brokers' own files. Two of the brokers restrict bots on their own sites: 하나 disallows everything on hanaw.com, and 한화 disallows its file viewer `/main/common/common_file/fileView.cmd`. If the caller wants to avoid even the CDN copies, drop rows 1 to 3 and keep only the 미래에셋 row, which comes from a host that allows bots.

Headings and fields seen, in page order:

**하나증권 (4 pages)**
- p1 left column: "BUY (유지)", "목표주가(12M)", "현재주가(7.07)", "Key Data" (KOSPI 지수, 52주 최고/최저, 시가총액, 시가총액비중, 발행주식수, 60일 평균 거래량, 60일 평균 거래대금, 외국인지분율, 주요주주 지분율), "Consensus Data" (매출액, 영업이익, 순이익, EPS, BPS for 2026/2027), "Stock Price" chart (주가 vs 상대지수), "Financial Data" (매출액, 영업이익, 세전이익, 순이익, EPS, 증감율, PER, PBR, EV/EBITDA, ROE, BPS, DPS for 2024 to 2027F), "Analyst"
- p1 right column: title "메모리 이익 체력 확인. 실적 상향 여력 충분", then bold sub-heads "2Q26 Review: 성과급 반영 감안하면 추정치 상회", "26년 하반기 및 2027년 추정치 상향 여력에 주목", "불확실성이 높아진 만큼 중요해지는 실적" (the last one restates 투자의견 and 목표주가)
- p2: "도표 1" quarterly results, "도표 2" estimate before/after revision. Sources noted as "자료: 삼성전자, 하나증권"
- p3: "추정 재무제표": "손익계산서", "대차대조표", "투자지표" (주당지표, 주가지표, 재무비율), "현금흐름표"
- p4: "투자의견 변동 내역 및 목표주가 괴리율" (날짜, 투자의견, 목표주가, 괴리율 평균 / 최고/최저), "Compliance Notice" (1% 지분 보유 여부, 외부 압력 없음, 제3자 사전 제공 없음, 애널리스트 보유 여부), "투자등급 관련사항 및 투자의견 비율공시" ("투자의견의 유효기간은 추천일 이후 12개월"; BUY "목표주가가 현주가 대비 15% 이상 상승 여력", Neutral, Reduce; 산업 Overweight/Neutral/Underweight; 비율 BUY 97.27% / Neutral 2.73% / Reduce 0.00%, 기준일 2026-07-05)

**대신증권**
- p1: "투자의견 BUY 매수, 유지", "6개월 목표주가", "현재주가 (26.06.24)", 업종, KOSPI, 시가총액, 시가총액비중, 자본금, 52주 최고/최저, 120일 평균거래대금, 외국인지분율, 주요주주, "주가수익률(%)" (절대수익률, 상대수익률 for 1M/3M/6M/12M), price chart "Relative to KOSPI". Body: "투자전략: 두렵지 않다" with numbered points "1. 견고해지는 이익의 성벽", "2. 자사주 매입과 주주환원 정책의 강화", "3. 베일에 가려진 기회". Point 3 opens with market worries ("시장에서는 ... 우려") before the counter-argument.
- "영업실적 및 주요 투자지표" (2023A to 2027F)
- "표 1. 실적 추이 및 전망", "그림 1~3" (DRAM/NAND ASP), HBM charts, "표 2. 주요가정"
- "재무제표": "포괄손익계산서", "재무상태표", "Valuation 지표", "재무비율" (성장성, 수익성, 안정성), "현금흐름표"
- "[Compliance Notice]" ("금융투자업규정 4-20조 1항5호사목"), "[투자의견 및 목표주가 변경 내용]" (제시일자, 투자의견, 목표주가, 괴리율(평균,%), 괴리율(최대/최소,%)), "투자의견 비율공시 및 투자등급관련사항" (Buy "향후 6개월간 시장수익률 대비 10%p 이상 주가 상승 예상", Marketperform, Underperform)

**한화투자증권**
- p1: "Buy(유지)", "목표주가 580,000원, 현재 주가(07/06): 318,000원", Analyst / RA, headline "2Q26 Review: ...", sub-head "완벽해지는 반도체 사업부"
- "[ Compliance Notice ]" (공표일), "[ 삼성전자 주가와 목표주가 추이 ]", "[ 투자의견 변동 내역 ]", "[ 목표주가 변동 내역별 괴리율 ]" (평균주가 대비, 최고(최저)주가 대비), "[ 종목 투자등급 ]" (Buy "향후 1 년간 +15% 이상의 절대수익률", Hold -15 to +15%, Sell), "[ 산업 투자의견 ]" (Positive/Neutral/Negative), "[ 당사 조사분석자료의 투자등급 부여 비중 ]" (매수 96.3%, 중립 3.7%, 매도 0.0%)

**미래에셋 Minutes (weekly)**: "Top Stories", "Top Picks 기업" (+신규 / -제외), "투자전략 아이디어", per-sector tables (구분, 담당자, 종목명, 투자의견, 현재 주가, TP, vs. TP, 수익률), and "Compliance" with "투자의견 및 목표주가 변동추이" and 괴리율.

How this compares with the structure the brief expected:

| Expected heading | Seen? |
|---|---|
| 투자의견 | yes, all four |
| 목표주가 (with horizon: 12M or 6개월) | yes, all four |
| 투자포인트 | not as a heading in the three company notes. The argument runs as headline plus 2 to 4 bold sub-heads (하나) or numbered points under "투자전략" (대신). The word "투자포인트" appears only inside the 미래에셋 weekly. |
| 실적 전망 | yes, as tables ("영업실적 및 주요 투자지표", "Consensus Data", "도표/표") |
| 밸류에이션 | yes, as a table ("Valuation 지표", "투자지표") rather than a narrative section in these notes |
| 리스크 | no separate risk section in any of the three. Risks appear inside the text (대신 point 3: "시장의 우려는 합리적이라 생각") |
| 재무제표 요약 | yes, a full page of 손익/재무상태/현금흐름 in 하나 and 대신 |
| 컴플라이언스 노트 | yes, all four |
| 투자등급 및 괴리율 | yes, all four, with ratio disclosure (매수 96 to 97%) |

Caveat: all three company documents are results notes, not coverage initiations. An initiation report may carry 투자포인트 and 리스크 headings. That was not checked (not fetched).

---

## 4. SEC: Analyzing Analyst Recommendations

| URL | Status |
|---|---|
| https://www.sec.gov/about/reports-publications/investor-publications/analyzing-analyst-recommendations | fetched via WebFetch (curl got 403). Dated "Aug. 29, 2010", "Last Reviewed or Updated" Aug. 30, 2010 |
| https://www.investor.gov/introduction-investing/investing-basics/glossary/analyst-research-reports | not fetched (WebFetch 403; curl 200 but the body is rendered by script and holds no entry text) |

Section headings: "Who Analysts Are and Who They Work for", "Potential Conflicts of Interest", "Disclosure and Recent Rule Changes", "What Conflicts May Mean to You", "Uncovering Conflicts" (sub-heads "Identify the Underwriter", "Research Ownership Interests", "Unlock the Mystery of "Lock-ups""), "How You Can Protect Yourself".

What readers are told to check, under "How You Can Protect Yourself" (WebFetch summary of the page):
1. Read all disclosures about the firm's and analysts' conflicts of interest, and review the types of ratings the firm has issued.
2. Review the company's financial reports on EDGAR.
3. Check whether a lock-up period is about to expire.
4. Check whether the analyst's firm underwrote a recent offering.
5. Research the company through independent sources.
6. Ask whether the investment suits your finances, goals, time horizon and risk tolerance. Never rely solely on an analyst's recommendation.

---

## 5. Fund decision documents with mandated items

### 5a. UCITS KIID: Commission Regulation (EU) No 583/2010

| URL | Status |
|---|---|
| https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32010R0583 | fetched |

Article 4 sets the order. Quoted section titles:
1. Title "Key investor information", with the fixed statement "This document provides you with key investor information about this fund. It is not marketing material. ..."
2. Identification of the UCITS and the management company
3. "Objectives and investment policy"
4. "Risk and reward profile": "a synthetic indicator, supplemented by: (a) a narrative explanation of the indicator and its main limitations; (b) a narrative explanation of risks which are materially relevant ... and which are not adequately captured by the synthetic indicator." Required statements include "a statement that the lowest category does not mean a risk-free investment" and "a brief explanation as to why the UCITS is in a specific category". Annex I: "rank the fund on a scale from 1 to 7 on the basis of its volatility record", "No colours shall be used for distinguishing between items on the scale."
5. "Charges": a table as laid down in Annex II
6. "Past performance": "a bar chart covering the performance of the UCITS for the last 10 years", at most half a page, linear Y-axis
7. "Practical information" (depositary and others)
8. Authorisation statement
9. "This key investor information is accurate as at [the date of publication]"

Rules: Article 5 asks for language that is "clear, succinct and comprehensible", says "the use of jargon is avoided", and requires that "technical terms are avoided when everyday words can be used instead". Article 6: "shall not exceed two pages of A4-sized paper". Article 22: review "at least every twelve months".

### 5b. US summary prospectus: Form N-1A Items 2 to 8

| URL | Status |
|---|---|
| https://www.sec.gov/files/form-n-1a.pdf (marked "SEC 2052 (12/23)") | fetched via WebFetch, text extracted from the saved PDF |
| https://www.sec.gov/files/formn-1a.pdf | not fetched (403 by curl, 404 by WebFetch) |

General Instruction C.3(a): "disclose the information required by Items 2 through 8 in numerical order at the front of the prospectus. Do not precede these Items with any other Item except the Cover Page". Items 3 and 4 must be written "in plain English under rule 421(d)".

| Item | Title (quoted) | Required elements |
|---|---|---|
| 2 | "Risk/Return Summary: Investment Objectives/Goals" | "Disclose the Fund's investment objectives or goals." |
| 3 | "Risk/Return Summary: Fee Table" | "Fees and Expenses of the Fund"; "Shareholder Fees (fees paid directly from your investment)"; "Annual Fund Operating Expenses (expenses that you pay each year as a percentage of the value of your investment)"; "Example" (assumes $10,000 invested); "Portfolio Turnover" |
| 4 | "Risk/Return Summary: Investments, Risks, and Performance" | (a) "Principal Investment Strategies of the Fund"; (b)(1) "Narrative Risk Disclosure": "Unless the Fund is a Money Market Fund, disclose that loss of money is a risk of investing in the Fund"; (b)(2) "Risk/Return Bar Chart and Table": annual total returns for each of the last 10 calendar years, highest and lowest quarter, 1/5/10-year average annual returns against "a broad measure of market performance", plus "a statement to the effect that the Fund's past performance (before and after taxes) is not necessarily an indication of how the Fund will perform in the future" |
| 5 | "Management" | (a) "Investment Adviser(s)"; (b) portfolio managers |
| 6 | "Purchase and Sale of Fund Shares" | minimum investment; how to redeem |
| 7 | "Tax Information" | |
| 8 | "Financial Intermediary Compensation" | statement headed "Payments to Broker-Dealers and Other Financial Intermediaries" |

### 5c. Korea 간이투자설명서

| URL | Status |
|---|---|
| https://m.samsungfund.com/upload/core/2M5000-Aa.pdf (삼성GREAT CHINA증권자투자신탁 제1호[주식], 작성기준일 2026.11.17) | fetched (robots allows all) |
| https://m.samsungfund.com/upload/core/2ETFU4-Aa.pdf (삼성KODEX 미국우주항공증권상장지수투자신탁[주식], 작성기준일 2026.02.09) | fetched (first page read) |
| https://www.law.go.kr/법령/자본시장과금융투자업에관한법률시행령/제134조 | not fetched (the page loaded but the article body was empty) |
| 금감원 / 금융투자협회 간이투자설명서 작성 기준 | not fetched (not found) |

So the legal list of items was not read. The items below are what two real documents show, in page order (2M5000-Aa):
1. "<간이투자설명서>" title, "(작성기준일 : ...)", fund name and "펀드 코드"
2. "투자 위험 등급": a 6-level scale "1 매우 높은 위험 / 2 높은 위험 / 3 다소 높은 위험 / 4 보통 위험 / 5 낮은 위험 / 6 매우 낮은 위험", the fund's grade ("2등급(높은위험)"), and the reason ("일간 수익률의 최대손실예상액을 감안하여 2등급으로 분류"; the ETF uses "투자대상 자산의 종류 및 위험도를 감안하여"), plus "『예금자보호법』에 따라 보호되지 않는 실적배당상품", plus a one-paragraph list of the main risks
3. A note that this is a summary ("투자설명서의 내용 중 중요사항을 발췌·요약한 핵심정보")
4. "[요약정보]"
5. "투자목적 및 투자전략"
6. "분류" (투자신탁, 주식형, 개방형, 추가형, 종류형, 모자형)
7. "투자비용": per class 판매수수료, 총보수, 판매보수, "동종유형 총보수", 총보수ㆍ비용, and "1,000만원 투자시 투자자가 부담하는 투자기간별 총보수ㆍ비용 예시" for 1/2/3/5/10 years (assumes 5% annual return)
8. "투자실적 추이(연평균 수익률)": 최근 1년/2년/3년/5년/설정일이후 against "비교지수", plus "수익률 변동성(%)". Footnote: "변동성이 높을수록 수익률 등락이 빈번해 펀드의 손실위험이 높다는 것을 의미합니다."
9. "운용전문인력": name, 운용현황, 동종집합투자기구 연평균 수익률, 운용경력년수
10. "투자자 유의사항": 예금자보호 없음, 금융위 미보증, 투자성향 적합성, "과거의 투자실적이 장래에도 실현된다는 보장은 없습니다", 소규모펀드 warning
11. "주요투자위험" table (구분 / 투자위험의 주요내용: e.g. 환율변동위험, 국가위험, 외국세법에 의한 위험)
12. "매입 방법", "환매 방법", "환매수수료", "기준가" (산정방법, 공시장소), "과세", "전환절차"
13. "집합투자업자", "모집기간", "효력발생일", "존속기간", "판매회사", "참조", "집합투자기구 종류(Class)" table

---

## 6. Retail-facing stock summary pages from an exchange or regulator

| URL | Status |
|---|---|
| KRX 정보데이터시스템 전종목 기본정보 (`data.krx.co.kr`, bld `MDCSTAT01901`) | not fetched. The data endpoint answered `LOGOUT` (HTTP 400), so login is now required. No login was attempted. |
| https://www.data.go.kr/data/15094808/openapi.do?format=md (금융위원회_주식시세정보, 일간, 무료, 수정일 2026-12-17) | fetched. The spec page lists request filters, which name the fields: 기준일자, 단축코드, ISIN코드, 종목명, 시장구분, 대비, 등락률, 거래량, 거래대금, 상장주식수, 시가총액. The output table on the page shows only header/body. A key is needed to call the API, and none was used. |
| https://www.investor.gov/introduction-investing/investing-basics/investment-products/stocks ("Stocks - FAQs") | fetched |

Investor.gov "Stocks - FAQs" headings: "What are stocks?", "What kinds of stocks are there?" (Common, Preferred; Growth stocks, Income stocks, Value stocks, Blue-chip stocks; large-cap / mid-cap / small-cap / microcap / penny stocks), "What are the benefits and risks of stocks?", "How to buy and sell stocks", "Understanding fees", "Avoiding fraud". Risk wording worth noting: "Large company stocks as a group, for example, have lost money on average about one out of every three years." and "you can lose money you invest in stocks."

---

## Cross-reference: elements that recur across sources

| Element | Morningstar | CFRA | Value Line | KR broker | KIID | N-1A | 간이투자설명서 |
|---|---|---|---|---|---|---|---|
| One headline rating on a fixed scale | stars 1-5 | STARS 1-5 | Timeliness 1-5 | BUY/Hold/Sell | SRRI 1-7 | — | 위험등급 1-6 |
| Separate risk scale | Uncertainty | Qualitative Risk Assessment | Safety 1-5 | — | (same SRRI) | — | (same 등급) |
| Value or target with horizon | Fair value (~3 yr) | 12-month target | 3-5 yr range | 목표주가 6M/12M | — | — | — |
| Bull and bear or catalysts and risks | Bulls/Bears, bull/bear case | "catalysts and risks" | Commentary | inside text | narrative risk | principal risks | 주요투자위험 |
| Multi-year financial table | yes | yes (10 yr) | yes (up to 17 yr) | yes (3A+2F) | — | — | — |
| Past performance vs benchmark | — | price chart | Relative Price Strength | 상대수익률, 상대지수 | 10-yr bar chart | 10-yr bar chart + index | 1/2/3/5 yr vs 비교지수 |
| Cost to investor | — | — | — | — | Charges | Fee table + Example | 투자비용 + 1,000만원 예시 |
| Rating definitions and history | yes | yes | yes | 투자등급, 괴리율, 비율공시 | — | — | — |
| Date / as-of | — | DATE OF REPORT | — | 작성일, 현재주가(date) | "accurate as at" | — | 작성기준일 |
| Conflicts disclosure | footer | — | — | Compliance Notice | — | Item 8 | — |
