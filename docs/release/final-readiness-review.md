# Final product acceptance / reviewer handover — 14 December 2026

> **Hồ sơ Lab lịch sử** · [OpenGuard Kids trên Railway](../final/README.md) · Tài liệu dưới đây mô tả bản cũ hoặc quy trình LAN riêng. Đợt nghiệm thu Cloud dùng duy nhất Windows 11 x64 và bảng C01–C14 trong tài liệu liên kết.

## Disposition: NO-GO for v1.0.0

The latest fully verified integrated **Lab** delivery at the time of this review is [22c2012](https://github.com/techeback-ctrl/OpenGuard/commit/22c2012ce5cd265eac1045ddbd4ea373de0558cf). This is a scoped source review and evidence consolidation, not an independent reviewer signature, Windows Client result, or production authorization. Keep the approved 90 tasks and 44 FR/AC unchanged. The canonical tasks file has 2/90 checked (T005 and T006); the canonical trace has 6 PARTIAL, 38 NOT RUN and no final PASS. These are formal recorded verdicts, not an implementation percentage.

## Verified baseline

| Evidence | Result | Exact reference |
|---|---|---|
| Linux regression | 1911 passed, 37 skipped | [run 49242363845](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49242363845/job/151491735340) |
| Windows native | 7/7 jobs; loopback 402; T086 3 x 67; isolated LOCK/UNLOCK 3/3 | [run 49242363807](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49242363807) |
| Windows packaging | Server offline install and TLS/login, EXE payload, relocation, 24 wheels, 13 files + checksum receipt | [job 151492257685](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49242363907/job/151492257685) |
| Runtime provenance | PSF 3.13.17 hash and Authenticode verified; transfer digest verified | [job 151491736074](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49242363907/job/151491736074) |
| LAN | Actual two Linux virtual IP interfaces, no default routes; synthetic journal and event flow | [job 151491735234](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49242363907/job/151491735234) |
| SCM lifecycle | 7 passed, earlier 28d3d8f only, not current SHA | [run 49226216039](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49226216039) |

[Integrated Lab artifact 16729971605](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49242363907/artifacts/16729971605), 87,256,009 bytes, expires 2026-12-28 08:17:32 UTC; outer SHA-256 ea779ed485b1fc0d2754a92e0c73a46d02cf49987362e023b2ff88a39ac8de63. SHA256SUMS receipt SHA-256 52940bf63421fefc66ac82ff7cc51e9f9b7c6945f5a880cdd5ecc0a1d96bc13d. Do not reuse that receipt for any new revision or call it production-ready.

## Patched runtime candidate

PSF [3.13.18](https://www.python.org/downloads/release/python-31318/) was released 25 October 2026 as security-only source. The source-only PSF release does not mean no redistributable Windows binaries exist. Qualify the separate Astral Python Build Standalone [immutable 20261211 release](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211), asset id 866116347, cpython-3.13.18+20261211-x86_64-pc-windows-msvc-install_only.tar.gz, 48,601,828 bytes, SHA-256 b2beeb6595d743546592a04c476f80b0f840073c04f281993b07499f7c80fa9e. Standard GIL build and existing CPython 3.13 ABI; third-party build, not PSF-signed Windows installer. Verify immutable release metadata, exact archive hash and repository attestation before execution; do not treat release immutability alone as attestation. New workflow tests archive refusals, native version/Tk/Expat/SSL/SQLite, offline Agent wheels and Server package. No fallback to unsigned/unverified archive. If qualification passes, separately adapt both strict ZIP/EXE allowlists and preserve all licenses, verify relocation on clean Client and re-run full regression at the actual patched delivery SHA. Review bundled OpenSSL/Expat/Tcl/MSVC dependency provenance and advisories. The current integrated Lab installer remains 3.13.17. The new upstream qualification archive is not the integrated installer.

## Source review findings (not independent sign-off)

| ID | Severity / status | Source and disposition |
|---|---|---|
| RR01 | Release blocker | tools/runtime_bundle.py pins 3.13.17 and explicitly marks security_current/production_release_allowed false. Qualify 3.13.18, review dependencies and then bind a new integrated EXE/archive to the new runtime. |
| RR02 | Scope / release blocker | agent/service/core_host.py: options explicitly returns synthetic=True; docs/lab-safety.md prohibits real-child data and arbitrary enforcement. Native approval cannot be inferred from an SCM record or simulated command journal. Verify academic requirements with the permitted Lab demonstration; any broader enforcement is a separately reviewed scope, not a silent switch. |
| RR03 | Release blocker | docs/release/client-lan-acceptance.md has C01-C14 NOT RUN for both Win10 and Win11. GitHub windows-2022 is Server, not Client; no accessible authorized Client VM or two-machine Lab established. |
| RR04 | Key lifecycle / privacy OPEN | agent/sync/key_provisioning.py returns existing sealed scoped HMAC and never replaces it; server/policy.py derives the device key only for a consented active bearer. Rotation/revocation cleanup and recovery across original key replacement need evidence. PRIVACY.md retains explicit limitations for WAL/snapshots and key lifecycle. Do not claim physical erasure. |
| RR05 | Integrity review OPEN | core_host.verify_stage hashes the allowlisted Agent/shared/fixtures source trees; core_installer.verify_runtime_tree validates ACL/owner and link structure, not a full post-install binary/dependency digest inventory. Review independently the trust boundary of the dedicated runtime, wheels and import path, plus real protected Core first start/restart. |
| RR06 | Removal/rollback OPEN | core_host.claim_first_start intentionally requires the original vault after claim. If first start is interrupted, preserve state and require authorized recovery. Normal removal retains protected Core state and is not Hybrid Deletion ACK. Verify safe rollback, revocation, cleanup and baseline DNS on both actual Client versions; no automatic broad deletion. |
| RR07 | Release identity / documentation OPEN | Setup EXE unsigned; independent sign-off, Authenticode decision, redistribution/license review, official Spec Kit convergence, actual installed-product video and complete handover still open. Do not publish tag until verified. |

Positive source controls checked: explicit Client-only administrator guard, demand-start SCM, exact owned record checks, separate Standard User UI, source receipt, authenticated local IPC, device/child consent check and scoped key provision, TLS/pinning, restrictive Lab endpoint. The review is targeted to release-critical paths, not a claim that every source file or privacy path was audited. Reviewer must inspect canonical PRIVACY.md, Constitution, traceability and evidence against actual installed behavior.

## Acceptance and evidence capture

Use existing [C01-C14 matrix](client-lan-acceptance.md), [Integrated Setup](integrated-setup.md) and [T086/T087 product acceptance](../evidence/final-product-acceptance.md). Keep only authorized disposable Client VM snapshots and synthetic roles; record exact final candidate source SHA, independently obtained receipt SHA, Windows edition/build and x64, network isolation and rollback capability, test case, expected/actual, elapsed seconds, result and redacted evidence. One Server and a separate Client for each of Win10 and Win11; do not grant real-child monitoring, alter global DNS/firewall/CA, or bypass client guards.

Operator record for each case: `Cxx | Win10/Win11 | exact SHA | expected | actual | elapsed | PASS/FAIL/NOT RUN | evidence reference | rollback`. Both OS columns remain NOT RUN. Do not record private keys, SID, full DB, passwords, tokens, pairing codes, real activity or identities. If any safety/consent/pinning/rollback check fails, stop normal operation and revert the authorized snapshot if restoration is not confirmed.

Independent reviewer: not assigned / decision OPEN. Owner release approval: conditional on verified gates, not issued for this candidate. T086/T087 and official trace unchanged.

## Demo capture checklist (actual footage only)

Capture after the final version is installed on the authorized Client and Server, with a separate take for the second Client OS. Use synthetic profile and .test domains, blur any credentials/identifiers, show UTC/VN timestamp and exact candidate short SHA. Do not label a previous synthetic demo as real. Suggested sequence (approximately 4–5 minutes, real recording and narration):

| Segment | Evidence visible on screen |
|---|---|
| 00:00–00:35 | Two independent machines, Win10/11 edition, installed candidate SHA, Dashboard TLS without certificate error. |
| 00:35–01:10 | Admin Core registration and manual start, Standard User Tray, explicit consent and pairing (mask code). |
| 01:10–02:00 | Per-device quota and schedule, actual warning/60s grace with labelled time-lapse if necessary, authorized ordinary app/NT6. |
| 02:00–02:50 | Parent LOCK/UNLOCK/ADD15, durable ACK and Tray; DNS UDP/TCP .test allow/block and management endpoint still available. |
| 02:50–03:35 | Actual temporary isolated LAN link loss, reconnect, durable sync, parent/child report parity and revocation/deletion status. |
| 03:35–04:40 | Normal restart/recovery, UI and owned SCM removal, baseline DNS/NT6 check and final result table. |

Record actual measurements uncut or mark time-lapse; keep failure/rollback evidence. No generated reenactment is accepted as actual native footage. The existing analysis/design report remains in reports/; this handover supplements it.

## Release decision

NO-GO until RR01–RR07, actual native cases, formal review/trace, final artifact receipts and owner approval close. Do not create a tag, publish release, deploy, modify main, or store real data. Keep the verified Lab artifact available only for the authorized synthetic Lab.
