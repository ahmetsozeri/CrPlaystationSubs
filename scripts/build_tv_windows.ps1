# Android TV sideloadable debug APK build on Windows, no WSL/Ubuntu required.
# Bootstraps official Android command-line tools/SDK packages if missing.
# JDK 17/21 and explicit SDK license approval remain necessary.
# This does NOT prove HDMI overlay support on the physical ONVO TV.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$project = Join-Path $root 'android-tv'
$dist = Join-Path $root 'release'
# An ordinary Windows 11 system may have no JDK at all. Reuse an existing
# 17/21 installation or request one user-authorized WinGet install once.
& (Join-Path $PSScriptRoot 'ensure_jdk_windows.ps1')
if (-not $?) { throw 'Windows JDK preparation failed' }
$sdk = $env:ANDROID_HOME
if (-not $sdk) { $sdk = $env:ANDROID_SDK_ROOT }
if (-not $sdk) { $sdk = Join-Path $env:LOCALAPPDATA 'Android\Sdk' }
if (-not (Test-Path (Join-Path $sdk 'platforms\android-35\android.jar')) -or
    -not (Test-Path (Join-Path $sdk 'build-tools\35.0.0\aapt2.exe')) -or
    -not (Test-Path (Join-Path $sdk 'platform-tools\adb.exe'))) {
    & (Join-Path $PSScriptRoot 'prepare_android_sdk_windows.ps1') -SdkRoot $sdk
    if ($LASTEXITCODE -ne 0) { throw 'Android SDK preparation failed' }
}
$env:ANDROID_HOME = $sdk
# Existing SDK installations do not necessarily imply a compatible JDK.
# Reject an unsupported runtime BEFORE downloading Gradle or compiling APK.
$java = Get-Command java.exe -ErrorAction SilentlyContinue
$javac = Get-Command javac.exe -ErrorAction SilentlyContinue
if (-not $java -or -not $javac) {
    throw 'Android APK için JDK 17 veya 21 ve javac.exe gerekli (JAVA_HOME / PATH).'
}
$javacVersion = [string](& $javac.Source '-version' 2>&1)
if ($LASTEXITCODE -ne 0 -or $javacVersion -notmatch '^javac\s+(17|21)(?:\.|\s|$)') {
    throw "Android Gradle Plugin 8.6.1 requires JDK 17/21; found: $javacVersion"
}
# AGP 8.6.1 requires Gradle 8.7. Prefer an in-project wrapper; otherwise
# bootstrap a pinned official distribution once. Do not require the user to
# install Gradle or Node/npm globally. Network is needed only on first build.
$gradleWrapper = Join-Path $project 'gradlew.bat'
if (Test-Path $gradleWrapper) { $gradle = $gradleWrapper }
else {
    $gradleVersion = '8.7'
    $cache = Join-Path $root '.build-tools'
    $gradleHome = Join-Path $cache "gradle-$gradleVersion"
    $gradle = Join-Path $gradleHome 'bin\gradle.bat'
    if (-not (Test-Path -LiteralPath $gradle)) {
        New-Item -ItemType Directory -Force -Path $cache | Out-Null
        $download = "https://services.gradle.org/distributions/gradle-$gradleVersion-bin.zip"
        $archive = Join-Path $cache "gradle-$gradleVersion-bin.zip"
        Write-Host 'İlk Gradle kurulumu: resmi dağıtım indiriliyor (yaklaşık 130 MB), imzası SHA-256 ile doğrulanacak.'
        # SHA-256 is fetched independently from the official HTTPS distribution
        # endpoint and checked BEFORE extracting executable code.
        # Independently published official Gradle 8.7 -bin SHA-256.
        # https://gradle.org/release-checksums/ — avoids relying on a runtime
        # .sha256 HTTP response that PowerShell sometimes receives as bytes.
        $expected = '544c35d6bd849ae8a5ed0bcea39ba677dc40f49df7d1835561582da2009b961d'
        Invoke-WebRequest -Uri $download -OutFile $archive -UseBasicParsing
        $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $archive).Hash.ToLowerInvariant()
        if ($actual -ne $expected) {
            Remove-Item -LiteralPath $archive -Force -ErrorAction SilentlyContinue
            throw 'Gradle dağıtımı SHA-256 eşleşmedi; güvenlik için çıkarılmadı'
        }
        Expand-Archive -LiteralPath $archive -DestinationPath $cache -Force
        if (-not (Test-Path -LiteralPath $gradle)) { throw 'Gradle indirildi fakat gradle.bat bulunamadı' }
        Remove-Item -LiteralPath $archive -Force
    }
}
Set-Location $project
& $gradle ':app:assembleDebug' '--no-daemon' '--stacktrace'
if ($LASTEXITCODE -ne 0) { throw 'Android APK build failed' }
$apk = Join-Path $project 'app\build\outputs\apk\debug\app-debug.apk'
if (-not (Test-Path -LiteralPath $apk -PathType Leaf)) { throw 'APK output not found' }
# Gradle exit code alone does not establish an installable APK. The debug
# output must have the expected signed package, Android 9-compatible SDK
# values and our actual application version before it reaches release/.
$apksigner = Join-Path $sdk 'build-tools\35.0.0\apksigner.bat'
$aapt2 = Join-Path $sdk 'build-tools\35.0.0\aapt2.exe'
if (-not (Test-Path -LiteralPath $apksigner -PathType Leaf) -or
    -not (Test-Path -LiteralPath $aapt2 -PathType Leaf)) {
    throw 'APK signature/manifest verifier missing from Android SDK'
}
& $apksigner 'verify' '--verbose' '--print-certs' $apk
if ($LASTEXITCODE -ne 0) { throw 'Unsigned or invalid APK: apksigner verification failed' }
$badging = (& $aapt2 'dump' 'badging' $apk | Out-String)
if ($LASTEXITCODE -ne 0 -or
    $badging -notmatch "package: name='com[.]crplaystationsubs[.]tv'" -or
    $badging -notmatch "(?:sdkVersion|minSdkVersion)\s*:\s*'26'" -or
    $badging -notmatch "targetSdkVersion:'32'") {
    throw 'APK package identity or Android 9 SDK compatibility check failed'
}
# Reject stale packages with a different versionCode or versionName.
$versionSource = Get-Content -LiteralPath (Join-Path $project 'app\build.gradle') -Raw
$versionMatch = [regex]::Match($versionSource, 'versionName\s+[''"]([^''"]+)[''"]')
$codeMatch = [regex]::Match($versionSource, 'versionCode\s+([0-9]+)')
if (-not $versionMatch.Success -or -not $codeMatch.Success -or
    -not $badging.Contains("versionName='$($versionMatch.Groups[1].Value)'") -or
    -not $badging.Contains("versionCode='$($codeMatch.Groups[1].Value)'")) {
    throw 'APK versionCode/versionName disagree with source; refusing stale debug build'
}
New-Item -ItemType Directory -Force -Path $dist | Out-Null
$target = Join-Path $dist 'CrPlaystationSubs_TV_debug.apk'
Copy-Item $apk $target -Force
Get-FileHash -Algorithm SHA256 $target | Format-List
Write-Host 'Development APK:' $target
Write-Warning 'Debug signature. Physical ONVO overlay permission/HDMI test still required.'
