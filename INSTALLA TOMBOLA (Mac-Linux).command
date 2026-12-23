#!/bin/bash
cd "$(dirname "$0")"
echo "==============================================="
echo "  INSTALLAZIONE DI TOMBOLA PARLANTE"
echo "==============================================="
echo ""
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python non e' installato. Provo a installarlo in automatico."
  echo "(Serve internet; potrebbe chiedere la password del computer.)"
  echo ""
  if [ "$(uname)" = "Darwin" ]; then
    echo "Scarico Python per Mac da python.org..."
    curl -L -o /tmp/tombola_python.pkg "https://www.python.org/ftp/python/3.12.8/python-3.12.8-macos11.pkg" &&     echo "Installo Python (inserisci la password del Mac quando richiesto)..." &&     sudo installer -pkg /tmp/tombola_python.pkg -target /
    rm -f /tmp/tombola_python.pkg
  else
    echo "Installo Python con il gestore pacchetti (inserisci la password)..."
    if command -v apt-get >/dev/null 2>&1; then
      sudo apt-get update && sudo apt-get install -y python3 python3-pip python3-tk espeak-ng
    elif command -v dnf >/dev/null 2>&1; then
      sudo dnf install -y python3 python3-pip python3-tkinter espeak-ng
    else
      echo "Non riesco a installarlo da solo: installa Python3 a mano."
    fi
  fi
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo ""
  echo "Python non risulta ancora installato. Chiudi e rilancia questo file,"
  echo "oppure installa Python da https://www.python.org/downloads/"
  read -p "Premi INVIO per chiudere..."
  exit 1
fi

echo "Installo i componenti per la voce..."
python3 -m pip install --upgrade pip
python3 -m pip install pyttsx3 pygame qrcode
if [ "$(uname)" = "Linux" ]; then
  echo "Su Linux servono anche: sudo apt install python3-tk espeak-ng"
fi
echo ""
echo "FATTO! Avvia con 'AVVIA TOMBOLA (Mac-Linux).command'"
read -p "Premi INVIO per chiudere..."
