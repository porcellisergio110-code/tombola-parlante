@echo off
chcp 65001 >nul
title Installazione Tombola Parlante
echo.
echo ===============================================
echo   INSTALLAZIONE DI TOMBOLA PARLANTE
echo ===============================================
echo.
set "PYCMD="
echo Controllo di Python...
python --version >nul 2>&1 && set "PYCMD=python"
if not defined PYCMD py --version >nul 2>&1 && set "PYCMD=py"
if defined PYCMD goto installdeps

echo Python non e' installato. Provo a installarlo in automatico.
echo (Serve la connessione a internet. Se chiede un permesso, accetta.)
echo.

rem --- 1) prova con winget ---
where winget >nul 2>&1
if not errorlevel 1 (
  echo Installazione di Python con winget in corso, attendi qualche minuto...
  winget install -e --id Python.Python.3.12 --scope user --accept-source-agreements --accept-package-agreements
)
call :trovapython
if defined PYCMD goto installdeps

rem --- 2) scarica l'installer ufficiale da python.org ---
echo Scarico Python da python.org, attendi...
set "PYURL=https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe"
set "PYEXE=%TEMP%\tombola_python_setup.exe"
powershell -NoProfile -Command "try { [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%PYURL%' -OutFile '%PYEXE%' } catch { exit 1 }"
if not exist "%PYEXE%" goto nodownload
echo Installazione di Python in corso, attendi...
"%PYEXE%" /quiet InstallAllUsers=0 PrependPath=1 Include_pip=1 Include_launcher=1
del "%PYEXE%" >nul 2>&1
call :trovapython
if defined PYCMD goto installdeps

echo.
echo Python e' stato installato. Devo solo riavviare l'installazione:
echo CHIUDI questa finestra e fai di nuovo doppio clic su INSTALLA TOMBOLA.bat
echo.
pause
exit /b

:nodownload
echo.
echo Non sono riuscito a scaricare Python (manca internet?).
echo Scaricalo a mano da https://www.python.org/downloads/ (metti la spunta
echo su "Add Python to PATH") e rilancia INSTALLA TOMBOLA.bat
echo.
pause
exit /b

:installdeps
echo Python trovato. Installo i componenti per la voce...
echo.
%PYCMD% -m pip install --upgrade pip
%PYCMD% -m pip install pyttsx3 pygame qrcode
echo.
echo ===============================================
echo   FATTO! Ora avvia con AVVIA TOMBOLA.bat
echo ===============================================
echo.
pause
exit /b

:trovapython
set "PYCMD="
python --version >nul 2>&1 && set "PYCMD=python"
if not defined PYCMD py --version >nul 2>&1 && set "PYCMD=py"
if defined PYCMD goto :eof
for /f "delims=" %%P in ('dir /b /s "%LocalAppData%\Programs\Python\python.exe" 2^>nul') do set "PYCMD=%%P"
goto :eof
