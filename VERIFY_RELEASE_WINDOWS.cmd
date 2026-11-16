@echo off
setlocal
cd /d "%~dp0"
set "PY=%~dp0windows\.build-venv\Scripts\python.exe"
if not exist "%PY%" (
  echo Gercek Windows derlemesi once BUILD_WINDOWS.cmd ile tamamlanmali.
  pause
  exit /b 2
)
"%PY%" "%~dp0windows\verify_release.py" --release "%~dp0release"
if errorlevel 1 (
  echo Paket butunlugu dogrulanamadi veya dosya eksik.
  pause
  exit /b 2
)
echo Tum kayitli dosyalarin SHA-256 butunlugu dogrulandi.
echo Bu test PS5 ve ONVO HDMI cihaz kabul testi degildir.
pause
endlocal
