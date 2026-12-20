---
name: verify-notification-delivery
description: Model-check external notification delivery (send_pending_notifications in backend/app/services/notification_service.py) with TLA+ and TLC for duplicate sends, terminal status flips, and events stuck forever. Use when a change touches send_pending_notifications or its callers (the notification jobs in backend/app/main.py, POST /api/notifications/test), NotificationEvent status/attempts/next_attempt_at, the session settings in backend/app/db/session.py, or when implementing PR-7 (issue N-04).
---

# Verify notification delivery

> **소유자용 요약.** 이 스킬은 알림 외부 발송(Telegram·Gmail)이 지키겠다고 한 약속 세 가지를 TLA+ 모델로 모든 실행 순서에 대해 검사한다. ① 같은 알림은 한 번만 간다(크래시 직후의 한 건만 예외). ② `sent`·`failed`가 된 상태는 다시 바뀌지 않는다. ③ 모든 알림은 결국 `sent`나 `failed`로 끝난다. 결제(B-03·B-04)나 인증 코드 흐름보다 이 대상을 고른 이유는 세 가지다. 피해가 사용자에게 바로 보인다(같은 메일·텔레그램이 두 번 간다). 버그가 "두 발송자가 특정 순서로 겹칠 때"만 나서 단위 테스트가 거의 닿지 않는다(분석 문서가 "테스트 없음"으로 적었다). PR-7 재설계를 앞두고 있어서 모델이 고치기 전 버그와 고친 뒤 설계를 둘 다 검사할 수 있다. 결제 B-03·B-04는 한 요청 안의 분기 실수라 테스트 한 개로 잡히고, 인증 코드 흐름은 P0 핫픽스(5cfcaee)가 고쳤고 `test_notifications_api.py`의 주소 고정·재발송 제한 테스트가 이미 덮는다. **현재 코드는 ①과 ②를 어긴다(N-04 확인).** 이 모델은 다음을 다루지 않는다. 알림 이벤트 생성의 중복 INSERT(N-09), 발송 시점 권한 재확인(N-10), 채널 인증(N-01·N-02), 공급자가 메시지를 받았는데 우리 쪽은 타임아웃으로 본 경우, 실제 시각·백오프 길이, 3개 이상의 발송자·이벤트. 통과는 모델과 그 범위에 대한 통과이지 시스템 전체의 보증이 아니다.

## What this checks

Three promises of external delivery, each checked over every interleaving of the model:

| Property | Plain sentence | Harm when broken |
|---|---|---|
| `NoUnexplainedDuplicate` | A user gets a notification more than once only when a crash cut off the record of the message sent right before it. | The same email or Telegram message arrives twice or more. |
| `TerminalIsFinal` | Once a row says `sent` or `failed`, it never changes. | Notification history says `failed` for a message the user received, or flips back. `attempts` goes backwards. |
| `EveryEventSettles` | Every event ends `sent` or `failed` and stays there. | A notification is never delivered and never marked failed. |

The allowance in `NoUnexplainedDuplicate` is the at-least-once promise of the PR-7 plan ("발송 직후 프로세스가 죽으면 한 번 중복될 수 있다"). It excuses exactly one duplicate per crash, for the message the crashed sender delivered in its last step. It does not excuse earlier messages of the same batch. Do not widen it.

Two models share these properties:

- `NotificationDeliveryCurrent.tla` describes the code at the sync commit.
- `NotificationDeliveryPR7.tla` describes the PR-7 design in `docs/harness/records/project/issue-remediation-plan-2026-12-19.md` (N-04 steps 1-4). It is a design model. No code implements it yet.

## Does my change touch the verified code?

Run this, with the sync commit from the coverage record below:

```sh
git diff 0538c84..HEAD -- backend/app/services/notification_service.py backend/app/main.py backend/app/api/notifications.py backend/app/db/session.py backend/app/models.py
```

