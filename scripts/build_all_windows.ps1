# Optional one-command Windows build, keeping stage failures explicit.
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'build_release_windows.ps1')
if (-not $?) { throw 'Windows EXE build failed' }
& (Join-Path $PSScriptRoot 'build_tv_windows.ps1')
if (-not $?) { throw 'Android APK build failed' }
Write-Host 'Both build recipes finished. Real device/end-to-end acceptance is still pending.'
