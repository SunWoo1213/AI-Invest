# Report targets after the Korea-focused turn, and publication timing (2026-12-22)

Goal: give the owner the evidence to choose which assets get AI reports (daily note / base report) and when to publish. Not a decision. Repository unchanged.

Labels: **measured** = counted today from a keyless public page (raw files in `raw/`); **doc** = a repo document line; **page** = source's own page fetched today; **inferred** = reasoning, not checked.

Method notes
- Keyless requests today: DART search 21 + DART day lists 9 + robots 1 + todayRSS 1, data.go.kr pages 4, Treasury pages 3 (one 404), BOK RSS 4, Fed RSS 1. User-Agent `research-client/1.0`, 40 s timeouts, 2 s between DART requests. No keys, no logins, no ECOS sample key. Nothing hung.
- DART counting: `https://dart.fss.or.kr/dsab007/detailSearch.ax` (robots.txt does not disallow `/dsab007/`; it disallows `/dsaf001/main.do`, `/report/viewer.do`, which were not requested). Window 2026-09-22..2026-12-22, `finalReport=recent`, restricted by corp code. Parsed rows equalled the site's total for all 10 companies. Script: `scripts/dart_count.py`, output `dart_counts.json`. Filer names were not recorded in this file.
- Business days in the window: 62. Weekdays minus 09-24, 09-25, 10-05, 10-09; each of those four had 0 KOSPI-market filings on DART's day list (measured), against 112 on 09-28.
- "company disclosure" = every filing except the three ownership types (임원ㆍ주요주주특정증권등소유상황보고서, 주식등의대량보유상황보고서, 최대주주등소유주식변동신고서). It still includes routine items (대규모기업집단현황공시, 특수관계인 거래, 공정거래자율준수프로그램), so it overstates "news".

## 1. Catalogue count (`backend/app/services/market_service.py:32-94`, 34 assets)

| group | assets | after Korea-focus |
|---|---|---|
| official daily price, public-display terms confirmed (KOGL type 1, page today) | 10 KR stocks, KOSPI, KOSDAQ, XAU (KRW, KRX gold) | 13 |
| official daily price, reuse terms not confirmed | DGS3MO, DGS10 (Treasury XML, "재사용 문구를 찾지 못함" `report-format-and-inputs-research-2026-12-22.md:460`), KTB_1Y/10Y/30Y and USDKRW (ECOS, "이용 조건 미확인" `:462`, plan `:368`) | 6 |
| non-official, conditioned | BTC-USD, ETH-USD (CoinGecko, "Powered by CoinGecko"; clear commercial licence from Basic $35/mo, `report-format...:468`) | 2 |
| no daily source found | XAG (`data-sources-research-2026-12-21.md:162`) | 1 |
| dropped | 10 US stocks, ^GSPC, ^IXIC | 12 |

So 19 official (13 with confirmed display terms), 2 conditioned, 1 none. Matches `data-sources-research-2026-12-21.md:160` (19 official).

Current report targets: `REPORT_SCHEDULER_TARGET_TICKERS = "DGS10,XAU,BTC-USD,NVDA,005930.KS"` (`backend/app/core/config.py:137`), catalogue `ai_service.py:35-41`. NVDA leaves under the Korea-focus. The `assets` table (`models.py:84-100`) has only id, category, ticker, name.

## 2. Same-day material: DART, measured

| company | filings in window | business days with any filing / 62 | days with a company disclosure / 62 | last 20 business days: any / company |
|---|---|---|---|---|
| 삼성전자 | 145 | 34 | 11 | 11 / 4 |
| SK하이닉스 | 35 | 20 | 15 | 10 / 8 |
| LG에너지솔루션 | 20 | 14 | 13 | 5 / 5 |
| 삼성바이오로직스 | 67 | 25 | 15 | 5 / 3 |
| 현대자동차 | 32 | 16 | 15 | 5 / 5 |
| 기아 | 25 | 14 | 14 | 4 / 4 |
| 셀트리온 | 23 | 14 | 12 | 3 / 2 |
| POSCO홀딩스 | 17 | 12 | 11 | 3 / 3 |
| NAVER | 43 | 20 | 14 | 9 / 6 |
| KB금융 | 34 | 21 | 18 | 4 / 4 |

Reading: company disclosures land on 11-18 of 62 business days (18-29%) for every company. Samsung's high "any" count is mostly insider ownership reports (many directors filing in early December). Typical company-disclosure types seen: 영업(잠정)실적, 기업설명회개최, 주요사항보고서, 자기주식 취득/처분, 타법인주식취득, 조회공시 답변, 풍문 해명, 단일판매ㆍ공급계약, 분기보고서.

