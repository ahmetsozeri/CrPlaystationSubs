# Prepare a supported JDK for the Android 9 APK build on native Windows.
# Prefer an already installed JDK 17 or 21. Only invoke the official WinGet
# installer with explicit user consent; never accept terms or elevate silently.
param([switch]$Offline)
$ErrorActionPreference = 'Stop'
if (-not $env:ProgramFiles) { throw 'Windows Program Files path is unavailable' }

function Test-CrpsJdk([string]$jdkPath) {
    if ([string]::IsNullOrWhiteSpace($jdkPath)) { return $false }
    $java = Join-Path $jdkPath 'bin\java.exe'
    $javac = Join-Path $jdkPath 'bin\javac.exe'
    if (-not (Test-Path -LiteralPath $java -PathType Leaf) -or
        -not (Test-Path -LiteralPath $javac -PathType Leaf)) { return $false }
    try {
        $compilerVersion = (& $javac '-version' 2>&1 | Out-String).Trim()
        if ($LASTEXITCODE -ne 0 -or $compilerVersion -notmatch '^javac\s+(17|21)(?:[.]|\s|$)') {
            return $false
        }
        $runtimeVersion = (& $java '-version' 2>&1 | Out-String)
        if ($LASTEXITCODE -ne 0 -or $runtimeVersion -notmatch 'version "(17|21)[.]') {
            return $false
        }
        return $true
    } catch { return $false }
}

function Find-CrpsJdk {
    $candidates = @()
    if ($env:JAVA_HOME) { $candidates += $env:JAVA_HOME }
    $javaCommand = Get-Command java.exe -ErrorAction SilentlyContinue
    if ($javaCommand) { $candidates += (Split-Path -Parent (Split-Path -Parent $javaCommand.Source)) }
    $knownFolders = @(
        (Join-Path $env:ProgramFiles 'Eclipse Adoptium'),
        (Join-Path $env:ProgramFiles 'Microsoft'),
        (Join-Path $env:ProgramFiles 'Java')
    )
    foreach ($parent in $knownFolders) {
        if (Test-Path -LiteralPath $parent -PathType Container) {
            $candidates += @(Get-ChildItem -LiteralPath $parent -Directory -ErrorAction SilentlyContinue |
                Where-Object { $_.Name -match '(?i)^(jdk[-_]?17|jdk[-_]?21|temurin[-_]?17|temurin[-_]?21)' } |
                Sort-Object Name -Descending | ForEach-Object FullName)
        }
    }
    foreach ($candidate in ($candidates | Select-Object -Unique)) {
        if (Test-CrpsJdk $candidate) { return $candidate }
    }
    return $null
}

$jdkHome = Find-CrpsJdk
if (-not $jdkHome) {
    if ($Offline) { throw 'Offline modunda uyumlu JDK 17/21 zaten kurulu olmali; indirme yapilmadi.' }
    $winget = Get-Command winget.exe -ErrorAction SilentlyContinue
    if (-not $winget) {
        throw 'JDK 17/21 eksik ve WinGet bulunamadi. Java kurulumu onaylanmadan APK derlenemez.'
    }
    Write-Host 'Android APK icin ucretsiz Eclipse Temurin 17 JDK gerekli.'
    Write-Host 'Resmi WinGet paket kimligi: EclipseAdoptium.Temurin.17.JDK'
    $answer = Read-Host 'JDK 17 kurulumunu Windows WinGet ile baslatayim mi? (E/H)'
    if ($answer -notmatch '^(?i:e|evet|y|yes)$') {
        throw 'JDK yuklemesi kullanici tarafindan onaylanmadi; Android APK derlemesi durduruldu.'
    }
    & $winget.Source 'install' '--id' 'EclipseAdoptium.Temurin.17.JDK' '--exact' '--source' 'winget'
    if ($LASTEXITCODE -ne 0) { throw 'Temurin JDK kurulumu basarisiz veya iptal edildi.' }
    $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' +
                [Environment]::GetEnvironmentVariable('Path','User')
    $env:JAVA_HOME = [Environment]::GetEnvironmentVariable('JAVA_HOME','Machine')
    $jdkHome = Find-CrpsJdk
    if (-not $jdkHome) { throw 'WinGet bitti, ancak JDK 17/21 ve javac bulunamadi.' }
}
$env:JAVA_HOME = $jdkHome
$bin = Join-Path $jdkHome 'bin'
$env:Path = $bin + ';' + $env:Path
Write-Host 'Android SDK / Gradle icin dogrulanmis JAVA_HOME:' $jdkHome