The change is in scope if the diff touches any item in the coverage record: the body of `send_pending_notifications`, how many callers run it or how they run it, `NotificationEvent.status`/`attempts`/`next_attempt_at`, the session's `autoflush` or isolation, or the initial status that `create_notification_events` gives a delivery-channel row. Message text, URL building, and the provider HTTP code are out of scope unless they change what `DeliveryResult.success` means.

## Run

```sh
python3 .claude/skills/verify-notification-delivery/run.py            # all 14 runs, about 30 s
python3 .claude/skills/verify-notification-delivery/run.py --list     # the table of runs
python3 .claude/skills/verify-notification-delivery/run.py --only current-duplicate
```

- Java 11 or later. The script tries `$JAVA`, then `$JAVA_HOME/bin/java`, then `java` on PATH. Tested with Temurin 21.0.5+11 (`brew install --cask temurin@21`). The macOS `/usr/bin/java` stub without a JDK does not count.
- tla2tools.jar v1.7.4 is pinned by SHA-256 in `run.py`. Set `$TLA2TOOLS_JAR` to a local copy, or the script downloads it once to `~/.cache/ai-invest-tla/`.
- Exit 0: every run matched its recorded outcome. Exit 1: a `MISMATCH`. Exit 2: a `TOOL-ERROR` (TLC could not parse or run the model).

Each run checks `TypeOK` plus one property, and prints one of:

- `OK`: the outcome matches the record. For a `broken-*` run this means the property failed on the broken variant, as it must.
- `FINDING`: the property fails on the model of the current code, as recorded. These are real bugs, listed below. They stay until the code is fixed.
- `MISMATCH`: the outcome changed. Read the trace before anything else.
- `TOOL-ERROR`: a syntax error, an unbound constant, or a Java problem. The log path follows.

The script prints the folder that holds each run's `tlc.out`, with the full counterexample trace.

## Read a result

Read every counterexample and every passing model with the pstack `/statechart` skill (`/pstack:statechart` in Claude Code). It gives the shortest path to each broken rule in plain words and, when nothing breaks, a chart of the states. Use the module and constants of the run in question.

Tell a real bug from a modeling error:

1. The error line must name the property the run checks. A `TypeOK` violation is a modeling error.
2. Walk the trace one step at a time against the step table below. Each step must be something the code can do at that point. If a step has no code path (a sender commits before its loop ends, a SELECT returns a row it cannot see), the model is wrong. Fix the model, not the property.
3. If every step is a real code path, the bug is real. Tell it in the code's words: which caller, which row, which write wins.

## Steps and the code they stand for

Current model (`NotificationDeliveryCurrent.tla`), all in `send_pending_notifications`:

| Model step | Code |
|---|---|
| Sender | One call of `send_pending_notifications` on its own `AsyncSession`. Callers: `run_notification_delivery_job` (every `NOTIFICATION_DELIVERY_INTERVAL_MINUTES`, 1), `run_notification_digest_job` (`main.py`), `create_test_notification` behind `POST /api/notifications/test`. `max_instances=1` is per job id, so these overlap. Under `AsyncIOScheduler` they interleave at each `await db.execute`. A second process or instance interleaves anywhere. |
| `Read` | The `select(NotificationEvent).where(status == "pending", channel in DELIVERY_CHANNELS, next_attempt_at due)`. Plain SELECT, no lock, no claim. |
| `Deliver(s, e, ok)` | One loop iteration: `_send_telegram` or `_send_email`, then `event.attempts += 1` and the in-memory `status`/`next_attempt_at` writes. `ok` is `delivery.success`. |
| `Commit` | The single `await db.commit()` after the loop. `autoflush=False` in `backend/app/db/session.py`, so no write reaches the table before it. SQLAlchemy updates only the columns this session changed, with no version column, so the last commit wins per column. |
| `Crash` | Any exception or process stop before the commit ends. The caller logs it and the session rolls back the whole batch. Sent messages stay sent. |
| `BackoffElapses` | `next_attempt_at = now + 2 ** attempts` minutes passes. |
| `MaxAttempts = 3` | `if event.attempts >= 3: event.status = "failed"`. |
| `CountAttempts` | `TRUE` mirrors `event.attempts += 1`. `FALSE` is the broken variant. |

