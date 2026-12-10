# Remote command delivery and durable ACK — synthetic lab evidence

Date: 2026-12-10 (UTC+7). Branch: `001-openguard-kids-mvp`.
Baseline [e0e297f](https://github.com/techeback-ctrl/OpenGuard/commit/e0e297f3c45e828aeee3d5254e5b566acf3fef49); existing T056/T064, FR-011/AC-011 and relevant FR-032/AC-032, M10, 2D.2-23, 2D.3-22 mappings. Scoped evidence only; task/AC closure and native acceptance are not claimed.

## Verified hosted regression

| Commit | GitHub Actions run | Actual outcome |
|---|---|---|
| b0034cb (inherited code) | [48502730890](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48502730890) | 237 passed |
| f9deb96 | [48504882138](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48504882138) | 237 passed in 29.76 s; new modules wired without breaking prior regression |
| 9a97366 | [48504998854](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48504998854) | 244 passed in 44.89 s; real WSS integration |
| 0dd2914 | [48505040949](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48505040949) | 257 passed in 33.96 s; concurrent replay, persistence and rollback |
| 5844eb2 | [48505208667](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48505208667) | RED: 1 failed, 257 passed in 44.22 s; ADD15 crossing local midnight |
| 376cef2 | [48505260324](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48505260324) | GREEN: 258 passed in 48.18 s |
| d2e26d7 | [48505420500](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48505420500) | FINAL: 260 passed in 38.33 s; job 149009936380 success, pip check clean |

Source tested: `d2e26d79850e7bfde2053fb81a1232ec4aab759a`.
Existing Foundation Regression, Ubuntu 24.04, CPython 3.13, real SQLite/Uvicorn/HTTPS/WSS with disposable TLS certificate and network namespace limited to loopback. No production deployment or native machine changes. Main verified unchanged at `47a6b41d8b26de4d8ec6c261bc47eda95212da49`. Initial integration and unit tests were added after implementation; the midnight defect has actual RED/GREEN evidence. No broader test-first claim.

## Implementation and verified behavior

- Parent HTTPS POST /commands (queued, not applied) and GET /commands/{command_id}; session, CSRF for write, parent ownership, exact target and strict allowlist of lock/unlock/add15. UUIDv4 supplied once by the parent caller as the stable idempotency key. Reusing same ID/scope/kind returns the original command; conflicting replay is rejected. Command issuance and encrypted audit are atomic.
- Persistent pinned WSS /commands only enabled with explicit lab command key. Credential checked at connection, each queue offer and receipt transaction; idle polling 250 ms; receipt timeout 5 s; retry/reconnect uses durable receipt reconciliation before new delivery. Default app retains its previous notification-only WSS channel. No arbitrary execution, remote shell or machine modification.
- Reuse remote_command/audit_entry; migration 5 adds only first-offer metadata and queue index. An offer is not evidence of execution. Expired means no accepted ACK before expiry, not proof of no prior effect; delivery_uncertain identifies unconfirmed offers. A matching previously committed receipt can be accepted late if its reported application time was within validity and the device is still authenticated/authorized.
- Agent journal explicitly synthetic; AES-GCM state and receipt in a single SQLite write transaction. Same command ID concurrent/replay/restart cannot repeat a committed effect in the same durable journal. The model changes only manual_locked and per-day bonus_sec; UNLOCK does not bypass other constraints, NT6 exempt in the model. ADD15 is 900 seconds, capped to the issuance day: expiry is min(issue+300 seconds, next 00:00 UTC+7). No actual quota grant or OS action.
- Tested real WSS commands, three online commands each satisfying a measured under-five-second assertion (no individual measurements exported), wrong scope/role/CSRF, exact expiry and late receipt, live revocation, concurrent 8-way replay, disconnect after Agent commit before ACK, disconnect after Server ACK commit before confirmation, explicit reconnect/restart, failed receipt insertion rolls back state, rejected synthetic effect reports rejected. No ActivityEvent history added.
- Source [integration tests](../../../tests/integration/test_commands.py) and [journal unit tests](../../../tests/unit/test_command_journal.py). Simple source indentation/line inspection on the ten changed Python files found max 225 lines/file (188 for product source), max 33 lines/function. This is a scoped inspection, not final A09 tooling acceptance.

## Decisions and remaining acceptance

Lab-only choices: explicit command storage key; client-provided UUIDv4; 250 ms queue poll; encrypted local single-state journal; 32 pending-receipt batch bound. Parent dashboard UI, full parent login, actual key lifecycle, rate limiting, server retention cleanup, local cleanup lifecycle without new commands, deployment proxy trust, physical DB snapshot rollback, durable key/DPAPI/ACL, hardware/Windows effect attestation, trusted clock across reboot, full quota and NT6 enforcement, real network latency, and Windows client acceptance are not complete. Reported receipt proves a synthetic journal transaction, not actual Windows restriction; client-reported application time is not native attestation. Reconnect paths tested by explicit re-open; continuous Windows service lifecycle not accepted. Retain existing Q/R/S/QA/A, quality and independent review gates. No release approval or full AC-011/T056/T064 completion claimed.

Next scoped work: authenticated offline ActivityEvent outbox/batch sync, with 7 fields/9 types, durable Server commit before ACK, idempotency and deletion generation/cutoff checks. Keep actual enforcement disabled until native safety prerequisites are met.
