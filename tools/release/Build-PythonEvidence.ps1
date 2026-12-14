# CI only: compare the original build interpreter and tooling before/after.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidateSet('Capture','Verify')][string]$Mode)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if ($env:GITHUB_ACTIONS -ne 'true') { throw 'Hosted CI only' }
$builder=Join-Path $env:pythonLocation 'python.exe'
if (-not (Test-Path -LiteralPath $builder -PathType Leaf)) { throw 'Pinned build interpreter missing' }
$probe=@'
import hashlib, importlib.metadata as meta, json, pathlib, sys
import packaging, pip, pytest
exe = pathlib.Path(sys.executable).resolve(strict=True)
assert exe == pathlib.Path(sys.argv[1]).resolve(strict=True)
assert sys.implementation.name == 'cpython' and sys.version_info[:2] == (3, 13)
assert sys.maxsize > 2**32 and pathlib.Path(sys.prefix).resolve() == exe.parent
def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
names = ('python.exe', 'python313.dll', 'python3.dll', 'pythonw.exe')
value = {'executable': str(exe), 'version': sys.version, 'prefix': sys.prefix,
         'files': {name: digest(exe.parent / name) for name in names},
         'tooling': {name: meta.version(name) for name in ('packaging', 'pip', 'pytest')}}
print(json.dumps(value, sort_keys=True, ensure_ascii=True))
'@
$raw=& $builder -I -B -c $probe $builder
if ($LASTEXITCODE -ne 0) { throw 'Build interpreter fingerprint failed' }
$raw=($raw -join ([Environment]::NewLine)).Trim()
$null=$raw | ConvertFrom-Json
$receipt=Join-Path $env:RUNNER_TEMP 'ogk-build-python-evidence.json'
if ($Mode -eq 'Capture') {
    if (Test-Path -LiteralPath $receipt) { throw 'Builder evidence already exists' }
    [IO.File]::WriteAllText($receipt,$raw)
    Write-Host 'Original builder fingerprint recorded'
} else {
    if ([IO.File]::ReadAllText($receipt) -cne $raw) { throw 'Original builder fingerprint changed' }
    Write-Host 'Original builder executable, DLLs and tooling versions unchanged'
}
