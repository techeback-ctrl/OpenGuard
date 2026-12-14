# Requires Windows PowerShell 5.1, manually elevated by the authorized Lab administrator.
# Verify this script and SHA256SUMS independently BEFORE running it.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidateSet('Install','Start','Stop','Restart','Status','Remove')][string]$Action,
    [Parameter(Mandatory=$true)][string]$CoreRoot,
    [string]$ReceiptSha256,
    [string]$Revision,
    [string]$ConfigDir,
    [switch]$AuthorizedLab
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

function Require-AdminClient {
    $id = [Security.Principal.WindowsIdentity]::GetCurrent()
    $admin = New-Object Security.Principal.WindowsPrincipal($id)
    $os = Get-CimInstance Win32_OperatingSystem
    if (-not $AuthorizedLab -or -not $admin.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator) -or
        $id.IsSystem -or [Diagnostics.Process]::GetCurrentProcess().SessionId -le 0 -or
        -not [Environment]::Is64BitProcess -or $os.ProductType -ne 1 -or
        -not $os.Version.StartsWith('10.')) { throw 'Authorized Windows 10/11 x64 Client admin only' }
}
function Assert-Private([string]$Path, [switch]$Directory) {
    $item = Get-Item -LiteralPath $Path -Force
    if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or ($Directory.IsPresent -ne $item.PSIsContainer)) {
        throw 'Unexpected protected path'
    }
    for ($parent = [IO.Directory]::GetParent($item.FullName); $null -ne $parent; $parent = $parent.Parent) {
        if ($parent.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Unexpected ancestor link' }
    }
    $acl = Get-Acl -LiteralPath $Path
    $sidType = [Security.Principal.SecurityIdentifier]
    $owner = $acl.GetOwner($sidType).Value
    $allowed = @('S-1-5-32-544','S-1-5-18')
    if ($owner -notin $allowed -or ($Directory -and -not $acl.AreAccessRulesProtected)) { throw 'Private owner/DACL required' }
    $seen = @{}
    foreach ($ace in $acl.GetAccessRules($true,$true,$sidType)) {
        $sid = $ace.IdentityReference.Value
        if ($sid -notin $allowed -or $ace.AccessControlType -ne 'Allow' -or
            (($ace.FileSystemRights -band [Security.AccessControl.FileSystemRights]::FullControl) -ne
              [Security.AccessControl.FileSystemRights]::FullControl)) { throw 'Private DACL required' }
        $seen[$sid]=$true
    }
    if ($seen.Count -ne 2) { throw 'Incomplete protected DACL' }
}
function New-Private([string]$Path) {
    if (Test-Path -LiteralPath $Path) { throw 'Fresh bootstrap directory required' }
    $acl = New-Object Security.AccessControl.DirectorySecurity
    $acl.SetSecurityDescriptorSddlForm('O:BAD:P(A;OICI;FA;;;BA)(A;OICI;FA;;;SY)')
    [IO.Directory]::CreateDirectory($Path,$acl) | Out-Null
    Assert-Private $Path -Directory
}
function Assert-Tree([string]$Root) {
    # Traversal is explicit and checks each node before descending.
    $stack = New-Object 'System.Collections.Generic.Stack[string]'
    $stack.Push($Root)
    while ($stack.Count -gt 0) {
        $path = $stack.Pop()
        $item = Get-Item -LiteralPath $path -Force
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Unexpected staging link' }
        $acl = Get-Acl -LiteralPath $path
        $allowed = @('S-1-5-32-544','S-1-5-18')
        if ($acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -notin $allowed) { throw 'Staging owner mismatch' }
        $seen = @{}
        foreach ($ace in $acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])) {
            $sid=$ace.IdentityReference.Value
            if ($sid -notin $allowed -or $ace.AccessControlType -ne 'Allow' -or
                (($ace.FileSystemRights -band [Security.AccessControl.FileSystemRights]::FullControl) -ne
                  [Security.AccessControl.FileSystemRights]::FullControl)) { throw 'Staging ACL mismatch' }
            $seen[$sid]=$true
        }
        if ($seen.Count -ne 2) { throw 'Incomplete staging ACL' }
        if ($item.PSIsContainer) { foreach ($child in Get-ChildItem -LiteralPath $path -Force) { $stack.Push($child.FullName) } }
    }
}
function Invoke-Checked([string]$Exe,[string[]]$Arguments) {
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw 'Installer phase failed; preserve protected files' }
}
function Read-Receipt {
    if ($ReceiptSha256 -cnotmatch '^[a-f0-9]{64}$' -or $Revision -cnotmatch '^[a-f0-9]{40}$') { throw 'Independent receipt and revision required' }
    $receipt = Join-Path $PSScriptRoot 'SHA256SUMS'
    Assert-Private $receipt
    if ((Get-FileHash -LiteralPath $receipt).Hash.ToLowerInvariant() -cne $ReceiptSha256) { throw 'Checksum receipt mismatch' }
    $files=@{}
    foreach ($line in Get-Content -LiteralPath $receipt) {
        if ($line -cnotmatch '^([a-f0-9]{64})  ([A-Za-z0-9_.-]+)$' -or $Matches[2] -in @('.','..') -or
            $files.ContainsKey($Matches[2])) { throw 'Invalid checksum receipt' }
        $files.Add($Matches[2],$Matches[1])
    }
    foreach ($name in @('Core-Setup.ps1','OpenGuard-Kids-Setup.exe','OpenGuard-Python-Runtime.zip',
                         'OpenGuard-Core-Admin-Tools.zip','OpenGuard-Kids-Core-UI-Lab.zip','SOURCE.txt')) {
        $file=Join-Path $PSScriptRoot $name
        Assert-Private $file
        if (-not $files.ContainsKey($name) -or (Get-FileHash -LiteralPath $file).Hash.ToLowerInvariant() -cne $files[$name]) {
            throw 'Delivery file digest mismatch'
        }
    }
    if ((Get-Content -LiteralPath (Join-Path $PSScriptRoot 'SOURCE.txt') -Raw).Trim() -cne $Revision) {
        throw 'Delivery revision mismatch'
    }
}
function Install-Core {
    Assert-Private $PSScriptRoot -Directory
    Assert-Private (Split-Path -Parent $CoreRoot) -Directory
    Assert-Private $ConfigDir -Directory
    if (Test-Path -LiteralPath $CoreRoot) { throw 'Core root exists; never overwrite state' }
    Read-Receipt
    $boot=Join-Path $PSScriptRoot ('bootstrap-'+[Guid]::NewGuid().ToString('N'))
    New-Private $boot
    $exe=Join-Path $PSScriptRoot 'OpenGuard-Kids-Setup.exe'
    $runtime=Join-Path $boot 'python'
    $argsLine='--prepare-runtime "'+$runtime+'"'
    $result=Start-Process -FilePath $exe -ArgumentList $argsLine -WorkingDirectory $boot -Wait -PassThru
    if ($result.ExitCode -ne 0) { throw 'Offline bootstrap runtime rejected' }
    $kit=Join-Path $boot 'kit'
    New-Private $kit
    Expand-Archive -LiteralPath (Join-Path $PSScriptRoot 'OpenGuard-Core-Admin-Tools.zip') -DestinationPath $kit
    Assert-Tree $kit
    $python=Join-Path $runtime 'python.exe'
    $venv=Join-Path $boot 'venv'
    $env:PYTHONDONTWRITEBYTECODE='1'
    Push-Location $boot
    try { Invoke-Checked $python @('-I','-B','-m','venv',$venv) } finally { Pop-Location }
    $runner=Join-Path $venv 'Scripts\python.exe'
    $env:PIP_CONFIG_FILE='NUL'
    Push-Location $boot
    try {
    Invoke-Checked $runner @('-I','-B','-m','pip','--isolated','--disable-pip-version-check','--no-cache-dir',
        'install','--no-index','--no-deps','--only-binary=:all:','--require-hashes','--no-compile',
        '--find-links',(Join-Path $kit 'wheels'),'-r',(Join-Path $kit 'requirements\agent-lab-windows-amd64-cp313.lock'))
    Invoke-Checked $runner @('-I','-B','-m','pip','--isolated','check')
    } finally { Pop-Location }
    Assert-Tree $boot
    $entry="import runpy,sys; sys.path.insert(0,sys.argv.pop(1)); runpy.run_module('tools.integrated_core',run_name='__main__')"
    # Use an explicit trusted import root, never the UI or process working directory.
    Push-Location $boot
    try {
        Invoke-Checked $runner @('-I','-B','-c',$entry,$kit,'--root',$CoreRoot,'--delivery',$PSScriptRoot,
            '--receipt-sha256',$ReceiptSha256,'--revision',$Revision,'--config-dir',$ConfigDir,'--authorized-lab')
    } finally { Pop-Location }
    Write-Host 'Core registered for manual start. Keep protected staging until acceptance; no pairing yet.'
}
Require-AdminClient
if (-not [IO.Path]::IsPathRooted($CoreRoot) -or $CoreRoot.StartsWith('\\') -or
    [IO.Path]::GetFullPath($CoreRoot) -cne $CoreRoot) { throw 'Explicit absolute local Core root required' }
# The privileged workflow always originates inside a fixed administrator-
# protected Program Files parent, never an arbitrary user-writable folder.
$base = Join-Path ([Environment]::GetFolderPath([Environment+SpecialFolder]::ProgramFiles)) 'OpenGuardKidsLab'
Assert-Private $base -Directory
if ($PSScriptRoot -ine (Join-Path $base 'Delivery') -or $CoreRoot -ine (Join-Path $base 'Core')) {
    throw 'Use the fixed administrator-controlled Lab installation paths'
}
Assert-Private $PSScriptRoot -Directory
if ($Action -eq 'Install') {
    if ($ConfigDir -ine (Join-Path $base 'Config')) { throw 'Use the fixed protected configuration directory' }
    Install-Core
    exit 0
}
Assert-Private $CoreRoot -Directory
$python=Join-Path $CoreRoot 'python\python.exe'
Assert-Private $python
Assert-Tree (Join-Path $CoreRoot 'python')
Push-Location $CoreRoot
try {
    Invoke-Checked $python @('-I','-B','-m','agent.service.core_installer',$Action.ToLowerInvariant(),
                             '--config',(Join-Path $CoreRoot 'core.json'),'--authorized-lab')
} finally { Pop-Location }
