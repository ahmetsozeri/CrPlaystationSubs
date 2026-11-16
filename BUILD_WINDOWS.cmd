@echo off
setlocal
cd /d "%~dp0"
echo CrPlaystationSubs - Windows 11 tam derleme (EXE + Android TV APK + model testi)
echo Ilk kurulum icin internet gerekir. Eksik Python 3.12 / JDK 17 yalniz onayinizla WinGet ile kurulur.
echo Android SDK lisanslari tarafinizdan incelenip kabul edilmelidir.
echo Gercek PS5 ve HDMI TV testleri bu derlemeyle otomatik onaylanmaz.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\prepare_and_build_windows.ps1"
if errorlevel 1 (
  echo Derleme/kurulum tamamlanamadi. Yukaridaki gercek hatayi inceleyin.
  pause
  exit /b 1
)
echo Tam derleme ciktisi: release klasoru. Cihaz kabul testi yine gerekli.
pause
endlocal
