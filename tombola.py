# -*- coding: utf-8 -*-
"""TOMBOLA PARLANTE - il banditore della tombola che chiama i numeri a voce. 🎱
Estrae i numeri da 1 a 90, li dice ad alta voce (con la Smorfia napoletana) e li segna
sul tabellone. Numeri GIGANTI, bottoni grandi, tutto OFFLINE: niente internet.
Gira su Windows, Mac e Linux. La voce usa il sintetizzatore del computer (pyttsx3)."""
import random, threading, os, sys

# --- Smorfia napoletana (tradizione popolare, versione per famiglie) ---
SMORFIA = {
    1: "l'Italia", 2: "la bambina", 3: "la gatta", 4: "il maialino",
    5: "la mano", 6: "quella che guarda in giù", 7: "il vaso", 8: "la Madonna",
    9: "la figliolanza", 10: "i fagioli", 11: "i topolini", 12: "il soldato",
    13: "Sant'Antonio", 14: "l'ubriaco", 15: "il ragazzo", 16: "il sedere",
    17: "la sfortuna", 18: "il sangue", 19: "la risata", 20: "la festa",
    21: "la donna nuda", 22: "il matto", 23: "lo sciocco", 24: "le guardie",
    25: "il Natale", 26: "Nanninella", 27: "il vaso da notte", 28: "il petto",
    29: "il papà dei bambini", 30: "le palle del tenente", 31: "il padrone di casa",
    32: "il capitone", 33: "gli anni di Cristo", 34: "la testa", 35: "l'uccellino",
    36: "le nacchere", 37: "il monaco", 38: "le mazzate", 39: "la corda al collo",
    40: "la noia", 41: "il coltello", 42: "il caffè", 43: "la donna al balcone",
    44: "la prigione", 45: "il vino buono", 46: "i soldi", 47: "il morto",
    48: "il morto che parla", 49: "il pezzo di carne", 50: "il pane",
    51: "il giardino", 52: "la mamma", 53: "il vecchio", 54: "il cappello",
    55: "la musica", 56: "la caduta", 57: "il gobbo", 58: "il pacco",
    59: "i peli", 60: "ci si lamenta", 61: "il cacciatore", 62: "il morto ammazzato",
    63: "la sposa", 64: "la giacca", 65: "il pianto", 66: "le due zitelle",
    67: "il totano nella chitarra", 68: "la zuppa cotta", 69: "sottosopra",
    70: "il palazzo", 71: "l'uomo di poco conto", 72: "la meraviglia",
    73: "l'ospedale", 74: "la grotta", 75: "Pulcinella", 76: "la fontana",
    77: "le gambe delle donne", 78: "la bella figliola", 79: "il ladro",
    80: "la bocca", 81: "i fiori", 82: "la tavola imbandita", 83: "il maltempo",
    84: "la chiesa", 85: "le anime del purgatorio", 86: "la bottega",
    87: "i pidocchi", 88: "i caciocavalli", 89: "la vecchia", 90: "la paura",
}


class Tombola:
    def __init__(self):
        self.rimasti = list(range(1, 91))
        random.shuffle(self.rimasti)
        self.estratti = []          # in ordine di uscita
        self.voce_attiva = True
        self._motore = None
        self._lock = threading.Lock()
        # cartella con le voci già pronte (accanto a questo file)
        base = os.path.dirname(os.path.abspath(__file__))
        self._voce_dir = os.path.join(base, "voce")
        self._mixer_ok = None   # None=non provato, True/False dopo il primo uso

    # -------- estrazione --------
    def estrai(self):
        """Estrae un nuovo numero. Restituisce (numero, smorfia) o None se finiti."""
        if not self.rimasti:
            return None
        n = self.rimasti.pop()
        self.estratti.append(n)
        return n, SMORFIA.get(n, "")

    def ultimo(self):
        if not self.estratti:
            return None
        n = self.estratti[-1]
        return n, SMORFIA.get(n, "")

    def ricomincia(self):
        self.rimasti = list(range(1, 91))
        random.shuffle(self.rimasti)
        self.estratti = []

    def quanti_usciti(self):
        return len(self.estratti)

    def e_uscito(self, n):
        return n in self.estratti

    def finita(self):
        return not self.rimasti

    # -------- voce (sintetizzatore del computer, offline) --------
    def _prepara_motore(self):
        if self._motore is not None:
            return self._motore
        try:
            import pyttsx3
            m = pyttsx3.init()
            try:
                for v in m.getProperty("voices"):
                    testo = (getattr(v, "id", "") + " " + getattr(v, "name", "") + " " +
                             " ".join(getattr(v, "languages", []) or [])).lower()
                    if "it" in testo or "ital" in testo:
                        m.setProperty("voice", v.id)
                        break
            except Exception:
                pass
            m.setProperty("rate", 150)
            self._motore = m
        except Exception as e:
            print(f"[tombola] voce non disponibile: {e}")
            self._motore = False
        return self._motore

    def parla(self, testo):
        if not self.voce_attiva or not testo:
            return
        def _dire():
            with self._lock:
                m = self._prepara_motore()
                if not m:
                    return
                try:
                    m.say(testo)
                    m.runAndWait()
                except Exception as e:
                    print(f"[tombola] errore voce: {e}")
                    self._motore = None
        threading.Thread(target=_dire, daemon=True).start()

    # -------- voci già pronte (file audio nella cartella 'voce', offline) --------
    def _init_mixer(self):
        if self._mixer_ok is not None:
            return self._mixer_ok
        try:
            import pygame
            pygame.mixer.init()
            self._mixer_ok = True
        except Exception as e:
            print(f"[tombola] audio pronto non disponibile: {e}")
            self._mixer_ok = False
        return self._mixer_ok

    def _riproduci(self, nomefile):
        """Prova a riprodurre un file dalla cartella 'voce'. True se riuscito."""
        percorso = os.path.join(self._voce_dir, nomefile)
        if not os.path.exists(percorso):
            return False
        if not self._init_mixer():
            return False
        def _play():
            with self._lock:
                try:
                    import pygame
                    pygame.mixer.music.load(percorso)
                    pygame.mixer.music.play()
                except Exception as e:
                    print(f"[tombola] errore audio: {e}")
        threading.Thread(target=_play, daemon=True).start()
        return True

    def di(self, nome, testo_ripiego):
        """Dice una frase: prima prova la voce pronta 'voce/<nome>.mp3', poi il sintetizzatore."""
        if not self.voce_attiva:
            return
        if not self._riproduci(f"{nome}.mp3"):
            self.parla(testo_ripiego)

    def annuncia(self, n, smorfia):
        """Dice il numero e la smorfia. Usa la voce pronta 'voce/<n>.mp3' se c'e',
        altrimenti il sintetizzatore del computer."""
        if not self.voce_attiva:
            return
        if not self._riproduci(f"{n}.mp3"):
            testo = str(n)
            if smorfia:
                testo += f".  {smorfia}"
            self.parla(testo)
