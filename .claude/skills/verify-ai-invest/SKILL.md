---
name: verify-ai-invest
description: Launch the AI-Invest web app (FastAPI backend + React/Vite frontend) in a hermetic local instance and drive it in headless Chromium as a seeded FREE/PLUS/PRO user, capturing screenshots, ARIA snapshots, API traffic and DB rows as proof. Use to prove a PR or change works in the real app (asset report and paywall, comments, notification settings, mock billing, favorites), or whenever a claim about user-visible behavior needs evidence.
---

# verify-ai-invest

> **이 스킬은 무엇이고 언제 쓰나.** AI-Invest를 실제 사용자처럼 조작해서 변경이 동작함을 증명하는 도구다. 일회용 SQLite DB와 빈 포트로 백엔드·프론트를 따로 띄우고, FREE·PLUS·PRO 등 시드 사용자로 로그인한 상태의 헤드리스 브라우저로 화면을 누른 뒤 스크린샷·접근성 스냅샷·API 기록·DB 행을 증거로 남긴다. LLM·스케줄러·Telegram·Gmail·Toss는 모두 꺼져 있어 외부 호출이 없고, 운영 중인 개발 서버(8000·5173)와 `.env`는 건드리지 않는다. PR마다 "실제로 눌러 봤다"는 근거가 필요할 때, 그리고 기능 동작을 두고 말이 엇갈릴 때 쓴다. 기능별 조작법은 `features/`에 있다.

Proves user-visible behavior of AI-Invest by driving the real app. One instance per `VERIFY_ROOT`. Everything goes through one CLI: `.claude/skills/verify-ai-invest/scripts/vai`.

## Setup for every shell call

Shell state does not persist between tool calls, so start each Bash call with:

```bash
export VERIFY_ROOT=<your session scratchpad>/verify        # instance state + evidence live here
export VERIFY_PY=<python with backend/requirements.txt>     # defaults to backend/.venv/bin/python, else python3
V=<repo root>/.claude/skills/verify-ai-invest/scripts/vai
```

`VERIFY_ROOT` must be outside the repo. Never point it at a directory another run is using.

## Launch

```bash
$V launch
```

It refuses if `$VERIFY_ROOT/run/state.env` exists (run `$V doctor` to reuse it, or `$V cleanup`). Otherwise it:

1. Installs tooling once, idempotently: `npm ci` when `frontend/node_modules` is missing, and a Playwright venv at `$VERIFY_ROOT/.tools-venv` (uv if present, else venv + pip, then `playwright install chromium`). The app's Python gets no new dependency.
2. Picks two free ports (never 8000/5173), writes a random `SECRET_KEY` to `run/secret_key`, and records ports and PIDs in `run/state.env`.
3. Starts `scripts/serve_backend.py`, which refuses to start unless every setting matches its rule in `scripts/hermetic.py` (LLM and scheduler flags off, every credential empty, `PAYMENT_PROVIDER=mock`, `MARKET_LIVE_TICKERS=VERIFY_NONE`, everything else at its `config.py` default), the DB is SQLite and `OPENAI_BASE_URL=http://127.0.0.1:9`. It prints the names that break a rule, never their values, and swaps Telegram/Gmail delivery for fakes that append to `run/fake_deliveries.jsonl`. `AI_INVEST_SKIP_DOTENV=1` stops `config.py` reading the repo-root `.env`. A value left in your shell for a setting that must stay at its default makes the start fail and names the setting.
4. Starts Vite directly (`node node_modules/vite/bin/vite.js --port <p> --strictPort`) with `VITE_API_BASE_URL` pointed at the backend.
5. Waits until usable: `/health` reports this run's `PROJECT_NAME`, `/db-check` passes, the demo price cache contains 005930.KS, then seeds, then waits for Vite to serve `index.html` and `src/main.jsx`. If the backend or Vite exits first, launch prints the end of its log, runs cleanup and exits 1.

