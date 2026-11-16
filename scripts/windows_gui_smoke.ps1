# Real frozen Windows EXE UI smoke (not PS5/HDMI acceptance).
# Uses the already SHA-verified binary; does not rebuild or mock Tk.
param(
    [Parameter(Mandatory=$true)][string]$ExePath,
    [string]$OutputPath = 'windows-ui-evidence.json'
)
$ErrorActionPreference = 'Stop'
$exe = (Resolve-Path -LiteralPath $ExePath).Path
$report = [ordered]@{
    schema = 1
    frozen_exe = $exe
    process_started = $false
    window_handle_observed = $false
    expected_title_observed = $false
    graceful_close = $false
    status = 'blocked'
    real_ps5_tested = $false
    real_hdmi_tested = $false
}
$proc = $null
try {
    $proc = Start-Process -FilePath $exe -WorkingDirectory (Split-Path -Parent $exe) -PassThru
    $report.process_started = $true
    $end = (Get-Date).AddSeconds(35)
    do {
        Start-Sleep -Milliseconds 650
        $proc.Refresh()
        if ($proc.HasExited) {
            throw "Frozen UI process terminated before display; exit=$($proc.ExitCode)"
        }
        if ($proc.MainWindowHandle -ne [IntPtr]::Zero) {
            $report.window_handle_observed = $true
            $report.expected_title_observed = $proc.MainWindowTitle -like '*CrPlaystationSubs*'
            break
        }
    } while ((Get-Date) -lt $end)
    if (-not $report.window_handle_observed) {
        throw 'Windows runner did not expose a GUI window; no UI success is claimed'
    }
    if (-not $report.expected_title_observed) {
        throw 'Frozen app opened an unexpected desktop window title'
    }
    # Closing proves the real Tk event loop accepted WM_CLOSE and exited.
    $submitted = $proc.CloseMainWindow()
    if (-not $submitted -or -not $proc.WaitForExit(15000)) {
        throw 'Frozen window failed to respond to normal close event'
    }
    $report.graceful_close = $true
    $report.status = 'passed_frozen_windows_ui_host'
} catch {
    $report.error = "$_"
} finally {
    if ($proc) {
        $proc.Refresh()
        if (-not $proc.HasExited) {
            & taskkill.exe /PID $proc.Id /T /F *> $null
        }
        $proc.Dispose()
    }
    $report | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $OutputPath -Encoding utf8
    $report | ConvertTo-Json -Depth 3 | Write-Host
}
if ($report.status -ne 'passed_frozen_windows_ui_host') { exit 2 }
# PowerShell may inherit a stale LASTEXITCODE from a previous native command.
# Report success deterministically after all host GUI assertions pass.
exit 0
