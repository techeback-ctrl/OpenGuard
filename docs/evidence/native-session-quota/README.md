# Native Session Monitoring & Quota Runtime Integration — Lab evidence

Date 2026-12-11 UTC+7. Branch `001-openguard-kids-mvp`. Source commit [7097337](https://github.com/techeback-ctrl/OpenGuard/commit/7097337fbf8b2a4b58eb26819e8a275bad21babc).
FR-014–018 and related existing T037–T041, T081 and T086; no new normative IDs or formal acceptance changes.
Baseline: [Quota Engine evidence](../quota-engine/README.md), 387 Linux / 184 selected Windows / 2 SCM tests PASS.

## Implementation

- `agent/time/windows_session.py`: Win32 foreground handle and transient process token SID/session comparison, GetLastInputInfo and GetTickCount64 DWORD idle arithmetic (300s cap), input-desktop and WTS active-session checks, visible non-minimized status window. No key contents, window titles, application history, process paths, screenshots or content are captured. No automatic launching, OS restrictions or hidden monitoring. Actual sampler runs in the explicitly visible user-session window, not LocalSystem session 0.
- `agent/time/native_runtime.py`: separate monotonic observation lease (900ms), strict minimal fields, replay/age validation, periodic worker (200ms) separated from the authenticated heartbeat/policy worker. Missing, hidden, locked, disconnected or sleeping samples do not charge quota. Service notifications clear stale observations; power transitions also invalidate trusted time and require new authenticated time. Reject a pre-suspend in-flight confirmation via generation check. Clear visible status immediately when policy confirmation is rejected.
- `agent/service/quota_ipc.py`: distinct named pipe for quota observations/status. SID and session verified at server; expected service PID verified by client; SCM-aware client rediscovers PID. No quota grants, direct command operations, policy editing, credential reads or arbitrary execution. The report pipe retains its original read-only contract. The authenticated same-user sample remains user-process-controlled; this is NOT proof of trusted sensor provenance or tamper resistance. No actuator wired.
- `agent/service/runtime.py`, `scm.py`: optional explicit quota Lab composition, quota/IPC/network workers, separate existing command client where enabled, bounded worker shutdown, WTS and power control forwarding. The final commit extracts SCM control dispatch to enforce <=40 lines/function.
- `agent/tray/quota.py`, `main.py`: explicitly enabled, visible and normally closable Tk status panel, countdown, warnings, grace and reasons. No stale countdown when observation/IPC freshness is lost. Foreground and idle collection stops when the window is hidden/closed and its lease expires. No production notification-area icon or hardened installation claimed.
- `tools/scm_lab/quota_runtime.py`: explicit disposable Lab factory, distinct DPAPI keys, private ACL-protected encrypted journal and policy SQLite databases; require existing state on restart. `test_scm_quota.py` creates a demand-start LocalSystem service, pinned real HTTPS policy, separate Standard User process, positive idle status (180s remaining, 0s charged), negative access tests against both DPAPI blobs and SQLite databases, visibility-loss safe stop and service removal. This probe supplies synthetic idle, not another account's real input. No live user restrictions.
- `test_windows_quota_native.py`: real foreground/idle Windows calls and visible/hidden Tk window; separate deterministic active signal with real UI visibility and ServiceRuntime, HTTPS/WSS, LOCK/ADD15/UNLOCK journal and actual stopwatch over approximately 20 seconds. The latter uses synthetic active input, not physical input injection. `test_native_quota.py`: portable lease/replay/session/power transitions, strict fields/IPC scope, UI text, interrupted sync and accelerated one-hour trace.

## Verified preceding revision

Code `c5928ac4d74c5b64afdd9af8dff5e014972e1424`: [Linux 48727379133](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48727379133) SUCCESS, 401 passed / 11 skipped / 1 warning in 88.00s. The independent reference for the accelerated 3,600-second scenario is 1,500 active seconds (300 before idle threshold + 600 + 600); test asserts exact 1,500, therefore error 0s on this trace. [SCM 48727379140](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48727379140) SUCCESS, manual 1 passed in 1.41s, recovery 1 passed in 58.59s, new LocalSystem quota/separate Standard User idle 1 passed in 17.73s. The subsequent change is SCM handler extraction only; rerun on exact final source required. Previous interim Windows jobs can be cancelled by branch concurrency, not reported as PASS.

## Final source CI receipts

| Workflow | Run | Observed at capture |
|---|---|---|
| Linux | [48727536316](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48727536316) | in_progress; Isolated regression=in_progress |
| Windows | [48727536349](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48727536349) | in_progress; Resolve exact Windows wheel hashes and install=success; Focused WSS lifecycle regression (three repetitions)=in_progress; Seven Windows native checks=pending; Focused synthetic quota regression=pending; Focused native session and quota UI acceptance=pending; Windows loopback regression=pending |
| SCM | [48727536397](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48727536397) | in_progress; Install exact Lab candidates=success; Disposable manual LocalSystem SCM lifecycle=success; Live LocalSystem and Standard User recovery acceptance=success; LocalSystem quota and separate Standard User idle signal=success |

Expected totals: 401 Linux passes + 11 platform/opt-in skips; 200 selected Windows passes; 3 separate SCM tests. New tests: 14 portable + 2 Windows-only + 1 SCM-only. Focused tests overlap regression, do not count twice. No new dependency versions. Scoped line/indentation inspection: 18 modified Python files; max 223 lines/file, final max 34 lines/function. No new task IDs, main unchanged 47a6b41d8b26de4d8ec6c261bc47eda95212da49, no deployment, no API key.

## Limits

Do not mark final native gate PASS until final source jobs complete. The accelerated trace is not a physical 60-minute stopwatch measurement. The short real-time test uses synthetic activity, and actual sleep/resume/lock messages are exercised via fixture transitions without changing Runner power or locking its desktop. Physical Windows 10/11 timing, visibility and session change, true sleep/hibernate, native DPAPI restart under quota load, reliable protected sampler identity and anti-tamper, notification-area visibility, native group/NT6 classification, usage-event linkage, persistent WSS command worker under LocalSystem and actual Safe Lock/app/DNS/network enforcement remain open. Lost observation means safe stop, not proof of measured usage. Current SQLite counters and warning state are operational; production privacy/retention/unenrollment inventory and independent review still required. Callback latency under storage contention and one-second reserve measurement uncertainty require native acceptance. No claim of production readiness or enforcement. No live child data.

References: [GetLastInputInfo](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getlastinputinfo), [WTS session information](https://learn.microsoft.com/en-us/windows/win32/api/wtsapi32/nf-wtsapi32-wtsquerysessioninformationa), [Power broadcasts](https://learn.microsoft.com/en-us/windows/win32/power/wm-powerbroadcast), [GetTickCount64](https://learn.microsoft.com/en-us/windows/win32/api/sysinfoapi/nf-sysinfoapi-gettickcount64).

### Final source progress update

- [Linux 48727536316](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48727536316), job 149788613171: SUCCESS, 401 passed, 11 skipped, 1 warning in 108.62s.
- [SCM 48727536397](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48727536397), job 149788613788: SUCCESS, manual lifecycle 1 passed in 1.66s, security/recovery 1 passed in 57.04s, LocalSystem quota/separate Standard User idle 1 passed in 18.74s.
- [Windows 48727536349](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48727536349), job 149788652372: WSS focused and seven native checks SUCCESS; focused quota still in progress, new native focused and full regression pending at last observation. Final Windows gate remains OPEN.

## Native Quota UI & Command Synchronization — follow-up closure

Prior exact source `7097337`: [Windows 48727536349](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48727536349), job 149788652372 FAILURE. WSS focused 6/6, native foundation 7/7, synthetic quota 26/26. Native focused group: 15 passed, 1 failed in 97.20s. Accelerated trace explicitly logged expected 1500s, measured 1500s, absolute error 0s. Failed `test_native_service_quota_panel_and_real_stopwatch` at generic UI/IPC state wait; actual enrollment, heartbeat, policy fetch, WSS connection and POST /commands HTTP 202 observed. No final command receipt or real stopwatch success established by that run. Full selected 200-test regression skipped. Linux 401 and SCM 3 passed on that revision.

Source review identified a concrete race: CommandClient.run evaluated eligibility before awaiting a WSS frame. A visible/authorized session becoming eligible during receive could be rejected based on the old boolean, and a session losing eligibility could use a stale positive. The old timeout log does not establish this as the sole cause. Fix evaluates the callable only after validating the received command offer, retaining scope, expiry, authenticated time and deduplicated journal checks. No widening of eligibility, reapplication of rejected commands or native restriction actuator.

Code [2ce3b3b](https://github.com/techeback-ctrl/OpenGuard/commit/2ce3b3bdc629884333c8f06586ac75586d8e8bdb):
- Report and quota IPC readiness barrier uses private listener events and publishes ready only after both required listeners start.
- Unexpected command worker termination is surfaced and stops the Lab runtime; no silently dead command channel.
- Tray rechecks visibility/lock every poll, invalidates old in-flight replies across visibility transitions, clears stale countdown immediately, and retains only the current minimal view in memory.
- Parent command requests and receipt polling run separately from Tk event pumping. Test asserts parent applied receipt, synthetic effect, actual Service view, matching Tray state and ADD15 countdown increase. Named stages and elapsed times identify failure point. No test-body or teardown exception suppression.
- Added four portable cases: two delivery-time eligibility directions, no eligibility evaluation for idle WSS receive, stale UI response rejected across hide/resume. Existing 16 focused cases retained. Expected 20 focused, 204 selected Windows, 405 Linux passes (+11 platform/opt-in skips), 3 SCM tests.
- Run the formerly failing actual UI/IPC/stopwatch test first, then all existing gates and expanded regression. Repeated test invocations not unique counts. Real-time 20s stopwatch target absolute error <=2s; accelerated 60-minute target <=30s/hour. Neither is a physical 60-minute Windows 10/11 acceptance. No genuine runtime RED replay on old code claimed; prior actual failure is recorded above.
- Scoped source inspection across five changed Python files: max 243 lines/file, 32 lines/function. Main verified unchanged at 47a6b41d8b26de4d8ec6c261bc47eda95212da49. No new dependencies, no deployment or API key.

### CI for revised source

| Workflow | Run |
|---|---|
| Linux | [48730841003](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48730841003) |
| Windows | [48730841043](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48730841043) |
| SCM | [48730841067](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48730841067) |

All launched; final acceptance OPEN pending verified job results. Keep Windows 10/11 client, native sensor provenance/anti-tamper, physical lifecycle, notification-area, NT6 and actual enforcement gates OPEN. The delivery-time check narrows the stale eligibility window, not proof of atomic eligibility through arbitrary real OS effects.

### Closure progress: fast UI repro PASS

The previously failing Windows test node `test_native_service_quota_panel_and_real_stopwatch` ran as its own dedicated first step, **Fast native quota command and stopwatch repro**, on job 149799501208, run 48730841043. GitHub step conclusion SUCCESS observed. This establishes the test assertions passed, including LOCK/ADD15/UNLOCK parent receipts and Tray state, 20-second synthetic active signal stopwatch within 2 seconds absolute error, and hidden-window accounting stop. Raw timing values require completed job logs; no numeric stopwatch error invented. The exact cause of the original intermittent failure is not conclusively isolated by this single green retest.

| Workflow | Verified at capture |
|---|---|
| [48730841003](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48730841003) | in_progress; Isolated regression=in_progress |
| [48730841043](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48730841043) | in_progress; Fast native quota command and stopwatch repro=success; Focused WSS lifecycle regression (three repetitions)=in_progress; Seven Windows native checks=pending; Focused synthetic quota regression=pending; Focused native session and quota UI acceptance=pending; Windows loopback regression=pending |
| [48730841067](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48730841067) | in_progress; Disposable manual LocalSystem SCM lifecycle=success; Live LocalSystem and Standard User recovery acceptance=success; LocalSystem quota and separate Standard User idle signal=in_progress |

Keep final gate OPEN until all required expanded regression runs complete. No native enforcement, actual child input monitoring, or physical client acceptance.

### Verified final Native Quota UI & Command Synchronization regression

Source `2ce3b3bdc629884333c8f06586ac75586d8e8bdb`, 2026-12-11 (UTC+7).

- [Linux 48730841003](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48730841003), job 149799500849: 405 passed, 11 platform/opt-in skips, 1 warning in 113.46s.
- [Windows 48730841043](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48730841043), job 149799501208: 1 fast UI case in 48.91s; focused WSS 6/6; 7 native checks; 26 synthetic quota checks; 20 native focused in 99.51s; full selected 204 passed in 1092.03s. Zero failed or errors. Two stopwatch runs: 20.022s and 20.012s elapsed, both 20s measured; absolute errors .022s/.012s. Accelerated one-hour scenario 1500s expected and measured. Parent command-to-ACK-and-Tray times in two runs: LOCK 4.537/4.956s, ADD15 4.745/4.952s, UNLOCK 4.753/4.553s. These are synthetic state changes, not OS restriction effects.
- [SCM 48730841067](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48730841067), job 149799501377: 1 manual lifecycle in 1.50s, 1 recovery/security in 58.09s, 1 LocalSystem quota idle in 17.63s.

Hosted Lab closure PASS for the above source. No actual 60-minute Windows client measurement, production release, native actuator acceptance or independent review claimed. The subsequent owned-application Lab increment has separate evidence.
