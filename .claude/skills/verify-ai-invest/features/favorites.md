# Favorites

A signed-in user stars assets from the detail page, a category card, or the MyPage `즐겨찾기 자산` search. Favorites sync to the account through `/api/favorites`, appear as chips on MyPage that link back to the detail page, and can be removed from either place. The state survives reloads and new sessions.

## Sub-features

- `fav-star-detail` `즐겨찾기` on `/detail/005930.KS` turns into `즐겨찾기 해제` (pressed).
- `fav-mypage-chip` MyPage lists the favorite as a link to its detail page.
- `fav-search-add` searching `000660` on MyPage and clicking `추가` adds SK Hynix.
- `fav-remove` the chip's `x` (`005930.KS 즐겨찾기 해제`) removes it.
- `fav-persist` after reload and in a new session the list matches the server.

## How to get to it (user POV)

- `/detail/:ticker` star button.
- Category page card buttons `즐겨찾기 추가` / `즐겨찾기 해제`, and the sidebar list.
- MyPage section `즐겨찾기 자산`.

## Driving it with vai

Preconditions:

- Baseline from `README.md`. `pro` has no favorites.
- Mutates `pro`'s favorites.

```bash
OUT=$($V evidence favorites)
```

- **Star on the detail page.** Run `$V browse --as pro --out "$OUT/star" 'goto /detail/005930.KS' 'click role=button[name="즐겨찾기"][pressed=false]' 'expect-api POST /api/favorites 200' 'expect role=button[name="즐겨찾기 해제"][pressed=true]' 'goto /mypage' 'expect role=link[name="Samsung Electronics"]' 'shot mypage-chip'`.
- **Add from search, remove Samsung Electronics.** Run `$V browse --as pro --out "$OUT/edit" 'goto /mypage' 'fill role=textbox[name="티커나 자산명으로 검색"] :: 000660' 'click role=button[name="추가"]' 'expect-api POST /api/favorites 200' 'expect role=button[name="000660.KS 즐겨찾기 해제"]' 'click role=button[name="005930.KS 즐겨찾기 해제"]' 'expect-api DELETE /api/favorites/005930.KS 204' 'reload' 'expect role=button[name="000660.KS 즐겨찾기 해제"]' 'expect-none role=button[name="005930.KS 즐겨찾기 해제"]' 'shot after-edit'`.
- **New session reads the server.** Run `$V browse --as pro --out "$OUT/persist" 'goto /detail/005930.KS' 'expect role=button[name="즐겨찾기"][pressed=false]' 'goto /detail/000660.KS' 'expect role=button[name="즐겨찾기 해제"][pressed=true]' 'shot persist'`.
- **Proof.** Run `$V db --out "$OUT" --name favorites "SELECT u.nickname, f.ticker, f.display_name FROM user_favorite_assets f JOIN users u ON u.id=f.user_id"`. One row: `verify_pro`, `000660.KS`, and the display name the page sent.

## Gotchas

- `role=button[name="즐겨찾기"]` matches by substring, so add `[pressed=false]` or `[pressed=true]`. On MyPage the chip buttons are named `<TICKER> 즐겨찾기 해제`.
- MyPage search with an empty query lists many assets, each with `추가`. Fill the query first so exactly one `추가` remains.
- The search options are the assets of `GET /api/market/catalog`, in catalogue order. An asset with `listed = false` in `backend/app/catalog/assets.toml` or missing from it is not searchable, and `POST /api/favorites` rejects it with 400. A favorite saved before the asset left shows as a `제공 종료` chip (see `not-provided.md`).
- Signed-out favorites live in `localStorage` and are merged into the account on login (`/api/favorites/import-local`). Not covered here because login is Google-only.
- Tickers are case-sensitive on the server (a lower-case ticker is not in the catalogue, so it is rejected). Use the UI's ticker.
