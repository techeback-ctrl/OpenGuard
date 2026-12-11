# Core Agent Time Accounting & Quota Enforcement — Lab increment

Date: 2026-12-11 (UTC+7). Branch `001-openguard-kids-mvp`. Source commit [42b35e3](https://github.com/techeback-ctrl/OpenGuard/commit/42b35e3bcc2f9f1329b5b85ae302ce8a7fc881ee).
Scope: FR-014–018 / AC-014–018; T031–035, T037–041; existing heartbeat, policy and command journal integration. No new normative task or acceptance IDs. Q1/Q2/Q4/Q5 design retained; full acceptance remains open.

## Baseline

WSS lifecycle source a4cbefe: Windows 158 PASS, Linux 361 PASS (8 platform/opt-in skips), SCM 2 PASS; verified in [Windows recovery evidence](../windows-service-recovery/README.md).

## Implemented

- `agent/time/clock.py`: in-memory authenticated server UTC anchor with monotonic elapsed time, 72-hour policy confirmation lifetime, committed time floor, rejection of invalid/regressed proof and minimal technical clock anomaly indicator. Wall clock is diagnostic only. Restart cannot reconstruct a trusted anchor without fresh authenticated server time; safe stop when proof unavailable.
- `agent/time/schedule.py`: UTC+7 calendar, Monday-first 336 half-hour slots, weekday/weekend quota and trusted midnight classification.
- `agent/time/usage.py`: strict transient synthetic session observations, foreground/managed/visible, first 300 idle seconds, lock/sleep/out-of-scope exclusions, NT6 exemption. No process identity, titles, keyboard content, screenshot, browsing history or persisted per-app samples.
- `agent/time/store.py`, `quota.py`: encrypted singleton operational counter in the existing per-device command journal DB. SQLite BEGIN IMMEDIATE, FULL synchronous, secure_delete, AES-GCM with scoped AAD. No separate allowance ledger or ActivityEvent expansion. Each active eligible trusted UTC second is reserved and committed once before the synthetic decision; repeated reads cannot double debit. A decision expires at the end of that second. Unknown/unobserved intervals are not measured. Grace expires after 60 seconds following the last reserved quota second; no extra debit. No grace for manual lock, schedule or initially zero quota; policy changes preserve usage. Persist current day, used_sec, trusted floor, paid-second marker, grace deadline, previous remaining balance and clock anomaly boolean; purpose is current enforcement/checkpoint only, not reporting or reconstruction of deleted activity.
- Read committed LOCK/UNLOCK/ADD15 state under the same SQLite write transaction as the quota snapshot, not an additional credit counter. ADD15 uses existing deduplicated 900s per command receipt; current-day only, no manual lock/schedule bypass. Existing CommandClient continues to authenticate WSS and commit receipt before ACK; synthetic eligibility checks managed/visible scope and confirmed policy. ACK still means synthetic journal effect, not verified OS restriction.
- `agent/time/runtime.py`: caller-owned quota/pinned heartbeat/verified policy composition; observe locally, sync separately via the caller. Real HTTPS heartbeat/policy integration and WSS command + deletion test. Activity deletion must not reset operational quota.
- Test suite adds 20 test functions (26 cases including 7 parameter variants), including 3-minute countdown, exact 60-second grace, threshold math, ADD15 rearm, same-second dedup, idle boundary, independent device budgets, rollover, wall/monotonic rollback, offline expiry, restart, corrupt state/transaction failure, verified policy change, live command ACK and deletion.

## Test receipts at capture

| Workflow | Run | Observed status |
|---|---|---|
| Linux | [48704300706](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48704300706) | SUCCESS: 387 passed, 8 skipped, 1 warning in 101.45s |
| Windows | [48704300791](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48704300791) | IN PROGRESS; dependency install, WSS focused regression and native gate SUCCESS; focused quota regression running, selected full regression pending |
| SCM | [48704300774](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48704300774) | success: No broken requirements found.; 1 passed in 1.19s; 1 passed in 61.80s (0:01:01) |

Expected distinct case totals if all collected: Linux 387 passing + existing 8 platform/opt-in skips; selected Windows 184 passing; SCM 2 separate. Do not count focused repeats twice. Actual totals require completed CI logs. No verified behavioral RED claimed in this increment. Scoped source indentation inspection: max 281 lines/file, max 23 lines/function, not full A09.

## Limits and next acceptance

Lab only. No native Windows session/foreground/idle sensor, independent periodic production Service scheduler, actual Tray countdown/status/warning wiring, quota-generated app events, OS/app/network restriction actuator, group quota (SHOULD), or persistent WSS command worker wired into native Service yet. The caller must enforce the decision validity deadline and reliable sampling; one-second reservation can overcount a partial final second and miss unobserved intervals. Actual stopwatch <=30s/hour, <=5s native schedule application and online command-to-effective-restriction latency still require licensed Windows 10/11 Lab. Current grace and accounting treat only ordinary eligible use; no actual emergency call. Full database rollback/deletion by privileged operator, native DPAPI/ACL integration of new quota state, protected installer, real reboot time proof and native NT6 acceptance remain open. Operational counter is encrypted current device state, not a history; production retention/removal on unenrollment and privacy inventory review still required. Normal restart must use initialize=False; explicit initialize=True is enrollment-only in Lab, not authorization for replacing missing state. No production deployment, main change, OpenAI API key, or restriction of a real machine. Keep formal acceptance gates and independent review open.

## Final synthetic Quota Engine regression

Verified on source commit `42b35e3bcc2f9f1329b5b85ae302ce8a7fc881ee`, 2026-12-11 (UTC+7).

- [Linux 48704300706](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48704300706): 387 passed, 8 platform/opt-in skips, 1 warning in 101.45s.
- [Windows 48704300791](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48704300791): WSS focused 6/6, 7 native checks in 14.68s, quota focused 26/26 in 37.73s, full selected regression 184 passed in 975.99s.
- [SCM 48704300774](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48704300774): 1 passed in 1.19s and 1 passed in 61.80s.

Synthetic hosted Lab increment PASS for this source revision. No native Windows sensor, actual lock/network enforcement, Windows 10/11 client or production acceptance implied. The next native session integration requires its own evidence.
