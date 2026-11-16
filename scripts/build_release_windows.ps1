# Windows 11 portable EXE builder. Run from a Windows PowerShell terminal.
# No WSL, Ubuntu, Node.js, or paid service required. Not verified on real Windows yet.
param([switch]$SkipTesseractBundle, [switch]$SkipNeuralAcceptance)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$win = Join-Path $root 'windows'
& (Join-Path $PSScriptRoot 'ensure_python_windows.ps1')
if (-not $?) { throw 'Windows EXE environment Python preparation failed' }
$dist = Join-Path $root 'release'
New-Item -ItemType Directory -Force -Path $dist | Out-Null
Set-Location $win
# The model installer already prepared .venv with the real CT2 and Marian
# tokenizer runtime. Reuse that environment for PyInstaller: a second venv
# would re-download large native wheels, consume disk space, and risk build
# failures after the 470 MB model has already passed smoke testing.
# An independently requested development EXE build still has a .build-venv
# fallback. The release audit below uses whichever interpreter built the EXE.
$python = Join-Path $win '.venv\Scripts\python.exe'
$venvVersionCheck = 'import sys; assert sys.maxsize > 2**32 and sys.version_info[:2] in [(3,11),(3,12)]'
$useModelVenv = $false
if (Test-Path -LiteralPath $python -PathType Leaf) {
    & $python -c $venvVersionCheck *> $null
    $useModelVenv = ($LASTEXITCODE -eq 0)
}
if (-not $useModelVenv) {
    # Select 64-bit CPython 3.12/3.11, never the unsupported default 3.13.
    $pythonLauncher = $null
    $pythonDirect = $null
    $pyCommand = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($pyCommand) {
        foreach ($candidate in @('-3.12', '-3.11')) {
            & $pyCommand.Source $candidate -c $venvVersionCheck *> $null
            if ($LASTEXITCODE -eq 0) { $pythonLauncher = $candidate; break }
        }
    }
    if (-not $pythonLauncher) {
        foreach ($name in @('python3.12.exe', 'python3.11.exe', 'python.exe')) {
            $candidate = Get-Command $name -ErrorAction SilentlyContinue
            if (-not $candidate) { continue }
            & $candidate.Source -c $venvVersionCheck *> $null
            if ($LASTEXITCODE -eq 0) { $pythonDirect = $candidate.Source; break }
        }
    }
    if (-not $pythonLauncher -and -not $pythonDirect) {
        throw '64-bit Python 3.11/3.12 required to build the real Windows EXE'
    }
    $python = Join-Path $win '.build-venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
        if ($pythonLauncher) { & $pyCommand.Source $pythonLauncher -m venv .build-venv }
        else { & $pythonDirect -m venv .build-venv }
        if ($LASTEXITCODE -ne 0) { throw 'Failed to create Windows build Python environment' }
    }
    & $python -c $venvVersionCheck *> $null
    if ($LASTEXITCODE -ne 0) { throw 'Existing Windows build venv is incompatible' }
    Write-Host 'Model venv missing; using standalone build .build-venv.'
} else {
    Write-Host 'Reusing the smoke-tested MarianMT .venv for the real EXE build.'
}
# pip preserves already installed compatible CT2/Torch wheels; only missing
# OCR/PyInstaller dependencies are resolved during a normal production build.
& $python -m pip install -r requirements-ocr.txt -r requirements-model.txt -r requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw 'Python build dependencies unavailable' }
# Export the precise interpreter used to produce the EXE for the following
# combined release audit. This prevents verifying with a stale secondary venv.
$env:CRPS_RELEASE_BUILD_PYTHON = $python
$pyinstallerArgs = @('--noconfirm', '--clean', '--windowed', '--onedir',
          '--name', 'CrPlaystationSubs', '--distpath', $dist,
          '--collect-all', 'PIL', '--collect-all', 'pytesseract',
          '--collect-all', 'ctranslate2', '--collect-all', 'sentencepiece',
          '--collect-all', 'transformers', '--collect-all', 'sacremoses',
          # Real gameplay calls CT2 and MarianTokenizer, NOT PyTorch.
          # torch is needed to CONVERT the official checkpoint once but
          # should not be bundled into the on-device EXE. Excluding optional
          # ML training frameworks avoids gigabytes of runtime dependencies.
          # Frozen EXE neural and OCR selftests remain hard release gates.
          '--exclude-module', 'torch', '--exclude-module', 'torchvision',
          '--exclude-module', 'torchaudio', '--exclude-module', 'tensorflow',
          '--exclude-module', 'jax', '--exclude-module', 'flax')
