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
