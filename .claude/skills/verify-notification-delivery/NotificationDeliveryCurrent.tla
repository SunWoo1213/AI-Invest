---------------------- MODULE NotificationDeliveryCurrent ----------------------
(***************************************************************************)
(* send_pending_notifications as it is at the sync commit in SKILL.md.     *)
(* backend/app/services/notification_service.py, send_pending_notifications *)
(*                                                                         *)
(* One sender = one call of send_pending_notifications on its own          *)
(* AsyncSession. Callers: run_notification_delivery_job (every minute),    *)
(* run_notification_digest_job (backend/app/main.py), and                  *)
(* create_test_notification behind POST /api/notifications/test. Under     *)
(* AsyncIOScheduler they interleave at every `await db.execute`, and a     *)
(* second uvicorn process or instance interleaves anywhere.                *)
(*                                                                         *)
(* Steps and the code they stand for:                                      *)
(*   Read      the SELECT of pending, due rows. No lock, no claim.         *)
(*   Deliver   one loop iteration: provider call, then in-memory writes    *)
(*             to the ORM object (status, attempts, next_attempt_at).      *)
(*   Commit    the single `await db.commit()` after the loop. The session  *)
(*             is autoflush=False (backend/app/db/session.py), so nothing   *)
(*             reaches the table before it. SQLAlchemy writes only the     *)
(*             columns this session changed, with no version check.        *)
(*   Crash     any exception or process death before Commit. The caller    *)
(*             logs it and the session rolls back. Messages already        *)
(*             handed to Telegram or Gmail stay sent.                      *)
(***************************************************************************)
EXTENDS Naturals, TLC

CONSTANTS
    Events,        \* notification_events rows on a delivery channel
    Senders,       \* concurrent calls of send_pending_notifications
    MaxAttempts,   \* the literal 3 in `if event.attempts >= 3`
    MaxCrashes,    \* bound on Crash steps, keeps the model finite
    CountAttempts, \* TRUE: the code runs `event.attempts += 1`. FALSE is a broken variant.
    NoEvent        \* model value: "no event"

Terminal == {"sent", "failed"}

\* An untouched column in a session's dirty set.
NoWrite == [st |-> "none", att |-> 0, backoff |-> FALSE]

VARIABLES
    status,    \* committed notification_events.status
    attempts,  \* committed notification_events.attempts
    due,       \* committed: next_attempt_at IS NULL OR next_attempt_at <= now
    pc,        \* sender phase: "idle" or "working"
    batch,     \* rows the sender's SELECT returned that its loop has not reached
    loaded,    \* the attempts value each of the sender's ORM objects holds
    dirty,     \* the sender's uncommitted writes, per row
    sends,     \* messages the provider accepted, per event. Never rolled back.
    excused,   \* duplicates the promise allows: one per crash, for the message sent just before it
    lastSent,  \* the event whose message the sender's latest step delivered, or NoEvent
    crashes

vars == <<status, attempts, due, pc, batch, loaded, dirty, sends, excused, lastSent, crashes>>

TypeOK ==
    /\ status \in [Events -> {"pending", "sent", "failed"}]
    /\ attempts \in [Events -> Nat]
    /\ due \in [Events -> BOOLEAN]
    /\ pc \in [Senders -> {"idle", "working"}]
    /\ batch \in [Senders -> SUBSET Events]
    /\ sends \in [Events -> Nat]
    /\ excused \in [Events -> Nat]
    /\ lastSent \in [Senders -> Events \cup {NoEvent}]

Init ==
    \* create_notification_events inserts delivery-channel rows as pending, next_attempt_at NULL.
    /\ status = [e \in Events |-> "pending"]
    /\ attempts = [e \in Events |-> 0]
    /\ due = [e \in Events |-> TRUE]
    /\ pc = [s \in Senders |-> "idle"]
    /\ batch = [s \in Senders |-> {}]
    /\ loaded = [s \in Senders |-> [e \in Events |-> 0]]
    /\ dirty = [s \in Senders |-> [e \in Events |-> NoWrite]]
    /\ sends = [e \in Events |-> 0]
    /\ excused = [e \in Events |-> 0]
    /\ lastSent = [s \in Senders |-> NoEvent]
    /\ crashes = 0

\* select(NotificationEvent).where(status == "pending", channel in DELIVERY_CHANNELS,
\*   next_attempt_at is null or <= now). Plain SELECT under READ COMMITTED: it sees
\* committed rows only and takes no row lock. LIMIT and ORDER BY are left out, so the
\* model lets the loop visit rows in any order.
Read(s) ==
    /\ pc[s] = "idle"
    /\ LET picked == {e \in Events : status[e] = "pending" /\ due[e]}
       IN /\ picked # {}
          /\ batch' = [batch EXCEPT ![s] = picked]
    /\ loaded' = [loaded EXCEPT ![s] = attempts]
    /\ pc' = [pc EXCEPT ![s] = "working"]
    /\ lastSent' = [lastSent EXCEPT ![s] = NoEvent]
    /\ UNCHANGED <<status, attempts, due, dirty, sends, excused, crashes>>

