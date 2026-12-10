# Windows native foundation — scoped hosted Lab evidence

Date: 2026-12-10 (UTC+7). Branch: `001-openguard-kids-mvp`.
Baseline [aa08ece](https://github.com/techeback-ctrl/OpenGuard/commit/aa08ece49faaec06046a720c6392914fe26c811f), 358 passing Linux tests. Existing T009/T020/T027/T081/T086 and relevant network, privacy and recovery requirements. No AC closure or Windows client equivalence claimed.

## Hosted CI receipts

| Commit | Run | Observed result |
|---|---|---|
| fea71be | [48519908974](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48519908974) | Workflow initialization failed; YAML pip colon syntax corrected |
| 287d3cc | [48520286642](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48520286642) | Windows dependency install stopped on Linux SQLAlchemy hash; platform-specific wheel selection corrected |
| 588b31f | [48520481710](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48520481710) | FAILURE: 149 passed, 6 failed in 934.50s; unsupported PyHANDLE context manager affected storage and IPC. Dependency checks passed. |
| 588b31f | [48520481798](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48520481798) | Linux: 1 failed, 357 passed, 7 platform skips in 96.27s; Chromium DevTools startup timed out |
| 1ba0f13 | [commit](https://github.com/techeback-ctrl/OpenGuard/commit/1ba0f13223ee0b58972df0e71a0157da01dfaf32) | Bounded Chromium startup allowance 12 to 40 seconds; no assertion weakened; Linux regression verified on run 48521336175 (358 passed, 7 Windows-only skips, 1 warning in 108.92s) |

Windows workflow uses hosted Windows Server 2022 x64, not Windows 10/11 client. Existing exact dependency versions, previous compatible wheel hashes, registry hash selection for platform-specific wheels and tzdata 2025.2; hash-enforced binary installs and pip check. This is a Lab candidate, not immutable reviewed Windows release lock or completed provenance/OSV approval. Python socket audit hook is bounded Python test-process protection only, not OS-level firewall isolation or exhaustive native egress evidence. No real child data.

## Implementation

- `agent/storage/crypto.py`: user-scoped DPAPI key wrapping with purpose entropy, no plaintext fallback.
- `agent/storage/acl.py`, `keys.py`: explicit owner/SYSTEM protected DACL, private key file creation, verification, rejection of missing key on existing database and reparse points. Native key lifecycle and full race/ancestor/recovery review remain open.
- `agent/service/ipc.py`: local named pipe, first-instance and remote-client rejection flags, bounded frames, Windows token SID/session matching, read-only operation allowlist and server PID comparison; client receives no device token. Trusted PID provisioning from SCM and real separate-account access-control validation remain open.
- `agent/service/runtime.py`, `scm.py`: compose EventSync, retention and report provider with stoppable IPC worker and SCM adapter. No automatic install, startup or restrictions; actual SCM registration, LocalSystem service execution and recovery policy not tested here.
- `agent/tray/main.py`: visible, normally closable Tkinter report window via IPC; no actual notification-area icon or enforced visibility/foreground integration.
- `tests/integration/test_windows_native.py`: seven Windows-only checks for DPAPI purpose/corruption/reopen, DACL/SQLite WAL, encrypted outbox restart, cross-process pipe and PID mismatch, wrong Windows session, operation allowlist, live report API through native window/runtime. Windows run above governs actual results. Existing selected HTTPS/WSS, pinning, commands, offline/restart, retention and report integration tests run in Windows workflow. No simulation of PASS.
- Scoped indentation-based source inspection: longest changed Python module 211 lines, longest function 32 lines; not full A09 acceptance.

## Remaining gates

Verify CI results and resolve failures before claiming hosted Lab PASS. Full Windows 10/11 AMD64 client acceptance remains open: authorized licensed disposable VMs with consent/snapshot/rollback, SCM installation/start/stop/recovery and uninstall, separate LocalSystem and standard-user accounts, native permissions/DPAPI across identity and reboot, UI/IPC session boundaries, actual tray and visibility, network enforcement and NT6 safety, independent reviewer. No deploy, main modification, real PC restrictions or OpenAI API key. Main checked at 47a6b41d8b26de4d8ec6c261bc47eda95212da49.


## Compatibility fix and SCM lifecycle — follow-up, 2026-12-10

| Code commit | Run | Verified outcome at capture |
|---|---|---|
| 6980fc3 | [48528895217](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48528895217) | 3 passed, 4 failed in 29.79s; SQLite default-owner and pipe impersonation defects remained; expanded regression correctly gated |
| 6980fc3 | [48528895223](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48528895223) | Linux 358 passed, 7 platform skips, 1 warning in 117.36s |
| 45bb4b9 | [48529472736](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48529472736) | in_progress; Seven Windows native checks=success; Windows loopback regression=in_progress; no overall PASS claimed |
| 45bb4b9 | [48529472368](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48529472368) | success: No broken requirements found.; 358 passed, 7 skipped, 1 warning in 104.92s (0:01:44) |
| 6f6cb1e | [48529529056](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48529529056) | success: No broken requirements found.; 1 passed in 1.47s |
| 6f6cb1e | [48529529317](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48529529317) | in_progress; Isolated regression=in_progress; no overall PASS claimed |

- Fix 2a88e5a: explicit token.Close() in finally rather than PyHANDLE context-manager assumption. Fast gate (the seven original native tests) executes before the complete selected Windows network regression (155 cases at baseline); no test assertions removed. 45bb4b9 fast gate verified successful on job 149092830348, with overall run status as shown above.
- Fix aea0147 and 9aeba6e: scope the default owner of newly created objects to the process's own user for dedicated SCM lifetime. Elevated runner can otherwise use Administrators as the default owner for SQLite-created WAL/SHM. Restore previous default owner on scope exit, close token, do not enable privileges or add any allowed SID. Same owner/SYSTEM DACL checks still required. Native test fixture exercises this process-scoped operation.
- Fix 3e481a1: use win32security.ImpersonateNamedPipeClient (not win32pipe); ensure RevertToSelf after token identification, retain SID/session/operation/PID checks, handle early pipe client disconnect. References: [pywin32 security module](https://mhammond.github.io/pywin32/win32security.html), [SetTokenInformation](https://timgolden.me.uk/pywin32-docs/win32security__SetTokenInformation_meth.html), [Microsoft named-pipe impersonation](https://learn.microsoft.com/en-us/windows/desktop/api/namedpipeapi/nf-namedpipeapi-impersonatenamedpipeclient).
- Separate [SCM Lab workflow](../../../.github/workflows/windows-scm-lab.yml) on hosted Windows Server 2022, [SCM lifecycle fixture](../../../tools/scm_lab/test_scm_lifecycle.py) and [host](../../../tools/scm_lab/host.py). Actual SCM creates unique demand-start service, starts LocalSystem host, verifies current SYSTEM identity, opens protected DPAPI-encrypted Outbox, verifies authenticated read-only pipe against actual SCM PID, stops, restarts with existing DPAPI key required, stops, removes disposable state and service, verifies SCM absence. Intentional offline transport and empty synthetic fixture, no real credentials, data, autostart, recovery actions, or enforcement. Actual job 149092997886: 1 passed in 1.47s; pip check and Python socket guard passed. This is a lifecycle smoke, not full live network service under SYSTEM, not proof of standard-user isolation (runner client elevated), not automatic SCM crash recovery or client Windows 10/11 acceptance.
- Scoped changed Python files max 217 lines/file and 32 lines/function; no new dependency versions, no DACL relaxation, no new task IDs, main still 47a6b41d8b26de4d8ec6c261bc47eda95212da49. No deployment or actual user device changes. Keep Windows full selected regression, independent review, client OS, native tray, SCM recovery and production release gates OPEN until corresponding evidence exists. Source commits above are all on feature branch. This documentation-only receipt does not trigger another CI.
