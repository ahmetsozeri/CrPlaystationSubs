@echo off
setlocal
cd /d "%~dp0"
if not exist "%~dp0CrPlaystationSubs.exe" (
  echo CrPlaystationSubs.exe bulunamadi. Once BUILD_WINDOWS.cmd ile gercek EXE olustur.
  pause
  exit /b 2
)
if not exist "%~dp0tools\configure_tv_firewall_windows.ps1" (
  echo Windows guvenlik duvari betigi eksik.
  pause
  exit /b 2
)
echo Bu islem yalniz guvenilen OZEL (Private) Windows aginda, AYNI yerel alt agdan
 echo gelen altyazi ayarli TCP portuna ve kesif 8788/UDP isteklerine izin verir.
echo Public ag veya Internet icin kural eklemez.
echo Windows UAC yonetici onayi gerekir. Bu islem geri alinabilir.
choice /C ESK /N /M "E=Etkinlestir, S=Sil, K=Vazgec: "
if errorlevel 3 exit /b 0
if errorlevel 2 (
  set "ACTION=Disable"
) else (
  set "ACTION=Enable"
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\configure_tv_firewall_windows.ps1" -Action %ACTION% -Application "%~dp0CrPlaystationSubs.exe"
if errorlevel 1 (
  echo Windows izin adimi iptal edildi veya hata olustu.
  pause
  exit /b 2
)
echo Ag izni yalniz TV istemci testi ve ozel LAN iletisimine izin verir.
pause
endlocal