Time of day (DART KOSPI day list, measured): 2026-12-21, 179 filings: 5 before 09:00, 79 during 09:00-15:30, 92 at 15:30-18:00, 3 after 18:00 (last 19:08). 2026-12-18, first 200 of 216: 79 / 110 / 11 (last 18:35). Most of a day's filings are in by 18:00-19:00 KST on that day.

## 3. Same-day material: institutions, measured or doc

| source | measured | KST time of day |
|---|---|---|
| BOK 보도자료(전체) RSS `B0000552` | 100 items 09-16..12-22; 53 of 62 business days had one. Many are not market-moving (awards, statistics calendars) | 12:00 most common (40/100), 06:00 (16/100, statistics), then 14:00-17:00 |
| BOK 보도자료(통화정책) RSS `P0000559` | 8 of 62 business days | 10:00-16:00 |
| Fed `press_all.xml` | 20 items 11-12..12-21; 14 of 29 KST business days (US/KR calendars differ; approximate) | RSS timestamps map to 15:00-21:00 KST; real release times not checked |
| Fed speeches, BEA, Treasury press | doc: 3/week, 1/week, ~10/week (Treasury reuse not established) `report-format...:400-408` | — |
| Samsung newsroom | doc: 12/week, "변형, 임의 가공 후 배포는 허용되지 않습니다" → title+link only `sources.md:126` | — |
| Gold, BTC, ETH | doc: no gold-specific clean source; BTC: SEC crypto ~1 per 2 weeks, Bitcoin Core rare, Optech weekly `sources.md:151-152`; ETH not researched | — |

## 4. Candidate table

Price arrival times are for close of KST business day D (winter). "Note material" = how often a daily note would have new official material beyond prices.

| candidate | price source, display terms | D's value available (KST) | same-day official material | base report from official data | missing / unverified | note material |
|---|---|---|---|---|---|---|
| 삼성전자 | data.go.kr 주식시세 V3, KOGL 1 (page today; `data-sources-research...:132`) | D+1 after 13:00 (page today) | DART 11/62 company days, 34/62 any (measured); newsroom title+link | DART financials, dividends, holdings (key; unverified); price history | DART key; DART reuse silent; newsroom no-modification | some days (most days if insider reports count) |
| SK하이닉스 | same | same | DART 15/62, 8 of last 20 (measured) | same | same; newsroom not clean `sources.md:127` | some days |
| KB금융 | same | same | DART 18/62 (measured) | same | same | some days |
| other 7 KR stocks | same | same | DART 11-15/62 (measured) | same | same | some days |
| KOSPI | data.go.kr 지수시세 V3, KOGL 1 (page today); or ECOS 802Y001 (terms unverified) | D+1 after 13:00 | market-wide: BOK press 53/62 days (measured), DART whole market | index history only; no fundamentals | which index names in API need key | most days, but mostly indirect |
| KOSDAQ | same | same | same | same | same | most days, indirect |
| KTB 1Y/10Y/30Y | ECOS 817Y002, terms unverified | D evening: D's value seen at 22:00 same day (one observation, `pr-daily-collection-design...:32`) | BOK monetary press 8/62 days; BOK all press 53/62 | ECOS curve, base rate (P0000559: 3.25 on 2026-11-26, `report-format...:197`), computed spreads | ECOS terms, ECOS publish time | some days (rate-specific) |
| US 10Y, 3M | Treasury XML, reuse wording not found | "usually available ... by 6:00 PM Eastern Time" (page today) = D+1 08:00 (winter) / 07:00 (summer) | Fed press 14/29 days (measured), speeches, BEA | nominal/real curve, BEI computed, NY Fed EFFR, FOMC table | Treasury reuse terms | most days (`sources.md:150`) |
| USD/KRW | ECOS 731Y001, terms unverified (ECB ref rate alternative, cite ECB) | D evening (one observation) | indirect: BOK, Fed; BOK monthly FX report | ECOS history | ECOS terms | some days, indirect |
| Gold (KRX, KRW) | data.go.kr 일반상품 V3, KOGL 1 (page today) | D+1 after 13:00 | none gold-specific; BOK "국내 생산 금 거래 실시" 12-14 was a rare one (measured) | price history; CFTC COT weekly (terms unverified) | per-gram unit not stated | rarely |
| Bitcoin | CoinGecko, not official, attribution | UTC midnight close = D+1 09:00 | SEC crypto ~1 per 2 weeks | supply, dominance (CoinGecko), not official | Demo commercial scope; weekend rule | rarely |
| Ethereum | CoinGecko | same | not researched | same | same | rarely (inferred) |
| KR-listed US-index ETFs (e.g. TIGER/KODEX 미국S&P500) | data.go.kr 증권상품시세 V3 (ETF), KOGL 1 (page today) | D+1 after 13:00 | none clean (KIND blocks automation; US index news not clean) | price history | whether a given ETF is in the API needs key (inferred: all KRX ETFs) | rarely |
| Silver | none | — | — | — | — | not a candidate |

