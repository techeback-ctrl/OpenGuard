# Windows 10/11 x64 lab — T002 acceptance checklist (PENDING)

This is a preparation/checklist, not an executed test report. Prior runner: Windows Server 2022, build 20348, product_type=3, CPython 3.13.17 AMD64; psutil 7.2.2 and pywin32 312 import PASS on Server only. Client gate exit 2. Microsoft [Win32_OperatingSystem ProductType](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-operatingsystem): workstation=1, domain controller=2, server=3. The prior runner cannot satisfy client VM requirement.

## Prerequisites (all pending until actually provided)

- [ ] Owner/lab operator approves specific Windows 10 or 11 x64 client VM, adult-only synthetic fixture scope; no real child data, no production machine, no unnecessary elevated privileges.
- [ ] Valid Windows license/support and isolated network policy; identify VM by nonpersonal lab ID, record actual edition/build, CPU architecture, Python version and pointer width, no hostnames, account names, license keys, serials or secrets.
- [ ] Snapshot and documented rollback plan before test; verify ability to restore. No Windows Service install/start, firewall/DNS change, OS lock or active restriction in T002.
- [ ] Resolve the Windows candidate from existing exact verified registry records; complete publisher/source/independent security review, refresh OSV and verify downloaded bytes. No unverified installer or new provider. Keep clean dedicated runtime and tooling environments.
- [ ] Capture actual test logs, record evidence digest/commit, reviewer and Owner decisions.

## Read-only platform check after consent (not run)

In the authorized lab, from the verified project checkout, execute:

```powershell
Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber,OSArchitecture,ProductType
py -3.13 -c "import platform,struct,sys; print(sys.version.split()[0],platform.system(),platform.machine(),struct.calcsize('P')*8)"
```

Expected: Windows 10 or 11 client, ProductType 1, x64/AMD64, CPython >=3.11. Candidate lock is CPython 3.13 AMD64; other Python minors need their own resolution and checks. Do not claim Windows 10 and 11 both tested from one VM.

## Clean target install after package review and consent

Use dedicated verified wheelhouses for the [Windows runtime lock](../t002-runner/run-48273938657/agent/runtime/requirements.lock) and [Windows tooling lock](../t002-runner/run-48273938657/agent/tooling/requirements.lock). Reacquire exact artifacts from recorded registry URLs, verify SHA-256 against committed candidate and fresh trusted registry data, no unapproved extras. Record actual publisher proof/risks and complete advisory check before installing. Local offline install only, separate environments. Use existing validator via the verified tooling environment before runtime install:

```powershell
py -3.13 -m venv .venv-t002-tool
py -3.13 -m venv .venv-t002-runtime
$tool = ".\.venv-t002-tool\Scripts\python.exe"
$runtime = ".\.venv-t002-runtime\Scripts\python.exe"
$base = "docs/evidence/t002-runner/run-48273938657/agent"
& $tool -m pip install --no-index --only-binary=:all: --require-hashes --find-links wheelhouse/agent-tooling -r "$base/tooling/requirements.lock"
& $tool -m pip check
& $tool tools/check_dependency_lock.py --profile agent --lock "$base/runtime/requirements.lock" --wheelhouse wheelhouse/agent-runtime
& $runtime -m pip install --no-index --only-binary=:all: --require-hashes --find-links wheelhouse/agent-runtime -r "$base/runtime/requirements.lock"
& $runtime -m pip check
& $runtime tools/check_environment.py --profile agent
& $tool -m pytest -q
```

Stop at any nonzero exit, preserve sanitized actual logs and exit code; do not run next step on a failed validation. No automatic native acceptance. Smoke must show actual Windows client build/architecture, psutil and win32api/win32service/win32serviceutil/win32pipe imports and environment gate exit 0. Product AC and G3 remain separately NOT RUN; Windows lab readiness is only T002.

## Independent reviewer acceptance (blank)

| Item | Actual result / evidence |
|---|---|
| Reviewer identity/role and independence from implementation | PENDING |
| Candidate commit/lock and publisher verification or documented risk decision per package | PENDING |
| Actual FastAPI telemetry/egress privacy evidence or safe candidate decision | PENDING |
| Windows VM consent, OS/build, snapshot/rollback | PENDING |
| Actual native package install/import, pip checks, regression and raw evidence | PENDING |
| Reviewer findings / required corrections / decision | PENDING |
| Owner acceptance after all required evidence | PENDING |

No reviewer or Owner signature implied. Keep T002 unchecked until genuine acceptance. Record unresolved items, do not waive required gates.
