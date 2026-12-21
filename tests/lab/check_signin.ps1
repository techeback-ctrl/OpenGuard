# Read-only snapshot from the installed Standard User environment.
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'OpenGuardKidsCloudLab'
$name = Get-Content -LiteralPath (Join-Path $root 'service.txt') -Raw
if ($name -cnotmatch '\AOpenGuardKidsLab-[a-f0-9]{32}\z') { throw 'Unexpected binding' }
$service = Get-Service -Name $name
$service.Status
if ($service.Status -ne 'Running') { exit 1 }
$probe = @"
from agent.tray.product import clients_for
import sys

model = clients_for(sys.argv[1]).setup.status()
keys = ('state', 'runtime', 'heartbeat', 'paired', 'policy_version',
        'reason', 'dns_ready', 'dns_routed')
print({key: model.get(key) for key in keys})
ok = (model.get('state') == 'connected' and model.get('runtime') == 'running'
      and model.get('heartbeat') == 'online' and model.get('paired') is True
      and model.get('policy_version') is not None
      and model.get('dns_ready') is True and model.get('dns_routed') is True)
sys.exit(0 if ok else 1)
"@
& (Join-Path $root 'View\Scripts\python.exe') -I -B -c $probe $name
exit $LASTEXITCODE
