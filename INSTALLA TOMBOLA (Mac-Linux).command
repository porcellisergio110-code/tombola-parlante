#!/bin/bash
cd "$(dirname "$0")"
echo "==============================================="
echo "  INSTALLAZIONE DI TOMBOLA PARLANTE"
echo "==============================================="
echo ""
if ! command -v python3 >/dev/null 2>&1; then
  echo "ATTENZIONE: Python3 non e installato."
  echo "Su Mac: installa da https://www.python.org/downloads/"
  echo "Su Linux: sudo apt install python3 python3-pip python3-tk espeak"
  read -p "Premi INVIO per chiudere..."
  exit 1
fi
echo "Installo i componenti per la voce..."
python3 -m pip install --upgrade pip
python3 -m pip install pyttsx3 pygame
if [ "$(uname)" = "Linux" ]; then
  echo "Su Linux servono anche: sudo apt install python3-tk espeak"
fi
echo ""
echo "FATTO! Avvia con 'AVVIA TOMBOLA (Mac-Linux).command'"
read -p "Premi INVIO per chiudere..."
