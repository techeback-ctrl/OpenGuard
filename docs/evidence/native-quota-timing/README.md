# Native Quota Timing — Reliability Fix & Regression Closure

Baseline: [17a869a](https://github.com/techeback-ctrl/OpenGuard/commit/17a869acf761064a360e1fd8e5667ef811766a5a).
[Linux 48752549979](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48752549979): 461 passed, 18 skipped.
[Windows 48752549935](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48752549935), job 149871729633: individual stopwatch elapsed 20.016s, measured 20s; grouped stopwatch elapsed 21.011s, measured 19s, absolute error 2.011s exceeded 2s. The full Windows regression was skipped. [SCM 48751639335](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48751639335) passed four cases at preceding network source f55bf93.

## Investigation and candidate fix

- The existing sampler runs every 200ms with a 900ms observation lease. Quota transactions open/close SQLite connections (WAL, FULL sync, encrypted counter), while sync, IPC and command journal operations compete for resources. Last-connection close can incur WAL checkpoint work. The log does not isolate which operations caused the missed reservation; these are source-derived contributors, not a proven sole root cause.
- The old stopwatch started before its first snapshot and ended after its last snapshot closed, including asymmetric connection teardown latency. The new independent monotonic readings bracket the actual counter read, log open/read/close times, and enforce the worst-case absolute error including read uncertainty <= 2s over >= 20s. No rounding, tolerance increase, retry-to-green or ignored failures.
- Keep one idle WAL connection for each quota journal and policy cache during the sampler lifecycle. All accounting transactions remain independent, encrypted, verified and FULL-synchronous as before; no long-lived read transaction, no in-memory grant, no change to the persisted anti-rollback floor. Close both handles when the sampler stops, even on exception.
- Capture aggregate sampler and quota IPC call duration/gap diagnostics in the Windows Lab test only. No observation contents or identity logged. Keep existing 900ms lease, safe stop, no backfill of unobserved seconds, command and NT6 behavior.
- Add deterministic read-boundary and uncertainty tests plus durable accounting under the scoped connection lifetime. Execute three actual Windows stopwatch iterations, fail if any fails, and run the selected full Windows regression even if a focused test fails (provided dependencies installed and job not cancelled).
- No dependency additions, no main changes or deployment. Acceptance remains OPEN until exact-revision Linux, Windows native and relevant SCM job logs complete. Physical Windows 10/11, production timing and Network Safety final runtime gates remain OPEN.

Related existing FR-014–018, T037–T041, T081, T086. No new normative IDs or release approval.
