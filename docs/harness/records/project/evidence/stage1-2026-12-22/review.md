# Independent review: stage1-foundation-design-2026-12-22.md

Goal: decide whether the owner can approve the stage-1 design before code is written.
Base: main 269a82d. Scratch: (임시 폴더) (backend copy, verify skill copy, proto/ scripts). No repository file was changed. A throwaway Postgres 16 container was started for the prototypes and stopped afterwards.
Labels: ran = executed, read = read in source, inferred = reasoned from read code.

Verdict: approve after fixes. The direction (catalogue as data, keep rows, Korea focus, split docs from code) holds. The DB sync as written breaks the verify skill and races, the "retired" behaviour needs a gate the design never names, and 1-B is not behaviour-preserving as scoped.

## Blockers

B1. Startup sync breaks the verify skill's seed, so 1-B's own check and CI `verify-skill` fail. [ran]
`launch.sh:88` runs `seed.py` after the backend is up. `seed.py:60-61` inserts `Asset(ticker="NVDA")` and `Asset(ticker="XAU")`; `assets.ticker` is unique (`models.py:94`). Prototype `proto/sync_proto.py` synced the 34 catalogue rows, then a copy of `seed.py` ran:
`sqlite3.IntegrityError ... INSERT INTO assets (category, ticker, name) ... ('STOCK_US', 'NVDA', 'NVIDIA')`.
1-B does not list `seed.py`. Fix: seed get-or-creates, or (better, see B2) drop the eager sync.

B2. Check-then-insert sync is not safe when two processes start together. [ran]
Six processes ran the sync at once against an empty Postgres `assets`: 1 succeeded, 5 failed with `UniqueViolation`. The plan has an API process and a separate worker (plan :447, ARCHITECTURE_DECISION :127). "Runs twice gives the same result" is not "runs concurrently". The design does not say which process syncs or what happens when sync fails (bootstrap mode swallows DB errors and continues, `main.py:142-156`, while catalogue validation errors stop the app).
Cheaper alternative that removes B1 and B2: keep the three get-or-create sites, take name and kind from the catalogue, and refuse tickers not in it. No startup write, no race, no seed conflict.

B3. The retired-asset outcomes in 3.2 need a catalogue gate that no PR names; without it old data stays reachable and new data can be written. [read, ran]
Rows are kept, so `_resolve_asset` (`community.py:16-27`) finds them. Removing lazy creation (`community.py:57-78`) does not stop posting: the row already exists (`test_profile_api.py:84-90` posts to NVDA with a pre-existing row and passes). `/api/reports/{ticker}` (`main.py:484-499`) has no catalogue check and returns the stored report (`test_report_access_api.py:99`). The chatbot reads it too: on `/detail/NVDA` the context ticker goes to `_report_help_response` -> `_fetch_saved_report` (`chat_service.py:273-336, 506-515`). `GET /api/market/latest-context/TSLA` returns `200 demo_mock ... "TSLA demo market update"` (ran). Needed: one `catalogue` membership check at every ticker-taking endpoint (reports, comments GET/POST/PUT/DELETE, latest-context, history, favourites add/import, notification test), owned by 1-C.

## Should-fix

S1. 1-B is not behaviour-preserving as scoped. [read]
It bundles currency/unit fields and one `kind`. Today the formats are quirks: `formatters.js:1-32` gives KR stocks no currency symbol and `^KQ11` falls to `US_STOCK` (`assetCategories.js:11`); digest text for KRW=X is a bare number (`notification_service.py:236-246`). Reading `currency` changes the screenshots and digest text. `KRW=X` moves from `INDEX`/`STOCK_US` to `FX`. Move formatting and `kind`/FX into a separate PR, or drop the "unchanged" claim.

S2. `alembic check` and `check_schema` do not catch a missing FX migration. [ran]
With `FX` added to `AssetCategory` and no migration: `alembic check` -> "No new upgrade operations detected.", `scripts.check_schema` -> "schema ok". Writing FX then fails: `invalid input value for enum assetcategory: "FX"`. SQLite tests accept any value. Needed: a `-m postgres` test that runs the sync or get-or-create with FX. A deployed `create_all` DB never gains the value. Or cut the FX change from stage 1 (S7).

S3. The 1-B check is real but narrow. [ran]
Under the verify env, `/api/market/prices` is deterministic (two runs gave identical 18,350-byte JSON), so a byte diff works. It only runs the mock path. Paths no test or check covers: the sync, removed lazy creation, `/api/market/catalog`, MyPage search fallback, CategoryView, Header/App menus, chat_grounding currency, digest formatting. 1-B is also too large for one review (TOML, loader, API, migration, kind, 6 backend copies, 7 frontend files, 3 lazy sites). Split it into backend relocation, frontend reading the catalogue, and the DB/kind change.

