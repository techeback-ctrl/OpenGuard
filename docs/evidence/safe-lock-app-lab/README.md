# OGK Safe Lock & Application Blocking — scoped owned-application Lab

Date: 2026-12-11 (UTC+7). Branch `001-openguard-kids-mvp`. Code [4a7a92c](https://github.com/techeback-ctrl/OpenGuard/commit/4a7a92cd7dd5446034db22da8e4d979b00d0f1a3).
Related existing T043/T044/T048/T049 and FR-004, FR-006, FR-021/022; Q1-C/D/E/F/G, Q2 valid-operation constraints. No new requirement/task IDs or formal gate closure.

## Baseline

[Native quota evidence](../native-session-quota/README.md): source 2ce3b3b; 405 Linux PASS, 204 selected Windows PASS, 3 SCM PASS; WSS/Tray synthetic ACK timing and 20s stopwatch verified.

## Implementation scope

- [shared/safety.py](../../../shared/safety.py) defines logical school/emergency/OS safety/administration/status/server-channel exceptions. Roles are assigned only by the explicit local fixture registry, not a remote policy or an IPC observation. Unknown targets are never eligible for restriction. Real school/111/emergency access is not exercised or called.
- [App rules](../../../agent/policy/app_rules.py) strictly typed executable name and SHA-256, authoritative hash matches survive renaming. A name-only match with differing executable bytes is unverified; conflicting hash actions produce safe stop rather than unsafe enforcement. Explicit app allow does not override manual lock, schedule or quota. Ordinary app block rules still apply during quota grace. Safe roles take precedence. No new policy fields, raw path history, process inventory or ActivityEvent additions.
- [QuotaRuntime](../../../agent/time/runtime.py) and [NativeQuota](../../../agent/time/native_runtime.py) expose an internal read-only decision, tied to current authenticated policy version, trusted time, valid-until deadline and fresh visible managed session. Loss of observation, expired/uncertain proof and changed/unconfirmed policy yield safe stop. Quota/WSS command journal stays authoritative; no added remote commands or application IPC action. No extra debit from app decisions.
- [AppController](../../../agent/policy/app_controller.py) evaluates admission and reconciles an explicitly registered owned cooperative fixture, not arbitrary processes. A closed outcome requires running-before, successful bounded close request and observed exit. An unverified exit cannot be reported as closed.
- [Owned-window Lab](../../../tools/app_lab/owned.py) launches only the fixed visible [fixture script](../../../tools/app_lab/fixture_window.py), with the known Python executable and own child process handle. Foreground observation uses pywin32 only to match registered child PID in the current session; no unrelated process list or content collection. No machine-wide process hooks, OS lockdown, service auto-install or terminating other applications. Launcher refuses a new ordinary fixture when admission says block. Cooperative stdin close lets the fixture exit normally; forced cleanup if needed is restricted to the test-created child. No claim of general process termination or pre-execution blocking.
- [Explanation UI](../../../agent/tray/explanations.py) distinguishes successful exit, refusal, unverified exit and safe stop. Rule-source label is explicitly a Lab fixture label, not a verified parent identity; production authorship/provenance still open.
- Native test checks actual renamed executable copy hash (not execution of the renamed copy), foreground owned target or safe no-match, signed app block, actual owned child process exit, refusal through the Lab launcher, preservation of separate simulated safe/unknown processes, hide/safe stop, real pinned WSS LOCK/UNLOCK and admission/exit/reopen. The UI remains normally closable and no real restrictions are applied. Synthetic active observation in this test is not proof of trusted native sensor provenance. The test invokes reconciliation explicitly; no production automatic app enforcement loop wired.
- Portable tests: precedence of manual/schedule/quota, all six safety roles, rename and name mismatch, conflicting/invalid scope, grace, truthful outcome, explanation, current command state and expired policy/view. 9 test functions with 16 collected portable cases expected; 3 Windows-only cases. Expected Linux 421 passing + 14 platform/opt-in skips, selected Windows 223 passing, focused 19, SCM 3. Actual counts require CI logs.

## CI receipts at capture

| Workflow | Run | Observed |
|---|---|---|
| Linux | [48735203213](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48735203213) | in_progress; Isolated regression=in_progress |
| Windows | [48735203203](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48735203203) | in_progress; Resolve exact Windows wheel hashes and install=success; Focused Safe Lock and owned application acceptance=success; Fast native quota command and stopwatch repro=in_progress; Focused WSS lifecycle regression (three repetitions)=pending; Seven Windows native checks=pending; Focused synthetic quota regression=pending; Focused native session and quota UI acceptance=pending; Windows loopback regression=pending |
| SCM | [48735203247](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48735203247) | in_progress; Install exact Lab candidates=success; Disposable manual LocalSystem SCM lifecycle=success; Live LocalSystem and Standard User recovery acceptance=in_progress; LocalSystem quota and separate Standard User idle signal=pending |

Code inspection: 11 changed Python files, max 201 lines/file, max 28 lines/function (scoped indentation inspection). No dependency change, main unchanged 47a6b41d8b26de4d8ec6c261bc47eda95212da49. No deployment or OpenAI API key. Focused runs overlap selected regression; never count them twice.

## Remaining gates

This is a constrained application Lab, not full Safe Lock or product acceptance. Full gate OPEN pending actual completed CI logs. Real arbitrary-app identification/termination and race/privilege/consent review, trusted identity and rule authorship, actual operating-system enforcement, independently verified WSS effective-state ACK (existing ACK still synthetic), permanent NT6 resources and accessibility on physical Windows client, native notification-area visibility, approved network/firewall/DNS scope, rollback and fail-open cleanup, physical Windows 10/11 acceptance, Privacy/Safety/Architecture and independent review remain OPEN. Do not close AC-021/022 or S04/QA07/R04 based on fixture exit alone. No machine-wide blocking or internet changes. Never test on real emergency or system/admin processes. Do not infer a native effective-action <5s guarantee from prior synthetic ACK/Tray latency.

### Verified progress update

- Windows run 48735203203, job 149813835487: Focused Safe Lock and owned application acceptance SUCCESS, fast quota command/stopwatch repro SUCCESS. Full Windows regression not yet complete; exact focused case counts and logs pending.
- SCM run 48735203247, job 149813835039: SUCCESS; 1 manual lifecycle passed in 1.50s, 1 recovery/security passed in 58.09s, 1 quota/separate-account idle passed in 17.84s.
- Linux run 48735203213, job 149813835148: success: 421 passed, 14 skipped, 1 warning in 107.53s (0:01:47).

The step conclusion verifies the focused step passed, not the physical client or full enforcement gates.

### Verified final application Lab regression

Source `4a7a92cd7dd5446034db22da8e4d979b00d0f1a3`, 2026-12-11 UTC+7:
- [Linux 48735203213](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48735203213), job 149813835148: 421 passed, 14 platform/opt-in skips, 1 warning in 107.53s.
- [Windows 48735203203](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48735203203), job 149813835487: 19 focused passed in 35.70s; real foreground matched registered fixture; actual cooperative exit verified for app_rule and manual LOCK; synthetic command ACK/Tray times 4.956s LOCK and 4.927s UNLOCK. Full selected regression 223 passed in 1135.83s. Native and quota gates also SUCCESS. Stopwatch errors .007s and .004s; accelerated trace error zero. No false assertion of machine-wide restriction.
- [SCM 48735203247](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48735203247), job 149813835039: manual lifecycle 1 passed in 1.50s, recovery/security 1 passed in 58.09s, quota/separate Standard User 1 passed in 17.84s.

Scoped application Lab regression PASS. Full OS enforcement, actual NT6 resources, authorship, effective-state ACK, Windows 10/11 physical client and independent review still open. DNS/network increment requires its own evidence.
