# -*- coding: utf-8 -*-
"""TOMBOLA PARLANTE - interfaccia con bottoni grandi e numeri giganti. 🎱
Si avvia da "AVVIA TOMBOLA.bat" (Windows) o "AVVIA TOMBOLA (Mac-Linux).command"."""
import tkinter as tk
from tkinter import font as tkfont
from tkinter import simpledialog, messagebox
from tombola import Tombola

# --- colori (alto contrasto, stile festa) ---
SFONDO = "#0d1b3e"       # blu notte
VERDE = "#1db954"        # pulsante estrai
ROSSO = "#e03b3b"        # ricomincia
AZZURRO = "#3aa0ff"
ORO = "#ffcc00"          # numero gigante
BIANCO = "#ffffff"
GRIGIO = "#2a3a63"       # celle tabellone non uscite
GRIGIO_TXT = "#8fa0c8"


class App:
    def __init__(self, root):
        self.root = root
        self.t = Tombola()
        self.auto = False            # estrazione automatica attiva?
        self.intervallo = 5000       # millisecondi fra un numero e l'altro
        self._job = None             # id del timer
        self._srv = None             # server dei telefoni
        self._poller_on = False      # controllo premi attivo?
        self._premi_fatti = set()    # premi gia' annunciati in questa partita
        self._montepremi = {}        # premio -> "X,XX €"
        # come dividere i soldi raccolti (in percentuale)
        self.PCT = {"ambo": 10, "terno": 15, "quaterna": 20, "cinquina": 25, "tombola": 30}
        self.NOMI_PREMI = {"ambo": "Ambo", "terno": "Terno", "quaterna": "Quaterna",
                           "cinquina": "Cinquina", "tombola": "Tombola"}
        root.title("TOMBOLA PARLANTE")
        root.configure(bg=SFONDO)
        root.geometry("1100x760")
        root.minsize(900, 640)

        # font grandi
        self.f_num = tkfont.Font(family="Arial", size=180, weight="bold")
        self.f_smorfia = tkfont.Font(family="Arial", size=30, weight="bold")
        self.f_btn = tkfont.Font(family="Arial", size=26, weight="bold")
        self.f_btn2 = tkfont.Font(family="Arial", size=18, weight="bold")
        self.f_cella = tkfont.Font(family="Arial", size=15, weight="bold")
        self.f_info = tkfont.Font(family="Arial", size=16)

        # --- titolo ---
        tk.Label(root, text="🎱  TOMBOLA PARLANTE", bg=SFONDO, fg=ORO,
                 font=tkfont.Font(family="Arial", size=24, weight="bold")).pack(pady=(14, 4))

        # --- zona sinistra (numero) + destra (tabellone) ---
        corpo = tk.Frame(root, bg=SFONDO)
        corpo.pack(fill="both", expand=True, padx=16, pady=6)

        sinistra = tk.Frame(corpo, bg=SFONDO)
        sinistra.pack(side="left", fill="both", expand=True)

        # numero gigante
        self.lbl_num = tk.Label(sinistra, text="–", bg=SFONDO, fg=ORO, font=self.f_num)
        self.lbl_num.pack(pady=(10, 0))
        self.lbl_smorfia = tk.Label(sinistra, text="Premi ESTRAI per cominciare",
                                    bg=SFONDO, fg=BIANCO, font=self.f_smorfia, wraplength=520)
        self.lbl_smorfia.pack(pady=(0, 10))

        # pulsante ESTRAI grande
        self.btn_estrai = tk.Button(sinistra, text="🎲  ESTRAI", command=self.estrai,
                                    bg=VERDE, fg=BIANCO, font=self.f_btn,
                                    activebackground="#17a44a", activeforeground=BIANCO,
                                    relief="flat", height=2, cursor="hand2")
        self.btn_estrai.pack(fill="x", padx=30, pady=8)

        # fila pulsanti secondari
        fila = tk.Frame(sinistra, bg=SFONDO)
        fila.pack(fill="x", padx=30, pady=4)
        self.btn_ripeti = tk.Button(fila, text="🔁  Ripeti", command=self.ripeti,
                                   bg=AZZURRO, fg=BIANCO, font=self.f_btn2,
                                   activebackground="#2a7fd0", activeforeground=BIANCO,
                                   relief="flat", height=2, cursor="hand2")
        self.btn_ripeti.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.btn_voce = tk.Button(fila, text="🔊  Voce: SÌ", command=self.toggle_voce,
                                 bg=GRIGIO, fg=BIANCO, font=self.f_btn2,
                                 activebackground="#39508a", activeforeground=BIANCO,
                                 relief="flat", height=2, cursor="hand2")
        self.btn_voce.pack(side="left", fill="x", expand=True, padx=6)
        self.btn_ricomincia = tk.Button(fila, text="♻️  Ricomincia", command=self.ricomincia,
                                        bg=ROSSO, fg=BIANCO, font=self.f_btn2,
                                        activebackground="#c02e2e", activeforeground=BIANCO,
                                        relief="flat", height=2, cursor="hand2")
        self.btn_ricomincia.pack(side="left", fill="x", expand=True, padx=(6, 0))

        # fila ESTRAZIONE AUTOMATICA
        fila2 = tk.Frame(sinistra, bg=SFONDO)
        fila2.pack(fill="x", padx=30, pady=(10, 0))
        self.btn_auto = tk.Button(fila2, text="▶  AUTOMATICO", command=self.toggle_auto,
                                  bg=ORO, fg=SFONDO, font=self.f_btn2,
                                  activebackground="#e0b400", activeforeground=SFONDO,
                                  relief="flat", height=2, cursor="hand2")
        self.btn_auto.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.btn_vel = tk.Button(fila2, text="⏱  Velocità: Media", command=self.cambia_velocita,
                                 bg=GRIGIO, fg=BIANCO, font=self.f_btn2,
                                 activebackground="#39508a", activeforeground=BIANCO,
                                 relief="flat", height=2, cursor="hand2")
        self.btn_vel.pack(side="left", fill="x", expand=True, padx=(6, 0))

        # fila CARTELLE (stampa / telefoni)
        fila3 = tk.Frame(sinistra, bg=SFONDO)
        fila3.pack(fill="x", padx=30, pady=(10, 0))
        self.btn_stampa = tk.Button(fila3, text="🖨  Stampa cartelle", command=self.stampa_cartelle,
                                    bg=AZZURRO, fg=BIANCO, font=self.f_btn2,
                                    activebackground="#2a7fd0", activeforeground=BIANCO,
                                    relief="flat", height=2, cursor="hand2")
        self.btn_stampa.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.btn_tel = tk.Button(fila3, text="📱  Cartelle sui telefoni", command=self.telefoni,
                                 bg=VERDE, fg=BIANCO, font=self.f_btn2,
                                 activebackground="#17a44a", activeforeground=BIANCO,
                                 relief="flat", height=2, cursor="hand2")
        self.btn_tel.pack(side="left", fill="x", expand=True, padx=(6, 0))
        self._server = None

        # fila MONTEPREMI
        fila4 = tk.Frame(sinistra, bg=SFONDO)
        fila4.pack(fill="x", padx=30, pady=(10, 0))
        self.btn_montepremi = tk.Button(fila4, text="💰  Montepremi", command=self.montepremi,
                                        bg=GRIGIO, fg=BIANCO, font=self.f_btn2,
                                        activebackground="#39508a", activeforeground=BIANCO,
                                        relief="flat", height=2, cursor="hand2")
        self.btn_montepremi.pack(fill="x")
        # riga premi vinti
        self.lbl_premi = tk.Label(sinistra, text="", bg=SFONDO, fg=VERDE,
                                  font=self.f_btn2, wraplength=520, justify="center")
        self.lbl_premi.pack(pady=(8, 0))

        self.lbl_info = tk.Label(sinistra, text="Numeri usciti: 0 / 90",
                                 bg=SFONDO, fg=GRIGIO_TXT, font=self.f_info)
        self.lbl_info.pack(pady=(12, 0))

        # --- tabellone 1..90 (9 colonne x 10 righe) ---
        destra = tk.Frame(corpo, bg=SFONDO)
        destra.pack(side="right", fill="y", padx=(16, 0))
        tk.Label(destra, text="TABELLONE", bg=SFONDO, fg=AZZURRO,
                 font=self.f_btn2).pack(pady=(4, 6))
        griglia = tk.Frame(destra, bg=SFONDO)
        griglia.pack()
        self.celle = {}
        for n in range(1, 91):
            r = (n - 1) // 9
            c = (n - 1) % 9
            cell = tk.Label(griglia, text=str(n), width=3, height=1,
                            bg=GRIGIO, fg=GRIGIO_TXT, font=self.f_cella,
                            relief="flat", borderwidth=1)
            cell.grid(row=r, column=c, padx=2, pady=2)
            self.celle[n] = cell

        # tasto INVIO / barra spazio = estrai
        root.bind("<Return>", lambda e: self.estrai())
        root.bind("<space>", lambda e: self.estrai())

    # ---- azioni ----
    def estrai(self):
        ris = self.t.estrai()
        if ris is None:
            self.ferma_auto()
            self.lbl_num.config(text="✔")
            self.lbl_smorfia.config(text="Finito! Sono usciti tutti i 90 numeri.")
            self.btn_estrai.config(state="disabled", bg=GRIGIO)
            self.t.di("fine", "Tombola! Sono usciti tutti i numeri.")
            return
        n, smorfia = ris
        self.lbl_num.config(text=str(n))
        self.lbl_smorfia.config(text=smorfia if smorfia else "")
        cell = self.celle[n]
        cell.config(bg=ORO, fg=SFONDO)
        self.lbl_info.config(text=f"Numeri usciti: {self.t.quanti_usciti()} / 90")
        self.t.annuncia(n, smorfia)

    def ripeti(self):
        ris = self.t.ultimo()
        if ris is None:
            return
        n, smorfia = ris
        self.t.annuncia(n, smorfia)

    def ricomincia(self):
        self.ferma_auto()
        self.t.ricomincia()
        for cell in self.celle.values():
            cell.config(bg=GRIGIO, fg=GRIGIO_TXT)
        self.lbl_num.config(text="–")
        self.lbl_smorfia.config(text="Premi ESTRAI per cominciare")
        self.lbl_info.config(text="Numeri usciti: 0 / 90")
        self.btn_estrai.config(state="normal", bg=VERDE)
        self._premi_fatti = set()
        self.lbl_premi.config(text="")
        self.t.di("ricomincia", "Si ricomincia!")

    def toggle_voce(self):
        self.t.voce_attiva = not self.t.voce_attiva
        if self.t.voce_attiva:
            self.btn_voce.config(text="🔊  Voce: SÌ")
        else:
            self.btn_voce.config(text="🔇  Voce: NO")

    # ---- estrazione automatica ----
    def toggle_auto(self):
        if self.auto:
            self.ferma_auto()
        else:
            if self.t.finita():
                return
            self.auto = True
            self.btn_auto.config(text="⏸  FERMA", bg=ROSSO, fg=BIANCO)
            self._auto_tick()

    def ferma_auto(self):
        self.auto = False
        if self._job is not None:
            self.root.after_cancel(self._job)
            self._job = None
        self.btn_auto.config(text="▶  AUTOMATICO", bg=ORO, fg=SFONDO)

    def _auto_tick(self):
        if not self.auto:
            return
        self.estrai()
        if self.auto and not self.t.finita():
            self._job = self.root.after(self.intervallo, self._auto_tick)
        else:
            self.ferma_auto()

    def cambia_velocita(self):
        # cicla fra Lenta (8s), Media (5s), Veloce (3s)
        giro = {8000: (5000, "Media"), 5000: (3000, "Veloce"), 3000: (8000, "Lenta")}
        self.intervallo, nome = giro.get(self.intervallo, (5000, "Media"))
        self.btn_vel.config(text=f"⏱  Velocità: {nome}")

    # ---- cartelle da stampare ----
    def stampa_cartelle(self):
        n = simpledialog.askinteger("Cartelle da stampare",
                                    "Quante cartelle vuoi stampare?\n(a gruppi di 6, come la tombola tradizionale)",
                                    initialvalue=6, minvalue=6, maxvalue=120, parent=self.root)
        if not n:
            return
        try:
            import cartelle
            n_serie = (n + 5) // 6          # arrotonda a serie da 6
            percorso = cartelle.crea_html(n_serie)
            n = n_serie * 6
            cartelle.apri(percorso)
            messagebox.showinfo("Cartelle pronte",
                                f"Ho creato {n} cartelle. Si apre il browser: premi Stampa (Ctrl+P).",
                                parent=self.root)
        except Exception as e:
            messagebox.showerror("Errore", f"Non riesco a creare le cartelle:\n{e}", parent=self.root)

    # ---- cartelle sui telefoni (WiFi, con QR) ----
    def telefoni(self):
        try:
            if self._server is None:
                import server_cartelle
                url, porta, srv = server_cartelle.avvia(self.t, n_serie=12)  # 72 cartelle
                self._server = (url, srv)
                self._srv = srv
                if self._montepremi:
                    srv.valori = dict(self._montepremi)
                if not self._poller_on:
                    self._poller_on = True
                    self.root.after(1200, self._controlla_premi)
            self._finestra_qr(self._server[0])
        except Exception as e:
            messagebox.showerror("Errore", f"Non riesco ad avviare il collegamento:\n{e}", parent=self.root)

    def _finestra_qr(self, url):
        win = tk.Toplevel(self.root)
        win.title("Collega i telefoni")
        win.configure(bg=BIANCO)
        tk.Label(win, text="📷  Inquadra il codice col telefono", bg=BIANCO, fg=SFONDO,
                 font=self.f_btn2).pack(pady=(14, 8))
        try:
            import qrcode
            qr = qrcode.QRCode(border=2)
            qr.add_data(url)
            qr.make()
            m = qr.get_matrix()
            n = len(m)
            cell = 8
            cv = tk.Canvas(win, width=n * cell, height=n * cell, bg=BIANCO, highlightthickness=0)
            cv.pack(padx=24)
            for y, row in enumerate(m):
                for x, v in enumerate(row):
                    if v:
                        cv.create_rectangle(x * cell, y * cell, (x + 1) * cell, (y + 1) * cell,
                                            fill="black", outline="black")
        except Exception:
            tk.Label(win, text="(codice QR non disponibile)", bg=BIANCO, fg=GRIGIO_TXT).pack()
        tk.Label(win, text=url, bg=BIANCO, fg=AZZURRO, font=self.f_info).pack(pady=(10, 4))
        tk.Label(win, text="I telefoni devono essere sulla stessa rete WiFi del PC.\n"
                           "Oppure scrivi questo indirizzo nel browser del telefono.",
                 bg=BIANCO, fg=GRIGIO_TXT, font=self.f_info, justify="center").pack(pady=(0, 14), padx=16)

    # ---- controllo premi (ambo/terno/quaterna/cinquina/tombola) ----
    def _controlla_premi(self):
        try:
            if self._srv is not None:
                import server_cartelle
                premi = server_cartelle.calcola_premi(self._srv)
                for liv in ("ambo", "terno", "quaterna", "cinquina", "tombola"):
                    if premi.get(liv) and liv not in self._premi_fatti:
                        self._premi_fatti.add(liv)
                        self._annuncia_premio(liv, premi[liv])
        except Exception:
            pass
        if self._poller_on:
            self.root.after(1200, self._controlla_premi)

    def _annuncia_premio(self, liv, nome=""):
        self.t.di(liv, self.NOMI_PREMI[liv] + "!")
        testo = self.NOMI_PREMI[liv].upper() + "!"
        if nome:
            testo += f"  {nome}"
        if self._montepremi.get(liv):
            testo += f"  ({self._montepremi[liv]})"
        attuale = self.lbl_premi.cget("text")
        self.lbl_premi.config(text=(attuale + "   •   " + testo) if attuale else testo)
        if liv == "tombola":
            self._fine_tombola()

    def _fine_tombola(self):
        """Qualcuno ha fatto TOMBOLA: si smette di dare i numeri (la partita finisce)."""
        self.ferma_auto()
        self.btn_estrai.config(state="disabled", bg=GRIGIO)
        self.lbl_num.config(text="✔")
        self.lbl_smorfia.config(text="TOMBOLA! Partita finita. Premi Ricomincia per una nuova partita.")

    # ---- montepremi ----
    def montepremi(self):
        pre = len(self._srv.claimed) if self._srv else 6
        n = simpledialog.askinteger("Montepremi",
                                    "Quante cartelle sono state vendute?",
                                    initialvalue=max(1, pre), minvalue=1, maxvalue=5000, parent=self.root)
        if not n:
            return
        prezzo = simpledialog.askfloat("Montepremi",
                                       "Prezzo di ogni cartella (in euro)?",
                                       initialvalue=1.0, minvalue=0.1, maxvalue=1000, parent=self.root)
        if not prezzo:
            return
        totale = n * prezzo
        self._montepremi = {k: f"{totale * self.PCT[k] / 100:.2f}".replace(".", ",") + " €"
                            for k in self.PCT}
        if self._srv is not None:
            self._srv.valori = dict(self._montepremi)
        righe = "\n".join(f"  {self.NOMI_PREMI[k]}: {self._montepremi[k]}  ({self.PCT[k]}%)"
                          for k in ("ambo", "terno", "quaterna", "cinquina", "tombola"))
        messagebox.showinfo("Montepremi",
                            f"Raccolti: {totale:.2f} € ({n} cartelle x {prezzo:.2f} €)\n\n"
                            f"Premi:\n{righe}\n\n"
                            "I premi compaiono sui telefoni quando si vince.",
                            parent=self.root)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
