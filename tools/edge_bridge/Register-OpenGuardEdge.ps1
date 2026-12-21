# Run separately in a consenting Standard User lab account. No service or network changes.
[CmdletBinding()]
param([switch]$Remove, [switch]$BuildOnly)
$ErrorActionPreference = 'Stop'
if ($Remove -and $BuildOnly) { throw 'Select one action.' }
$folder = Join-Path $env:LOCALAPPDATA 'OpenGuardKidsEdge'
$exe = Join-Path $folder 'OpenGuardEdge.exe'
$manifest = Join-Path $folder 'host.json'
$key = 'HKCU:\Software\Microsoft\Edge\NativeMessagingHosts\com.openguard.kids'
$origin = 'chrome-extension://cmamjkpkhhicikcmjfkbnmodlplgfnce/'
$source = Join-Path $PSScriptRoot 'OpenGuardEdge.cs'
$compiler = Join-Path $env:SystemRoot 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'

function Build-OpenGuardEdgeHost([string] $OutputFile) {
    & $compiler /nologo /target:exe /platform:x64 /optimize+ /warnaserror+ "/out:$OutputFile" $source
    if ($LASTEXITCODE -ne 0) { throw 'Native host build failed.' }
}

if ($BuildOnly) {
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('OGK-Edge-' + [guid]::NewGuid().ToString('N') + '.exe')
    Build-OpenGuardEdgeHost $temp
    Write-Output $temp
    return
}
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
if ($identity.Groups.Value -contains 'S-1-5-32-544') { throw 'Use the standard Windows account.' }

if ($Remove) {
    $owned = Get-Item -LiteralPath $key
    if ($owned.GetValue('') -ne $manifest -or $owned.ValueCount -ne 1 -or $owned.SubKeyCount) {
        throw 'Registration changed. Nothing removed.'
    }
    foreach ($file in @($folder, $manifest, $exe)) {
        if ((Get-Item -LiteralPath $file).Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw 'Unexpected link. Nothing removed.'
        }
    }
    $hostInfo = Get-Content -LiteralPath $manifest -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($hostInfo.path -ne $exe -or $hostInfo.name -ne 'com.openguard.kids' -or
        $hostInfo.allowed_origins.Count -ne 1 -or $hostInfo.allowed_origins[0] -ne $origin) {
        throw 'Registration changed. Nothing removed.'
    }
    Remove-Item -LiteralPath $key
    Remove-Item -LiteralPath $manifest, $exe
    if (-not (Get-ChildItem -LiteralPath $folder -Force)) { Remove-Item -LiteralPath $folder }
    return
}

$module = Join-Path $env:LOCALAPPDATA 'OpenGuardKidsCloudLab\View\Lib\site-packages\agent\tray\web_host.py'
if (-not (Test-Path -LiteralPath $module -PathType Leaf)) { throw 'Install the matching OpenGuard Kids UI first.' }
if ((Test-Path -LiteralPath $folder) -or (Test-Path -LiteralPath $key)) { throw 'Existing registration or files. No changes.' }
New-Item -ItemType Directory -Path $folder | Out-Null
try {
    Build-OpenGuardEdgeHost $exe
    $config = @{
        name = 'com.openguard.kids'
        description = 'OpenGuard Kids'
        path = $exe
        type = 'stdio'
        allowed_origins = @($origin)
    } | ConvertTo-Json
    [IO.File]::WriteAllText($manifest, $config, [Text.UTF8Encoding]::new($false))
    $parent = Split-Path -Parent $key
    if (-not (Test-Path -LiteralPath $parent)) {
        New-Item -Path $parent -Force | Out-Null
    }
    New-Item -Path $key -Value $manifest | Out-Null
} catch {
    foreach ($file in @($manifest, $exe)) {
        if (Test-Path -LiteralPath $file -PathType Leaf) { Remove-Item -LiteralPath $file }
    }
    if (-not (Get-ChildItem -LiteralPath $folder -Force)) { Remove-Item -LiteralPath $folder }
    throw
}
Write-Output 'OpenGuard Kids Edge host registered for the current user.'
