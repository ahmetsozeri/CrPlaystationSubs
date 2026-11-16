# CrPlaystationSubs Windows 11 one-command *production-path* build attempt.
# Native EXE + Android APK are compiled by their real toolchains, not host stubs.
# PS5 streaming, neural quality/latency and ONVO HDMI overlay still require
# separate physical-device acceptance. They are NEVER marked as confirmed here.
param(
    [string]$LocalModelSource = '',
    [switch]$SkipModel
)
$ErrorActionPreference = 'Stop'
# Prevent a stale environment variable from an earlier shell/build.
Remove-Item Env:CRPS_RELEASE_BUILD_PYTHON -ErrorAction SilentlyContinue
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$release = Join-Path $root 'release'
# On a clean Windows machine no global Python may be installed. Prepare the
# supported interpreter once (user-authorized WinGet only when required).
& (Join-Path $PSScriptRoot 'ensure_python_windows.ps1')
if (-not $?) { throw 'Windows Python preparation failed' }
# Genuine OCR dependencies must exist before packaging; this optional user-
# approved WinGet step avoids a half-working EXE on a clean Windows PC.
& (Join-Path $PSScriptRoot 'ensure_tesseract_windows.ps1')
if ($LASTEXITCODE -ne 0 -or -not $?) { throw 'Tesseract OCR preparation failed' }

if (-not $SkipModel) {
    Write-Host '1/3: Gerçek çevrimdışı İngilizce-Türkçe MarianMT kurulumu ve smoke testi...'
    $setup = Join-Path $root 'windows\setup_model_windows.ps1'
    if ($LocalModelSource) {
        & $setup -LocalSource $LocalModelSource
    } else {
        & $setup
    }
    if ($LASTEXITCODE -ne 0 -or -not $?) {
        throw 'Gerçek neural model smoke testi başarısız oldu. Paket tamamlandı denilemez.'
    }
} else {
    Write-Warning 'Model kurulumu bilinçli olarak atlandı; üretim kabulü başarısız sayılacak.'
}

Write-Host '2/3: Gerçek Windows .exe derleme...'
& (Join-Path $PSScriptRoot 'build_release_windows.ps1') -SkipNeuralAcceptance:$SkipModel
if ($LASTEXITCODE -ne 0 -or -not $?) { throw 'Native Windows EXE derlemesi başarısız.' }
$exe = Join-Path $release 'CrPlaystationSubs\CrPlaystationSubs.exe'
if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) {
    throw 'PyInstaller başarı bildirdi ama gerçek EXE bulunamadı.'
}

Write-Host '3/3: Gerçek Android TV .apk derleme...'
& (Join-Path $PSScriptRoot 'build_tv_windows.ps1')
if ($LASTEXITCODE -ne 0 -or -not $?) { throw 'Native Android APK derlemesi başarısız.' }
$apk = Join-Path $release 'CrPlaystationSubs_TV_debug.apk'
if (-not (Test-Path -LiteralPath $apk -PathType Leaf)) {
    throw 'Gradle başarı bildirdi ama gerçek APK bulunamadı.'
}

