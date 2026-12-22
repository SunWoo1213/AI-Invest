# D. How publishers serve two reader levels from one analysis

Fetched 2026-12-22 with WebFetch/WebSearch. Anything not fetched today is marked "unverified (memory)". Quotes are at most one short sentence per page.

Goal of this note: the AI-Invest report needs a layperson level and an expert level written from the same computed facts. This note records how real publishers do that and what they say about keeping the levels consistent.

## Summary table

| # | Publisher | Levels and URLs | Common between levels | What differs | Separate texts or layers | Consistency mechanism |
|---|---|---|---|---|---|---|
| 1 | Bank of England (Inflation Report 2017-2019) | L1 icon announcement; L2 Visual Summary `bankofengland.co.uk/inflation-report/2018/may-2018/visual-summary`; L3 full report with technical "Monetary Policy Summary". Design and test: BoE Staff Working Paper 2018 "Enhancing central bank communications with behavioural insights" (`.../working-paper/2018/enhancing-central-bank-communications-with-behavioural-insights.pdf`) | Same decision, same headline numbers (Bank Rate 0.5%, 2% target, inflation path) | Visual Summary: Flesch-Kincaid grade 7.3 vs 15.3; 1069 vs 879 words (plain was longer); icons, £100 savings examples, "you" address; only headline figures | Separate texts, published together, each linking down to the next | Same release, same institution; the plain layer is a summary of the report's main messages. No written consistency rule found |
| 2 | Bank of England (current Monetary Policy Report) | Monetary Policy Summary + Overview + chapters on one page `bankofengland.co.uk/monetary-policy-report/2025/november-2025`; plain explainer "Our latest decision explained" `bankofengland.co.uk/monetary-policy/the-interest-rate-bank-rate` | Rate decision, vote, CPI and target | Explainer defines "interest", uses a £100 example, few numbers (4%, 3.6%, 2%); report has projections, footnotes, "output gap" etc. | Summary-plus-full layers in one document, plus a separate evergreen explainer page | Same release; explainer links to Summary and Minutes. No visual summary found on the 2025 page (fetch read 100k of 921k chars) |
| 3 | European Central Bank | "Our monetary policy statement at a glance" `ecb.europa.eu/press/press_conference/visual-mps/2025/html/mopo_statement_explained_september.en.html`; full monetary policy statement and press release; Economic Bulletin; Explainers `ecb.europa.eu/ecb-and-you/explainers/html/index.en.html` (with `tell-me` and `tell-me-more` URL paths) | Same decision and same September 2025 staff projections | At a glance: ~250 words, Q-and-A headings ("What did we decide?"), numbers only in two charts, only "2%" in text, "Not an expert?" box | Separate texts, same release, link to the full statement | Written policy: the 2025 strategy statement commits to "layered and visualised versions of monetary policy communication geared towards the wider public". Consistency is by being produced with the decision, not by a stated rule |
| 4 | IMF | WEO Oct 2026 page `imf.org/en/Publications/WEO/Issues/2026/10/13/world-economic-outlook-october-2026` lists 3 blogs tied to chapters, e.g. `imf.org/en/blogs/articles/2026/10/06/blog-targeted-support-not-subsidies-can-best-protect-people-when-inflation-surges` | Same finding (targeted transfers beat price suppression) and same headline multiples | Blog ~600-700 words, 6-7 numbers, no charts, no methods, no uncertainty ranges, firm policy voice | Separate texts; blog cites "an analytical chapter" and links to the WEO page | Same institution, same release week; blog authors not stated as chapter authors. No consistency rule found |
| 5 | Cochrane (systematic reviews) | Plain language summary (PLS) vs Abstract vs full review. Handbook Ch. III `cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-iii`; PLS template `.../template-writing-cochrane-plain-language-summary.docx` | Same main results ("those presented in the summary of findings table(s) and the Abstract"), same question, same limitations | PLS: 400-850 words, 2-3 Key messages bullets read first, fixed headings (What did we want to find out / do / find / limitations / how up to date); no summary statistics, no confidence intervals, no "low-certainty evidence" jargon | Separate text inside the same review record | Explicit rule (Handbook III.3): reporting of objectives, outcomes, results, caveats and conclusions must be consistent across main text, abstract and summaries incl. PLS. Template ties PLS results to the SoF table and Abstract. Certainty mapped to plain words (moderate "probably", low "may", very low "very uncertain"): unverified (memory), guidance PDF redirected |
| 6 | eLife | eLife digest under the abstract. Guide `elifesciences.org/inside-elife/85518309/plain-language-summaries-how-to-write-an-elife-digest` | Same paper's findings | Digest: 4 parts with word caps 150/75/100/75, sentences under 35 words, at most 3 acronyms, no hype | Separate text placed directly under the abstract (same page) | Written by eLife Features editors from author answers; authors must check the digest before publication |
| 7 | Simple English Wikipedia | Guideline `simple.wikipedia.org/wiki/Wikipedia:How_to_write_Simple_English_pages`; pair `simple.wikipedia.org/wiki/Inflation` (~600 words) vs `en.wikipedia.org/wiki/Inflation` (10 sections, 80+ refs) | Topic only | Vocabulary (start from Basic English 850), one subordinate clause max, active voice; often 25-50% more words than EN version | Fully separate texts, separate communities | None enforced. Copying EN without simplifying is forbidden; nothing keeps facts in sync. Its own Sun example shows the rewrite also corrected the science |
| 8 | Nielsen Norman Group (UX) | Progressive disclosure `nngroup.com/articles/progressive-disclosure/`; Inverted pyramid `nngroup.com/articles/inverted-pyramid/` | One interface / one article | First layer holds what most users need; advanced in second layer; more than two levels usually hurts usability | Layers of one artifact | Design rule, not a consistency rule: choose layer 1 by task analysis and frequency of use |
| 9 | EU data-protection regulators (Article 29 WP, WP260 rev.01, transparency guidelines) | Layered privacy notice, para 30 (PDF via `dataprotection.ro/servlet/ViewDocument?id=1443`; EDPB link 404) | Same processing facts | First layer: what has the most impact and what could surprise the reader; detail in lower layers | Layers of one notice | Explicit: "It is important that the information contained within the different layers of a layered notice is consistent" and the layers must not conflict |
| 10 | Korean fund disclosure (FSS) | 핵심설명서 / 간이투자설명서 / 투자설명서; FSS plan reported by Dailian 2025-12-21 `dailian.co.kr/news/view/1588711/` | Same fund | Three lengths of the same product facts | Three separate documents | Negative case: FSS found items duplicated and scattered across the three and terms not matching, plus jargon despite a plain-term rule; it is merging them into one 통합 핵심설명서 and commissioning term simplification. Later reports (searched, not fetched): FSC/FSS 2026-12 guideline puts loss structure and risks first |
| 11 | Toss Securities research center | Full reports on the website, summary version in the MTS app. Bizwatch 2024-09-23 `news.bizwatch.co.kr/article/market/2024/09/23/0002` | Same report | App summary vs full report; retail target unlike institutional-sales research | Separate texts (summary derived from report) | Same research team (3 analysts). How the summary is kept consistent is not stated |
| 12 | Reuters / LSEG Super Summaries | Factsheet PDF `lseg.com/.../lda-reuters-super-summaries-factsheet.pdf` | Earnings facts from LSEG data plus Reuters reporting | Fixed six sections: headline, overview, outlook, result drivers, key details, analyst coverage | Separate AI-assisted format alongside full Reuters reporting | Every item overseen by Reuters journalists and editors before publication; AI role disclosed. Closest to AI-Invest's setting (machine-drafted text over structured financial data) |

