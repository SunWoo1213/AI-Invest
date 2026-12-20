# Notification settings

The `수신 동의` section of MyPage (`/mypage`, also routed at `/settings/notifications`) holds two consent toggles, `Telegram 수신` and `Google Mail 수신`, and the channel connect flows under each. PLUS and above can switch external channels on and connect Telegram by entering a numeric chat_id, receiving a code from the bot, and confirming it. FREE users see the toggles disabled and an upgrade banner.

## Sub-features

- `notif-free-locked` FREE sees both toggles disabled and a `플랜 업그레이드` link.
- `notif-toggle` PLUS turns `Telegram 수신` on, the status line confirms, and it is still on after reload.
- `notif-telegram-connect` PLUS requests a code for a chat_id, and the bot (fake sender) sends it.
- `notif-telegram-verify` PLUS enters the code, sees `연결됨 · chat_id ...`, and receives a welcome message.
- `notif-telegram-disconnect` PLUS clicks `해제` and the chat_id form returns.
- `notif-toggle-off` PLUS turns `Telegram 수신` off and it stays off after reload.

## How to get to it (user POV)

- Header nickname link to `/mypage`, section `수신 동의`.
- `알림 설정` link in a category page's favorites sidebar.
- Direct URL `/settings/notifications` (same page).

## Driving it with vai

Preconditions:

- Baseline from `README.md`. No channel rows. `run/fake_deliveries.jsonl` absent or without chat_id `900000001`.
- Mutates `plus`'s preferences and channel rows, and appends to `run/fake_deliveries.jsonl`.

```bash
OUT=$($V evidence notifications)
T='div.rounded-lg:has-text("Telegram 수신")'
```

- **FREE is locked.** Run `$V browse --as free --out "$OUT/free" 'goto /mypage' 'expect role=heading[name="수신 동의"]' 'expect role=link[name="플랜 업그레이드"]' 'expect role=checkbox[name="Telegram 수신"][disabled]' 'expect role=checkbox[name="Google Mail 수신"][disabled]' 'shot locked'`.
- **Toggle on and request a code.** Run `$V browse --as plus --out "$OUT/connect" 'goto /mypage' 'click role=checkbox[name="Telegram 수신"]' 'expect-api PUT /api/notifications/preferences 200' 'expect text="수신 동의 설정이 저장되었습니다."' 'reload' 'expect role=checkbox[name="Telegram 수신"][checked]' 'fill role=textbox[name="숫자 chat_id"] :: 900000001' 'click role=button[name="코드 받기"]' 'expect-api POST /api/notifications/channels/telegram/connect 200' 'shot code-requested'`.
- **Read the code the bot sent.** Run `CODE=$(grep '"to": "900000001"' "$VERIFY_ROOT/run/fake_deliveries.jsonl" | grep -o '확인 코드: [A-Z0-9]*' | tail -1 | awk '{print $3}'); echo "$CODE"`. A 10-character code prints.
- **Verify, then disconnect, then toggle off.** Run `$V browse --as plus --out "$OUT/verify" 'goto /mypage' "fill role=textbox[name=\"봇이 보낸 코드\"] :: $CODE" "click $T >> role=button[name=\"확인\"]" 'expect-api POST /api/notifications/channels/telegram/verify 200' 'expect text="Telegram 채널을 연결했습니다."' 'expect text=/연결됨 · chat_id/' 'shot connected' "click $T >> role=button[name=\"해제\"]" 'expect-api DELETE /api/notifications/channels/telegram 204' 'expect text="Telegram 채널 연결을 해제했습니다."' 'expect role=textbox[name="숫자 chat_id"]' 'click role=checkbox[name="Telegram 수신"]' 'expect-api PUT /api/notifications/preferences 200' 'reload' 'expect-none role=checkbox[name="Telegram 수신"][checked]' 'shot disconnected'`.
- **Proof.** Run `$V db --out "$OUT" --name prefs "SELECT p.user_id, u.nickname, p.telegram_enabled, p.email_enabled FROM notification_preferences p JOIN users u ON u.id=p.user_id"` (`verify_plus` has `telegram_enabled` 0 after the last step) and `$V db --out "$OUT" --name channels "SELECT user_id, channel, verification_status FROM notification_channel_connections"` (empty after disconnect). `run/fake_deliveries.jsonl` has two Telegram lines to `900000001`: the code, then the welcome message. Copy it into `$OUT` before cleanup if the feature proof cites it.

## Gotchas

- Strict mode matters here. Telegram and Email each have a `확인` button and a code field, so scope Telegram buttons with `$T`. Use double quotes around steps that expand `$T` or `$CODE`.
- A second `코드 받기` within 60 seconds returns 429 (cooldown). Re-launch instead of retrying.
- The Email flow sends to the account's Google address through the fake Gmail sender. It works the same way (`코드 발급`, then `Gmail 확인 코드`), but is not in this recipe yet.
- Only `telegram_enabled` and `email_enabled` have controls. `daily_digest_enabled`, quiet hours, timezone and the price/news/report toggles have no UI and, per the audit, no effect (N-07, N-08). A PR that adds them must add sub-features here.
- The FREE banner promises in-app notifications, but no screen shows them (audit section 13). There is nothing to drive.
