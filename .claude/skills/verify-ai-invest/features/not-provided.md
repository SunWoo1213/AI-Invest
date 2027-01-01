# Assets not provided

An asset the service does not provide is either retired (removed from `backend/app/catalog/assets.toml`, for example `NVDA`) or hidden (`listed = false`, for example `XAU`). Its database rows stay, but no page, API route, chatbot answer, price list, news list, or notification shows it or uses it. The detail and snapshot pages show `제공하지 않는 자산입니다.`, and a favorite saved before the asset left shows as a `제공 종료` chip that can still be removed.

## Sub-features

- `np-detail` `/detail/NVDA` and `/detail/XAU` show `제공하지 않는 자산입니다.` and request no report, comment, or latest-context data.
- `np-snapshot` `/market/%5EGSPC` and `/market/XAU` show the same message.
- `np-routes` every route that takes a ticker, an asset id, or a comment id of a not-provided asset answers 404 (favorite add: 400).
- `np-favorite` a stale favorite shows `제공 종료` on MyPage, in the category sidebar, and in the home `관심 종목` list, has no detail link, and its `x` (MyPage) removes it.
- `np-rows-kept` the seeded report and comment rows are still in the database after all of the above.

## How to get to it (user POV)

- An old bookmark or a link to `/detail/<ticker>` or `/market/<ticker>`.
- A favorite saved before the asset was retired or hidden: MyPage `즐겨찾기 자산`, category page sidebar, home `관심 종목`.

## Driving it with vai

Preconditions:

- Baseline from `README.md`: `NVDA` and `XAU` rows, each with a stored report and one comment by `plus`.
- `np-favorite` needs a stale favorite, which the API refuses to create. Insert it into the run's SQLite DB as setup: `sqlite3 "$VERIFY_ROOT/run/app.db" "INSERT INTO user_favorite_assets (user_id, asset_id, ticker, display_name, source, created_at, updated_at) SELECT u.id, a.id, a.ticker, a.name, 'verify-setup', datetime('now'), datetime('now') FROM users u, assets a WHERE u.nickname='verify_pro' AND a.ticker IN ('NVDA','XAU')"`.
- Mutates `pro`'s favorites.

```bash
OUT=$($V evidence not-provided)
```

- **Detail and snapshot pages.** Run `$V browse --as pro --out "$OUT/pages" 'goto /detail/NVDA' 'expect text="제공하지 않는 자산입니다."' 'expect-none text="VERIFY-SEED NVDA report of a retired asset."' 'expect-no-api GET /api/reports/' 'expect-no-api GET /api/community/' 'expect-no-api GET /api/market/latest-context/' 'shot detail-nvda' 'goto /detail/XAU' 'expect text="제공하지 않는 자산입니다."' 'shot detail-xau' 'goto /market/%5EGSPC' 'expect text="제공하지 않는 자산입니다."' 'shot market-gspc'`.
- **Routes.** For `T` in `NVDA XAU` (asset ids and comment ids from `$V db "SELECT a.id, a.ticker, c.id AS comment_id FROM assets a JOIN comments c ON c.asset_id=a.id"`), each of these prints `HTTP 404` on stderr: `$V api --as pro GET /api/reports/$T`, `GET /api/market/latest-context/$T`, `GET /api/market/history/$T`, `GET /api/community/$T/comments`, `GET /api/community/<asset id>/comments`, `POST /api/community/$T/comments '{"content":"x"}'`, `$V api --as plus PUT /api/community/$T/comments/<comment id> '{"content":"edit"}'`, `DELETE /api/community/$T/comments/<comment id>`, `POST /api/community/comments/<comment id>/like`, `POST /api/community/comments/<comment id>/report`. `$V api --as pro POST /api/favorites '{"symbol":"NVDA","name":"x"}'` prints `HTTP 400`.
- **Chatbot.** `$V api --as pro POST /api/chat/message '{"message":"이 자산 리포트 요약해줘","current_path":"/detail/NVDA"}'` answers as for an unknown asset (`어떤 자산의 AI 리포트를 보고 싶은지 알려주세요.`) with no `/detail/NVDA` action. `테슬라 리포트 보여줘` gets the same answer.
- **Stale favorite.** After the setup insert, run `$V browse --as pro --out "$OUT/favorite" 'goto /mypage' 'expect role=button[name="NVDA 즐겨찾기 해제"]' 'expect-none role=link[name="NVIDIA"]' 'shot mypage' 'aria mypage' 'goto /category/kr_top10' 'shot sidebar' 'goto /mypage' 'click role=button[name="NVDA 즐겨찾기 해제"]' 'expect-api DELETE /api/favorites/NVDA 204' 'reload' 'expect-none role=button[name="NVDA 즐겨찾기 해제"]' 'shot removed'`. The ARIA snapshot shows `text: NVIDIA제공 종료` next to the button.
- **Stale favorite on home.** Before the removal step above (or after re-running the setup insert), run `$V browse --as pro --out "$OUT/home" 'goto /' 'expect section:has(h2:text-is("관심 종목")) >> text="제공 종료"' 'expect-none section:has(h2:text-is("관심 종목")) >> role=link[name="NVIDIA"]' 'expect-none section:has(h2:text-is("관심 종목")) >> role=link[name="XAU"]' 'shot home-stale' 'aria home-stale'`. Both rows are plain text with `제공 종료`, no price, and no link.
- **Proof.** `$V db --out "$OUT" --name rows "SELECT a.ticker, (SELECT count(*) FROM ai_reports r WHERE r.asset_id=a.id) AS reports, (SELECT count(*) FROM comments c WHERE c.asset_id=a.id) AS comments FROM assets a"` still shows one report and one comment for `NVDA` and for `XAU`.

## Gotchas

- `/api/market/prices`, `/api/market/news`, and `/api/market/catalog` never contain a not-provided ticker. Grep their bodies for `"NVDA"` and `"XAU"` rather than trusting the screen alone.
- `/category/commodities` still opens by URL and shows an empty list titled `Assets`, because the group has nothing provided while gold is hidden. It is not in the header.
- A hidden asset's chip also says `제공 종료`, although the asset will come back when `listed` is set to `true`.
- Home says `제공 종료` only when the catalogue loaded (`status === "ready"`). If `GET /api/market/catalog` fails, home keeps every favorite as a link with its stored name and does not say `제공 종료` (`frontend/src/utils/homeRows.js`).
- The detail page decides from the catalogue (`GET /api/market/catalog`). If that request fails, the page falls back to the old `해당 티커의 시세 데이터가 없습니다.` message.