## Notes per source

### 1. Bank of England Visual Summary and the 2018 working paper (fetched, PDF text extracted)
- Paper describes a "three-layered Inflation Report" launched November 2017: layer 1 a shareable icon announcement, layer 2 the Visual Summary in plain English with icons and charts, layer 3 the full report with its technical Monetary Policy Summary.
- Readability table (Table 1): Monetary Policy Summary 879 words, Flesch-Kincaid 15.26; Visual Summary 1069 words, FK 7.34; a reduced-text version 535 words, FK 6.18.
- Result: Visual Summary raised average comprehension 25% vs the Monetary Policy Summary; a "relatable" version (more "you"/"us", personal examples) raised it 42%; cutting words alone gave no significant gain over the Visual Summary.
- Lesson for AI-Invest: the plain level was longer, not shorter. Relatability beat brevity.
- Visual Summary page (May 2018): "In a nutshell" with four icon headlines, £100 savings examples, expandable charts, links to every report chapter. Quote: "Higher interest rates might seem a bad thing, especially if you have a lot of debt."

### 2. Bank of England today
- November 2025 MPR page: Monetary Policy Summary, then Overview with "Key policy judgement" subsections, then numbered chapters with charts and footnotes. Quote: "CPI inflation is judged to have peaked."
- "Our latest decision explained" explainer: plain definitions, £100 at 1% becomes £101, a video. Quote: "Interest is what you pay for borrowing money and what banks pay you for saving money with them."
- I did not confirm whether the visual summary still exists (search found only 2017-2019 editions).

### 3. ECB
- At a glance (Sept 2025): Q-and-A sections, ~250 words, numbers in charts only. Quote: "We did this because inflation is set to stabilise at around our 2% target."
- Strategy statement 2025, paragraph 11: main products (monetary policy statement, press conference, Economic Bulletin, account) are complemented by "layered and visualised versions of monetary policy communication geared towards the wider public".
- Explainers index: "Our explainers translate complex topics into plain language". URL paths `tell-me` vs `tell-me-more` suggest short and long versions; the page does not say so.

### 4. IMF
- WEO October 2026 page lists a main blog plus one blog per analytical chapter (chapter 2 and chapter 3). Blog drops methods, model structure and uncertainty ranges; keeps the headline multiples. Blog quote: "Lower-income families face significantly higher inflation than wealthier households".

