# Comments

The `종목 토론방` section on `/detail/:ticker` lets a signed-in user with a confirmed nickname post a comment, like any comment, and report someone else's comment with a reason. The author sees `수정`/`삭제` on their own comment instead of `신고`. Visitors can read but not write.

## Sub-features

- `comment-post` a user with a nickname posts and the comment appears with their nickname.
- `comment-like` another user likes it and the count goes from 0 to 1.
- `comment-report` another user reports it with a reason and sees `신고가 접수되었습니다.`
- `comment-owner-controls` the author sees `수정`/`삭제` and no `신고` on their own comment.
- `comment-nickname-gate` a user without a confirmed nickname is sent to MyPage instead of posting.

## How to get to it (user POV)

- Scroll to `종목 토론방` on any `/detail/:ticker` page.

## Driving it with vai

Preconditions:

- Baseline from `README.md`. No comments on 005930.KS.
- Mutates: one comment by `pro`, one like and one report by `plus`.

```bash
OUT=$($V evidence comments)
```

- **Post.** PRO types a comment and presses the send button. Run `$V browse --as pro --out "$OUT/post" 'goto /detail/005930.KS' 'expect text="아직 작성된 댓글이 없습니다."' 'fill role=textbox[name="이 종목에 대한 생각을 남겨보세요"] :: verify comment from pro' 'click form button[type=submit]' 'expect-api POST /api/community/005930.KS/comments 200' 'expect text="verify comment from pro"' 'expect div.rounded-xl:has-text("verify comment from pro") >> role=button[name="삭제"]' 'expect-none role=button[name="신고"]' 'shot posted'`. The comment appears under `verify_pro` with owner controls.
- **Like and report.** PLUS likes, then reports with `스팸/홍보`. Run `$V browse --as plus --out "$OUT/react" 'goto /detail/005930.KS' 'expect div.rounded-xl:has-text("verify comment from pro") >> button:has(svg.lucide-heart) >> text="0"' 'click div.rounded-xl:has-text("verify comment from pro") >> button:has(svg.lucide-heart)' 'expect-api POST /like 200' 'expect div.rounded-xl:has-text("verify comment from pro") >> button:has(svg.lucide-heart) >> text="1"' 'click div.rounded-xl:has-text("verify comment from pro") >> role=button[name="신고"]' 'expect text="신고 사유를 선택해주세요."' 'click role=button[name="스팸/홍보"]' 'expect-api POST /report 200' 'expect text="신고가 접수되었습니다."' 'shot reported' 'aria reported'`.
- **Second read.** A visitor sees the count. Run `$V browse --out "$OUT/visitor" 'goto /detail/005930.KS' 'expect div.rounded-xl:has-text("verify comment from pro") >> button:has(svg.lucide-heart) >> text="1"' 'expect role=textbox[name="로그인 후 댓글 작성이 가능합니다"][disabled]' 'shot visitor'`.
- **Nickname gate.** Run `$V browse --as nonick --out "$OUT/nonick" 'goto /detail/005930.KS' 'expect text="댓글 작성 전 닉네임 설정이 필요합니다."' 'expect role=link[name="마이페이지에서 설정"]' 'shot nonick'`.
- **Proof.** Run `$V db --out "$OUT" --name side-effects "SELECT c.id, c.content, u.nickname AS author, (SELECT count(*) FROM comment_likes l WHERE l.comment_id=c.id) AS likes, (SELECT count(*) FROM comment_reports r WHERE r.comment_id=c.id) AS reports FROM comments c JOIN users u ON u.id=c.user_id JOIN assets a ON a.id=c.asset_id WHERE a.ticker='005930.KS'"`. One row: author `verify_pro`, `likes` 1, `reports` 1.

## Gotchas

- The send button and the like button have no accessible name (icon only; the like button's name is its count). The recipe uses `form button[type=submit]` and `button:has(svg.lucide-heart)`. If a PR adds `aria-label`s, switch to `role=` selectors.
- The three report reasons all send the same request. The backend does not store a reason (audit F-06). Do not claim a reason was recorded.
- Reporting your own comment is impossible from the UI because the button is hidden. The API returns 400.
- Liking twice toggles back to 0. Run the like step once per fresh launch.
- `삭제` opens a `window.confirm`. `browse` accepts it and logs it to `console.jsonl`.
- The comment API returns `created_at` in KST while other APIs return UTC (audit C-14). Do not assert times.
