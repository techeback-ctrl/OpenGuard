# Windows Service Recovery & Security — hosted Lab evidence

Date: 2026-12-10 UTC+7. Branch `001-openguard-kids-mvp`.
Baseline [b30d7d9](https://github.com/techeback-ctrl/OpenGuard/commit/b30d7d95af195189c873611f35b3606516ea5a4b), T020/T027/T081/T086, no new task ID. Prior verified [Windows](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48529472736) 155 passed (7 native gate tests included), [Linux](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48529529317) 358 passed/7 platform skips, [SCM](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48529529056) 1 passed.

## Current hosted evidence

| Source | Run | Observed at capture |
|---|---|---|
| 153e632 | [48565576277](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48565576277) | failure: No broken requirements found.; 1 passed in 1.52s; FAILED tests/integration/test_scm_security.py::test_local_system_live_network_and_standard_user_reconnect - Failed: SCM fixture did not reach expected state |
| c3bd21a | [48565591026](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48565591026) | success: No broken requirements found.; 361 passed, 8 skipped, 1 warning in 104.53s (0:01:44) |
| c3bd21a | [48565591248](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48565591248) | in_progress; Seven Windows native checks=success; Windows loopback regression=in_progress; no final PASS claimed |

Only completed jobs/steps above are verified; do not count in-progress tests as PASS. Windows Server 2022 hosted Runner, not Windows 10/11 client. SCM uses a separate explicitly enabled disposable test workflow; no real child data or actual PC restrictions.

## Changes

- [SCM Tray client](../../../agent/tray/scm_client.py) queries only SCM config/status for the explicitly configured Lab service and pipe. It verifies LocalSystem/own-process/running service, compares the named-pipe server PID and rechecks SCM after the reply. Unavailable or changed identity returns no report. Tray supports either explicit PID (existing fixture) or configured service-name discovery. No ability to start or stop the service from Tray. Three portable unit cases exercise restart race and service/pipe validation.
- [Recovery fixture](../../../tools/scm_lab/recovery.py) sets exactly one restart action delayed 3 seconds, then no action, only on disposable demand-start Lab service. No reboot, command action, autostart, or change to authorized Stop/Uninstall behavior. Recovery settings are removed in finally. A private, one-shot synthetic fault is injected only into the Lab host, never product runtime or remote command API. Subsequent host requires existing DPAPI key. The actual recovery acceptance test asserts changed PID, reconnect, normal stop staying stopped, and SCM removal.
- [Live runtime](../../../tools/scm_lab/live_runtime.py) is restricted to loopback, validates fixture scope, exercises authenticated pinned WSS version notification and negative pin tests for HTTPS and WSS inside LocalSystem service process, then runs EventSync and live report provider using the protected fixture. No remote enforcement or new command channel. Python socket guard installed in service host as well as test process; not a complete OS-level egress sandbox.
- [Standard-user probe](../../../tools/scm_lab/standard_probe.py) is designed to launch a distinct temporary non-admin account via CreateProcessWithLogonW with loaded profile, check actual SID/session/non-admin token, attempt file read/write access and SCM stop/change-config access without performing these operations, verify own-user DPAPI positive control and reject a synthetic SYSTEM DPAPI canary, then use one SCM report client across service restart. Test workspace uses explicit ACL; only synthetic DPAPI canary ciphertext is readable by probe (never the real activity key or plaintext). Account credentials generated in memory; profile/account removal in finally and disposable host isolation. Test fixtures are not an installer or production user-management feature.
- [Integrated test](../../../tests/integration/test_scm_security.py) uses real existing enrollment/HTTPS/SQLite fixtures and synthetic events, not hardcoded UI response. It requires OGK_SCM_SECURITY_LAB and hosted Windows Lab opt-in. Source inspection of 12 changed files: max 137 lines/file and max 31 lines/function; not full A09 tooling acceptance. No new dependency version, no main modification (main verified at 47a6b41d8b26de4d8ec6c261bc47eda95212da49), no deployment.

## Limits

Until integrated test and regression complete, leave this increment OPEN. WSS probe tests read-only version notification under LocalSystem, not persistent remote command delivery in service; UI reconnect test uses same report client in a real separate-account process, not physical interactive Windows tray rendering. Lab policy is one bounded restart, not production recovery-policy approval. Windows 10/11 client VM, independent review, protected installer/SCM identity provisioning, lifecycle, full storage/clock trust, native enforcement and privacy release gates remain open. Do not infer production acceptance from prior Windows Server passes.

References: [SCM service access rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights), [CreateProcessWithLogonW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithlogonw), [pywin32 service failure actions](https://timgolden.me.uk/pywin32-docs/SERVICE_FAILURE_ACTIONS.html).

## Follow-up after initial test failure

- Run 48565576277: prior manual LocalSystem smoke 1 passed in 1.52s; combined security/recovery test failed after 83.75s with a generic SCM-state timeout. Server log confirms WSS accepted and authenticated HTTPS /events/state and /events/report/day 200; no full recovery or Standard User acceptance claimed. Linux run 48565591026: 361 passed, 8 platform/opt-in skips, 1 warning, 104.53s. Windows run 48565591248: seven native checks succeeded, expanded regression cancelled by branch concurrency after new commits.
- Follow-up source commit [53610cf](https://github.com/techeback-ctrl/OpenGuard/commit/53610cf3e8c8ded489bfba5065e6a38bb1239eb2) removes the file-triggered fault from the host and replaces it with test-side termination of the exact test-created demand-start service PID, with identity validation and no privilege adjustment. Adds labeled stage waits and waits for the synthetic DPAPI canary before starting the separate user process. Normal stop and removal still required.
- [SCM rerun](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48566309335), [Linux](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48566309461), [Windows](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48566309627) initially returned failure with no job steps; SCM job log returned HTTP 404 BlobNotFound. Cause not established. SCM failed-job rerun request accepted; observed job status at this capture: completed/failure. Do not claim new test success or assume billing failure without evidence.
- Increment remains OPEN until actual hosted test and regression evidence. Previous description of one-shot fault injection applies to the first run only. The revised test explicitly targets the isolated fixture process; no crash trigger in shipped service.

## 2026-12-11 — verified rerun and WSS lifecycle hardening

Same branch. Source before fix: [53610cf](https://github.com/techeback-ctrl/OpenGuard/commit/53610cf3e8c8ded489bfba5065e6a38bb1239eb2). GitHub hosted runners subsequently executed all three formerly blocked jobs. Root cause of the earlier missing job logs / initialization failure remains unverified.

| Job | Run | Verified result |
|---|---|---|
| SCM recovery/security, job 149656800545 | [48566309335](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48566309335) | SUCCESS; 1 manual lifecycle test in 1.56s, 1 integrated LocalSystem/Standard User recovery test in 63.78s |
| Linux regression, job 149656809388 | [48566309461](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48566309461) | SUCCESS; 361 passed, 8 platform/opt-in skips, 1 warning in 106.72s |
| Windows regression, job 149656826250 | [48566309627](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48566309627) | FAILURE; 7 native checks passed in 16.23s; 158 passed, 2 teardown errors in 963.54s |

The two Windows errors are at fixture teardown for `test_refresh_rotation_and_wss_revocation` and `test_pinned_wss_valid_peer_rejects_invalid_credential`. Actual log: `ConnectionResetError: [WinError 10054]` in asyncio Proactor connection-lost callback, followed by the Uvicorn worker still alive after join(6). All test-body assertions passed; this is not an all-green regression. The integrated SCM test genuinely passed, including bounded crash recovery, real HTTPS and read-only WSS, separate Standard User access checks, cross-account synthetic DPAPI negative control, IPC reconnect, normal stop/uninstall. Windows Server remains distinct from Windows 10/11 client.

### Scoped fix and retest

Code commit [a4cbefe](https://github.com/techeback-ctrl/OpenGuard/commit/a4cbefe087eff5114ffbb4c4c0ff3774702199f5). Shared [TLS test fixture](../../../tests/integration/tls_fixture.py) uses asyncio.Runner and explicit thread-local SelectorEventLoop on Windows (socket-only test server). Linux retains default loop. No process-wide loop-policy changes, exception filtering that allows PASS, private asyncio monkey patches, dependency changes, or authentication/pin weakening. Graceful timeout 8s; outer join 15s; startup 8s; assertions require stopped worker, no callback/server-thread errors, no timeout cancellation, no tracked ASGI tasks or connections. Positive WSS helper additionally asserts normal close code 1000. This is a bounded Lab server mitigation, not an upstream CPython bug fix or production loop decision.

- Windows CI repeats both previously failing test nodes three times before the 7 native gate and unchanged 158-case selected regression.
- SCM workflow triggers on changes to the shared endpoint and TLS fixture, ensuring fresh SCM evidence for the same code commit.
- Scoped source inspection: maximum 334 lines/file and 25 lines/function across the changed Python files. No new tasks, no deploy, no main changes. Existing synthetic/loopback and hash-check boundaries retained.
- [Python asyncio platform limitations](https://docs.python.org/3.13/library/asyncio-platforms.html); [Runner API](https://docs.python.org/3.13/library/asyncio-runner.html).

| Code a4cbefe | Run | Actual result at capture |
|---|---|---|
| Windows | [48699317634](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48699317634) | in_progress; Resolve exact Windows wheel hashes and install=success; Focused WSS lifecycle regression (three repetitions)=in_progress; Seven Windows native checks=pending; Windows loopback regression=pending; no final PASS claimed |
| SCM | [48699317693](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48699317693) | in_progress; Install exact Lab candidates=success; Disposable manual LocalSystem SCM lifecycle=success; Live LocalSystem and Standard User recovery acceptance=in_progress; no final PASS claimed |
| Linux | [48699317638](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48699317638) | in_progress; Isolated regression=in_progress; no final PASS claimed |

Retain final regression gate OPEN until all three jobs complete successfully with actual logs. Focused repeats and native gate overlap with full regression; do not count them as additional unique tests. Hosted Lab evidence does not close Windows 10/11 client acceptance or independent review.

### Verified final WSS lifecycle regression

Source commit `a4cbefe087eff5114ffbb4c4c0ff3774702199f5`, 2026-12-11 (UTC+7). All three workflows completed successfully:
- Windows [48699317634](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48699317634), job 149694586079: focused repetitions 2 passed in 23.04s, 2 passed in 22.03s, 2 passed in 21.80s; seven native checks in 15.44s; 158 passed in 957.47s; zero teardown errors.
- Linux [48699317638](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48699317638), job 149694585347: 361 passed, 8 skipped, 1 warning in 97.21s.
- SCM [48699317693](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48699317693), job 149694586091: manual lifecycle 1 passed in 1.21s; security/recovery 1 passed in 59.49s.

Hosted regression closure: LAB PASS for this source revision. No production Windows loop decision, Windows 10/11 client acceptance, independent review or product release approval. The subsequent quota increment requires its own CI receipts.