# Optional legally distributable Tesseract bundle with Apache license notice.
$tessHome = $null
$tessHomes = @()
if ($env:ProgramFiles) { $tessHomes += (Join-Path $env:ProgramFiles 'Tesseract-OCR') }
if (${env:ProgramFiles(x86)}) { $tessHomes += (Join-Path ${env:ProgramFiles(x86)} 'Tesseract-OCR') }
if ($env:LOCALAPPDATA) { $tessHomes += (Join-Path $env:LOCALAPPDATA 'Programs\Tesseract-OCR') }
$tesseractCommand = Get-Command 'tesseract.exe' -ErrorAction SilentlyContinue
if ($tesseractCommand) { $tessHomes += (Split-Path -Parent $tesseractCommand.Source) }
foreach ($candidate in ($tessHomes | Select-Object -Unique)) {
    if ((Test-Path -LiteralPath (Join-Path $candidate 'tesseract.exe')) -and
        (Test-Path -LiteralPath (Join-Path $candidate 'tessdata\eng.traineddata'))) {
        $tessHome = $candidate
        break
    }
}
if (-not $tessHome -and -not $SkipTesseractBundle) {
    throw 'Tesseract veya eng.traineddata yok; scripts\ensure_tesseract_windows.ps1 ile kurulum yapın.'
}
if (-not $tessHome) { $tessHome = Join-Path $env:ProgramFiles 'Tesseract-OCR' }
$exe = Join-Path $tessHome 'tesseract.exe'
$eng = Join-Path $tessHome 'tessdata\eng.traineddata'
$license = @('LICENSE', 'LICENSE.txt', 'tesseract-LICENSE.txt') |
    ForEach-Object { Join-Path $tessHome $_ } | Where-Object { Test-Path $_ } | Select-Object -First 1