Ready line: `[launch] ready run=<RUN_ID>`, followed by both URLs. Takes about 3 seconds after the first install.

Seed (`scripts/seed.py`, through the app's own models; JWTs from the app's `create_access_token`):

| Persona | Tier | Purpose |
|---|---|---|
| `free` | FREE, nickname set | paywall, locked notification toggles |
| `plus` | PLUS ACTIVE (seed row) | notifications, likes/reports another user's comment |
| `pro` | PRO ACTIVE (seed row) | report view, comments author, favorites |
| `buyer` | FREE, nickname set | mock checkout and cancel (mutates its own subscription) |
| `nonick` | FREE, no confirmed nickname | nickname-gated paths |

Assets `005930.KS` (with one stored `ai_reports` row, `quality_status=pass`, body `VERIFY-SEED 005930.KS stored report body.`) and `000660.KS` (no report). Two rows for assets the service does not provide, each with a stored report and a `plus` comment: `NVDA` (retired: removed from `backend/app/catalog/assets.toml`) and `XAU` (hidden: `listed = false`). Every route must treat them as unknown, so they exist to prove that. Prices and news are demo data, no network. Tokens are in `run/tokens.json`; do not print them.

## Doctor

```bash
$V doctor
```

Read-only. Checks: state file present; recorded PIDs alive and still our `serve_backend.py` / our Vite port; backend PID owns its port; `/health` reports this run's project name; `/db-check`; price cache filled; hermetic guard line in `run/backend.log`; frontend serves `#root` and its `apiClient.js` points at this backend; every persona's token returns its expected tier from `/api/billing/me`. Ends with `[doctor] healthy`. Run it first whenever anything looks off. If it fails, do not drive: `$V cleanup` and `$V launch`.

## Drive

Read `features/README.md`, then the feature file. Each journey is a `$V browse` call (one headless Chromium session) plus `$V db` / `$V api` side-effect checks.

```bash
OUT=$($V evidence <feature-id>)            # fresh dir: $VERIFY_ROOT/evidence/<UTC stamp>-<feature-id>
$V browse --as pro --out "$OUT/<step>" \
  'goto /detail/005930.KS' \
  'expect-api GET /api/reports/005930.KS 200' \
  'expect text="VERIFY-SEED 005930.KS stored report body."' \
  'shot report' 'aria report'
$V db --out "$OUT" --name reports "SELECT id, quality_status FROM ai_reports"
$V api --as buyer --out "$OUT" POST /api/billing/cancel
```

`browse` steps (one string each; verb, a space, then the argument verbatim):

| Step | Meaning |
|---|---|
| `goto PATH` | open the frontend at PATH |
| `reload` | reload the page |
| `click SELECTOR` | click exactly one match; strict, so two matches fail |
| `fill SELECTOR :: VALUE` | type VALUE into exactly one match |
| `expect SELECTOR` | wait (10 s) until exactly one match is visible |
| `expect-none SELECTOR` | assert zero matches |
| `expect-api METHOD PATH STATUS` | wait for a response from the backend whose path contains PATH, since the last goto/click/fill/reload |
| `expect-no-api METHOD PATH` | after network idle, assert the session never requested it |
| `shot NAME` / `aria NAME` | full-page PNG / ARIA snapshot YAML into `--out` |

Selectors are Playwright selectors. Prefer `role=button[name="구독 시작"]`, `role=checkbox[name="Telegram 수신"][checked]`, `text="exact text"`. Scope duplicates with a container: `section:has(h2:text-is("Plus")) >> role=button[name="구독 시작"]`. Use CSS only where the app gives no accessible name, and say so in the feature's Gotchas. `--as` injects the persona's token into `localStorage.token` once per session, which is how the app's own Google login stores it. Omit `--as` for an anonymous visitor. `--timeout SECONDS` raises the per-step wait.

`api` and `db` are for side effects and for steps with no UI. Never report an API call as proof of a UI path.

