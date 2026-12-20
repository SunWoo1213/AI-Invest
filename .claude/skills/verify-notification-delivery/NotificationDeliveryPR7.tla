------------------------ MODULE NotificationDeliveryPR7 ------------------------
(***************************************************************************)
(* The PR-7 design for N-04, not yet code. Source:                         *)
(* docs/harness/records/project/issue-remediation-plan-2026-12-19.md,      *)
(* "PR-7", N-04 steps 1-4, and review defect 6 in                          *)
(* issue-remediation-plan-review-2026-12-19.md.                            *)
(*                                                                         *)
(*   Claim    step 1+2 in one transaction: SELECT ... FOR UPDATE SKIP      *)
(*            LOCKED LIMIT 1, then status='sending', lease (next_attempt_at *)
(*            = now + 2 min), attempts += 1, COMMIT. A lapsed `sending`    *)
(*            row with attempts >= 5 becomes `failed` instead (step 4).    *)
(*   Send     the provider call, outside any transaction.                  *)
(*   Record   step 3: commit the result for that one row.                  *)
(*   Crash    process death or exception after Claim. The row stays        *)
(*            `sending` until its lease lapses.                            *)
(*                                                                         *)
(* When send_pending_notifications is rewritten this way, make every       *)
(* action here match the real code, then move the sync commit.             *)
(***************************************************************************)
EXTENDS Naturals, TLC

CONSTANTS
    Events, Senders,
    MaxAttempts,       \* plan: 5
    MaxCrashes,
    NoEvent,
    AtomicClaim,       \* TRUE: claim is one locked transaction. FALSE: SELECT, then a separate UPDATE.
    ReclaimExpired,    \* TRUE: Claim also takes `sending` rows whose lease lapsed (step 4).
    GuardedRecord,     \* TRUE: Record writes only if the row is still `sending` with this claim's attempts.
    SendOutlivesLease  \* TRUE: a live sender can still be sending when its 2-minute lease lapses.

Terminal == {"sent", "failed"}

VARIABLES
    status,    \* committed status: pending | sending | sent | failed
    attempts,  \* committed attempts
    due,       \* pending row whose backoff has passed
    leaseLive, \* sending row whose lease has not lapsed
    orphan,    \* sending row whose holder crashed
    pc,        \* sender phase: idle | picked | claimed | done
    cur,       \* row the sender works on
    tok,       \* attempts value the sender's claim wrote (its fencing token)
    result,    \* provider outcome the sender holds: none | ok | fail
    sends, excused, lastSent, crashes

vars == <<status, attempts, due, leaseLive, orphan, pc, cur, tok, result,
          sends, excused, lastSent, crashes>>

TypeOK ==
    /\ status \in [Events -> {"pending", "sending", "sent", "failed"}]
    /\ attempts \in [Events -> Nat]
    /\ pc \in [Senders -> {"idle", "picked", "claimed", "done"}]
    /\ result \in [Senders -> {"none", "ok", "fail"}]
    /\ sends \in [Events -> Nat]
    /\ excused \in [Events -> Nat]

Init ==
    /\ status = [e \in Events |-> "pending"]
    /\ attempts = [e \in Events |-> 0]
    /\ due = [e \in Events |-> TRUE]
    /\ leaseLive = [e \in Events |-> FALSE]
    /\ orphan = [e \in Events |-> FALSE]
    /\ pc = [s \in Senders |-> "idle"]
    /\ cur = [s \in Senders |-> CHOOSE e \in Events : TRUE]
    /\ tok = [s \in Senders |-> 0]
    /\ result = [s \in Senders |-> "none"]
    /\ sends = [e \in Events |-> 0]
    /\ excused = [e \in Events |-> 0]
    /\ lastSent = [s \in Senders |-> NoEvent]
    /\ crashes = 0

Eligible(e) ==
    \/ status[e] = "pending" /\ due[e]
    \/ ReclaimExpired /\ status[e] = "sending" /\ ~leaseLive[e]

\* The UPDATE of the claim. t is the attempts value it writes.
\* t > MaxAttempts happens only for a lapsed `sending` row: step 4 marks it failed.
WriteClaim(s, e, t) ==
    /\ IF t > MaxAttempts
         THEN /\ status' = [status EXCEPT ![e] = "failed"]
              /\ pc' = [pc EXCEPT ![s] = "idle"]
              /\ UNCHANGED <<attempts, leaseLive, orphan, cur, tok>>
         ELSE /\ status' = [status EXCEPT ![e] = "sending"]
              /\ attempts' = [attempts EXCEPT ![e] = t]
              /\ leaseLive' = [leaseLive EXCEPT ![e] = TRUE]
              /\ orphan' = [orphan EXCEPT ![e] = FALSE]
              /\ pc' = [pc EXCEPT ![s] = "claimed"]
              /\ cur' = [cur EXCEPT ![s] = e]
              /\ tok' = [tok EXCEPT ![s] = t]
    /\ UNCHANGED <<due, result, sends, excused, lastSent, crashes>>

\* Steps 1+2: FOR UPDATE SKIP LOCKED, UPDATE, COMMIT as one atomic step.
Claim(s, e) ==
    /\ AtomicClaim
    /\ pc[s] = "idle"
    /\ Eligible(e)
    /\ WriteClaim(s, e, attempts[e] + 1)

