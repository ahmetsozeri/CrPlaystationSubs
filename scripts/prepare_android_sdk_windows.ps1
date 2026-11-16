# Prepare the exact Android components needed by CrPlaystationSubs on Windows.
# No Android Studio, WSL, Linux, Node/npm or global Gradle installation needed.
# The SDK license is ALWAYS accepted (or declined) interactively by the user;
# this script does not silently pipe `yes` into sdkmanager.
param(
    [string]$SdkRoot = '',
    [switch]$Offline
)
$ErrorActionPreference = 'Stop'
if (-not $IsWindows -and $PSVersionTable.PSEdition -eq 'Core') {
    throw 'Bu kurulum betiği yalnız Windows içindir.'
}
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
& (Join-Path $PSScriptRoot 'ensure_jdk_windows.ps1') -Offline:$Offline
if (-not $?) { throw 'Android SDK icin JDK 17/21 kurulumu tamamlanamadi' }
if (-not $SdkRoot) { $SdkRoot = $env:ANDROID_HOME }
if (-not $SdkRoot) { $SdkRoot = $env:ANDROID_SDK_ROOT }
if (-not $SdkRoot) { $SdkRoot = Join-Path $env:LOCALAPPDATA 'Android\Sdk' }
$SdkRoot = [IO.Path]::GetFullPath($SdkRoot)
$env:ANDROID_HOME = $SdkRoot
$env:ANDROID_SDK_ROOT = $SdkRoot
$platform = Join-Path $SdkRoot 'platforms\android-35\android.jar'
$buildTools = Join-Path $SdkRoot 'build-tools\35.0.0\aapt2.exe'
$adb = Join-Path $SdkRoot 'platform-tools\adb.exe'
$manager = Join-Path $SdkRoot 'cmdline-tools\latest\bin\sdkmanager.bat'

function Require-Jdk17 {
    $java = Get-Command 'java.exe' -ErrorAction SilentlyContinue
    $javac = Get-Command 'javac.exe' -ErrorAction SilentlyContinue
    if (-not $java -or -not $javac) {
        throw 'JDK 17 veya 21 gerekli. JAVA_HOME ve javac.exe Windows PATH üzerinde bulunmalı.'
    }
    $javacVersion = [string](& $javac.Source '-version' 2>&1)
    if ($LASTEXITCODE -ne 0 -or $javacVersion -notmatch '^javac\s+(17|21)(?:\.|\s|$)') {
        throw "Android Gradle Plugin 8.6 için uygun JDK 17/21 gerekli; bulunan: $javacVersion"
    }
}

Require-Jdk17
if ((Test-Path -LiteralPath $platform) -and (Test-Path -LiteralPath $buildTools) -and
    (Test-Path -LiteralPath $adb)) {
    Write-Host 'Android SDK Platform 35, Build Tools 35.0.0 ve ADB hazır:' $SdkRoot
    exit 0
}
if ($Offline) {
    throw 'Android SDK paketleri eksik. -Offline verildiği için indirme yapılmadı.'
}
if (-not (Test-Path -LiteralPath $manager)) {
    $cache = Join-Path $root '.build-tools'
    New-Item -ItemType Directory -Force -Path $cache | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $SdkRoot 'cmdline-tools') | Out-Null
    # Published by Android Developers, checked on 2026-11-15.
    # https://developer.android.com/studio#command-line-tools-only
    $uri = 'https://dl.google.com/android/repository/commandlinetools-win-15859902_latest.zip'
    $expectedSha = '90ae805d20434428bffcb699c290860f19bb5f66a67e6b330067e3de801fb04a'
    $archive = Join-Path $cache 'commandlinetools-win-15859902_latest.zip'
    Write-Host 'Resmi Android komut satırı araçları indiriliyor (155 MB; yalnız ilk kullanımda)...'
    Invoke-WebRequest -Uri $uri -OutFile $archive -UseBasicParsing
    $actualSha = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actualSha -ne $expectedSha) {
        Remove-Item -LiteralPath $archive -Force -ErrorAction SilentlyContinue
        throw 'Android komut satırı araçlarının SHA-256 değeri eşleşmedi. Kurulum durduruldu.'
    }
    $stage = Join-Path $cache 'android-tools-unpacked'
    if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
    try {
        Expand-Archive -LiteralPath $archive -DestinationPath $stage
        $source = Join-Path $stage 'cmdline-tools'
        $sourceManager = Join-Path $source 'bin\sdkmanager.bat'
        if (-not (Test-Path -LiteralPath $sourceManager)) {
            throw 'İndirilen resmi arşivde sdkmanager.bat bulunamadı.'
        }
        $target = Join-Path $SdkRoot 'cmdline-tools\latest'
        if (Test-Path -LiteralPath $target) {
            throw 'Eksik bir cmdline-tools/latest dizini var. Otomatik üzerine yazma güvenlik nedeniyle engellendi.'
        }
        Move-Item -LiteralPath $source -Destination $target
    } finally {
        if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
    }
    Remove-Item -LiteralPath $archive -Force
}
if (-not (Test-Path -LiteralPath $manager)) { throw 'SDK yöneticisi kurulamadı' }
Write-Host 'Android SDK lisanslarını inceleyip kabul etmek kullanıcı kararıdır.'
Write-Host 'Gerekli paketler: platforms;android-35, build-tools;35.0.0, platform-tools'
# sdkmanager prompts the user for licenses. Never suppress or preaccept this.
& $manager "--sdk_root=$SdkRoot" 'platforms;android-35' 'build-tools;35.0.0' 'platform-tools'
if ($LASTEXITCODE -ne 0) { throw 'SDK kurulumu başarısız veya lisanslar kabul edilmedi.' }
if (-not (Test-Path -LiteralPath $platform) -or
    -not (Test-Path -LiteralPath $buildTools) -or
    -not (Test-Path -LiteralPath $adb)) {
    throw 'SDK yöneticisi tamamlandı ancak Platform 35, Build Tools veya ADB eksik.'
}
Write-Host 'Android Studio kurmadan Android SDK hazırlığı tamamlandı:' $SdkRoot
Write-Host 'Şimdi scripts\build_tv_windows.ps1 ile gerçek APK derlenebilir.'
