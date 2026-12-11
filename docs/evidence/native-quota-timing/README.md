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

## Verified exact-revision hosted Lab evidence — 2026-12-11

Source [a6b7543](https://github.com/techeback-ctrl/OpenGuard/commit/a6b7543f58ee49b3b316f79360f253f3a238a5cf). Linux [48754456783](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48754456783), job 149878210357: 465 passed, 18 skipped, 2 warnings in 121.69s. Windows Server 2022 [48754457243](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48754457243), job 149878211762: 268 selected regression tests passed in 1144.52s; DNS lifecycle/IPv6/owned TLS 7/7, DNS/category/nslookup/network 34/34, WSS focused 6/6 (3 repetitions). UDP and TCP each 50/50 blocked, 0/20 educational false positives. Chromium SafeSearch synthetic browser regression passed. NT6 school and server paths preserved in owned Lab; independent TLS negative control remains unaffected. SCM [48754456914](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48754456914), job 149878210600: 4/4, including actual demand-start LocalSystem DNS restart, Standard User probe, fresh resolution, listener release and unchanged host DNS configuration. These are test results, not independent product acceptance.

Native quota stopwatch repeated three times plus grouped regression: 20.018s, 20.021s, 20.021s, 20.012s elapsed; each 20s measured, upper errors .018/.021/.021/.012s <=2s. Accelerated 3600s trace measured 1500/1500 active seconds. Max observed sampler gap .223s, sampler duration .068s; IPC gap .233s, IPC duration .081s. No physical input or physical one-hour acceptance. Baseline has all three CI workflows green.

Hosted timing regression PASS on a6b7543; Windows 10/11 physical client acceptance and independent review OPEN. Later revisions require their own receipts.