## Evidence

Everything goes under `$VERIFY_ROOT/evidence/`, which cleanup never deletes:

- `<stamp>-<feature>/<step>/`: `steps.log` (each step ok/FAIL with reason), `network.jsonl` (every backend `/api` call with request and JSON body), `console.jsonl` (console errors, page errors, accepted `confirm` dialogs), named `*.png` and `*.aria.yaml`, and `FAILED.png` on failure.
- `<stamp>-<feature>/api.jsonl` and `<name>.json` from `$V api --out` and `$V db --out`.
- `_run-<RUN_ID>/`: `backend.log`, `frontend.log`, `fake_deliveries.jsonl`, `seed.json`, copied at cleanup.

Proof standards:

- Drive the user's path: the route, the button, the form. Seeding the DB is setup, not proof.
- Capture the action and the resulting state: the `expect-api` for the request, then the visible change, then a second read (`reload` or another page) for persistence.
- Verify side effects alongside the screen: `$V db` rows for writes, `run/fake_deliveries.jsonl` for Telegram/Gmail sends.
- The only mocks are production boundaries: Toss (mock provider), Telegram/Gmail (fake senders), market data (demo tickers), LLM (disabled). Say which one a proof relied on.
- A journey that fails because the app lacks the path is a finding. Report it with the failing step; do not swap in an API call and call it verified.
- A run with any `FAIL` line is not a pass. Quote the evidence path in your report.

## Cleanup

```bash
$V cleanup
```

Stops only the PIDs recorded in `run/state.env`, and only if their command line still matches what launch started (children first, then the process, `kill -9` after 5 s). Copies run logs to `evidence/_run-<RUN_ID>/`, then deletes `$VERIFY_ROOT/run` (DB, tokens, secret). Keeps `evidence/` and `.tools-venv/`. Safe to run twice. Run it after every failed iteration as well, and confirm the evidence path still exists afterwards.

## Isolation

- Each `VERIFY_ROOT` holds one instance on its own free ports and DB, so two agents can run side by side with different roots. Never drive an instance this run did not launch; never kill a process by name.
- Journeys mutate the instance (comments, favorites, subscriptions). Re-launch for a clean slate rather than undoing by hand. `buyer` exists so billing does not change `free`.

## Helpers

All in `scripts/`, all invoked through `vai`:

| Command | File |
|---|---|
| `$V launch` / `$V doctor` / `$V cleanup` | `launch.sh`, `doctor.sh`, `cleanup.sh` (all source `env.sh`, the hermetic env) |
| `$V browse [--as P] --out DIR STEP...` | `browse.py` (Playwright, tools venv) |
| `$V api [--as P] [--out DIR] METHOD PATH [JSON]` | `api.py` (prints status to stderr, body to stdout; exit 1 on non-2xx) |
| `$V db [--out DIR --name N] "SELECT ..."` | `db.py` (opens the DB read-only) |
| `$V evidence FEATURE` / `$V env` | fresh evidence dir / print URLs and paths |
| (launch internals) | `serve_backend.py`, `seed.py` |

## Known startup noise

- `Database bootstrap failed and startup continued` in `backend.log` is expected on SQLite: `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` is Postgres syntax. `create_all` has already built the schema; the seed and `/db-check` prove it.
- `SECRET_KEY` is per run, so tokens from an earlier run are rejected. Doctor catches this.

## Maintaining the map

When a PR adds, removes or renames a user path, update the matching `features/*.md` in the same PR and drive it. When a PR adds, removes or renames a field of `Settings`, give it a rule in `scripts/hermetic.py` (and an export in `scripts/env.sh` unless the rule is `DEFAULT`). `backend/tests/test_verify_skill_contract.py` fails until you do, and the `verify-skill` CI job launches the instance and drives one journey on every PR. `/maintain-verification-skill` (pstack) keeps the map honest over time.
