# Real Windows native MP4 -> FFmpeg -> Tesseract -> bundled MarianMT smoke.
# Uses original text frames generated on the runner. Not PS5/ONVO HDMI proof.
param(
    [Parameter(Mandatory=$true)][string]$ExePath,
    [string]$OutputDirectory = 'video-neural-smoke'
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$exe = (Resolve-Path -LiteralPath $ExePath).Path
$destination = [IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Force -Path $destination | Out-Null
$video = Join-Path $destination 'crps-original-words.mp4'
$report = Join-Path $destination 'VIDEO_NEURAL_ACCEPTANCE.json'
$summary = Join-Path $destination 'VIDEO_ACCEPTANCE_CI_SUMMARY.json'
if (-not (Test-Path -LiteralPath $exe)) { throw 'Frozen Windows EXE missing' }

# FFmpeg is a test-host dependency here. A portable release still needs a
# separately installed or correctly licensed bundled FFmpeg for MP4 input.
$ffmpeg = Get-Command 'ffmpeg.exe' -ErrorAction SilentlyContinue
if (-not $ffmpeg) { $ffmpeg = Get-Command 'ffmpeg' -ErrorAction SilentlyContinue }
if (-not $ffmpeg) { throw 'Real FFmpeg not installed on the CI host' }
& python (Join-Path $root 'scripts/generate_original_video_smoke.py') --output $video --ffmpeg $ffmpeg.Source
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $video)) {
    throw 'Original local subtitle MP4 generation failed'
}
# Isolate the test from the runner profile so no remembered translations,
# developer model directories or previously used user credentials can pass.
$env:LOCALAPPDATA = Join-Path $destination 'empty-user-profile'
New-Item -ItemType Directory -Force -Path $env:LOCALAPPDATA | Out-Null
Remove-Item -LiteralPath $report -ErrorAction SilentlyContinue
$arguments = ('--accept-video "' + $video + '" --left 0 --top 0 --width 850 --height 125 '
            + '--fps 8 --seconds 22 --report "' + $report + '"')
$proc = Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory (Split-Path -Parent $exe) -PassThru
try {
    if (-not $proc.WaitForExit(150000)) {
        & taskkill.exe /PID $proc.Id /T /F *> $null
        throw 'Actual packaged MarianMT/FFmpeg/Tesseract video acceptance timed out'
    }
    if (-not (Test-Path -LiteralPath $report -PathType Leaf)) {
        throw 'Frozen EXE returned without VIDEO_NEURAL_ACCEPTANCE.json'
    }
    $result = Get-Content -LiteralPath $report -Raw | ConvertFrom-Json
    if ($proc.ExitCode -ne 0) {
        Write-Host 'Frozen video report:'
        $result | ConvertTo-Json -Depth 6 | Write-Host
        throw "Frozen EXE video acceptance failed (exit=$($proc.ExitCode))"
    }
    if ($result.status -ne 'neural_non_echo_output_observed' -or
        -not $result.actual_model_adapter -or
        -not $result.replay_completed -or
        $result.live_caption_deadline_ms -ne 1600 -or
        $result.capture_frames -lt 25 -or
        $result.replay_accepted_lines -lt 1 -or
        $result.translated_show_events -lt 1 -or
        $result.non_echo_outputs -lt 1 -or
        $result.tv_acks -ne 0) {
        $result | ConvertTo-Json -Depth 6 | Write-Host
        throw 'Real MP4 OCR + native MarianMT did not satisfy honest video acceptance'
    }
    # This output can be published; no game text, PIN, source video or token.
    $summaryObject = [ordered]@{
        schema = 1
        test_kind = 'original-synthetic-mp4-real-ffmpeg-tesseract-native-marianmt'
        passed = $true
        native_windows_exe = $true
        pretrained_marianmt = $true
        real_ffmpeg_decode = $true
        real_tesseract_ocr = $true
        source_count = $result.source_count
        replay_accepted_lines = $result.replay_accepted_lines
        translated_show_events = $result.translated_show_events
        p95_caption_pipeline_ms = $result.p95_caption_pipeline_ms
        live_caption_deadline_ms = $result.live_caption_deadline_ms
        real_ps5_video_tested = $false
        physical_onvo_hdmi_tested = $false
        product_ready = $false
    }
    $summaryObject | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $summary -Encoding utf8
    Write-Host 'REAL FROZEN VIDEO OCR + MarianMT ACCEPTANCE PASSED. No PS5 or ONVO HDMI hardware was used.'
} finally {
    $proc.Refresh()
    if (-not $proc.HasExited) { & taskkill.exe /PID $proc.Id /T /F *> $null }
    $proc.Dispose()
    # Never upload frames of any real game even if someone changes input path.
    Remove-Item -LiteralPath $video -ErrorAction SilentlyContinue
}