# Some package installers omit the Apache license text beside the binary.
# Retain it in source and include the complete license in portable EXE.
if (-not $license) {
    $fallbackLicense = Join-Path $root 'docs\licenses\APACHE-2.0.txt'
    if (Test-Path -LiteralPath $fallbackLicense -PathType Leaf) {
        $license = $fallbackLicense
    }
}
if (-not $SkipTesseractBundle -and (Test-Path $exe) -and (Test-Path $eng) -and $license) {
    $pyinstallerArgs += @('--add-binary', "${exe};tesseract")
    $dlls = Get-ChildItem -Path $tessHome -Filter '*.dll' -File
    foreach ($dll in $dlls) { $pyinstallerArgs += @('--add-binary', "$($dll.FullName);tesseract") }
    $pyinstallerArgs += @('--add-data', "${eng};tesseract\tessdata")
    $pyinstallerArgs += @('--add-data', "${license};third_party\tesseract")
    Write-Host 'Tesseract binaries, English model and license included.'
} else {
    if (-not $SkipTesseractBundle) {
        throw 'Portable OCR için Tesseract-OCR, eng.traineddata ve yeniden dağıtım lisansı gerekli. Önce bunları kur; bozuk EXE oluşturulmayacak.'
    }
    Write-Warning 'Tesseract bilerek pakete eklenmedi; hedef bilgisayarda ayrıca kurulması gerekli.'
}
& $python -m PyInstaller @pyinstallerArgs 'start.py'
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller EXE build failed' }
$app = Join-Path $dist 'CrPlaystationSubs'
if (-not (Test-Path (Join-Path $app 'CrPlaystationSubs.exe'))) {
    throw 'EXE output not found'
}
# A broken GUI-subsystem EXE can hang without a console.  Never allow the
# first user-facing build to wait indefinitely on a stale PyInstaller child.
# Start-Process -Wait alone has no timeout and can hold an entire CI job.
function Invoke-BoundedFrozenCheck {
    param([string]$BinaryPath, [string]$Arguments, [string]$ReportPath,
          [int]$MaxSeconds = 240)
    if (Test-Path -LiteralPath $ReportPath) {
        Remove-Item -LiteralPath $ReportPath -Force
    }
    $process = Start-Process -FilePath $BinaryPath -ArgumentList $Arguments -PassThru
    try {
        if (-not $process.WaitForExit($MaxSeconds * 1000)) {
            # Kill the frozen EXE and any subprocesses, including OCR workers.
            # This is a timeout FAILURE, not a passing source-host test.
            & taskkill.exe /PID $process.Id /T /F *> $null
            throw "Frozen EXE selftest TIMEOUT after $MaxSeconds seconds: $ReportPath"
        }
        if ($process.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $ReportPath -PathType Leaf)) {
            $diagnostic = ""
            if (Test-Path -LiteralPath $ReportPath -PathType Leaf) {
                $diagnostic = Get-Content -LiteralPath $ReportPath -Raw -ErrorAction SilentlyContinue
                if ($diagnostic.Length -gt 4000) { $diagnostic = $diagnostic.Substring(0,4000) }
            }
            throw "Frozen EXE selftest failed (exit=$($process.ExitCode)): $ReportPath`n$diagnostic"
        }
    } finally {
        $process.Dispose()
    }
}

# A file named .exe is not proof of a runnable OCR application. Exercise the
# actual PyInstaller binary against its packaged Tesseract/English model and
# frozen Python dependencies, *without* starting Tk or accessing the PS5.
$binary = Join-Path $app 'CrPlaystationSubs.exe'
$selftest = Join-Path $app 'BINARY_SELFTEST.json'
# An old successful report cannot be allowed to mask a newly broken build.
# Remove the *same* target file that the current executable must regenerate.
Remove-Item -LiteralPath $selftest -Force -ErrorAction SilentlyContinue
# Windows GUI-subsystem executables may return to PowerShell immediately
# when invoked with '&'. Start-Process -Wait obtains a real process exit code.
Invoke-BoundedFrozenCheck -BinaryPath $binary -Arguments (
    '--selfcheck-out "' + $selftest + '"') -ReportPath $selftest -MaxSeconds 120
$check = Get-Content -LiteralPath $selftest -Raw | ConvertFrom-Json
if ($check.status -ne 'passed' -or -not $check.frozen_windows_binary -or
    -not $check.ocr_synthetic_sample_confirmed) {
    throw 'EXE dosyası var fakat çalışma testinden geçmedi; BINARY_SELFTEST.json dosyasını inceleyin.'
}
Write-Host 'Native EXE started, imported dependencies and ran actual Tesseract successfully.'
# A local installed model is NOT portable. Include the real, smoke-tested
# CT2 model beside the EXE (with its attribution and SHA-256 manifest) before
# running the frozen binary neural check. Do not accept LOCALAPPDATA-only
# inference as evidence that this release works on another Windows PC.
if (-not $SkipNeuralAcceptance) {
    $modelBundler = Join-Path $win 'bundle_model_windows.py'
    & $python $modelBundler '--app' $app
    if ($LASTEXITCODE -ne 0) {
        throw 'Gercek MarianMT modeli dagitim klasorune eklenemedi; EXE tasinabilir degil.'
    }
    if (-not (Test-Path (Join-Path $app 'models\marian-ct2\MODEL_SHA256.json'))) {
        throw 'Portable MarianMT SHA-256 manifest was not generated.'
    }
} else {
    # A development-only build must not accidentally ship prior unverified
    # weights from a stale release folder.
    $oldModel = Join-Path $app 'models\marian-ct2'
    if (Test-Path -LiteralPath $oldModel) {
        Remove-Item -LiteralPath $oldModel -Recurse -Force
    }
}

