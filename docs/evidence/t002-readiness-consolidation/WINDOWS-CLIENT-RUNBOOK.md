# T002 — Current Windows 10/11 x64 Client Lab runbook (NOT RUN)

Use this single current runbook instead of older base-lock commands. This is a planned operator procedure, not a script executed or native receipt. Baseline 677bb0b2e35b40cdf2394618b8ac77681bc21bc6; current project checkout must contain the verified candidate files. Prior Windows Server 2022 ProductType=3, build 20348, exit 2: [actual native gate](../t002-network-transport/agent/native-gate.log). It does not satisfy Windows client.

## Authorization and safety first

- Real operator and Owner consent for specific nonpersonal lab ID, isolated licensed Windows 10/11 x64 client VM, adult role-play and synthetic only; prefer supported Windows 11 AMD64; Windows 10 use supported/licensed edition/ESU/LTSC or approved isolated compatibility lab as applicable. No production/child machine. One result never stands for both OSes; IV.6 native Windows 10 AND 11 coverage remains required; reviewer/Owner confirm setup receipt coverage. No actual VM or consent exists in this report.
- Record OS edition/build/architecture/security support, Python minor/patch, actual ProductType=1, VM snapshot and tested rollback/restore before installation. CPython 3.13 AMD64 is exact lock target; Python >=3.11 remains product requirement. Do not substitute Arm64 or Windows Server.
- Independent risk review and Owner authorization of exact candidate for this lab only; review [11 decisions](RESIDUAL-DECISIONS.md) and current [reconciliation](lock-reconciliation.json). No source/binary review or fresh audit inferred. Refresh OSV, reacquire only exact recorded wheel URLs, compare actual SHA-256/size to current official registry and lock, verify available publisher attestations and review missing ones. Do not execute until applicable risk disposition is approved. Record actual package registry/source/audit receipts; stop on any mismatch, yanked artifact, advisory or unresolved applicable gate. No unapproved new dependency.
- Standard user; no unnecessary admin, no global pywin32 install/post-install, no Service installation/start, process termination, firewall/DNS/registry/ACL changes, machine lock or restrictions. Use disposable separate venvs. No secrets, hostname/account names, keys, serials, license values or child data in evidence.

## Exact current inputs

| File | Git blob |
|---|---|
| [Agent runtime lock](../t002-network-transport/agent/runtime/requirements.lock) | 655c14d44aa07aa2534b0c42f23604ae543d2a2e |
| [Agent tooling lock](../t002-network-transport/agent/tooling/requirements.lock) | f00ae520f65a8a43bf0b6b2bec57a1513632e3cd |
| [Agent runtime registry](../t002-network-transport/agent/runtime/registry.json) | b5224a154ac97b8bceedb64e7bdb82c2cb7fed45 |
| [Agent tooling registry](../t002-network-transport/agent/tooling/registry.json) | 11c21064e3a1836a3fedd1adac7d570a56f9fea5 |

Runtime 3 wheels: psutil 7.2.2, pywin32 312, websockets 17.4. Tooling 6 wheels. Wheelhouses must be empty at acquisition then contain only exact reviewed files, separate runtime/tooling. Use new candidate, not old base. Store wheel bytes locally only in disposable lab; do not commit binaries/secrets.

## Read-only preflight (after consent)

From the verified checkout, operator runs and records actual commands/output/exit codes, sanitizes logs:

```powershell
Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber,OSArchitecture,ProductType
py -3.13 -c "import platform,struct,sys; print(sys.version.split()[0],platform.system(),platform.machine(),struct.calcsize('P')*8)"
git rev-parse HEAD
git hash-object docs/evidence/t002-network-transport/agent/runtime/requirements.lock
git hash-object docs/evidence/t002-network-transport/agent/tooling/requirements.lock
```

Stop if not authorized Windows 10/11 x64 client, ProductType 1, CPython 3.13 AMD64 with 64-bit pointer, exact approved commit and Git blobs. Git checkout line-ending conversion may change file bytes; compare and restore exact committed bytes by verified method before use, do not silently accept changed hashes. Record snapshot and restore evidence. No network/installation command until prior review conditions met.

## Offline clean install and readiness (only after review/consent)

Use verified local wheelhouses `wheelhouse/agent-tooling` and `wheelhouse/agent-runtime`; paths relative to verified checkout. The commands below are a planned sequence; preserve actual outputs and **stop at any nonzero exit**. This procedure uses existing checkers/tests, no new runtime feature.

```powershell
$base = "docs/evidence/t002-network-transport/agent"
$tool = ".\.venv-t002-tool\Scripts\python.exe"
$runtime = ".\.venv-t002-runtime\Scripts\python.exe"
function Assert-ExitZero { if ($LASTEXITCODE -ne 0) { throw "T002 command failed; stop and record exit code $LASTEXITCODE" } }

if ((Test-Path .venv-t002-tool) -or (Test-Path .venv-t002-runtime)) {
    throw "Use fresh disposable virtual environments"
}
py -3.13 -m venv .venv-t002-tool
Assert-ExitZero
py -3.13 -m venv .venv-t002-runtime
Assert-ExitZero
& $tool -m pip --isolated --disable-pip-version-check install --no-index --only-binary=:all: --require-hashes --find-links wheelhouse/agent-tooling -r "$base/tooling/requirements.lock"
Assert-ExitZero
& $tool -m pip check
Assert-ExitZero
& $tool tools/check_dependency_lock.py --profile agent --transport --lock "$base/runtime/requirements.lock" --wheelhouse wheelhouse/agent-runtime
Assert-ExitZero
& $runtime -m pip --isolated --disable-pip-version-check install --no-index --only-binary=:all: --require-hashes --find-links wheelhouse/agent-runtime -r "$base/runtime/requirements.lock"
Assert-ExitZero
& $runtime -m pip check
Assert-ExitZero
& $runtime -I -B -c "from websockets.asyncio.client import connect; import websockets; assert websockets.__version__ == '17.4'; print('WebSocket client import OK')"
Assert-ExitZero
& $runtime -B tools/check_environment.py --profile agent
Assert-ExitZero
& $tool -m pytest -q
Assert-ExitZero
```

Expected actual client gate exit 0, Python/SQLite/TLS capability, psutil and win32api/win32service/win32serviceutil/win32pipe import PASS and WebSocket client import 17.4; pytest expected at least current 96 tests with no mandatory failure/skip (check actual collection and exact baseline). Any different result requires investigation; no auto-pass. Record separate actual OS receipts, not a Server substitution or full Windows WSS/product acceptance. T002 setup does not authorize starting Windows Services or running enforcement. WSS wire and pin rotation/full auth on product remain at existing later tasks/gates.

## Evidence to return (blank)

| Field | Status |
|---|---|
| Nonpersonal lab ID, operator, actual consent and approved scope | PENDING |
| OS edition/build/architecture, ProductType 1, security support and Python patch | PENDING |
| Snapshot/restore evidence and isolation | PENDING |
| Exact commit and four reviewed candidate lock references, actual target wheel SHA-256 | PENDING |
| Fresh registry/audit/provenance and package-specific decisions | PENDING |
| Actual commands, exit codes, clean install and pip check | NOT RUN |
| Native environment gate and WebSocket import | NOT RUN |
| Actual regression and evidence digest/links | NOT RUN |
| Cleanup/restore and deviations | NOT RUN |
| Independent reviewer and Owner decisions | PENDING |

No identity, consent, snapshot, native result or signature filled. Restore disposable VM, preserve sanitized receipt, report any failure rather than changing system policies or bypassing validator. No automatic T002 closure.
