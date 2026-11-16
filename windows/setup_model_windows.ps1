# One-time offline model preparation on Windows 11 (Python 3.11/3.12).
# The moving official main branch has PyTorch weights but a verified immutable
# official revision includes the genuine SafeTensors checkpoint. Default setup
# downloads ONLY that pinned 470 MB checkpoint and verifies its SHA-256.
# A local --source with only PyTorch weights uses torch weights_only=True.
# Optionally use a model snapshot that the user already downloaded legitimately.
param([string]$LocalSource = '', [switch]$Force)
# Internet is required ONLY to install dependencies and the licensed model.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
& (Join-Path $PSScriptRoot '..\scripts\ensure_python_windows.ps1')
if (-not $?) { throw 'Windows model environment Python preparation failed' }
Write-Host 'CrPlaystationSubs - one-time local translation model setup'
# Select an explicit compatible Python runtime; never silently choose the
# newest 'py -3' (which may have no compatible PyTorch/CTranslate2 wheels).
# Windows launcher prefers 3.12 then 3.11 and requires a 64-bit interpreter.
$pythonLauncher = $null
$pythonDirect = $null
$pyCommand = Get-Command py.exe -ErrorAction SilentlyContinue
if ($pyCommand) {
    foreach ($candidate in @('-3.12', '-3.11')) {
        & $pyCommand.Source $candidate -c 'import sys; assert sys.maxsize > 2**32 and sys.version_info[:2] in [(3,11),(3,12)]' *> $null
        if ($LASTEXITCODE -eq 0) { $pythonLauncher = $candidate; break }
    }
}
# Some Windows 11 Python installs do not register the optional `py` launcher.
# Reuse a compatible python.exe instead of rejecting a working Python 3.11/12.
if (-not $pythonLauncher) {
    foreach ($name in @('python3.12.exe', 'python3.11.exe', 'python.exe')) {
        $candidate = Get-Command $name -ErrorAction SilentlyContinue
        if (-not $candidate) { continue }
        & $candidate.Source -c 'import sys; assert sys.maxsize > 2**32 and sys.version_info[:2] in [(3,11),(3,12)]' *> $null
        if ($LASTEXITCODE -eq 0) { $pythonDirect = $candidate.Source; break }
    }
}
if (-not $pythonLauncher -and -not $pythonDirect) {
    throw 'Python 3.11/3.12 (64-bit) is required; install it once and retry (no WSL/Ubuntu needed)'
}
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    if ($pythonLauncher) { & $pyCommand.Source $pythonLauncher -m venv .venv }
    else { & $pythonDirect -m venv .venv }
    if ($LASTEXITCODE -ne 0) { throw 'Python virtual environment could not be created' }
}
# Do not reinstall a working multi-GB dependency environment each build.
# Probe genuine imports; any incompatible/broken/missing dependency causes a
# normal pip install. Explicitly reject a stale unsupported Python venv.
& $python -c 'import sys; assert sys.maxsize > 2**32 and sys.version_info[:2] in [(3,11),(3,12)]'
if ($LASTEXITCODE -ne 0) { throw 'Existing .venv is not a compatible 64-bit Python 3.11/3.12 environment. Recreate it.' }
& $python -c 'import ctranslate2, transformers, sentencepiece, sacremoses, safetensors'
$dependenciesReady = ($LASTEXITCODE -eq 0)
if ($dependenciesReady) {
    & $python -m pip check *> $null
    $dependenciesReady = ($LASTEXITCODE -eq 0)
}
if (-not $dependenciesReady) {
    & $python -m pip install --upgrade pip
    if ($LASTEXITCODE -ne 0) { throw 'pip upgrade failed' }
    & $python -m pip install -r requirements-model.txt
    if ($LASTEXITCODE -ne 0) { throw 'Model dependencies unavailable' }
} else {
    Write-Host 'Verified model Python dependencies already installed; skipping pip download.'
}
# Fast-path needs only the neural RUNTIME, not PyTorch or Hugging Face Hub.
# A genuine English->Turkish smoke test runs on the already installed CT2
# weights before anything is reused. An invalid install falls through to the
# one-time download/conversion toolchain; never claim success from file names.
if (-not $Force -and -not $LocalSource) {
    & $python prepare_offline_model.py '--verify-existing-only'
    if ($LASTEXITCODE -eq 0) {
        Write-Host 'MODEL READY. Verified installed model reused without downloading torch or weights.'
        return
    }
    Write-Host 'No valid existing model. Preparing one-time model conversion dependencies.'
}
& $python -c 'import torch, huggingface_hub'
if ($LASTEXITCODE -ne 0) {
    & $python -m pip install 'torch>=2.2' 'huggingface-hub>=0.26,<1'
    if ($LASTEXITCODE -ne 0) { throw 'Model preparation dependencies unavailable' }
}
$installArgs = @('prepare_offline_model.py')
if ($LocalSource) {
    $resolvedSource = (Resolve-Path -LiteralPath $LocalSource -ErrorAction Stop).Path
    if (-not (Test-Path -LiteralPath $resolvedSource -PathType Container)) {
        throw 'LocalSource must be a directory containing the licensed MarianMT model snapshot'
    }
    Write-Host 'Using locally provided model source (offline download is skipped):' $resolvedSource
    $installArgs += @('--source', $resolvedSource)
}
if ($Force) { $installArgs += '--force' }
& $python @installArgs
if ($LASTEXITCODE -ne 0) { throw 'Real translation test failed. Previous model was preserved.' }
Write-Host 'MODEL READY. During gaming only the local PC and LAN are required.'
