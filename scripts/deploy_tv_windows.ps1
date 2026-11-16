# Install the *already-built* Android TV APK using an authorized ADB device.
# Works over the network if the TV already offers authorized ADB-over-TCP.
# It does not root, bypass overlay permissions, or create an APK.
param(
    [string]$Serial = '',
    [switch]$NoLaunch
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$apk = Join-Path $root 'release\CrPlaystationSubs_TV_debug.apk'
if (-not (Test-Path -LiteralPath $apk -PathType Leaf)) {
    throw "Derlenmiş APK bulunamadı: $apk. Önce build_tv_windows.ps1 ile gerçek Android SDK derlemesi gerekiyor."
}
$adbTool = Get-Command 'adb.exe' -ErrorAction SilentlyContinue
if (-not $adbTool) { $adbTool = Get-Command 'adb' -ErrorAction SilentlyContinue }
if (-not $adbTool) {
    throw 'Android SDK platform-tools (adb) Windows PATH üzerinde bulunamadı. Yükleme yapılmadı.'
}
$adb = $adbTool.Source
$raw = & $adb devices
if ($LASTEXITCODE -ne 0) { throw 'ADB cihaz listesi okunamadı' }
$devices = @($raw | ForEach-Object {
    if ($_ -match '^([^\s]+)\s+device\s*$') { $Matches[1] }
} | Where-Object { $_ })
if ($Serial) {
    if ($devices -notcontains $Serial) {
        throw "Seçilen seri bağlı ve yetkili değil: $Serial. Cihaz listesini adb devices ile doğrula."
    }
    $selected = $Serial
} elseif ($devices.Count -eq 1) {
    $selected = $devices[0]
} else {
    throw "Tam olarak bir yetkili TV/Android cihazı gerekli (bulunan: $($devices.Count)). Birden fazlaysa -Serial gir. Hiçbir cihaz değiştirilmedi."
}
Write-Host "Seçilen yetkili cihaz: $selected"
Write-Host "APK: $apk"
& $adb '-s' $selected 'install' '-r' $apk
if ($LASTEXITCODE -ne 0) { throw 'APK cihazda kurulamadı; cihaz izinleri ve imza uyuşmasını denetle' }
if (-not $NoLaunch) {
    & $adb '-s' $selected 'shell' 'am' 'start' '-n' 'com.crplaystationsubs.tv/.MainActivity'
    if ($LASTEXITCODE -ne 0) { throw 'APK kuruldu ancak uygulama cihazda açılamadı' }
}
Write-Host 'Yalnız APK kurulumu tamamlandı. HDMI katmanı ve gerçek çeviri hâlâ fiziksel cihaz testini gerektirir.'
