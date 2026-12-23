@echo off
chcp 65001 >nul
title Tombola Parlante
cd /d "%~dp0"
set "PYCMD=python"
python --version >nul 2>&1 || set "PYCMD=py"
%PYCMD% TombolaParlante.py
if errorlevel 1 (
  echo.
  echo Se vedi un errore, lancia prima INSTALLA TOMBOLA.bat
  pause
)
