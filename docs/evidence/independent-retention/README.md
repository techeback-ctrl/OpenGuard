# Independent retention scheduler — scoped Lab evidence

Date: 2026-12-10 UTC+7. Branch: `001-openguard-kids-mvp`.
Baseline [54a2504](https://github.com/techeback-ctrl/OpenGuard/commit/54a250400acf5dda466b9b046530da20816292f1), T075/T082, FR-029/AC-029, Privacy II.7/II.8.
No new task IDs, new ActivityEvent fields, production deployment or OS restriction.

## Hosted CI evidence

| Commit | Run | Actual outcome |
|---|---|---|
| 8b0759d | [48509409379](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48509409379) | 327 passed in 88.37s |
| e613d1c | [48511628863](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48511628863) | Initial startup test run not verified complete at evidence capture; no behavioral RED claimed |
| 478c61e | [48511798357](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48511798357) | 328 passed in 101.68s; startup cleanup |
| 8fb997c | [48511912133](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48511912133) | Collection error: duplicate module basename; fixed by relocating integration tests |
| 331a7ec | [48511981904](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48511981904) | 342 passed in 71.61s; independent periodic and Agent tests |
| f0afdf3 | [48512124612](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48512124612) | success: 2026-12-10T09:14:05.2442058Z 343 passed in 90.42s (0:01:30) |

Latest verified passing code: f0afdf3 (343 passed in 90.42s (0:01:30)). Existing Foundation Regression, locked dependencies and isolated Ubuntu loopback Runner. Main independently checked at `47a6b41d8b26de4d8ec6c261bc47eda95212da49`.

## Implementation

- Shared lifecycle-owned RetentionScheduler runs startup sweep and then cleanup every 60 seconds (configurable Lab interval). Sanitized in-memory ok/deferred/error status, retry on failure, explicit stop/join; no event contents logged. No dependency additions.
- Server uses ASGI lifespan worker with independent Events.cleanup transaction; removes ActivityEvent and event/batch retry metadata at 90 days from event ts, regardless of network traffic. Scheduler uses authoritative Server UTC with in-process monotonic comparison and a 5-second skew guard; detects forward/backward jumps and defers. This guard applies to scheduled cleanup, not a proof that every Server clock-dependent operation or startup OS time is trusted. Requires ASGI lifespan enabled and running process.
- Agent independent worker uses authenticated Server-time/monotonic anchor and encrypted single-value retention floor in SQLite. Floor is a known lower bound across ordinary restart, not a trusted elapsed clock across reboot. Startup prunes with last known floor/cutoff; valid live anchor enables offline timed cleanup. Missing, regressed or expired anchor (72h bound) defers unknown-time erasure, preserves still-unproven data encrypted, blocks preparation/upload without fresh state. Reconnect reconciles; no OS wall-clock guessing or retention extension from ingestion. No claim of unconditional deletion at exactly 90 days during powered-off or indefinitely untrusted offline state.
- AgentSyncRuntime owns retention for the Agent lifecycle even if network loop returns unauthorized/rejected; native Windows Service integration still open. Pending batch invalidated atomically when retention prunes; late valid ACK for stale local batch returns reconcile_required rather than clearing unrelated data.
- Tests: [ASGI lifecycle integration](../../../tests/integration/test_retention_lifecycle.py) and [unit](../../../tests/unit/test_retention_scheduler.py). Startup, real worker periodic sweep without HTTP requests, invalid intervals, retry, stop, fake monotonic exact retention boundary, clock jumps/rollback, lost anchor/reconnect, stale row fixture with preserved retention floor, expired batch ACK race. Final test adds runtime retention after network authorization failure; only claim PASS if final run succeeds. Source indentation/line inspection across ten changed Python files: max 284 lines/file, 38 lines/function; not full A09 tooling acceptance.

## Remaining gates and decisions

Lab choices: 60-second interval, five-second Server skew tolerance, one encrypted local retention floor and explicit caller-owned workers. No physical erasure of WAL/external copies, entire DB snapshot rollback protection, trusted elapsed time across Windows reboot, actual Windows Service/DPAPI/ACL or full parent/child report UI. Complete AC-029/T075/T082 still open pending these conditions and independent review. Scheduler is an application feature, not an external automation or deployment. No new server migration, no changes to main, no cloud backup. Next scoped work: Parent & Child Report UI and Windows Native Foundation/Network Acceptance.