PR-7 model (`NotificationDeliveryPR7.tla`):

| Model step | Plan text |
|---|---|
| `Claim` | Steps 1-2 in one transaction: `SELECT … FOR UPDATE SKIP LOCKED LIMIT 1`, `status='sending'`, `next_attempt_at=now+2분` (the lease), `attempts+=1`, commit. A lapsed `sending` row with `attempts >= 5` becomes `failed` (step 4). |
| `Send` | The provider call, outside a transaction. |
| `Record` | Step 3, the result commit for that one row. With `GuardedRecord`, the UPDATE carries `WHERE status='sending' AND attempts=<claimed attempts>`. |
| `LeaseExpires` | The 2-minute lease lapses. Without `SendOutlivesLease`, only a crashed holder's lease lapses. |
| `AtomicClaim = FALSE` | Broken variant: SELECT, then a separate unconditional UPDATE. |
| `ReclaimExpired = FALSE` | Broken variant: lapsed `sending` rows are never taken again. |

## Recorded outcomes

| Run | Property | Recorded | Meaning |
|---|---|---|---|
| `current-duplicate` | NoUnexplainedDuplicate | violated | FINDING N-04, overlap |
| `current-terminal` | TerminalIsFinal | violated | FINDING N-04, stale overwrite |
| `current-settles` | EveryEventSettles | pass | |
| `current-one-sender-no-crash` | NoUnexplainedDuplicate | pass | control: the duplicate needs overlap or a crash |
| `current-one-sender-crash` | NoUnexplainedDuplicate | violated | FINDING N-04, batch rollback |
| `broken-no-attempt-count` | EveryEventSettles | violated | liveness check can fail |
| `pr7-duplicate`, `pr7-terminal`, `pr7-settles` | all three | pass | the PR-7 design holds |
| `broken-pr7-split-claim` | NoUnexplainedDuplicate | violated | the atomic claim is what prevents duplicates |
| `broken-pr7-no-reclaim` | EveryEventSettles | violated | lease reclaim is what prevents stuck rows |
| `pr7-lease-too-short` | NoUnexplainedDuplicate | violated | the plan's timing assumption is load-bearing |
| `pr7-lease-too-short-guarded` | TerminalIsFinal | pass | the guarded result write still protects status |
| `broken-pr7-lease-too-short-unguarded` | TerminalIsFinal | violated | without the guard, a late write reverts `sent` |

## Findings in the current code

All three are N-04 in `docs/architecture/FUNCTION_LEVEL_ANALYSIS.md`. They are reported, not fixed. Product code is unchanged.

1. **Overlap sends twice** (`current-duplicate`, 5 states, no crash). The delivery job reads rows e1 and e2 as pending. Before it commits, the digest job (or `/test`) reads the same two rows, still pending in the table. The delivery job sends e1. The digest job sends e1. The user has e1 twice.
2. **One exception resends the whole batch** (`current-one-sender-crash`, 7 states, one sender). The job reads e1 and e2, sends e1, gets a provider failure on e2, then raises before or inside `db.commit()`. The rollback returns e1 to `pending` with `attempts` 0. The next run sends e1 again. A crash should cost at most the message in flight; here it costs every message already sent in the batch (up to `limit=50`).
3. **A stale commit flips a terminal status** (`current-terminal`, 17 states). Sender B reads e2 at `attempts` 0 and delivers it, but its batch is still running. Sender A fails e2 three times over three runs and commits `failed`, `attempts` 3. B then commits `sent`, `attempts` 1. The row went `failed` to `sent` and `attempts` went backwards. The reverse also happens: a scratch run of `[](status = "sent" => status' = "sent")` broke in 16 states, where a late failing sender writes `failed` over a delivered `sent`.

`current-settles` passes: under the bounds, every event still ends `sent` or `failed`.

