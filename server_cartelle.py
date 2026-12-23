# -*- coding: utf-8 -*-
"""Server delle cartelle sui telefoni. 📱
I giocatori aprono nel browser del telefono l'indirizzo del PC (stesso WiFi/hotspot),
SCELGONO la loro cartella e questa si illumina DA SOLA quando il banditore chiama i numeri.
Usa solo librerie standard di Python (niente da installare)."""
import socket, threading, json, html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import cartelle as cart_mod


def ip_locale():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80)); ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def _porta_libera(preferite=(8080, 8090, 8000, 8888, 5000)):
    for p in preferite:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind(("0.0.0.0", p)); s.close(); return p
        except Exception:
            s.close()
    # altrimenti una qualsiasi
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("0.0.0.0", 0)); p = s.getsockname()[1]; s.close(); return p


def _pagina_scelta(n):
    # raggruppa in serie da 6
    sezioni = ""
    for s in range(0, n, 6):
        serie_no = s // 6 + 1
        bottoni = "".join(
            f'<a class="scelta" href="/c/{i+1}">Cartella {i+1}</a>'
            for i in range(s, min(s + 6, n)))
        sezioni += f'<div class="serie">Serie {serie_no}</div><div class="griglia">{bottoni}</div>'
    return f'''<!DOCTYPE html><html lang="it"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scegli la cartella</title><style>
  body{{font-family:Arial,sans-serif;background:#0d1b3e;color:#fff;margin:0;padding:16px;text-align:center}}
  h1{{color:#ffcc00;font-size:28px;margin:10px 0}}
  p{{color:#8fa0c8;font-size:17px}}
  .serie{{color:#3aa0ff;font-weight:bold;font-size:18px;text-align:left;margin:18px 4px 6px}}
  .griglia{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}
  .scelta{{display:block;background:#1db954;color:#fff;text-decoration:none;font-size:18px;
           font-weight:bold;padding:18px 6px;border-radius:12px}}
  .scelta:active{{background:#17a44a}}
</style></head><body>
  <h1>🎱 Scegli la tua cartella</h1>
  <p>Tocca una cartella. Si illuminerà da sola quando escono i numeri!</p>
  {sezioni}
</body></html>'''


def _pagina_cartella(idx, grid):
    righe = ""
    for r in range(3):
        celle = ""
        for c in range(9):
            v = grid[r][c]
            if v is None:
                celle += '<td class="vuota"></td>'
            else:
                celle += f'<td data-n="{v}">{v}</td>'
        righe += f"<tr>{celle}</tr>"
    return f'''<!DOCTYPE html><html lang="it"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cartella {idx}</title><style>
  body{{font-family:Arial,sans-serif;background:#0d1b3e;color:#fff;margin:0;padding:8px;text-align:center}}
  h1{{color:#ffcc00;font-size:22px;margin:8px 0}}
  table{{width:100%;border-collapse:collapse;table-layout:fixed}}
  td{{border:2px solid #3aa0ff;height:17vw;font-size:7vw;font-weight:bold;color:#fff;text-align:center}}
  td.vuota{{background:#17224a;border-color:#2a3a63}}
  td.uscito{{background:#ffcc00;color:#0d1b3e}}
  #banner{{font-size:26px;font-weight:bold;color:#1db954;min-height:32px;margin:8px}}
  #conta{{color:#8fa0c8;font-size:15px;margin-top:8px}}
  a.back{{display:inline-block;margin-top:14px;color:#3aa0ff;font-size:16px}}
</style></head><body>
  <h1>La tua cartella n. {idx}</h1>
  <div id="banner"></div>
  <table>{righe}</table>
  <div id="conta">In attesa dei numeri...</div>
  <a class="back" href="/">&larr; Cambia cartella</a>
<script>
  const celle=[...document.querySelectorAll('td[data-n]')];
  const mieiNum=celle.map(td=>parseInt(td.dataset.n));
  async function aggiorna(){{
    try{{
      const r=await fetch('/api/estratti',{{cache:'no-store'}}); const d=await r.json();
      const usc=new Set(d.estratti);
      let presi=0;
      for(const td of celle){{const n=parseInt(td.dataset.n);
        if(usc.has(n)){{td.classList.add('uscito');presi++;}}}}
      document.getElementById('conta').textContent='Numeri usciti: '+d.estratti.length+' / 90  —  tuoi segnati: '+presi+' / 15';
      // vincite: cinquina (riga da 5) e tombola (tutti e 15)
      let cinquina=false;
      for(let r=0;r<3;r++){{let c=0;for(let k=0;k<5;k++){{}}}}
      const righe=[celle.slice(0,5),celle.slice(5,10),celle.slice(10,15)];
      for(const rg of righe){{if(rg.every(td=>td.classList.contains('uscito'))) cinquina=true;}}
      const banner=document.getElementById('banner');
      if(presi===15) banner.textContent='🎉 TOMBOLA! 🎉';
      else if(cinquina) banner.textContent='✨ CINQUINA! ✨';
      else banner.textContent='';
    }}catch(e){{}}
  }}
  aggiorna(); setInterval(aggiorna,1500);
</script></body></html>'''


class _Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, addr, tombola, pool):
        super().__init__(addr, _Handler)
        self.tombola = tombola
        self.pool = pool


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _invia(self, corpo, tipo="text/html; charset=utf-8", codice=200):
        dati = corpo.encode("utf-8")
        self.send_response(codice)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dati)))
        self.end_headers()
        self.wfile.write(dati)

    def do_GET(self):
        u = urlparse(self.path)
        pool = self.server.pool
        if u.path == "/" or u.path == "":
            self._invia(_pagina_scelta(len(pool)))
        elif u.path.startswith("/c/"):
            try:
                idx = int(u.path.split("/c/")[1])
            except Exception:
                idx = 1
            if 1 <= idx <= len(pool):
                self._invia(_pagina_cartella(idx, pool[idx - 1]))
            else:
                self._invia("<h1>Cartella non trovata</h1>", codice=404)
        elif u.path == "/api/estratti":
            est = list(getattr(self.server.tombola, "estratti", []))
            self._invia(json.dumps({"estratti": est}), tipo="application/json")
        else:
            self._invia("<h1>Pagina non trovata</h1>", codice=404)


def avvia(tombola, n_serie=12):
    """Avvia il server in un thread. Crea n_serie serie da 6 cartelle (default 12 = 72 cartelle).
    Restituisce (url, porta, server)."""
    pool = []
    for _ in range(n_serie):
        pool.extend(cart_mod.genera_serie())
    porta = _porta_libera()
    srv = _Server(("0.0.0.0", porta), tombola, pool)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://{ip_locale()}:{porta}"
    return url, porta, srv
