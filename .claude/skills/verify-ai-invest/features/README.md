# AI-Invest verification map

This directory is the maintained source for verifying AI-Invest's user-facing behavior. Read this index, then use the matching feature file as the recipe. Commands assume the setup block in `../SKILL.md` (`VERIFY_ROOT`, `VERIFY_PY`, `V`).

## Baseline preconditions

- `$V launch` started the instance from an empty `$VERIFY_ROOT/run`, and `$V doctor` ends with `[doctor] healthy`.
- Personas `free`, `plus`, `pro`, `buyer`, `nonick` exist with the tiers in `../SKILL.md`.
- Assets `005930.KS` (stored report, body `VERIFY-SEED 005930.KS stored report body.`) and `000660.KS` (no report) exist. All prices and news are demo data.
- Rows for `NVDA` (retired) and `XAU` (hidden) exist, each with a stored report and one comment by `plus`. The app must not show them anywhere.
- No comment on a provided asset, no favorite, notification channel, or mock subscription exists yet.
- Never drive an instance that this verification run did not launch.

## Driving conventions

- Run features in any order on a fresh launch. Each file lists what it mutates. Re-launch rather than undoing by hand.
- One `$V browse` call is one browser session. Start each with `goto`.
- Prefer `role=...[name="..."]` and `text="..."`. Scope duplicates with `>>`. CSS only where the app gives no accessible name, noted in Gotchas.
- Pair every click that writes with `expect-api` and then a visible result.
- Treat every command as literal. Keep quoted names unchanged. Korean UI strings are the handles.
- Put all artifacts of one feature under one `OUT=$($V evidence <feature-id>)`.

## Proof and skip reporting

- UI proof is `steps.log` with no `FAIL`, plus a screenshot and ARIA snapshot of the resulting state.
- Mutation proof adds a second read (`reload`, another page, or another persona) and a `$V db` row.
- Delivery proof is a line in `$VERIFY_ROOT/run/fake_deliveries.jsonl` (copied to `evidence/_run-<RUN_ID>/` at cleanup).
- Record the feature ID, persona, and entry point with every artifact.
- A path the app lacks is reported as a failing step with its evidence. `$V api` may then check the backend half, labeled as such, never as UI proof.

## Feature entry contract

Each feature file starts with an H1 title and one paragraph describing the user-visible behavior. It then uses exactly four H2 sections in this order.

1. `Sub-features` lists short IDs with one line for each behavior.
2. `How to get to it (user POV)` lists every user entry point.
3. `Driving it with vai` starts with `Preconditions:` and uses labeled bullets that pair each user action with an exact command and observable result.
4. `Gotchas` lists traps that can waste or invalidate a verification run.

## Features

- [Asset report and paywall](./asset-report.md): a PLUS/PRO user reads the stored AI report on `/detail/:ticker`, a FREE user gets the paywall, a ticker without a report shows "not ready".
- [Comments](./comments.md): post on the asset discussion board, like and report another user's comment.
- [Notification settings](./notifications.md): Telegram/Email consent toggles, Telegram channel connect, verify, disconnect, FREE lock.
- [Billing](./billing.md): mock checkout from `/pricing`, entitlement takes effect, cancel at period end.
- [Favorites](./favorites.md): star on the detail page, add from MyPage search, remove, persistence across reloads.
- [Assets not provided](./not-provided.md): a retired or hidden ticker shows `제공하지 않는 자산입니다.`, every route rejects it, and a stale favorite shows `제공 종료`.
