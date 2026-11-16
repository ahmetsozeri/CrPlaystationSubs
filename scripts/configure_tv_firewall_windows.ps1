# An explicit, reversible, tightly scoped Windows Defender Firewall rule.
# Run only when the user initiates TV_LAN_SETUP.cmd (UAC permission required).
# Never change the machine's network profile, policy or unrelated firewall rules.
param(
    [Parameter(Mandatory=$true)][ValidateSet('Enable','Disable')][string]$Action,
    [Parameter(Mandatory=$true)][string]$Application,
    [ValidateRange(1024,65535)][int]$Port=8787
)
$ErrorActionPreference='Stop'
# Reuse the Windows app's configured TCP port instead of always opening 8787.
# Parse local JSON as data (never execute/expand it), then validate the range.
# The existing explicit -Port argument still takes precedence, including after
# this script relaunches itself with administrator approval.
if (-not $PSBoundParameters.ContainsKey('Port') -and $env:LOCALAPPDATA) {
    $settingsFile=Join-Path $env:LOCALAPPDATA 'CrPlaystationSubs\settings.json'
    if (Test-Path -LiteralPath $settingsFile -PathType Leaf) {
        try {
            $saved=Get-Content -LiteralPath $settingsFile -Raw -Encoding UTF8 | ConvertFrom-Json
            $value=0
            if ([int]::TryParse([string]$saved.port, [ref]$value) -and
                $value -ge 1024 -and $value -le 65535) { $Port=$value }
        } catch {
            Write-Warning 'Invalid local TCP port setting; keeping default 8787.'
        }
    }
}
$ruleName='CrPlaystationSubs-TV-Private-LAN'
$discoveryRuleName='CrPlaystationSubs-TV-Discovery-Private-LAN'
$exe=[System.IO.Path]::GetFullPath($Application)
if ([System.IO.Path]::GetFileName($exe) -ne 'CrPlaystationSubs.exe') {
    throw 'This rule may only authorize CrPlaystationSubs.exe'
}
if ($Action -eq 'Enable' -and -not (Test-Path -LiteralPath $exe -PathType Leaf)) {
    throw 'A compiled CrPlaystationSubs.exe is required before opening a firewall rule'
}
$identity=[Security.Principal.WindowsIdentity]::GetCurrent()
$principal=New-Object Security.Principal.WindowsPrincipal($identity)
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    # The user already explicitly selected Enable/Disable in TV_LAN_SETUP.cmd.
    # Request a visible UAC prompt, never silently elevate or open a rule.
    $argsLine='-NoProfile -ExecutionPolicy Bypass -File "' + $PSCommandPath + `
        '" -Action ' + $Action + ' -Application "' + $exe + '" -Port ' + $Port
    $elevated=Start-Process -FilePath 'powershell.exe' -Verb RunAs -Wait -PassThru -ArgumentList $argsLine
    if ($elevated.ExitCode -ne 0) { throw 'Firewall change refused or failed' }
    exit 0
}
$old=Get-NetFirewallRule -Name $ruleName -ErrorAction SilentlyContinue
$oldDiscovery=Get-NetFirewallRule -Name $discoveryRuleName -ErrorAction SilentlyContinue
if ($Action -eq 'Disable') {
    if ($old) { $old | Remove-NetFirewallRule }
    if ($oldDiscovery) { $oldDiscovery | Remove-NetFirewallRule }
    Write-Host 'CrPlaystationSubs TV firewall rules removed; unrelated rules unchanged.'
    exit 0
}
# Narrowest practical user-facing LAN rule: program + TCP port + trusted
# Private network profile + same local IPv4 subnet. No Public/Internet rule.
# The user decides whether their home network is trusted (Private) in Windows.
if ($old) { $old | Remove-NetFirewallRule }
if ($oldDiscovery) { $oldDiscovery | Remove-NetFirewallRule }
try {
    New-NetFirewallRule -Name $ruleName -DisplayName 'CrPlaystationSubs TV (Private LAN)' `
        -Description 'TV subtitle receiver. Allow local TCP only on Private IPv4 subnet.' `
        -Enabled True -Direction Inbound -Action Allow -Profile Private `
        -Program $exe -Protocol TCP -LocalPort $Port -RemoteAddress LocalSubnet4 | Out-Null
    # Optional, untrusted discovery contains no secret, PIN or caption text.
    # Discovery always requires a separate PIN-authenticated TCP connection.
    New-NetFirewallRule -Name $discoveryRuleName -DisplayName 'CrPlaystationSubs TV discovery (Private LAN)' `
        -Description 'Local one-click TV server discovery only; no pairing credentials.' `
        -Enabled True -Direction Inbound -Action Allow -Profile Private `
        -Program $exe -Protocol UDP -LocalPort 8788 -RemoteAddress LocalSubnet4 | Out-Null
} catch {
    # Never leave a misleading half-configured pair of rules.
    $partialTcp=Get-NetFirewallRule -Name $ruleName -ErrorAction SilentlyContinue
    $partialUdp=Get-NetFirewallRule -Name $discoveryRuleName -ErrorAction SilentlyContinue
    if ($partialTcp) { $partialTcp | Remove-NetFirewallRule }
    if ($partialUdp) { $partialUdp | Remove-NetFirewallRule }
    Write-Warning 'The private LAN rules were not completely created; any new partial rules were removed.'
    throw
}
Write-Host "CrPlaystationSubs Private-LAN TCP $Port + discovery UDP 8788 rules created for $exe."
Write-Host 'This does not start the app or verify TV/PS5/HDMI hardware.'