# An APK file can be a ZIP but not a usable Android application. Require
# Android SDK signature validation and a real Android manifest SDK check before
# labelling the output as a correctly built debug APK.
$apksigner = Join-Path $env:ANDROID_HOME 'build-tools\35.0.0\apksigner.bat'
$aapt2 = Join-Path $env:ANDROID_HOME 'build-tools\35.0.0\aapt2.exe'
if (-not (Test-Path -LiteralPath $apksigner -PathType Leaf) -or
    -not (Test-Path -LiteralPath $aapt2 -PathType Leaf)) {
    throw 'Android SDK package signature / manifest verifier not found'
}
& $apksigner 'verify' '--verbose' '--print-certs' $apk
if ($LASTEXITCODE -ne 0) { throw 'APK signature validation failed (apksigner)' }
$apkBadging = (& $aapt2 'dump' 'badging' $apk | Out-String)
if ($LASTEXITCODE -ne 0 -or
    $apkBadging -notmatch "package: name='com[.]crplaystationsubs[.]tv'" -or
    $apkBadging -notmatch "(?:sdkVersion|minSdkVersion)\s*:\s*'26'" -or
    $apkBadging -notmatch "targetSdkVersion:'32'") {
    throw 'APK Android 9 minSdk/targetSdk/package identity validation failed'
}
# The manifest records *all* distributed files, not merely the two executable
# paths, and rejects old/missing/mismatched native model/OCR evidence.
# The EXE builder explicitly exports the exact Python executable that it
# used. Do not infer it from the existence of .venv / .build-venv: both may
# exist and one may be broken or from an unsupported Python version.
$python = $env:CRPS_RELEASE_BUILD_PYTHON
$releaseCheck = Join-Path $root 'windows\verify_release.py'
if (-not $python -or -not (Test-Path -LiteralPath $python -PathType Leaf)) {
    throw 'EXE builder did not provide its verified Python interpreter path'
}
$verifyArguments = @($releaseCheck, '--release', $release, '--write', '--apksigner', $apksigner, '--aapt2', $aapt2)
if ($SkipModel) { $verifyArguments += '--development-only' }
& $python @verifyArguments
if ($LASTEXITCODE -ne 0) { throw 'Release file SHA-256/acceptance manifest failed' }