### 5. Cochrane
- Handbook Chapter III, III.3: "Review authors should ensure that reporting of objectives, outcomes, results, caveats, and conclusions is consistent" across main text, tables, abstract, summary of findings table and PLS. PLS section: overall messages "should be consistent with the conclusions in the full review."
- Template (docx, text extracted): fixed headings; 400-850 words; Key messages 2-3 bullets, must explain any technical term even if explained later, because "they might be the only part of the summary that some people read"; no recommendations; results = those in the SoF table and Abstract; do not report statistics or confidence intervals; do not use "risk of bias" or "low-certainty evidence".
- Unverified (memory): the full PLS guidance maps GRADE certainty to fixed phrases (high: plain statement; moderate: "probably"; low: "may"; very low: "we are very uncertain"). Both guidance PDFs redirected to a Cochrane landing page today.

### 6. eLife digest
- Features editors draft from author answers to four questions; authors check before publication. Quote: "You will always be asked to check the digest before it is published."

### 7. Simple English Wikipedia
- Quote: "Simple English is not shorter English, although it frequently has shorter sentences."
- No sync mechanism. The two articles on Inflation differ in content, not just wording (Simple mentions the 1923 German hyperinflation prices; English lead covers liquidity trap, open market operations).

### 8. NN/g
- Progressive disclosure quote: "Initially, show users only a few of the most important options." More than two levels usually has poor usability.
- Inverted pyramid: conclusion first, readers can stop anywhere and still get the main point; "supports all types of readers".

### 9. Article 29 WP transparency guidelines (WP260 rev.01, para 30, PDF text extracted)
- Layered notices resolve "the tension between completeness and understanding". First layer must hold the processing with the most impact and anything that could surprise. Consistency sentence quoted in the table.

### 10. Korean fund documents (FSS)
- Dailian quote: "금융감독원은 21일 소비자가 공모펀드를 보다 쉽고 정확하게 이해할 수 있도록 '통합 핵심설명서'를 마련하겠다고 밝혔다."
- The only source found that reports the failure mode of separately maintained levels: duplication, scattering, mismatched terms.

### 11. Toss Securities
- Quote: "전통적으로 증권사 리서치센터가 법인영업의 한 축으로 활용된 것과 달리 토스증권의 리서치센터는 개인투자자를 주요 타깃으로 삼았다는 점이 특징이다."
- Search snippets (not fetched) also mention 한국투자증권 "들려주는 리서치" (AI voice reading of report summaries) and 미래에셋 "리서치 인텔리전스 허브" (generative-AI translate/summarize/compare, 혁신금융서비스 designation, 2026-10). Unverified beyond the snippet.

### 12. Reuters Super Summaries (factsheet PDF, text extracted)
- "A hybrid of human and machine intelligence"; six fixed sections; human editorial oversight of every item; AI disclosure under Reuters Trust Principles.

## Patterns

- Most common: separate texts published in the same release from the same analysis (BoE 2017-19, ECB, IMF, Cochrane, eLife, Toss, Reuters). True single-text layering (one text with expandable depth) appears in UX and legal guidance (NN/g, WP29) and in the BoE summary-plus-full report. Fully independent texts with no link (Simple Wikipedia) is the outlier and the one with no consistency guarantee.
- The plain level is not a shortened expert level. BoE's plain layer had more words; Simple Wikipedia is 25-50% longer; Cochrane's PLS is 400-850 words. What gets removed is statistics, intervals, methods and jargon. What gets added is definitions and everyday examples.
- The plain level keeps the conclusion and the headline numbers and drops uncertainty arithmetic. Cochrane replaces intervals with fixed hedge words (memory) and still requires stating limitations in plain words.
- Fixed headings recur for the plain level (Cochrane template, eLife's four questions, ECB "What did we decide?", Reuters' six sections). Key messages go first and must stand alone.

## Explicit statements on consistency
1. Cochrane Handbook III.3: results, caveats and conclusions must be consistent across main text, abstract and PLS; PLS results are those in the summary of findings table and Abstract.
2. WP29 WP260 para 30: information in different layers must be consistent and must not conflict.
3. eLife: authors check every digest before publication.
4. Reuters: journalists and editors oversee every AI-assisted summary before publication.
5. FSS (negative): three separately maintained documents drifted into duplicated and mismatched content, so they are being merged.

## Fetch failures
- 403: axios.com/about, agu.org plain language summary page, stylemanual.gov.au, morningstar.com.
- Tool refused domain: investopedia.com, vox.com.
- 404: Cochrane news page on PLS guidance, EDPB copy of WP260 (got it from dataprotection.ro instead).
- Redirect to landing page: both Cochrane PLS guidance PDFs (training.cochrane.org, community.cochrane.org).
- JS-rendered, no content: Bank of Korea 통화신용정책보고서 list and the menu page (BoK 알기 쉬운 경제지표해설 exists per search snippet only; unverified).
- Not covered: Federal Reserve (MPR index has no plain version; no explainer fetched), Axios Smart Brevity structure (only axioshq "What's new / Why it matters first" confirmed), Reuters Factbox/Explainer format, AGU, Korean brokerage institutional note vs retail page pair.