Price-only (no report), from the table: silver (no price at all, remove or mark 자료 없음), gold, Bitcoin, Ethereum, US-index ETFs, KOSDAQ and the short/long KTB tenors if folded into a market note, US 3M.

## 5. Suggested starting set (suggestion, not a decision)

Daily note + occasional base report:
1. 삼성전자. Continuity with stored reports; most filings; DART base data.
2. SK하이닉스. Highest recent company-disclosure rate (8 of last 20 business days).
3. A Korea market note covering KOSPI + 국고채 10Y + USD/KRW in one piece. This is the BOK 「일일 금융·외환시장 동향」 order (주가 → 금리 → 환율, `writing-F-daily-notes.md:19-20`). One note draws on BOK press (53/62 days) instead of three thin ones.
4. US 10Y (DGS10). Fed material most days; already a target.

Reasons for keeping it small: stage 0 and stage 5 need measured pass rates per note before scaling (`report-pipeline-rebuild-plan-2026-12-22.md:318,323`). Next to add: KB금융 (18/62), NAVER. Everything else price-only at first.

User's answer to question 6 (write a short note with "오늘 확인된 발표가 없습니다") means the "some days" assets will often produce price-plus-no-announcement notes: about 3 of 4 business days for a single KR stock (measured 18-29% company-disclosure days).

## 6. Timing

Collection cron: 08:00, 13:30, 19:00 KST (`pr-daily-collection-design-2026-12-21.md:272`).

One business day D (Tue), winter:

| KST | event |
|---|---|
| D 09:00-15:30 | KRX session. ~45% of KOSPI-market filings (measured) |
| D 12:00 | most common BOK press time (measured) |
| D 15:30-18:00 | ~50% of filings (measured) |
| D 19:00 | cron. Almost all of D's DART filings are in |
| D ~22:00 | ECOS KTB and USD/KRW for D seen (one observation) |
| D+1 08:00 | Treasury D posted "usually by 6:00 PM ET" = 08:00 KST. The 08:00 cron races it; 13:30 is safe |
| D+1 09:00 | CoinGecko D close; KRX opens on D+1 |
| D+1 13:00+ | data.go.kr D prices (stocks, indices, gold, ETFs). Friday's arrive Monday; a Monday holiday pushes further |
| D+1 13:30 | cron. First moment every input for D exists. Earliest generation of D's notes |

Plan's claim (`report-pipeline-rebuild-plan-2026-12-22.md:229`) verified on all four data.go.kr pages today: "데이터 갱신은 기준일자로부터 영업일 하루 뒤 오후 1시 이후에 업데이트됩니다. 예를 들어, 금요일 데이터는 차주 월요일에 제공됩니다." The real arrival time has not been measured (needs key, `backend/scripts/probe_data_go.py`).

Real publishers (`writing-F-daily-notes.md`): MTN 마감시황 15:45 (`:108`) and 한경유레카 장마감 브리핑 15:40 (`:124`) on the same day; KB 장마감코멘트 same day, time not stated (`:54-68`); Kiwoom pre-open with "한국 오전 6시 30분 기준" (`:102`); BOK daily states "17시 기준" (`:23`). They have intraday feeds; this project cannot publish D on D.

| schedule | when D's note appears | pros | cons |
|---|---|---|---|
| 1. publish when it passes | D+1 ~13:30 onward, varies | earliest | unpredictable time; assets appear one by one; KRX already trading D+1; no buffer to keep retrying |
| 2. generate on arrival, hold, publish at fixed time (e.g. D+1 17:00-18:00) | fixed, after D+1 close | predictable; 3-4 h retry window fits the user's "keep trying"; all assets released together; same slot as real 장마감 notes | still one business day behind; needs a rule for notes that pass after the slot |
| 3. generate overnight, publish morning | D+2 ~07:30 for KR prices | readable before the open | 1.5-2 days behind; overnight retries have no human watching |

Possibly better than plain 2 (inferred): 2 with a late-publish rule. Publish at the fixed slot; a note that passes later is published when it passes, marked "늦게 게시", until the next day's batch. Pick the slot after measuring real data.go.kr arrival times for two weeks.

## 7. Unverified

ECOS terms and publish time; Treasury reuse wording; DART reuse (terms silent); DART API financials (key); data.go.kr real arrival time; which index/ETF items each data.go.kr API carries; KRX gold unit; Fed release times (RSS timestamps only); Ethereum material; whether "company disclosure" filings are newsworthy (count includes routine items); BOK "9/week" earlier figure vs today's 53/62-day count (different feeds); US/KR holiday mismatch for DGS10.