# The report version MUST come from the same application package whose
# files were compiled. A stale literal previously stamped newer releases
# as v0.24 even when their source and Android versionName were different.
# build_tv_windows.ps1 changes PowerShell's current directory to android-tv.
# The app is not pip-installed into .build-venv; without this explicit source
# path, `from crps import __version__` fails AFTER a successful APK build.
# Pass the verified repo Windows source directory as a separate argv value
# rather than relying on a mutable working directory or global PYTHONPATH.
$versionProbe = 'import sys; sys.path.insert(0, sys.argv[1]); from crps import __version__; print(__version__)'
$actualVersion = (& $python '-c' $versionProbe (Join-Path $root 'windows') | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $actualVersion -notmatch '^[0-9]+[.][0-9]+[.][0-9]+-dev$') {
    throw 'Build Python cannot identify this source revision; refusing stale release report'
}
# SHA-256 and production/build distinctions explicitly recorded. A successful
# compilation is NOT a PlayStation session or ONVO HDMI overlay validation.
$neuralEvidencePath = Join-Path $release 'CrPlaystationSubs\NEURAL_BINARY_SELFTEST.json'
$neuralEvidence = $null
$pipelineEvidence = $null
if (-not $SkipModel) {
    $pipelineEvidencePath = Join-Path $release 'CrPlaystationSubs\PIPELINE_BINARY_SELFTEST.json'
    if (-not (Test-Path -LiteralPath $pipelineEvidencePath -PathType Leaf)) {
        throw 'Gercek EXE LAN ve oyun-son-tarih probe raporu bulunamadi.'
    }
    $pipelineEvidence = Get-Content -LiteralPath $pipelineEvidencePath -Raw | ConvertFrom-Json
    if ($pipelineEvidence.status -ne 'passed' -or
        $pipelineEvidence.realtime_deadline_ms -ne 1600 -or
        $pipelineEvidence.realtime_trials -ne 3 -or
        $pipelineEvidence.realtime_latencies_ms.Count -ne 3) {
        throw 'Gercek EXE runtime 1600 ms deadline raporu eksik.'
    }
    if (-not (Test-Path -LiteralPath $neuralEvidencePath -PathType Leaf)) {
        throw 'Gerçek EXE MarianMT hız/başlangıç ölçüm raporu bulunamadı.'
    }
    $neuralEvidence = Get-Content -LiteralPath $neuralEvidencePath -Raw | ConvertFrom-Json
    if ($neuralEvidence.status -ne 'passed' -or -not $neuralEvidence.model_smoke_confirmed -or
        $neuralEvidence.sample_count -lt 2 -or $neuralEvidence.inference_ms.Count -lt 2) {
        throw 'Gerçek EXE nöral kabul/hız ölçümleri eksik.'
    }
}
$report = [ordered]@{
    schema = 1
    app = 'CrPlaystationSubs'
    version = $actualVersion
    created_utc = [DateTime]::UtcNow.ToString('o')
    windows_exe_compiled = $true
    windows_exe_sha256 = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant()
    android_tv_apk_compiled = $true
    android_tv_apk_sha256 = (Get-FileHash -LiteralPath $apk -Algorithm SHA256).Hash.ToLowerInvariant()
    android_debug_signature_verified = $true
    android_9_manifest_identity_verified = $true
    all_release_files_sha256_verified = $true
    release_manifest_path = 'DELIVERY_BUNDLE.json'
    neural_model_install_command_passed = [bool](-not $SkipModel)
    native_exe_neural_inference_confirmed = [bool](-not $SkipModel)
    native_exe_neural_lan_pipeline_confirmed = [bool](-not $SkipModel)
    # Exactly three genuine CT2/CaptionEngine synthetic-input trials.  This is
    # NOT a PS5/OCR/video or ONVO latency measurement.
    native_exe_realtime_engine_candidate = $(if ($pipelineEvidence) { [bool]$pipelineEvidence.realtime_engine_candidate } else { $false })
    native_exe_realtime_engine_deadline_ms = $(if ($pipelineEvidence) { $pipelineEvidence.realtime_deadline_ms } else { $null })
    native_exe_realtime_engine_trials = $(if ($pipelineEvidence) { $pipelineEvidence.realtime_trials } else { $null })
    native_exe_realtime_engine_shown = $(if ($pipelineEvidence) { $pipelineEvidence.realtime_shown } else { $null })
    # Actual frozen CPU measurements. NOT end-to-end game/HDMI latency.
    neural_model_load_ms = $(if ($neuralEvidence) { $neuralEvidence.model_load_ms } else { $null })
    neural_inference_p50_ms = $(if ($neuralEvidence) { $neuralEvidence.inference_p50_ms } else { $null })
    neural_inference_p95_ms = $(if ($neuralEvidence) { $neuralEvidence.inference_p95_ms } else { $null })
    real_ps5_video_session_verified = $false
    onvo_android_9_hdmi_overlay_verified = $false
    onvo_long_session_verified = $false
    product_ready = $false
    note = 'Gerçek EXE/APK üretildiğinde bile Windows/PS5/ONVO fiziki kabulü ve gecikme testi zorunludur.'
}
New-Item -ItemType Directory -Force -Path $release | Out-Null
$destination = Join-Path $release 'BUILD_REPORT.json'
$report | ConvertTo-Json -Depth 4 | Set-Content -Path $destination -Encoding UTF8
Write-Host 'Gerçek EXE ve APK dosyaları üretildi. BUILD_REPORT.json içine SHA-256 yazıldı.'
# Deliver a single native EXE+APK ZIP only after all real model, OCR, LAN,
# signer, version and SHA-256 checks above succeeded. Keep old deliveries:
# the packager refuses to replace an existing named ZIP silently.
if (-not $SkipModel) {
    $nativeZip = Join-Path $root ("CrPlaystationSubs_NATIVE_" + $actualVersion + ".zip")
    & $python (Join-Path $root 'scripts\package_verified_native.py') `
        '--release' $release '--output' $nativeZip
    if ($LASTEXITCODE -ne 0) {
        throw 'Native source artifacts passed but single EXE+APK delivery ZIP failed integrity checks'
    }
    Write-Host 'Full native EXE+APK ZIP:' $nativeZip
} else {
    Write-Warning 'SkipModel ile gerçek MarianMT doğrulanmadı: native release ZIP üretilmeyecek.'
}
Write-Warning 'BU BIR SON URUN KABULU DEGILDIR: gerçek PS5/ONVO HDMI ve gecikme testleri hâlâ gerekli.'