# Source-side model smoke is NOT a portable EXE test. The compiled EXE may
# miss CT2 native DLLs, a tokenizer or the user's persisted model settings.
# Fail the build unless its own frozen Python process really translated two
# Turkish samples. An explicit development opt-out never claims completion.
if (-not $SkipNeuralAcceptance) {
    $neuralReport = Join-Path $app 'NEURAL_BINARY_SELFTEST.json'
    Remove-Item -LiteralPath $neuralReport -Force -ErrorAction SilentlyContinue
    Invoke-BoundedFrozenCheck -BinaryPath $binary -Arguments (
        '--model-selfcheck-out "' + $neuralReport + '" --require-bundled-model') `
        -ReportPath $neuralReport -MaxSeconds 240
    $neural = Get-Content -LiteralPath $neuralReport -Raw | ConvertFrom-Json
    if ($neural.status -ne 'passed' -or -not $neural.model_smoke_confirmed -or
        -not $neural.native_windows_binary -or $neural.test_injected -or
        -not $neural.packaged_model_verified -or $neural.sample_count -lt 2) {
        throw 'Gercek EXE icinde MarianMT kabul kontrolu basarisiz.'
    }
    Write-Host 'Actual native EXE MarianMT EN-to-TR smoke passed.'
    # Native acceptance does not stop at two isolated model outputs. The same
    # frozen EXE must exercise the *actual* CaptionEngine, authenticated LAN
    # HTTP pairing, subtitle polling and on-time TV receipt. No physical TV is
    # claimed: this loopback proof only checks the production protocol stack.
    $pipelineReport = Join-Path $app 'PIPELINE_BINARY_SELFTEST.json'
    Remove-Item -LiteralPath $pipelineReport -Force -ErrorAction SilentlyContinue
    Invoke-BoundedFrozenCheck -BinaryPath $binary -Arguments (
        '--pipeline-selfcheck-out "' + $pipelineReport + '"') `
        -ReportPath $pipelineReport -MaxSeconds 240
    $pipeline = Get-Content -LiteralPath $pipelineReport -Raw | ConvertFrom-Json
    if ($pipeline.status -ne 'passed' -or -not $pipeline.native_windows_binary -or
        $pipeline.model_injected -or -not $pipeline.packaged_model_verified -or
        -not $pipeline.authenticated_http_pairing -or
        -not $pipeline.native_ocr_read_confirmed -or
        $pipeline.ocr_to_neural_show_events -lt 1 -or
        $pipeline.translated_show_events -lt 3 -or $pipeline.accepted_tv_receipts -lt 3) {
        throw 'Gerçek EXE EN->TR/LAN uçtan uca kabul raporu yetersiz.'
    }
    # Functional acceptance deliberately permits up to 16 s for diagnosis.
    # Real playback retires a source after 1600 ms. Demand a genuine extra
    # timing probe in the frozen EXE, but keep its result SEPARATE from binary
    # build validity: slower CPUs must produce an honest performance warning.
    if ($pipeline.realtime_deadline_ms -ne 1600 -or
        $pipeline.realtime_trials -ne 3 -or
        $pipeline.realtime_shown -lt 0 -or $pipeline.realtime_shown -gt 3 -or
        $pipeline.realtime_latencies_ms.Count -ne 3) {
        throw 'Gercek EXE 1600 ms oyun zamanlama olcumunu kaydetmedi.'
    }
    if (-not $pipeline.realtime_engine_candidate) {
        Write-Warning 'CPU/MarianMT testinde en az bir altyazi 1600 ms sinirini asti. EXE derlendi ancak GERCEK ZAMANLI PERFORMANS ONAYI YOK.'
    } else {
        Write-Host 'Native EXE 3/3 synthetic text inputs reached CaptionEngine within production 1600 ms.'
    }
    Write-Host 'Native EXE real CT2 -> CaptionEngine -> PIN-paired localhost HTTP ACK passed.'

    # Real Windows visible desktop HWND pixels are captured by the same
    # WindowScreenSource used by the app; other-window occlusion is rejected.
    # This is NOT real PS5 capture or physical ONVO HDMI evidence.
    $visibleReport = Join-Path $app 'WINDOW_CAPTURE_BINARY_SELFTEST.json'
    Invoke-BoundedFrozenCheck -BinaryPath $binary -Arguments (
        '--visible-window-selfcheck-out "' + $visibleReport + '"') `
        -ReportPath $visibleReport -MaxSeconds 240
    $visible = Get-Content -LiteralPath $visibleReport -Raw | ConvertFrom-Json
    if ($visible.status -ne 'passed' -or
        $visible.real_visible_windows_pixels_tested -ne $true -or
        $visible.real_win32_occlusion_rejection -ne $true -or
        $visible.real_bundled_neural_translation -ne $true -or
        $visible.sample_count -ne 2 -or
        $visible.real_ps5_tested -ne $false -or
        $visible.remote_play_video_verified -ne $false -or
        $visible.onvo_external_hdmi_tested -ne $false -or
        $visible.product_ready -ne $false) {
        throw 'Real visible Windows HWND screen capture / MarianMT / occlusion acceptance FAILED'
    }
    Write-Host 'Real Win32 window -> ImageGrab -> Tesseract -> MarianMT -> CaptionEngine passed.'

} else {
    # A development build must not inherit stale positive neural evidence.
    Remove-Item -LiteralPath (Join-Path $app 'NEURAL_BINARY_SELFTEST.json') -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath (Join-Path $app 'PIPELINE_BINARY_SELFTEST.json') -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath (Join-Path $app 'WINDOW_CAPTURE_BINARY_SELFTEST.json') -Force -ErrorAction SilentlyContinue
    Write-Warning 'Neural and LAN pipeline acceptance deliberately SKIPPED; development-only EXE, not accepted.'
}

Write-Warning 'Binary smoke is not proof of neural model, PS5 video or ONVO HDMI playback.'
# Model preparation tools are optional developer recovery utilities. For a
# production build the actual validated model is already in models/marian-ct2.
# Python is needed only to prepare/replace the model, NOT for normal playback.
$tools = Join-Path $app 'tools'
New-Item -ItemType Directory -Force -Path $tools | Out-Null
foreach ($file in @('setup_model_windows.ps1', 'setup_model_windows.bat',
                     'prepare_offline_model.py', 'requirements-model.txt')) {
    Copy-Item (Join-Path $win $file) (Join-Path $tools $file) -Force
}
Copy-Item (Join-Path $win 'crps') (Join-Path $tools 'crps') -Recurse -Force
# The user's Private-LAN Windows Firewall is a genuine deployment gate.
# NEVER modify it automatically during a build: ship a reversible, opt-in UAC
# helper bound to the built EXE and the local TCP port instead.
Copy-Item (Join-Path $root 'TV_LAN_SETUP.cmd') (Join-Path $app 'TV_LAN_SETUP.cmd') -Force
Copy-Item (Join-Path $root 'scripts\configure_tv_firewall_windows.ps1') `
    (Join-Path $tools 'configure_tv_firewall_windows.ps1') -Force
Copy-Item (Join-Path $root 'LICENSE') (Join-Path $app 'LICENSE') -Force
Copy-Item (Join-Path $root 'docs\LICENSING.md') (Join-Path $app 'THIRD_PARTY_README.md') -Force
Write-Host 'Portable EXE folder:' $app
Write-Warning 'Not yet tested on actual Windows/PS5/ONVO. Windows Defender / SmartScreen may warn on an unsigned EXE.'
