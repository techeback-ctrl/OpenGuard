# Offline event synchronization and durable outbox — scoped Lab evidence

Date: 2026-12-10 (UTC+7). Branch: `001-openguard-kids-mvp`.
Baseline [ec1499a](https://github.com/techeback-ctrl/OpenGuard/commit/ec1499ae20ff9237fdaa9c0f11f5c47e83d4b3a2).
Existing T057/T065, FR-012/AC-012; related FR-002, FR-007, FR-029 and M06/M07. This is a synthetic Server/Agent network and persistence increment, not full product or Windows acceptance.

## Actual hosted evidence

| Commit | GitHub Actions run | Outcome |
|---|---|---|
| d2e26d7 | [48505420500](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48505420500) | 260 passed in 38.33 s |
| 37ebaaf | [48506502067](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48506502067) | RED: 1 failed, 260 passed in 46.25 s; event-state endpoint returned 404 |
| 5cbaaf6 | [48507034445](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507034445) | 278 passed in 52.66 s; real pinned HTTPS and transactional event retry |
| 64dc016 | [48507202894](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507202894) | 300 passed in 64.20 s; strict 7 fields/9 types, local journal tests |
| 059fcce | [48507323660](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507323660) | RED: 1 failed, 301 passed in 67.12 s; state-only sync failed to purge expired rows |
| 6c81fde | [48507347405](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507347405) | GREEN: 302 passed in 61.06 s |
| 324c95d | [48507556526](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507556526) | FINAL: 304 passed in 70.11 s; job 149017203212 success; pip check clean |

Tested code `324c95db9bf3f289173899ca8015bd56e7bb22c6`. Existing Foundation Regression; CPython 3.13.18 on hosted Ubuntu 24.04, real SQLite and disposable loopback HTTPS, network namespace with loopback only; no new dependencies. Main independently checked at `47a6b41d8b26de4d8ec6c261bc47eda95212da49`. 44 additional passing cases compared to baseline.

## Implementation

- Strict Pydantic ActivityEvent has exactly ts, device_id, child_id, type, subject, duration_sec and policy_id and the approved nine event types. Wire timestamps use existing epoch microseconds convention. Domain subjects must be in explicit synthetic normalized allowlist; application subjects restricted to normalized .exe names. No full URL, path, title, raw DNS subdomain, extra field or domain duration. No collector or new ActivityEvent field/type.
- SQLite Agent Outbox: AES-GCM encrypted event content and batch metadata, explicit Lab key and scope; WAL, FULL synchronous and secure_delete. Stable caller-created UUID per captured event, at most 4096 queued records, immutable pending batch up to 64 events and 64 KiB wire limit. Pending batch stores identity/order only, not a second copy of content. Capacity failure explicit; actual capture producer/backpressure integration remains open.
- Authenticated pinned HTTPS GET /events/state and POST /events, explicitly enabled for Lab. Server checks token expiry/revocation, scope and existing policy, strict event schema, time/90-day retention and current generation/cutoff inside the ingest transaction. Subject ciphertext and receipt-only metadata; commit before ACK. Migration 6 adds batch payload digest/count/expiry and event-key receipt digest/expiry; technical metadata outside ActivityEvent. These are Lab candidate metadata, not a new normative inventory approval.
- Batch idempotency uses keyed digests and rejects changed payload under the same ID; stable event keys deduplicate across new batches without conflating two legitimately identical events with different keys. ACK accepted_count means number of events covered by durable receipt, not number of new inserts. Local deletion only after exact receipt matches pending batch. Explicit restart/lost-ACK and concurrent replay tested.
- GET state returns scoped generation/cutoff and authenticated server UTC anchor. Reconciliation removes expired or pre/at-cutoff intervals, invalidates old batch, reuses stable event keys for retained events; stale generation rejected even for a previously accepted batch. app_stop uses separate interval_start metadata, not ts-duration_sec (idle time excluded from duration). The synthetic producer supplies trusted interval boundaries; Agent requires current in-memory monotonic anchor (max 72h Lab validity), rejects clock regression and cannot collect/prepare new events without authenticated state. Server independently checks supplied scope, generation, timestamps, interval and cutoff; this is not attestation against a compromised Agent. Existing pending events can be reconciled after restart using fresh state and authenticated stored metadata.
- Internal synthetic advance_deletion helper advances generation and cutoff at current Server time and deletes child events and receipt metadata atomically; not a public parent delete route or per-device deletion ACK. Purge at 90 days from event ts during authenticated state or ingest, plus explicit Server cleanup method; local prune on reconciliation/preparation/enqueue/cleanup with trusted time. Physical erasure of WAL, snapshots and backups is not claimed. Scheduled cleanup without any connection, trusted time after reboot, and complete Hybrid Deletion acceptance remain open.
- Caller-owned retry loop: 5-second wait for network loss/empty/reconciliation, 100 ms after accepted batch, stops on untrusted/unauthorized/rejected/storage failure. No automatic Windows Service activation.

## Tests and source inspection

[Integration](../../../tests/integration/test_offline_sync.py) and [unit](../../../tests/unit/test_event_outbox.py) cover lost ACK after real Server commit, restart, 65-event split, eight concurrent retries, event/batch conflict, rollback of failed second insertion, invalid schema, wrong policy, revocation/pin, deletion between state fetch and upload, preservation only of proven post-cutoff events, app_stop crossing cutoff, 89/90/91-day retention, partial expiry rebatch with stable survivor key, state-only retention regression, exact 7/9 schema, invalid ACK, anchor/cutoff rollback, corruption, reconnect loop. Simple source indentation/line inspection across 11 changed Python files: maximum 297 lines/file (215 product source), 40 lines/function. Not final A09 tooling approval.

## Remaining gates and decisions

No full task/AC, production deployment or release approval. Lab choices: fixture-only domain allowlist instead of production PSL, 64 events/64 KiB batch, 4096-record queue, explicit 72-hour in-memory anchor bound, stable UUID event keys and interval metadata with keyed receipt digests, bounded polling. Preserve existing privacy/safety/architecture and independent review gates. Remaining: production source minimization and PSL normalization, actual foreground/DNS event capture, local key protection (DPAPI/ACL), scheduled retention independent of sync, parent deletion authorization/CSRF/audit, per-device deletion receipt/ACK, cache/report invalidation, trusted time tolerance/boot lifecycle, server rate limiting, queue capacity handling, full snapshot rollback/recovery and Windows native acceptance. No real child data, OS changes, deploy or main modification. Next scoped increment: Hybrid Deletion Synchronization & Per-device Durable ACK.
