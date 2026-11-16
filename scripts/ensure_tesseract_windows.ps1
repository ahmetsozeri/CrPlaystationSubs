# Interactive, opt-in Tesseract installation for the Windows release builder.
# Never accepts third-party terms or elevates privileges silently.
$ErrorActionPreference = 'Stop'
function Find-TesseractHome {
    $tesseractDirs = @()
    if ($env:ProgramFiles) { $tesseractDirs += (Join-Path $env:ProgramFiles 'Tesseract-OCR') }
    if (${env:ProgramFiles(x86)}) { $tesseractDirs += (Join-Path ${env:ProgramFiles(x86)} 'Tesseract-OCR') }
    if ($env:LOCALAPPDATA) { $tesseractDirs += (Join-Path $env:LOCALAPPDATA 'Programs\Tesseract-OCR') }
    $available = Get-Command 'tesseract.exe' -ErrorAction SilentlyContinue
    if ($available) { $tesseractDirs += (Split-Path -Parent $available.Source) }
    foreach ($tesseractDir in ($tesseractDirs | Select-Object -Unique)) {
        $exe = Join-Path $tesseractDir 'tesseract.exe'
        $language = Join-Path $tesseractDir 'tessdata\eng.traineddata'
        if ((Test-Path -LiteralPath $exe -PathType Leaf) -and
            (Test-Path -LiteralPath $language -PathType Leaf)) { return $tesseractDir }
    }
    return $null
}

$tesseractDir = Find-TesseractHome
if ($tesseractDir) { Write-Host 'Tesseract ve İngilizce OCR modeli bulundu:' $tesseractDir; exit 0 }
$winget = Get-Command 'winget.exe' -ErrorAction SilentlyContinue
if (-not $winget) {
    throw 'Tesseract-OCR eksik. WinGet de bulunamadı: UB-Mannheim.TesseractOCR paketini kullanıcı onayıyla kurun.'
}
Write-Host 'İngilizce altyazı için gerekli Tesseract-OCR paketi eksik.'
Write-Host 'WinGet paketi: UB-Mannheim.TesseractOCR (Tesseract açık kaynak motoru)'
Write-Host 'Paket kaynağı: Windows WinGet; yükleme için İnternet ve gerekirse Windows izin onayı gerekir.'
$reply = Read-Host 'Şimdi WinGet üzerinden interaktif kurulum başlatılsın mı? (E/H)'
if ($reply -notmatch '^(?i:e|evet|y|yes)$') {
    throw 'Kullanıcı Tesseract yüklemeyi onaylamadı; eksik OCR ile EXE dağıtımı yapılamaz.'
}
# Explicit package ID. No --silent or --accept-*-agreements; winget/installer
# may show package terms and request elevation, and the user decides.
& $winget.Source 'install' '--id' 'UB-Mannheim.TesseractOCR' '--exact' '--source' 'winget'
if ($LASTEXITCODE -ne 0) { throw 'WinGet Tesseract kurulumu başarısız veya iptal edildi.' }
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
$tesseractDir = Find-TesseractHome
if (-not $tesseractDir) {
    throw 'Tesseract kuruldu bildirildi ancak tesseract.exe veya eng.traineddata bulunamadı.'
}
Write-Host 'Tesseract ve gerçek İngilizce OCR modeli hazır:' $tesseractDir
