# Windows native foundation — scoped hosted Lab evidence

Date: 2026-12-10 (UTC+7). Branch: `001-openguard-kids-mvp`.
Baseline [aa08ece](https://github.com/techeback-ctrl/OpenGuard/commit/aa08ece49faaec06046a720c6392914fe26c811f), 358 passing Linux tests. Existing T009/T020/T027/T081/T086 and relevant network, privacy and recovery requirements. No AC closure or Windows client equivalence claimed.

## Hosted CI receipts

| Commit | Run | Observed result |
|---|---|---|
| fea71be | [48519908974](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48519908974) | Workflow initialization failed; YAML pip colon syntax corrected |
| 287d3cc | [48520286642](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48520286642) | Windows dependency install stopped on Linux SQLAlchemy hash; platform-specific wheel selection corrected |
| 588b31f | [48520481710](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48520481710) | IN PROGRESS; dependency install and pip check step succeeded; no native test PASS claimed. |
| 588b31f | [48520481798](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48520481798) | Linux: 1 failed, 357 passed, 7 platform skips in 96.27s; Chromium DevTools startup timed out |
| 1ba0f13 | [commit](https://github.com/techeback-ctrl/OpenGuard/commit/1ba0f13223ee0b58972df0e71a0157da01dfaf32) | Bounded Chromium startup allowance 12 to 40 seconds; no assertion weakened, regression confirmation required |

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