## Update the verification after an intended change

1. Read the diff of each covered function. For each changed line, find its row in the step tables and change the matching action or constant. A change with no row (a new lock, a new status, a new caller) needs a new step or constant, true to what is atomic in the code.
2. Run the script. For each `MISMATCH`, read the trace as in "Read a result". Change a recorded outcome in `RUNS` only when the trace is a real code path and the new outcome is what the change intends, for example a FINDING that the fix turns into a pass.
3. Never weaken a property, drop a run, or shrink a bound to get a pass. Each `broken-*` run must still fail. If one passes, the property no longer guards anything.
4. Move the sync commit in the coverage record only after the models describe the code at the new commit, and say so in the commit message.

When PR-7 is implemented: make `NotificationDeliveryPR7.tla` match the real code (claim query, lease length, attempts cap, result write, crash handling), change its header from design to code, point the coverage record at it, and retire the current-model runs or keep them under a `legacy-` prefix. Check that the send plus the result write can never outlast the lease. `pr7-lease-too-short` shows that if it can, a live sender and a reclaimer both send. Enforce it with a total timeout on the provider call that is well below the lease, and keep the guarded result write so a late writer cannot revert a terminal status.

## Scope and assumptions

- Bounds: 2 events, 2 senders, 1 crash (0 or 1 in the one-sender runs). `MaxAttempts` 3 (code) or 5 (plan). The bugs need 2 senders and 2 events at most, so the bounds do not hide them. A pass says nothing about larger configurations.
- Time is abstract. Backoff and lease lapse are steps that may happen at any time after they are enabled. Real durations, clock skew, and the scheduler's exact timing are not modeled.
- The provider outcome is either delivered and acknowledged, or not delivered. A message the provider accepted while our side saw a timeout is not modeled. No design here can rule that duplicate out, since Telegram and Gmail send calls take no idempotency key.
- The loop's per-row `NotificationChannelConnection` lookup and its "channel not verified" branch are left out. That branch only marks `failed` without sending, a path the model already has through the attempts cap.
- `LIMIT` and `ORDER BY created_at` are left out, so the model lets the loop visit rows in any order.
- Postgres READ COMMITTED is assumed, as in `docker-compose.yml`. SQLite, used by some tests, has no `SKIP LOCKED`.
- Not covered: duplicate INSERT in `create_notification_events` (N-09), permission recheck at send time (N-10), channel verification (N-01, N-02), the welcome mail path in `send_welcome_notification_for_channel`, in-app rows (created `sent`).

## Coverage record

Sync commit: `0538c84`. At this commit the models were checked against the code below. From `c455e31` to `0538c84` the in-scope diff is import order, `Optional[X]` to `X | None`, two `noqa` comments and the removal of the report job wrapper in `main.py`. No step, caller or column changed, so the models and their results stand unchanged. Find the code by symbol name: line numbers are not recorded because every unrelated edit moves them.

| File | Item | Model |
|---|---|---|
| `backend/app/services/notification_service.py` | `send_pending_notifications` | Current: all steps |
| `backend/app/services/notification_service.py` | `create_notification_events` (delivery rows start `pending`, `next_attempt_at` NULL) | Current: `Init` |
| `backend/app/services/notification_service.py` | `create_test_notification` (third caller, `limit=20`) | Current: Senders |
| `backend/app/main.py` | `run_notification_digest_job`, `run_notification_delivery_job`, their `add_job` calls | Current: Senders |
| `backend/app/db/session.py` | `autoflush=False`, `expire_on_commit=False` | Current: `Commit` |
| `backend/app/models.py` | `NotificationEvent.status`, `attempts`, `next_attempt_at`, no version column | Current: variables |
| `docs/harness/records/project/issue-remediation-plan-2026-12-19.md` | PR-7, N-04 steps 1-4 | PR-7 design |

Learning record (Korean): `docs/harness/records/project/formal-verification-notification-delivery-2026-12-20.md`.
