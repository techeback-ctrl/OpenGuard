# T002 — Authorized hosted dependency verification (2026-12-09)

**Actual hosted dependency execution PASS; T002 IN PROGRESS.** Owner explicitly authorized bounded GitHub Actions for this increment. Baseline `d09abd801e544fac00d4b14b4fe8ce910b00e953`, isolated lab branch `lab/t002-dependency-runner`. No product runtime implementation, no main change, no deploy, no API key or active restriction. Constitution v0.1.34 and 44 FR/44 AC/90 task IDs preserved. All 44 primary product AC remain NOT RUN. Independent review not performed.

## Actual runs and recovery

- [Run 48273513419](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48273513419), [execution commit 9e6b1d0](https://github.com/techeback-ctrl/OpenGuard/commit/9e6b1d08d4950ebed96f0655553088bb0b6104d8): both resolve/verify/audit/install/smoke steps succeeded; both final job conclusions FAILURE due to artifact storage quota. Actual Linux job 148197179410, Windows job 148197179840; no artifacts available. Do not infer raw evidence from summary alone.
- [Run 48273938657](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48273938657), [execution commit 775e259](https://github.com/techeback-ctrl/OpenGuard/commit/775e259942d56f4409f02d47749f4fd9b7e60295): actual SUCCESS on both jobs (Linux 148198671530, Windows 148198670809). Recovery replaced artifact upload with bounded console frames for allowlisted public receipts. No artifact deletion or storage quota change. Code/workflow kept on isolated branch; no workflow merged into project.
- Local initial TDD 16 RED failures, 16 GREEN, 94 regression; BA actual 123 assertions, no JS errors/requests; correction to synthetic fixture URL to use actual fixture filename. Fallback emitter RED 4 failures/1 existing pass, GREEN 5/5, regression 99/99. Runner source file 242 lines, max function 27 lines. [Preparation](https://github.com/techeback-ctrl/OpenGuard/blob/9e6b1d08d4950ebed96f0655553088bb0b6104d8/docs/evidence/t002-runner/LOCAL-PREPARATION.md); [recovery](https://github.com/techeback-ctrl/OpenGuard/blob/775e259942d56f4409f02d47749f4fd9b7e60295/docs/evidence/t002-runner/ARTIFACT-RECOVERY.md).

## Exact target evidence

| Check | Ubuntu 24.04 / CPython 3.13.18 x86_64 | Windows Server 2022 / CPython 3.13.17 AMD64 |
|---|---|---|
| Runtime wheels | 15/15 registry SHA-256 matched | 2/2 registry SHA-256 matched |
| Tooling wheels | 5/5 matched | 6/6 matched |
| OSV exact-version queries | 20, zero matches | 8, zero matches |
| Runtime lock validator | 15 wheels, PASS | 2 wheels, PASS |
| Clean runtime install / pip check | PASS | PASS |
| Python regression | 99 passed, 0.62s | 99 passed, 1.63s |
| Dependency smoke | FastAPI 0.166.0, Uvicorn 0.56.0, SQLAlchemy 2.1.10 import PASS | psutil 7.2.2, pywin32 312 (win32api/win32service/win32serviceutil/win32pipe) import PASS |
| Windows client native gate | NOT RUN | BLOCKED, exit 2; Windows build 20348, product type 3 |
| Publisher attestations | 9/15 runtime present, 6 unavailable; 4/5 tooling present | 0/2 runtime present; 4/6 tooling present |

Links: [Linux lock](server/runtime/requirements.lock), [Windows candidate lock](agent/runtime/requirements.lock), [Linux registry](server/runtime/registry.json), [Windows registry](agent/runtime/registry.json), [Linux OSV raw](server/runtime/osv-raw.json), [Windows OSV raw](agent/runtime/osv-raw.json), [Linux smoke](server/smoke.log), [Windows smoke](agent/smoke.log), [Windows native gate](agent/native-gate.log), [manifest](manifest.json). Tooling audit and registry records included for both platforms.

All 46 recovered log-frame files (224552 bytes) verified independently against emitted length and SHA-256; exact text receipts stored including original line endings. Manifest records all file SHA-256 and sizes, execution commit/job IDs and summaries. No wheel binaries stored; raw pip download/install logs excluded intentionally, step exit codes in run logs; registry response, wheel digests, locks, OSV queries/responses, available public provenance payloads, lock-check, pip-check, regression and smoke receipts preserved. 28 exact package/version/target checks, including repeated tooling on different targets; not 28 distinct packages. OSV feed query time 2026-12-09, no skipped or paginated results; this is a known-advisory snapshot, not a guarantee of absence of vulnerabilities. All packages were resolved binary-only, no yanked wheel accepted.

## Remaining acceptance conditions

Actual hash-verified locks are candidate evidence only, not promoted to release requirements. PyPI HTTPS registry identity and SHA-256 verified; publisher attestation presence/raw payloads recorded, independent cryptographic signature and publisher verification NOT RUN. Review available attestations against expected publishers and document missing attestations; do not claim complete provenance. New Server transitive opentelemetry-api 1.46.1 requires privacy/source/egress review before approving dependency stack; no telemetry/exporter behavior or added external provider approved. New versions are observed resolved candidates, not a new runtime minimum/architecture decision. No actual application networking, schema, WSS, TLS handshake, child data or native restriction tested. Windows Server runner is not Windows 10/11 client lab. Authorized Windows client VM consent, snapshot/rollback, OS build/architecture and exact candidate wheel/clean install/import validation remain outstanding. Independent reviewer decision pending. T002 remains unchecked (0/90 complete); P1/T001/QA06 OPEN, G1 CONDITIONAL/BLOCKED for affected scope, G2/G3 NOT RUN; existing R/S/QA/A blockers retained. Owner limited runner authorization ends at this bounded dependency execution; no general CI/deploy authorization.
