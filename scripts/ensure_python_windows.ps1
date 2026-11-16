# Native Windows 11: reuse a compatible CPython or optionally install it once.
# This script never auto-accepts package agreements or installs without consent.
# It changes PATH only for the current PowerShell session, not globally.
$ErrorActionPreference = 'Stop'
$probe = 'import sys; assert sys.version_info[:2] in [(3,11),(3,12)] and sys.maxsize > 2**32; print("CRPS_PYTHON_READY")'

function Test-CrpsPython([string]$exe, [string[]]$arguments = @()) {
    if ([string]::IsNullOrWhiteSpace($exe)) { return $false }
    try {
        $response = (& $exe @arguments '-c' $probe 2>$null | Out-String).Trim()
        return ($LASTEXITCODE -eq 0 -and $response -eq 'CRPS_PYTHON_READY')
    } catch { return $false }
}

function Find-CrpsPython {
    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        foreach ($v in @('-3.12','-3.11')) {
            if (Test-CrpsPython $launcher.Source @($v)) { return $launcher.Source }
        }
    }
    $candidates = @()
    foreach ($name in @('python3.12.exe','python3.11.exe','python.exe')) {
        $command = Get-Command $name -ErrorAction SilentlyContinue
        if ($command) { $candidates += $command.Source }
    }
    if ($env:LOCALAPPDATA) {
        $candidates += (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe')
        $candidates += (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python311\python.exe')
    }
    if ($env:ProgramFiles) {
        $candidates += (Join-Path $env:ProgramFiles 'Python312\python.exe')
        $candidates += (Join-Path $env:ProgramFiles 'Python311\python.exe')
    }
    foreach ($candidate in ($candidates | Select-Object -Unique)) {
        if (Test-Path -LiteralPath $candidate -PathType Leaf) {
            if (Test-CrpsPython $candidate) { return $candidate }
        }
    }
    return $null
}

$found = Find-CrpsPython
if (-not $found) {
    $winget = Get-Command winget.exe -ErrorAction SilentlyContinue
    if (-not $winget) {
        throw '64-bit Python 3.11/3.12 yok ve WinGet bulunamadi. Python 3.12 gerekli.'
    }
    Write-Host 'CrPlaystationSubs Windows EXE ve gercek MarianMT icin CPython 3.12 gereklidir.'
    Write-Host 'Resmi Python Software Foundation WinGet paketi: Python.Python.3.12'
    $answer = Read-Host 'Python 3.12 kurulumunu Windows WinGet ile baslatayim mi? (E/H)'
    if ($answer -notmatch '^(?i:e|evet|y|yes)$') {
        throw 'Python kurulumu onaylanmadi; native Windows EXE derlemesi durduruldu.'
    }
    & $winget.Source 'install' '--id' 'Python.Python.3.12' '--exact' '--source' 'winget'
    if ($LASTEXITCODE -ne 0) { throw 'Python.Python.3.12 WinGet kurulumu basarisiz veya iptal edildi.' }
    $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' +
                [Environment]::GetEnvironmentVariable('Path','User')
    $found = Find-CrpsPython
    if (-not $found) {
        throw 'Python kurulumu bitti ancak uygun 64-bit Python 3.12/3.11 bulunamadi.'
    }
}
# If WinGet installed CPython without updating the current shell PATH, expose
# the validated directory immediately; the `py.exe` launcher needs no change.
if ((Split-Path -Leaf $found).ToLowerInvariant() -ne 'py.exe') {
    $env:Path = (Split-Path -Parent $found) + ';' + $env:Path
}
Write-Host 'Windows icin uyumlu Python dogrulandi:' $found