\* Broken variant: a plain SELECT, then an unconditional UPDATE in a later step.
ClaimRead(s, e) ==
    /\ ~AtomicClaim
    /\ pc[s] = "idle"
    /\ Eligible(e)
    /\ pc' = [pc EXCEPT ![s] = "picked"]
    /\ cur' = [cur EXCEPT ![s] = e]
    /\ tok' = [tok EXCEPT ![s] = attempts[e] + 1]
    /\ UNCHANGED <<status, attempts, due, leaseLive, orphan, result,
                   sends, excused, lastSent, crashes>>

ClaimWrite(s) ==
    /\ pc[s] = "picked"
    /\ WriteClaim(s, cur[s], tok[s])

Send(s, ok) ==
    /\ pc[s] = "claimed"
    /\ sends' = IF ok THEN [sends EXCEPT ![cur[s]] = @ + 1] ELSE sends
    /\ result' = [result EXCEPT ![s] = IF ok THEN "ok" ELSE "fail"]
    /\ lastSent' = [lastSent EXCEPT ![s] = IF ok THEN cur[s] ELSE NoEvent]
    /\ pc' = [pc EXCEPT ![s] = "done"]
    /\ UNCHANGED <<status, attempts, due, leaseLive, orphan, cur, tok, excused, crashes>>

\* Step 3. Failure below the cap goes back to pending with backoff, as today.
Record(s) ==
    /\ pc[s] = "done"
    /\ LET e == cur[s]
           mine == status[e] = "sending" /\ attempts[e] = tok[s]
       IN IF GuardedRecord /\ ~mine
            THEN UNCHANGED <<status, due>>
          ELSE IF result[s] = "ok"
            THEN /\ status' = [status EXCEPT ![e] = "sent"]
                 /\ UNCHANGED due
          ELSE IF tok[s] >= MaxAttempts
            THEN /\ status' = [status EXCEPT ![e] = "failed"]
                 /\ UNCHANGED due
          ELSE /\ status' = [status EXCEPT ![e] = "pending"]
               /\ due' = [due EXCEPT ![e] = FALSE]
    /\ pc' = [pc EXCEPT ![s] = "idle"]
    /\ result' = [result EXCEPT ![s] = "none"]
    /\ lastSent' = [lastSent EXCEPT ![s] = NoEvent]
    /\ UNCHANGED <<attempts, leaseLive, orphan, cur, tok, sends, excused, crashes>>

\* The sender dies holding its claim. Only the message its last step sent is excused.
Crash(s) ==
    /\ pc[s] # "idle"
    /\ crashes < MaxCrashes
    /\ LET e == cur[s]
           holder == pc[s] \in {"claimed", "done"}
                     /\ status[e] = "sending" /\ attempts[e] = tok[s]
       IN orphan' = IF holder THEN [orphan EXCEPT ![e] = TRUE] ELSE orphan
    /\ excused' = IF lastSent[s] # NoEvent
                    THEN [excused EXCEPT ![lastSent[s]] = @ + 1]
                    ELSE excused
    /\ pc' = [pc EXCEPT ![s] = "idle"]
    /\ result' = [result EXCEPT ![s] = "none"]
    /\ lastSent' = [lastSent EXCEPT ![s] = NoEvent]
    /\ crashes' = crashes + 1
    /\ UNCHANGED <<status, attempts, due, leaseLive, cur, tok, sends>>

\* The 2-minute lease lapses. The plan assumes a live sender finishes well inside
\* it (worst case 16 s), so without SendOutlivesLease only a crashed holder's lease lapses.
LeaseExpires(e) ==
    /\ status[e] = "sending"
    /\ leaseLive[e]
    /\ orphan[e] \/ SendOutlivesLease
    /\ leaseLive' = [leaseLive EXCEPT ![e] = FALSE]
    /\ UNCHANGED <<status, attempts, due, orphan, pc, cur, tok, result,
                   sends, excused, lastSent, crashes>>

BackoffElapses(e) ==
    /\ status[e] = "pending"
    /\ ~due[e]
    /\ due' = [due EXCEPT ![e] = TRUE]
    /\ UNCHANGED <<status, attempts, leaseLive, orphan, pc, cur, tok, result,
                   sends, excused, lastSent, crashes>>

Next ==
    \/ \E s \in Senders, e \in Events : Claim(s, e) \/ ClaimRead(s, e)
    \/ \E s \in Senders : ClaimWrite(s)
    \/ \E s \in Senders, ok \in BOOLEAN : Send(s, ok)
    \/ \E s \in Senders : Record(s)
    \/ \E s \in Senders : Crash(s)
    \/ \E e \in Events : LeaseExpires(e)
    \/ \E e \in Events : BackoffElapses(e)

Fairness ==
    /\ \A s \in Senders :
         /\ WF_vars(\E e \in Events : Claim(s, e) \/ ClaimRead(s, e))
         /\ WF_vars(ClaimWrite(s))
         /\ WF_vars(\E ok \in BOOLEAN : Send(s, ok))
         /\ WF_vars(Record(s))
    /\ \A e \in Events : WF_vars(LeaseExpires(e)) /\ WF_vars(BackoffElapses(e))

Spec == Init /\ [][Next]_vars /\ Fairness

-----------------------------------------------------------------------------
(* The same three properties as NotificationDeliveryCurrent.tla.           *)

NoUnexplainedDuplicate == \A e \in Events : sends[e] <= 1 + excused[e]

TerminalIsFinal ==
    [][\A e \in Events : status[e] \in Terminal => status'[e] = status[e]]_vars

EveryEventSettles == \A e \in Events : <>[](status[e] \in Terminal)
=============================================================================
