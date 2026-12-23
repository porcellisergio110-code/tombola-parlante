# -*- coding: utf-8 -*-
"""Crea le CARTELLE della tombola da stampare (numeri grandi). 🎱
Come la tombola TRADIZIONALE: una SERIE e' fatta di 6 cartelle che insieme
contengono tutti i 90 numeri (ogni numero sta su una sola cartella della serie).
Ogni cartella e' 3 righe x 9 colonne, 5 numeri per riga.
Genera un file HTML che si apre nel browser: da lì si stampa (2 cartelle per foglio)."""
import random, os, sys, webbrowser

# colonne per decine: col1=1-9, col2=10-19, ... col9=80-90
DECADI = [(1, 9), (10, 19), (20, 29), (30, 39), (40, 49),
          (50, 59), (60, 69), (70, 79), (80, 90)]
# quanti numeri ha ogni colonna (in tutto fanno 90)
COLN = [9, 10, 10, 10, 10, 10, 10, 10, 11]


def _matrice_conteggi():
    """6x9: quanti numeri ha ogni cartella in ogni colonna.
    Ogni cartella: 15 numeri (base 1 per colonna + 6 extra). Colonne: somma = COLN."""
    while True:
        M = [[1] * 9 for _ in range(6)]        # base: 1 numero per colonna
        extra_col = [COLN[c] - 6 for c in range(9)]   # +1 da distribuire per colonna
        extra_card = [6] * 6                    # ogni cartella deve arrivare a 15 (9+6)
        ok = True
        for c in range(9):
            for _ in range(extra_col[c]):
                cands = [k for k in range(6) if M[k][c] < 3 and extra_card[k] > 0]
                if not cands:
                    ok = False
                    break
                k = random.choice(cands)
                M[k][c] += 1
                extra_card[k] -= 1
            if not ok:
                break
        if ok and all(e == 0 for e in extra_card) \
           and all(sum(M[k][c] for k in range(6)) == COLN[c] for c in range(9)):
            return M


def _righe_da_conteggi(colcounts):
    """Da 9 conteggi (1..3, somma 15) a una griglia 3x9 con 5 per riga."""
    for _ in range(300):
        grid = [[0] * 9 for _ in range(3)]
        rowcount = [0, 0, 0]
        ok = True
        for c in sorted(range(9), key=lambda x: -colcounts[x]):
            k = colcounts[c]
            righe = sorted(range(3), key=lambda r: (rowcount[r], random.random()))
            scelte = [r for r in righe if rowcount[r] < 5][:k]
            if len(scelte) < k:
                ok = False
                break
            for r in scelte:
                grid[r][c] = 1
                rowcount[r] += 1
        if ok and all(rc == 5 for rc in rowcount):
            return grid
    return None


def genera_serie():
    """Una serie TRADIZIONALE: 6 cartelle che insieme hanno tutti i 90 numeri."""
    while True:
        M = _matrice_conteggi()
        righe_cart = []
        ok = True
        for k in range(6):
            g = _righe_da_conteggi(M[k])
            if g is None:
                ok = False
                break
            righe_cart.append(g)
        if not ok:
            continue
        serie = [[[None] * 9 for _ in range(3)] for _ in range(6)]
        for c in range(9):
            pool = list(range(DECADI[c][0], DECADI[c][1] + 1))
            random.shuffle(pool)
            idx = 0
            for k in range(6):
                take = M[k][c]
                chunk = sorted(pool[idx:idx + take])
                idx += take
                righe = [r for r in range(3) if righe_cart[k][r][c]]
                for r, val in zip(righe, chunk):
                    serie[k][r][c] = val
        tutti = sorted(v for cart in serie for row in cart for v in row if v is not None)
        if tutti == list(range(1, 91)):
            return serie


def genera_una_cartella():
    """Una singola cartella valida (presa da una serie)."""
    return genera_serie()[random.randint(0, 5)]


def _html_cartella(cart, etichetta):
    righe = ""
    for r in range(3):
        celle = ""
        for c in range(9):
            v = cart[r][c]
            celle += '<td class="vuota"></td>' if v is None else f'<td>{v}</td>'
        righe += f"<tr>{celle}</tr>"
    return f'''
    <div class="cartella">
      <div class="intestazione">TOMBOLA&nbsp;&nbsp;&bull;&nbsp;&nbsp;{etichetta}</div>
      <table>{righe}</table>
    </div>'''


def crea_html(n_serie=1, percorso=None):
    if percorso is None:
        percorso = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "cartelle_tombola.html")
    blocchi = []
    for s in range(n_serie):
        serie = genera_serie()
        for i, cart in enumerate(serie):
            et = f"Serie {s+1} &ndash; Cartella {i+1} di 6" if n_serie > 1 else f"Cartella {i+1} di 6"
            blocchi.append(_html_cartella(cart, et))
    corpo = "".join(blocchi)
    tot = n_serie * 6
    html = f'''<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"><title>Cartelle Tombola</title>
<style>
  @page {{ size: A4; margin: 10mm; }}
  body {{ font-family: Arial, sans-serif; margin: 0; }}
  .cartella {{ border: 4px solid #0d1b3e; border-radius: 10px; margin: 0 0 10mm 0;
               padding: 6px; page-break-inside: avoid; }}
  .cartella:nth-child(2n) {{ page-break-after: always; }}
  .intestazione {{ background: #0d1b3e; color: #ffcc00; font-weight: bold;
                   font-size: 22px; text-align: center; padding: 8px;
                   border-radius: 6px; margin-bottom: 6px; letter-spacing: 1px; }}
  table {{ width: 100%; border-collapse: collapse; }}
  td {{ width: 11.1%; height: 70px; border: 2px solid #0d1b3e; text-align: center;
        font-size: 40px; font-weight: bold; color: #0d1b3e; }}
  td.vuota {{ background: #eef1f8; border: 2px solid #c8d0e6; }}
  .note {{ text-align:center; color:#555; font-size:13px; margin:4px 0 12px; }}
  @media screen {{ body {{ background:#f0f0f0; padding:16px; }}
                   .cartella {{ background:#fff; max-width:800px; margin:0 auto 16px; }} }}
</style></head>
<body>
  <div class="note">{tot} cartelle ({n_serie} serie da 6). Stampa (Ctrl+P / Cmd+P) e ritaglia: ogni foglio contiene 2 cartelle.</div>
  {corpo}
</body></html>'''
    with open(percorso, "w", encoding="utf-8") as f:
        f.write(html)
    return percorso


def apri(percorso):
    try:
        if sys.platform.startswith("win"):
            os.startfile(percorso)
        elif sys.platform == "darwin":
            os.system(f'open "{percorso}"')
        else:
            webbrowser.open("file://" + percorso)
    except Exception as e:
        print("Apri a mano il file:", percorso, e)


if __name__ == "__main__":
    n = 1
    if len(sys.argv) > 1:
        try: n = max(1, min(20, int(sys.argv[1])))
        except: pass
    p = crea_html(n)
    print("Create", n, "serie (", n * 6, "cartelle ) in:", p)
    apri(p)
