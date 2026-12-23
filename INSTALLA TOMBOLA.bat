@echo off
chcp 65001 >nul
title Installazione Tombola Parlante
echo.
echo ===============================================
echo   INSTALLAZIONE DI TOMBOLA PARLANTE
echo ===============================================
echo.
echo Controllo di Python...
python --version >nul 2>&1
if errorlevel 1 (
  echo.
  echo  ATTENZIONE: Python non e' installato.
  echo  Scaricalo da https://www.python.org/downloads/
  echo  Durante l'installazione metti la spunta su "Add Python to PATH".
  echo.
  pause
  exit /b
)
echo Python trovato. Installo i componenti per la voce...
echo.
python -m pip install --upgrade pip
python -m pip install pyttsx3 pygame
echo.
echo ===============================================
echo   FATTO! Ora puoi avviare con AVVIA TOMBOLA.bat
echo ===============================================
echo.
pause
