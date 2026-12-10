# Hybrid deletion synchronization and per-device ACK — scoped Lab evidence

Date: 2026-12-10 UTC+7. Branch: `001-openguard-kids-mvp`.
Baseline [bbebe2d](https://github.com/techeback-ctrl/OpenGuard/commit/bbebe2dd2f1beb9cd68b3eab5771da156108eb04).
Existing T075/T082, FR-029/AC-029, II.7/II.8 and M06/M07/M08/M11/M12/M13; related FR-012 and AC-012. Evidence of the synthetic network/persistence increment only.

## Hosted CI evidence

| Commit | Run | Actual outcome |
|---|---|---|
| 324c95d | [48507556526](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507556526) | 304 passed in 70.11 s |
| 6c78624 | [48508574895](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48508574895) | 304 passed, 1 setup error; inherited base_lab fixture missing, not behavioral RED |
| 3561701 | [48509010614](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48509010614) | 304 passed, 17 setup errors; same fixture registration issue |
| ee2395a | [48509107288](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48509107288) | 321 passed in 82.96 s; fixed fixture registration, Unicode CSRF test uses direct service; explicit synthetic time-travel credential fixture |
| b1ddf85 | [48509220494](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48509220494) | 325 passed in 67.94 s; includes local rollback and stale Agent snapshot |
| 8b0759d | [48509409379](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48509409379) | success: 2026-12-10T08:57:57.0252895Z 327 passed in 88.37s (0:01:28) |

Latest verified passing code: 8b0759d (327 passed in 88.37s (0:01:28)). Existing Foundation Regression, Ubuntu/CPython 3.13 locked dependencies, disposable real SQLite and HTTPS with pinned TLS on loopback. No new dependency or server migration: reuse deletion_state, deletion_receipt, deletion_ack, audit_entry and existing event receipt schema. Main independently checked at 47a6b41d8b26de4d8ec6c261bc47eda95212da49.

## Implementation

- Parent POST /children/{child_id}/delete-data requires valid parent session, child ownership, CSRF, explicit boolean confirmation, and stable UUIDv4 idempotency key. Scoped deletion, generation/cutoff advance, event and retry-receipt erasure, per-device target snapshot and encrypted audit commit in one SQLite transaction. Retry returns original receipt without advancing generation. No account, policy, credential, consent, command, or quota reset. No activity contents in deletion audit.
- GET /deletions/{receipt_id} is scoped to issuer/owner; per-device status and stable server ack_at. Snapshot includes every device associated with the child at request time including revoked devices; revocation is not erasure. No devices means confirmed immediately; otherwise pending until every target has ACK. New enrollment does not satisfy prior targets.
- Agent obtains authenticated generation and cutoff from GET /events/state, reconciles the encrypted Outbox transaction, clears invalid pending batch, verifies retained events and their full interval, then sends POST /deletion/ack. ACK derived from committed local state, repeatable after restart and lost reply; Server records ACK in a transaction and confirms only the matching current generation/cutoff and authenticated device. Latest generation covers prior pending cutoffs for same device; old ACK rejected. Upload blocked while that device still owes deletion ACK. Stable local generation acts as the retry journal; there is no additional persisted ACK queue.
- Parent GET /children/{child_id}/activity-summary and Agent GET /events/report are HTTPS/no-store, fresh aggregate queries rather than a materialized cache; current generation and cutoff plus strict 90-day filter; count, app_stop duration, DNS query count, earliest event expiry and remaining seconds. Device reports restricted to own device, parent to own child. DNS has no duration. Only current Outbox contains local activity; no additional report cache created.
- Outbox startup prunes using last authenticated persisted time/cutoff; no new untrusted activity upload before fresh state. Retention remains explicit on state/ingest/cleanup; no automatic OS service activation or unconditional trusted time across reboot. No claim of physical erasure of WAL or external snapshots.

## Test scope and boundaries

[Integration tests](../../../tests/integration/test_deletion.py). Actual tests verify RBAC/CSRF, confirmation, idempotency/concurrency, generation monotonicity, encrypted audit, rollback when audit insert fails, two Agents with lost ACK/restart, revoked device stays pending, cross-device ACK rejection, newer generation reconciles older obligations, upload gate before ACK, preserve new post-cutoff data, report expiry and scope, local DELETE rollback and stale Agent snapshot fixture against current Server. Last run adds concurrent delete/upload and new enrollment target snapshot checks; only claim their PASS if the run above reports success. Stale snapshot is a disposable test fixture, not a backup feature. Source indentation/line inspection of 12 changed Python files found maximum 388 lines/file (240 product source), 38 lines/function (36 product source); not full A09 tool acceptance.

Lab decisions: parent-supplied UUID, audit receipt mapping, all device rows at request including revoked, re-ACK current generation on each sync, no historical activity replicas, fresh summaries scoped as above. Server stores ACK receipt time rather than trusting a client completed_at timestamp. Agent receipt attests to the synthetic Outbox transaction, not native hardware or compromised Agent. Full T075/T082/AC-029 remain open for Windows/real capture, parent/child report UI, per-event expiry display, independent scheduled retention with no connections, protected time across reboot, durable key/DPAPI/ACL, full Server/database snapshot rollback guard, storage lifecycle/metadata retention policy, privacy and independent review. No cloud backup feature, no release, no deployment, no main change, no actual child data.
