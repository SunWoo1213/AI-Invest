# Asset report and paywall

The asset detail page (`/detail/:ticker`) shows price, demo news, the stored AI report, and the discussion board. A PLUS or PRO user sees the latest stored report for the ticker. A FREE user sees the report section blurred under a paywall and the app never requests the report. A paid user on a ticker with no stored report sees a "not ready" card. Pages never trigger report generation.

## Sub-features

- `report-paid` PRO/PLUS sees the stored report body with a `Complete` badge.
- `report-paywall` FREE sees the paywall heading and a `요금제 보기` link, and no `/api/reports` request is made.
- `report-anonymous` a visitor without a token sees the login variant of the paywall.
- `report-missing` a paid user on `000660.KS` gets a 404 and the "not ready" card.
- `report-navigate` moving between assets inside the app shows each asset's own report state.

## How to get to it (user POV)

- Type or follow a link to `/detail/005930.KS`.
- Header nav (`한국 주식`, `채권`, ...) to a category page, then click an asset card heading.
- MyPage favorites chip link.

## Driving it with vai

Preconditions:

- Baseline from `README.md`. The 005930.KS report row exists; 000660.KS has none.

```bash
OUT=$($V evidence asset-report)
```

- **Paid user reads the report.** Open Samsung Electronics as PRO. Run `$V browse --as pro --out "$OUT/paid" 'goto /detail/005930.KS' 'expect-api GET /api/reports/005930.KS 200' 'expect role=heading[name="AI 분석 리포트"]' 'expect text="VERIFY-SEED 005930.KS stored report body."' 'expect text="Complete"' 'expect-none role=heading[name="Plus 이상에서 AI 리포트를 볼 수 있습니다."]' 'shot report' 'aria report'`. The ARIA snapshot lists `paragraph: VERIFY-SEED 005930.KS stored report body.` under `heading "AI 분석 리포트"`.
- **FREE user hits the paywall.** Open Samsung Electronics as FREE. Run `$V browse --as free --out "$OUT/free" 'goto /detail/005930.KS' 'expect role=heading[name="Plus 이상에서 AI 리포트를 볼 수 있습니다."]' 'expect role=link[name="요금제 보기"]' 'expect-no-api GET /api/reports/' 'expect-none text="VERIFY-SEED 005930.KS stored report body."' 'shot paywall' 'aria paywall'`. The paywall shows and `network.jsonl` has no `/api/reports` line.
- **Anonymous visitor.** Run `$V browse --out "$OUT/anon" 'goto /detail/005930.KS' 'expect role=heading[name="로그인 후 구독 권한을 확인합니다."]' 'expect section:has(h2:text-is("AI 분석 리포트")) >> role=link[name="로그인"]' 'expect-no-api GET /api/reports/' 'shot anon'`. The header also has a `로그인` link, so the paywall's link is scoped to the report section.
- **Missing report and in-app navigation.** As PRO, go Samsung Electronics, then Korean stocks, SK Hynix, Korean stocks, Samsung Electronics. Run `$V browse --as pro --out "$OUT/navigate" 'goto /detail/005930.KS' 'expect text="VERIFY-SEED 005930.KS stored report body."' 'click role=link[name="한국 주식"]' 'click role=heading[name="SK Hynix"]' 'expect role=heading[name="SK Hynix(000660)"]' 'expect-api GET /api/reports/000660.KS 404' 'expect text="The scheduled AI report is not ready yet."' 'shot hynix-not-ready' 'click role=link[name="한국 주식"]' 'click role=heading[name="Samsung Electronics"]' 'expect role=heading[name="Samsung Electronics(005930)"]' 'expect text="VERIFY-SEED 005930.KS stored report body."' 'shot back-on-samsung'`. Each asset shows its own state.
- **Proof.** `$V db --out "$OUT" --name reports "SELECT r.id, a.ticker, r.quality_status FROM ai_reports r JOIN assets a ON a.id=r.asset_id"` shows the 005930.KS row and the NVDA and XAU seed rows, three in all. No row was added by viewing.

## Gotchas

- The paywall overlays a blurred `ReportCard`. For FREE the card renders the "No stored AI report" placeholder under the blur, so assert the paywall heading and `expect-no-api`, not just the missing body text.
- `report-navigate` through a category page remounts the detail component, so it passes today. The audit's F-02 bug ("not ready" on an asset after visiting another asset and coming back) needs detail-to-detail navigation without leaving the route (`docs/architecture/FEATURE_AUDIT_2026-12-19.md` section 11). No seeded user path does that yet. Do not count this journey as proof that F-02 is fixed.
- Demo prices are fake and every asset carries the `거시 지표` badge because demo market cap is 0. Expected under `MARKET_LIVE_TICKERS=VERIFY_NONE`.
- The report header text `AI Research Report`, `Complete`, and the "not ready" sentence are English in the app. Assert them as written.
- `/api/reports/{ticker}` is case-sensitive. `/detail/005930.ks` shows `제공하지 않는 자산입니다.`
