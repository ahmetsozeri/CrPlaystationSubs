# Windows-only EXE recipe. NOT executed/verified in this Linux environment.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
& (Join-Path $PSScriptRoot '..\scripts\ensure_python_windows.ps1')
if (-not $?) { throw 'Windows Python preparation failed' }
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
if ($pythonLauncher) { & $pyCommand.Source $pythonLauncher -m venv .venv }
else { & $pythonDirect -m venv .venv }
if ($LASTEXITCODE -ne 0) { throw 'Python virtual environment could not be created' }
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
& $python -m pip install -r requirements-ocr.txt -r requirements-model.txt -r requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw 'Python dependencies could not be installed' }
& $python -m PyInstaller --noconfirm --clean --windowed --onedir --name CrPlaystationSubs `
    --collect-all PIL --collect-all pytesseract --collect-all ctranslate2 `
    --collect-all sentencepiece --collect-all transformers --collect-all sacremoses `
    start.py
if ($LASTEXITCODE -ne 0) { throw 'EXE build failed' }
Write-Host 'See dist/CrPlaystationSubs. No downloaded model or Tesseract binary is bundled.'
Write-Host 'Model installer: setup_model_windows.bat (requires source distribution).'
Write-Host 'This recipe still requires a real Windows build and installation test.'
