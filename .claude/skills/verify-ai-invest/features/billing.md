# Billing

`/pricing` lists Free, Plus and Pro. With `PAYMENT_PROVIDER=mock`, `구독 시작` activates the plan at once and lands on `/billing/success`, and the new entitlement applies immediately (Plus unlocks reports). Cancel is scheduled for period end: the subscription becomes `CANCELED` with `cancel_at_period_end=true` and access is kept until the period ends. The mock provider is a development path. Production uses Toss, which this skill never calls.

## Sub-features

- `billing-plans` three plan cards; the user's current plan shows `현재 플랜`.
- `billing-checkout` FREE user starts Plus and sees `구독이 활성화되었습니다: PLUS / ACTIVE`.
- `billing-entitlement` right after checkout the stored report on `/detail/005930.KS` is visible.
- `billing-cancel-ui` the user cancels from the UI. **Fails today:** no cancel control exists anywhere in the app (audit section 8, top-10 item 4).
- `billing-cancel-effect` after cancel, status is `CANCELED`, `cancel_at_period_end` is true, and reports stay visible until period end.

## How to get to it (user POV)

- Header `요금제` link, or `요금제 보기` on the report paywall, or `플랜 업그레이드` on MyPage.
- Cancel: no entry point.

## Driving it with vai

Preconditions:

- Baseline from `README.md`. `buyer` is FREE with no subscription row.
- Mutates `buyer`'s subscription. Never use `free` here; other features need it FREE.

```bash
OUT=$($V evidence billing)
```

- **Checkout.** Run `$V browse --as buyer --out "$OUT/checkout" 'goto /pricing' 'expect section:has(h2:text-is("Free")) >> role=button[name="현재 플랜"]' 'click section:has(h2:text-is("Plus")) >> role=button[name="구독 시작"]' 'expect-api POST /api/billing/checkout 200' 'expect text="구독이 활성화되었습니다: PLUS / ACTIVE"' 'shot success' 'goto /pricing' 'expect section:has(h2:text-is("Plus")) >> role=button[name="현재 플랜"]' 'goto /detail/005930.KS' 'expect-api GET /api/reports/005930.KS 200' 'expect text="VERIFY-SEED 005930.KS stored report body."' 'shot report-unlocked'`.
- **Cancel from the UI.** Look for a cancel control where a user would. Run `$V browse --as buyer --out "$OUT/cancel-ui" 'goto /pricing' 'expect role=button[name=/해지|취소/]' 'shot pricing'`. Today this step FAILS. Report `billing-cancel-ui` as failing with `$OUT/cancel-ui/steps.log`. If a PR adds the control, replace this bullet with the real path (and expect `POST /api/billing/cancel 200`).
- **Cancel effect (backend half, not UI proof).** Run `$V api --as buyer --out "$OUT" POST /api/billing/cancel`. It returns 200 with `canceled: true`. Run `$V api --as buyer --out "$OUT" POST /api/billing/cancel || echo "second cancel rejected as expected"`. It returns 400, nothing left to cancel. Run `$V api --as buyer --out "$OUT" GET /api/billing/me`. It shows `tier` PLUS, `status` CANCELED, `cancel_at_period_end` true, `can_view_reports` true.
- **Access kept after cancel.** Run `$V browse --as buyer --out "$OUT/after-cancel" 'goto /detail/005930.KS' 'expect-api GET /api/reports/005930.KS 200' 'expect text="VERIFY-SEED 005930.KS stored report body."' 'shot after-cancel'`.
- **Proof.** Run `$V db --out "$OUT" --name subscriptions "SELECT s.id, u.nickname, s.tier, s.status, s.provider, s.cancel_at_period_end, s.canceled_at IS NOT NULL AS canceled FROM subscriptions s JOIN users u ON u.id=s.user_id WHERE u.nickname='verify_buyer'"`. One row: `PLUS`, `CANCELED`, provider `mock`, `cancel_at_period_end` 1.

## Gotchas

- `/billing/success` reads tier and status from `/api/billing/me`. With the mock provider it says ACTIVE at once. With Toss it polls, and billing-key finalization returns 501 (audit B-06). Nothing here proves the Toss path.
- `구독 시작` exists on both paid cards. Always scope by `section:has(h2:text-is("Plus"))` or `"Pro"`.
- Plan names in the cards are English (`Free`, `Plus`, `Pro`) from `/api/billing/plans`. Prices are KRW (Plus 1,000, Pro 3,000).
- Upgrading Plus to Pro by mock checkout replaces the row (one `mock` row per user). Re-launch before re-running checkout.
- Seeded PLUS/PRO rows use provider `seed`. They can be canceled through the API too, but do not use them for billing journeys.
