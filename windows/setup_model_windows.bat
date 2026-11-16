@echo off
cd /d "%~dp0"
echo CrPlaystationSubs - ucretsiz cevrimdisi EN-TR model kurulumu
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup_model_windows.ps1" %*
if errorlevel 1 (
  echo Kurulum basarisiz. Eski model korunur. Ayrintilar yukarida.
) else (
  echo Model testini gectiyse artik yerel ag disinda internete ihtiyac yok.
)
pause