S4. The copy inventory misses chat code, so "1-C touches only data, tests and dead code" cannot hold. [read]
Hard-coded `/category/us_top10` "미국 주식 TOP10" actions and Tesla/Nasdaq examples are at `chat_service.py:150-155, 286-291, 363-364, 399`. `chat_grounding.py:40-52` infers currency from ticker and group. `ChatbotPanel.jsx:106` uses a Tesla placeholder. `CategoryView.jsx` and `MyPage.jsx` appear in the code-map but not in the design's table.

S5. Notification rules are dead weight in 3.2. [read]
No API or service reads or writes `NotificationRule`. A grep of `app/` finds only `models.py` and `REQUIRED_TABLES`. Code-map's "API accepts any ticker (api/notifications.py:253)" is the test-notification endpoint, not rules. `evaluate_notifications` has no caller. The only live path is the digest (`create_scheduled_digest_notifications`, favourites-based). There, dropping the "확인 중" line must tell retired apart from a temporarily missing price, and `total_asset_count` and `[:max_assets]` count retired favourites.

S6. The calendar rule is internally inconsistent. [read, inferred]
"Each target follows its own data dates" conflicts with "the US 10Y target does not run on a Korean holiday". "Write once, using the latest US date" skips US dates over multi-day Korean holidays, against plan §3.3 ("dates not yet handled") and §5 (one run per asset, date, kind). Knowing a day is a Korean holiday needs the holiday table the design defers to stage 4. Without it, a holiday cannot be told apart from late data.

S7. 1-D is built ahead of any reader. [read]
The target file, its reader, validation and the "hidden asset still collected" rule have no reader until stage 2 (collector) or 4/5 (runs). At the end of stage 1 nothing is hidden, so the rule has no effect. The shape also lacks what later stages need: a template or kind for §3.3 base text, session close time and time zone for §3.2 announcement dating, and a publish time for §3.9. Recommendation: write the four targets and the required/optional inputs into the stage-2 or stage-4 design. Move the NVDA removal into 1-C, since 1-C retires NVDA from the catalogue. Removing NVDA alone fails no test (ran: 317 passed, 1 skipped). That only shows no test covers the setting.

S8. Document convention conflict. [read]
The design edits research-document sentences in place. The plan's precedent at :526 is "조사 원본이라 고치지 않고 여기에 적는다". Pick one and say why. Missed stale text: `.claude/rules/pstack-workflow.md:3` (stage order = issue-remediation 4-3) and `:11`, `:17` (old PR numbers).

## Notes

N1. The deletion claim is stronger than the code. Raw and ORM deletes first fail on the snapshot FK. Cascade happens only after that FK is cleared. [ran, fk_probe reproduced]
N2. The catalogue lacks group metadata (menu label, route, order) for Header and App, and an order for the four `home` cards. Prices keep English labels as keys, so `name_en` becomes a hidden API key. [read]
N3. Adding a Settings field (for example a catalogue path) means updating `hermetic.py` (CLAUDE.md rule 3). [read]
N4. Gold: deferring KRW is right. Plan §14 already records it. KRX gold unit is unconfirmed and no collector exists. The FX-multiply route invents an unofficial number. A remaining owner choice: show USD gold until stage 2, or hide it. [read]

## Verified as right

- Catalogue location, the lazy row sites, the 11 cache readers, the 34 to 21 ticker list. [read]
- Baseline 317 passed, 1 skipped. Removing NVDA from the report-target setting fails nothing. [ran]
- Keeping rows instead of deleting them is the reversible choice. [ran, fk_probe]
- Leaving the `/api/market/prices` shape alone until stage 2. Leaving `price_providers` routing alone. Not computing KRW gold.
- Splitting docs (1-A) from code, and relocation (1-B) from removal (1-C).

## Questions only the owner can answer

1. Retired assets: hide their old comments and reports completely, or show them read-only? May users still delete their own comments there?
2. The US 10Y note: US or Korean business days? Over a multi-day Korean holiday, one note per US date or only the latest?
3. Chatbot asked about a retired name ("테슬라"): an explicit "no longer provided" (the retired names must be kept somewhere), or the generic answer?
4. Gold until stage 2: show it in USD or hide it?
5. Accept deferring the report-target file (1-D) to the stage that first reads it?