\* One iteration of `for event in events`. ok = TRUE: the provider accepted the
\* message (DeliveryResult.success). ok = FALSE: it did not, and nothing was sent.
Deliver(s, e, ok) ==
    /\ pc[s] = "working"
    /\ e \in batch[s]
    /\ LET att == IF CountAttempts THEN loaded[s][e] + 1 ELSE loaded[s][e]
           w == IF ok
                  THEN [st |-> "sent", att |-> att, backoff |-> FALSE]
                ELSE IF att >= MaxAttempts
                  THEN [st |-> "failed", att |-> att, backoff |-> FALSE]
                ELSE [st |-> "keep", att |-> att, backoff |-> TRUE]
       IN dirty' = [dirty EXCEPT ![s][e] = w]
    /\ batch' = [batch EXCEPT ![s] = @ \ {e}]
    /\ sends' = IF ok THEN [sends EXCEPT ![e] = @ + 1] ELSE sends
    /\ lastSent' = [lastSent EXCEPT ![s] = IF ok THEN e ELSE NoEvent]
    /\ UNCHANGED <<status, attempts, due, pc, loaded, excused, crashes>>

\* `if events: await db.commit()`. Last writer wins per column.
Commit(s) ==
    /\ pc[s] = "working"
    /\ batch[s] = {}
    /\ status' = [e \in Events |->
                    IF dirty[s][e].st \in Terminal THEN dirty[s][e].st ELSE status[e]]
    /\ attempts' = [e \in Events |->
                    IF dirty[s][e].st # "none" THEN dirty[s][e].att ELSE attempts[e]]
    /\ due' = [e \in Events |-> IF dirty[s][e].backoff THEN FALSE ELSE due[e]]
    /\ pc' = [pc EXCEPT ![s] = "idle"]
    /\ dirty' = [dirty EXCEPT ![s] = [e \in Events |-> NoWrite]]
    /\ lastSent' = [lastSent EXCEPT ![s] = NoEvent]
    /\ UNCHANGED <<batch, loaded, sends, excused, crashes>>

\* An exception or process death between Read and the end of Commit. The session
\* rolls back every write of the batch. The promise excuses one duplicate: the
\* message delivered by the sender's very last step.
Crash(s) ==
    /\ pc[s] = "working"
    /\ crashes < MaxCrashes
    /\ excused' = IF lastSent[s] # NoEvent
                    THEN [excused EXCEPT ![lastSent[s]] = @ + 1]
                    ELSE excused
    /\ pc' = [pc EXCEPT ![s] = "idle"]
    /\ batch' = [batch EXCEPT ![s] = {}]
    /\ dirty' = [dirty EXCEPT ![s] = [e \in Events |-> NoWrite]]
    /\ lastSent' = [lastSent EXCEPT ![s] = NoEvent]
    /\ crashes' = crashes + 1
    /\ UNCHANGED <<status, attempts, due, loaded, sends>>

\* next_attempt_at = now + 2 ** attempts minutes passes.
BackoffElapses(e) ==
    /\ status[e] = "pending"
    /\ ~due[e]
    /\ due' = [due EXCEPT ![e] = TRUE]
    /\ UNCHANGED <<status, attempts, pc, batch, loaded, dirty, sends, excused, lastSent, crashes>>

Next ==
    \/ \E s \in Senders : Read(s)
    \/ \E s \in Senders, e \in Events, ok \in BOOLEAN : Deliver(s, e, ok)
    \/ \E s \in Senders : Commit(s)
    \/ \E s \in Senders : Crash(s)
    \/ \E e \in Events : BackoffElapses(e)

\* The delivery job runs every minute, so a sender always comes back. The provider
\* outcome stays adversarial: fairness never forces ok = TRUE. Crashes get no fairness.
Fairness ==
    /\ \A s \in Senders :
         /\ WF_vars(Read(s))
         /\ WF_vars(\E e \in Events, ok \in BOOLEAN : Deliver(s, e, ok))
         /\ WF_vars(Commit(s))
    /\ \A e \in Events : WF_vars(BackoffElapses(e))

Spec == Init /\ [][Next]_vars /\ Fairness

-----------------------------------------------------------------------------
(* Properties. The same three are stated in NotificationDeliveryPR7.tla.    *)

\* A user gets a notification more than once only because a crash cut off the
\* record of the message sent right before it.
NoUnexplainedDuplicate == \A e \in Events : sends[e] <= 1 + excused[e]

\* Once the table says sent or failed, it never changes.
TerminalIsFinal ==
    [][\A e \in Events : status[e] \in Terminal => status'[e] = status[e]]_vars

\* Every event ends sent or failed and stays there. Nothing stays pending forever.
EveryEventSettles == \A e \in Events : <>[](status[e] \in Terminal)
=============================================================================
