# Asset report and paywall

The asset detail page (`/detail/:ticker`) shows price, demo news, the stored AI report, and the discussion board. A PLUS or PRO user sees the latest stored report for the ticker. A FREE user sees the report section blurred under a paywall and the app never requests the report. A paid user on a ticker with no stored report sees a "not ready" card. Pages never trigger report generation.

## Sub-features

- `report-paid` PRO/PLUS sees the stored report body with a `Complete` badge.
- `report-paywall` FREE sees the paywall heading and a `요금제 보기` link, and no `/api/reports` request is made.
- `report-anonymous` a visitor without a token sees the login variant of the paywall.
- `report-missing` a paid user on `XAU` gets a 404 and the "not ready" card.
- `report-navigate` moving between assets inside the app shows each asset's own report state.

## How to get to it (user POV)

- Type or follow a link to `/detail/NVDA`.
- Header nav (`미국 주식`, `원자재`, ...) to a category page, then click an asset card heading.
- MyPage favorites chip link.

## Driving it with vai

Preconditions:

- Baseline from `README.md`. The NVDA report row exists; XAU has none.

```bash
OUT=$($V evidence asset-report)
```

- **Paid user reads the report.** Open NVDA as PRO. Run `$V browse --as pro --out "$OUT/paid" 'goto /detail/NVDA' 'expect-api GET /api/reports/NVDA 200' 'expect role=heading[name="AI 분석 리포트"]' 'expect text="VERIFY-SEED NVDA stored report body."' 'expect text="Complete"' 'expect-none role=heading[name="Plus 이상에서 AI 리포트를 볼 수 있습니다."]' 'shot report' 'aria report'`. The ARIA snapshot lists `paragraph: VERIFY-SEED NVDA stored report body.` under `heading "AI 분석 리포트"`.
- **FREE user hits the paywall.** Open NVDA as FREE. Run `$V browse --as free --out "$OUT/free" 'goto /detail/NVDA' 'expect role=heading[name="Plus 이상에서 AI 리포트를 볼 수 있습니다."]' 'expect role=link[name="요금제 보기"]' 'expect-no-api GET /api/reports/' 'expect-none text="VERIFY-SEED NVDA stored report body."' 'shot paywall' 'aria paywall'`. The paywall shows and `network.jsonl` has no `/api/reports` line.
- **Anonymous visitor.** Run `$V browse --out "$OUT/anon" 'goto /detail/NVDA' 'expect role=heading[name="로그인 후 구독 권한을 확인합니다."]' 'expect section:has(h2:text-is("AI 분석 리포트")) >> role=link[name="로그인"]' 'expect-no-api GET /api/reports/' 'shot anon'`. The header also has a `로그인` link, so the paywall's link is scoped to the report section.
- **Missing report and in-app navigation.** As PRO, go NVDA, then Commodities, Gold, US stocks, NVIDIA. Run `$V browse --as pro --out "$OUT/navigate" 'goto /detail/NVDA' 'expect text="VERIFY-SEED NVDA stored report body."' 'click role=link[name="원자재"]' 'click role=heading[name="Gold"]' 'expect role=heading[name="Gold(XAU)"]' 'expect-api GET /api/reports/XAU 404' 'expect text="The scheduled AI report is not ready yet."' 'shot xau-not-ready' 'click role=link[name="미국 주식"]' 'click role=heading[name="NVIDIA"]' 'expect role=heading[name="NVIDIA(NVDA)"]' 'expect text="VERIFY-SEED NVDA stored report body."' 'shot back-on-nvda'`. Each asset shows its own state.
- **Proof.** `$V db --out "$OUT" --name reports "SELECT r.id, a.ticker, r.quality_status FROM ai_reports r JOIN assets a ON a.id=r.asset_id"` shows exactly one NVDA row. No row was added by viewing.

## Gotchas

- The paywall overlays a blurred `ReportCard`. For FREE the card renders the "No stored AI report" placeholder under the blur, so assert the paywall heading and `expect-no-api`, not just the missing body text.
- `report-navigate` through a category page remounts the detail component, so it passes today. The audit's F-02 bug ("not ready" on NVDA after NVDA, XAU, AAPL, NVDA) needs detail-to-detail navigation without leaving the route (`docs/architecture/FEATURE_AUDIT_2026-12-19.md` section 11). No seeded user path does that yet. Do not count this journey as proof that F-02 is fixed.
- Demo prices are fake (`Gold` shows about `$490.68`) and every asset carries the `거시 지표` badge because demo market cap is 0. Expected under `MARKET_LIVE_TICKERS=VERIFY_NONE`.
- The report header text `AI Research Report`, `Complete`, and the "not ready" sentence are English in the app. Assert them as written.
- `/api/reports/{ticker}` is case-sensitive. `/detail/nvda` gets a 404.
