# Windows 10/11 x64 client lab handover — T002 (PENDING)

This is an operator packet, not a test receipt. Use [existing detailed commands/checklist](../t002-final-review/WINDOWS-LAB-AND-REVIEW.md); this document supersedes no mandatory requirement and adds concrete handover evidence fields. Prior Windows Server 2022 build 20348 ProductType 3 evidence [native-gate.log](../t002-runner/run-48273938657/agent/native-gate.log) exit 2 cannot satisfy Windows client gate. No VM was provisioned.

## Select and authorize lab

Preferred supported Windows 11 AMD64 client VM with valid license; [Microsoft Evaluation Center](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-11-enterprise) is an option only if eligible and evaluation terms accepted, choose x64 not Arm64. Windows 10 22H2 regular support ended 2025-10-14; if required for target coverage, select an appropriately licensed and security-supported LTSC/ESU edition or document isolated compatibility lab and obtain explicit approval per existing gates. [Microsoft lifecycle](https://learn.microsoft.com/en-us/lifecycle/announcements/windows-10-end-of-support), [supported client versions](https://learn.microsoft.com/en-us/windows/release-health/supported-versions-windows-client). No change of original Windows 10/11 support requirement. One Windows 11 result does not prove Windows 10. Do not install on production/child machine or assume macOS host can run AMD64 guest. Use disposable isolated VM, adult role-play, synthetic data, standard-user testing, snapshot with verified restore. Do not provide credentials, serial numbers, host/user identifiers, license keys or real child data in receipts.

## Execute only after actual consent and dependency review

1. Record nonpersonal lab ID, operator/Owner scope consent, OS edition/build/architecture, ProductType=1, CPython 3.13 x64 (current lock target), security patch status and snapshot/rollback proof. Windows major version alone is insufficient; verify workstation type and client build. On unsupported target stop. No platform bypass. Read-only commands in prior checklist.
2. Reacquire the [exact runtime](../t002-runner/run-48273938657/agent/runtime/requirements.lock) and [tooling](../t002-runner/run-48273938657/agent/tooling/requirements.lock) candidate wheel sets from recorded registry URLs, compare current PyPI and actual SHA-256, refresh OSV and record available publisher verification and reviewer disposition for missing attestations. Review native binaries before execution. Stop at any mismatch/new finding. Candidate hashes unchanged in this handover.
3. Follow prior clean separate venv install commands only after review/authorization: offline --no-index --only-binary=:all: --require-hashes, check tooling and runtime separately, existing lock validator, pip check, environment validator and project pytest. Require actual exit 0 on authorized client. For pywin32 upstream [README at exact version](https://github.com/mhammond/pywin32/blob/2a277cb5552756c2b4d42b524dc36d25e0bb6354/README.md) warns against post-install script inside venv; do not invoke it or install globally. No Windows Service installation/start, process termination, ACL/registry/firewall/DNS modification or machine restriction in T002. Do not use administrative privileges unnecessarily.
4. Save sanitized logs and actual exit codes, manifest SHA-256 and Git commit, confirm snapshot restore/cleanup, return to independent reviewer. No inferred PASS from prior Server result. Product AC/native enforcement tests remain separately NOT RUN.

## Operator receipt (blank)

| Required field | Status |
|---|---|
| Lab ID, authorized operator and consent reference | PENDING |
| OS edition/build, AMD64, ProductType=1, license/security support | PENDING |
| CPython patch version, bitness, snapshot and restore evidence | PENDING |
| Candidate commit, locks, wheel hashes and review disposition | PENDING |
| Fresh audit and approved isolated install/pip check | NOT RUN |
| Actual environment gate and imports on client | NOT RUN |
| Actual project regression and sanitized evidence hashes | NOT RUN |
| Cleanup/restore and exceptions | NOT RUN |
| Independent reviewer decision | PENDING |
| Owner acceptance | PENDING |

Use separate receipt for each tested OS/target. Do not claim Windows 10 and Windows 11 both validated from one client run. No service activation or real restriction authorized.

## Current candidate pointer (2026-12-09, supersedes old lock references only)

Use [current transport runtime lock](../t002-network-transport/agent/runtime/requirements.lock) and [current tooling lock](../t002-network-transport/agent/tooling/requirements.lock) after actual package-specific reviewer/Owner disposition and consent. With the current checkout run the existing lock validator with `--profile agent --transport`, and verify client library import `from websockets.asyncio.client import connect` plus exact version 17.4 in runtime venv. See [run receipt](../t002-network-transport/README.md). The same universal wheel is cryptographically verified in Linux and hash-matched on Windows Server; no Windows client wire test. No VM provisioned, no acceptance fields filled; all prior safety requirements remain. Use the new candidate locks, not the historical base lock in prior example commands. Do not run service/global post-install or real restriction.


## Current authoritative handover pointer (2026-12-09)

Historical checklist/lock references above retained as evidence. For the next actual review/lab use [consolidated readiness receipt](../t002-readiness-consolidation/README.md), [residual decisions](../t002-readiness-consolidation/RESIDUAL-DECISIONS.md) and [current Windows client runbook](../t002-readiness-consolidation/WINDOWS-CLIENT-RUNBOOK.md). Do not execute the older base-lock commands. All approval and execution fields remain pending; no gate waived.
