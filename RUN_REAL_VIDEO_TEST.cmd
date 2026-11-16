@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
  echo CrPlaystationSubs - gercek video ve cevirdisi neural model kabul testi
  echo Kullanim: RUN_REAL_VIDEO_TEST.cmd "C:\Videolarim\klip.mp4"
  echo Once arayuzden OCR bolgesini kalibre et ve gercek MarianMT modelini kur.
  echo Video PS5'ten alinan bir yerel klip olabilir. Bu test konsola baglanmaz.
  exit /b 2
)
set "VIDEO=%~1"
set "REPORT=%LOCALAPPDATA%\CrPlaystationSubs\REAL_VIDEO_ACCEPTANCE.json"
if exist "%~dp0release\CrPlaystationSubs\CrPlaystationSubs.exe" goto EXE
if exist "%~dp0windows\.venv\Scripts\python.exe" goto PYTHON
goto MISSING
:EXE
echo Derlenmis EXE ile gercek video + model testi calistiriliyor...
"%~dp0release\CrPlaystationSubs\CrPlaystationSubs.exe" --accept-video "%VIDEO%" --report "%REPORT%"
set "RESULT=%ERRORLEVEL%"
goto DONE
:PYTHON
echo Kurulu Python modeli kullaniliyor; EXE henuz derlenmemis.
"%~dp0windows\.venv\Scripts\python.exe" "%~dp0windows\start.py" --accept-video "%VIDEO%" --report "%REPORT%"
set "RESULT=%ERRORLEVEL%"
goto DONE
:MISSING
echo Ne derlenmis EXE ne de windows\setup_model_windows.bat modeli bulundu.
echo Modeli ve kaynak sanal ortamini hazirla; o zamana kadar kabul testini gecmis sayma.
exit /b 2
:DONE
echo Kabul raporu: "%REPORT%"
echo Gercek model yoksa veya kabul basarisizsa rapor 'blocked' olacaktir.
echo Bu test PS5 baglantisi veya ONVO HDMI kabulunun yerine gecmez.
exit /b %RESULT%
