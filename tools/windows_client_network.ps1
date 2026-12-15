# Explicit disposable Windows Client Lab only. Never invoked by the hosted Runner.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$env:PSModulePath = "$PSHOME\Modules"
$data = [Console]::In.ReadToEnd() | ConvertFrom-Json
if ($env:GITHUB_ACTIONS -eq 'true' -or $env:OGK_CLIENT_NETWORK_LAB -ne '1') { throw 'Client Lab only' }
$os = Get-CimInstance Win32_OperatingSystem
$principal = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if ($os.ProductType -ne 1 -or $os.Version -notlike '10.0.*' -or
    -not [Environment]::Is64BitProcess -or
    -not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Client admin required' }

$adapterId = [guid]$data.adapter
$runId = [guid]$data.run_id
if ($adapterId -eq $runId) { throw 'Invalid identity' }
$matches = @(Get-NetAdapter | Where-Object { $_.InterfaceGuid -eq $adapterId })
if ($matches.Count -ne 1 -or $matches[0].Name -cne 'OGK-Lab') { throw 'Dedicated adapter required' }
$nic = $matches[0]
$index = $nic.ifIndex
$tag = "OpenGuard isolated Client Lab $runId"
$store = 'PersistentStore'
$program = 'C:\OGK-Lab\client.exe'
$group = 'OpenGuard isolated Client Lab'

function Assert-Isolated {
    if ($nic.Status -ne 'Up') { throw 'Adapter unavailable' }
    $up = @(Get-NetAdapter | Where-Object { $_.Status -eq 'Up' })
    if ($up.Count -ne 1 -or $up[0].InterfaceGuid -ne $adapterId) { throw 'Other active adapter present' }
    $defaults = @(Get-NetRoute | Where-Object { $_.DestinationPrefix -in @('0.0.0.0/0','::/0') })
    if ($defaults.Count) { throw 'Default route present; not isolated' }
    $interfaces = @(Get-NetIPInterface -InterfaceIndex $index)
    if ($interfaces.Count -ne 2 -or @($interfaces | Where-Object { $_.Dhcp -ne 'Disabled' }).Count) {
        throw 'Static dual-stack Lab required'
    }
    $addresses = @(Get-NetIPAddress -InterfaceIndex $index)
    $ipv4 = @($addresses | Where-Object { $_.AddressFamily -eq 'IPv4' })
    $ipv6 = @($addresses | Where-Object { $_.AddressFamily -eq 'IPv6' -and $_.IPAddress -notlike 'fe80:*' })
    if ($ipv4.Count -ne 1 -or $ipv4[0].IPAddress -ne '192.0.2.10' -or $ipv4[0].PrefixLength -ne 24 -or
        $ipv6.Count -ne 1 -or $ipv6[0].IPAddress -ne '2001:db8::10' -or $ipv6[0].PrefixLength -ne 64) {
        throw 'Unexpected Lab addresses'
    }
    $programRoot = Get-Item -LiteralPath 'C:\OGK-Lab' -Force
    if ($programRoot.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Redirected Lab root' }
    if (-not (Test-Path -LiteralPath $program -PathType Leaf) -or
        ((Get-Item -LiteralPath $program -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) -or
        (Get-FileHash -LiteralPath $program -Algorithm SHA256).Hash.ToLowerInvariant() -cne $data.program_hash) {
        throw 'Registered test executable unavailable'
    }
}

function Dns-Row($key) {
    $family = if ($key -eq 'dns4') { 'IPv4' } elseif ($key -eq 'dns6') { 'IPv6' } else { throw 'Invalid family' }
    $rows = @(Get-DnsClientServerAddress -InterfaceIndex $index -AddressFamily $family)
    if ($rows.Count -ne 1) { throw 'DNS row unavailable' }
    return $rows[0]
}

function Same-List($actual, $expected) {
    return ((ConvertTo-Json -InputObject @($actual) -Compress) -ceq
            (ConvertTo-Json -InputObject @($expected) -Compress))
}

function Rule-Spec($key) {
    if ($key -cnotmatch '^(ordinary|resolver)-(tcp|udp)$') { throw 'Invalid rule key' }
    $parts = $key.Split('-')
    $ordinary = $parts[0] -eq 'ordinary'
    $addresses = if ($ordinary) { @('192.0.2.80','2001:db8::80') } else { @('192.0.2.54','2001:db8::54') }
    $ports = if ($ordinary) { @('80','443') } else { @('53','443','853') }
    return @{ Name = "OGK-Lab-$runId-$key"; Protocol = $parts[1].ToUpperInvariant();
              Addresses = $addresses; Ports = $ports }
}

function Local-Scope {
    $child = Get-LocalUser -Name 'OGK-LabChild'
    if (-not $child.Enabled -or $child.SID.Value -cne $data.child_sid) { throw 'Lab account unavailable' }
    $adminGroup = Get-LocalGroup -SID 'S-1-5-32-544'
    if (@(Get-LocalGroupMember -Group $adminGroup | Where-Object { $_.SID.Value -eq $child.SID.Value }).Count) {
        throw 'Standard account required'
    }
    return "D:(A;;CC;;;$($child.SID.Value))"
}

function Get-ExactRule($name, $policyStore) {
    $rows = @(Get-NetFirewallRule -PolicyStore $policyStore | Where-Object { $_.Name -ceq $name })
    if ($rows.Count -gt 1) { throw 'Ambiguous rule' }
    return $rows
}

function Rule-Matches($rule, $spec, $sid) {
    $app = $rule | Get-NetFirewallApplicationFilter
    $address = $rule | Get-NetFirewallAddressFilter
    $port = $rule | Get-NetFirewallPortFilter
    $iface = $rule | Get-NetFirewallInterfaceFilter
    $security = $rule | Get-NetFirewallSecurityFilter
    $remote = @($address.RemoteAddress | ForEach-Object { $_ -replace '/(32|128)$','' } | Sort-Object)
    return ($rule.Group -ceq $group -and $rule.Description -ceq $tag -and
        $rule.Enabled -eq 'True' -and $rule.Direction -eq 'Outbound' -and
        $rule.Action -eq 'Block' -and $rule.Profile -eq 'Any' -and
        $app.Program -ieq $program -and
        (Same-List $address.LocalAddress @('Any')) -and
        (Same-List $remote @($spec.Addresses | Sort-Object)) -and
        ($port.Protocol -eq $spec.Protocol -or $port.Protocol -eq $(if ($spec.Protocol -eq 'TCP') { '6' } else { '17' })) -and
        (Same-List $port.LocalPort @('Any')) -and
        (Same-List @($port.RemotePort | Sort-Object) @($spec.Ports | Sort-Object)) -and
        (Same-List $iface.InterfaceAlias @('OGK-Lab')) -and $security.LocalUser -ceq $sid)
}

function Read-Rule($spec, $sid) {
    $rows = @(Get-ExactRule $spec.Name $store)
    if ($rows.Count -eq 0) { return 'absent' }
    if (-not (Rule-Matches $rows[0] $spec $sid)) { return 'foreign' }
    return 'owned'
}

if ($data.action -ceq 'preflight') {
    Assert-Isolated
    $null = Local-Scope
    [Console]::WriteLine('{"ok":true}')
    exit
}
if ($data.action -cnotin @('read','change')) { throw 'Invalid operation' }

if ($data.key -cin @('dns4','dns6')) {
    $row = Dns-Row $data.key
    if ($data.action -eq 'change') {
        $baseline = if ($data.key -eq 'dns4') { @('192.0.2.53') } else { @('2001:db8::53') }
        $loopback = if ($data.key -eq 'dns4') { @('127.0.0.1') } else { @('::1') }
        $apply = (Same-List $data.before $baseline) -and (Same-List $data.after $loopback)
        $restore = (Same-List $data.before $loopback) -and (Same-List $data.after $baseline)
        if (-not ($apply -or $restore) -or -not (Same-List $row.ServerAddresses $data.before)) {
            throw 'DNS ownership conflict'
        }
        if ($apply) { Assert-Isolated }
        Set-DnsClientServerAddress -InputObject $row -ServerAddresses @($data.after) -Confirm:$false
        $row = Dns-Row $data.key
    }
    [Console]::WriteLine((ConvertTo-Json -InputObject @{value=@($row.ServerAddresses)} -Compress))
    exit
}

$spec = Rule-Spec $data.key
if ($data.child_sid -cnotmatch '^S-1-5-21-\d+-\d+-\d+-\d+$') { throw 'Invalid child identity' }
$sddl = "D:(A;;CC;;;$($data.child_sid))"
$state = Read-Rule $spec $sddl
if ($data.action -eq 'change') {
    if ($state -cne $data.before) { throw 'Firewall ownership conflict' }
    if ($data.before -eq 'absent' -and $data.after -eq 'owned') {
        Assert-Isolated
        if ((Local-Scope) -cne $sddl) { throw 'Scope changed' }
        if (@(Get-ExactRule $spec.Name 'ActiveStore').Count) { throw 'Rule name already active' }
        $parameters = @{ PolicyStore=$store; Name=$spec.Name; DisplayName=$spec.Name;
            Group=$group; Description=$tag; Enabled='True'; Profile='Any'; Direction='Outbound';
            Action='Block'; Program=$program; LocalUser=$sddl; InterfaceAlias='OGK-Lab';
            RemoteAddress=$spec.Addresses; Protocol=$spec.Protocol; RemotePort=$spec.Ports }
        New-NetFirewallRule @parameters | Out-Null
        $active = @(Get-ExactRule $spec.Name 'ActiveStore')
        if ($active.Count -ne 1 -or -not (Rule-Matches $active[0] $spec $sddl)) { throw 'Effective rule not verified' }
    } elseif ($data.before -eq 'owned' -and $data.after -eq 'absent') {
        $rows = @(Get-ExactRule $spec.Name $store)
        if ($rows.Count -ne 1 -or -not (Rule-Matches $rows[0] $spec $sddl)) { throw 'Rule changed' }
        $rows[0] | Remove-NetFirewallRule -Confirm:$false
    } else { throw 'Invalid rule transition' }
    $state = Read-Rule $spec $sddl
}
[Console]::WriteLine((ConvertTo-Json -InputObject @{value=$state} -Compress))
