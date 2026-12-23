# -*- coding: utf-8 -*-
"""Server delle cartelle sui telefoni. 📱
Il giocatore inquadra il CODICE QR (o apre l'indirizzo del PC, stessa rete WiFi),
scrive il SUO NOME, SCEGLIE una o PIÙ cartelle; queste si illuminano DA SOLE
quando il banditore chiama i numeri, avvisando AMBO, TERNO, QUATERNA, CINQUINA
e TOMBOLA (con il premio in euro, se impostato). Il banditore annuncia chi vince.
Usa solo librerie standard di Python."""
import socket, threading, json, html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, quote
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
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("0.0.0.0", 0)); p = s.getsockname()[1]; s.close(); return p


def livello_cartella(grid, estratti):
    """Miglior premio di una cartella: 0,2=ambo,3=terno,4=quaterna,5=cinquina,15=tombola.
    Ambo/terno/quaterna/cinquina si contano SULLA STESSA RIGA."""
    est = set(estratti)
    tot = 0
    best = 0
    for r in range(3):
        c = sum(1 for x in grid[r] if x is not None and x in est)
        tot += c
        best = max(best, c)
    if tot == 15:
        return 15
    if best >= 5:
        return 5
    return best if best >= 2 else 0


def calcola_premi(srv):
    """Per ogni premio, il NOME del primo giocatore che l'ha fatto (o None).
    Le cartelle in gioco sono quelle scelte dai telefoni."""
    est = list(getattr(srv.tombola, "estratti", []))
    res = {"ambo": None, "terno": None, "quaterna": None, "cinquina": None, "tombola": None}
    soglie = [(2, "ambo"), (3, "terno"), (4, "quaterna"), (5, "cinquina"), (15, "tombola")]
    for idx in list(srv.claimed):
        if 1 <= idx <= len(srv.pool):
            lv = livello_cartella(srv.pool[idx - 1], est)
            nome = srv.giocatori.get(idx) or "un giocatore"
            for soglia, chiave in soglie:
                if lv >= soglia and res[chiave] is None:
                    res[chiave] = nome
    return res


def _parse_ids(testo, n):
    ids = []
    for pezzo in testo.replace(",", "-").split("-"):
        pezzo = pezzo.strip()
        if pezzo.isdigit():
            k = int(pezzo)
            if 1 <= k <= n and k not in ids:
                ids.append(k)
    return ids


def _pagina_nome():
    return '''<!DOCTYPE html><html lang="it"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tombola Parlante</title><style>
  body{font-family:Arial,sans-serif;background:#0d1b3e;color:#fff;margin:0;padding:24px;text-align:center}
  h1{color:#ffcc00;font-size:30px;margin:20px 0 8px}
  p{color:#8fa0c8;font-size:17px}
  input{width:100%;box-sizing:border-box;font-size:22px;padding:16px;border-radius:12px;border:none;margin:18px 0;text-align:center}
  button{width:100%;background:#1db954;color:#fff;border:none;font-size:22px;font-weight:bold;padding:16px;border-radius:12px}
</style></head><body>
  <h1>🎱 Tombola Parlante</h1>
  <p>Scrivi il tuo nome per giocare</p>
  <form action="/scegli" method="get">
    <input name="n" maxlength="20" placeholder="Il tuo nome" autofocus required>
    <button type="submit">Entra</button>
  </form>
</body></html>'''


def _pagina_scelta(n, nome):
    nome_mostra = html.escape(nome) if nome else ""
    sezioni = ""
    for s in range(0, n, 6):
        serie_no = s // 6 + 1
        bottoni = "".join(
            f'<div class="scelta" data-id="{i+1}">Cartella {i+1}</div>'
            for i in range(s, min(s + 6, n)))
        sezioni += f'<div class="serie">Serie {serie_no}</div><div class="griglia">{bottoni}</div>'
    return f'''<!DOCTYPE html><html lang="it"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scegli le cartelle</title><style>
  body{{font-family:Arial,sans-serif;background:#0d1b3e;color:#fff;margin:0;padding:16px 16px 92px;text-align:center}}
  h1{{color:#ffcc00;font-size:24px;margin:8px 0}}
  p{{color:#8fa0c8;font-size:16px}}
  .serie{{color:#3aa0ff;font-weight:bold;font-size:18px;text-align:left;margin:16px 4px 6px}}
  .griglia{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}
  .scelta{{background:#2a3a63;color:#fff;font-size:17px;font-weight:bold;padding:18px 6px;border-radius:12px;cursor:pointer;border:3px solid transparent}}
  .scelta.sel{{background:#1db954;border-color:#ffcc00}}
  #barra{{position:fixed;left:0;right:0;bottom:0;background:#0d1b3e;padding:12px;border-top:2px solid #3aa0ff}}
  #gioca{{display:block;width:100%;background:#ffcc00;color:#0d1b3e;border:none;font-size:20px;font-weight:bold;padding:16px;border-radius:12px}}
  #gioca:disabled{{background:#555;color:#999}}
</style></head><body>
  <h1>🎱 Ciao {nome_mostra}!</h1>
  <p>Tocca una o più cartelle, poi premi GIOCA.</p>
  {sezioni}
  <div id="barra"><button id="gioca" disabled onclick="gioca()">GIOCA</button></div>
<script>
  const sel=new Set();
  document.querySelectorAll('.scelta').forEach(d=>d.onclick=()=>{{
    const id=d.dataset.id;
    if(sel.has(id)){{sel.delete(id);d.classList.remove('sel');}} else {{sel.add(id);d.classList.add('sel');}}
    const b=document.getElementById('gioca');
    b.disabled=sel.size===0;
    b.textContent=sel.size? ('GIOCA con '+sel.size+' cartell'+(sel.size===1?'a':'e')) : 'GIOCA';
  }});
  function gioca(){{ if(sel.size) location.href='/c/'+[...sel].join('-')+location.search; }}
</script></body></html>'''


def _blocco_cartella(idx, grid):
    righe = ""
    for r in range(3):
        celle = ""
        for c in range(9):
            v = grid[r][c]
            celle += '<td class="vuota"></td>' if v is None else f'<td data-n="{v}">{v}</td>'
        righe += f"<tr>{celle}</tr>"
    return f'''<div class="cartella" data-idx="{idx}">
      <div class="testa"><span>Cartella {idx}</span><span class="premio"></span></div>
      <table>{righe}</table></div>'''


def _pagina_cartelle(ids, pool, nome):
    nome_mostra = html.escape(nome) if nome else ""
    blocchi = "".join(_blocco_cartella(i, pool[i - 1]) for i in ids)
    return f'''<!DOCTYPE html><html lang="it"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Le mie cartelle</title><style>
  body{{font-family:Arial,sans-serif;background:#0d1b3e;color:#fff;margin:0;padding:8px 8px 24px;text-align:center}}
  h1{{color:#ffcc00;font-size:20px;margin:6px 0}}
  #conta{{color:#8fa0c8;font-size:14px;margin:4px}}
  .cartella{{margin:10px 0 18px}}
  .testa{{color:#3aa0ff;font-weight:bold;font-size:16px;margin:0 2px 4px;display:flex;justify-content:space-between}}
  .premio{{color:#1db954}}
  table{{width:100%;border-collapse:collapse;table-layout:fixed}}
  td{{border:2px solid #3aa0ff;height:15vw;font-size:6.5vw;font-weight:bold;color:#fff;text-align:center}}
  td.vuota{{background:#17224a;border-color:#2a3a63}}
  td.uscito{{background:#ffcc00;color:#0d1b3e}}
  a.back{{display:inline-block;margin-top:10px;color:#3aa0ff;font-size:16px}}
</style></head><body>
  <h1>🎱 Cartelle di {nome_mostra}</h1>
  <div id="conta">In attesa dei numeri...</div>
  {blocchi}
  <a class="back" href="/">&larr; Cambia nome o cartelle</a>
<script>
  const LIV={{2:'AMBO!',3:'TERNO!',4:'QUATERNA!',5:'CINQUINA!',15:'TOMBOLA!'}};
  const CHIAVE={{2:'ambo',3:'terno',4:'quaterna',5:'cinquina',15:'tombola'}};
  const stato={{}};
  function parla(t){{ try{{ const u=new SpeechSynthesisUtterance(t); u.lang='it-IT'; speechSynthesis.speak(u);}}catch(e){{}} }}
  async function aggiorna(){{
    let d;
    try{{ d=await (await fetch('/api/estratti',{{cache:'no-store'}})).json(); }}catch(e){{ return; }}
    const usc=new Set(d.estratti);
    const val=d.valori||null;
    document.getElementById('conta').textContent='Numeri usciti: '+d.estratti.length+' / 90';
    document.querySelectorAll('.cartella').forEach(cart=>{{
      const idx=cart.dataset.idx;
      const celle=[...cart.querySelectorAll('td[data-n]')];
      let tot=0,best=0;
      const righe=[celle.slice(0,5),celle.slice(5,10),celle.slice(10,15)];
      for(const rg of righe){{ let c=0; for(const td of rg){{ if(usc.has(parseInt(td.dataset.n))){{td.classList.add('uscito');c++;tot++;}} }} best=Math.max(best,c); }}
      let liv=0; if(tot===15) liv=15; else if(best>=5) liv=5; else if(best>=2) liv=best;
      if(liv>(stato[idx]||0)){{
        stato[idx]=liv;
        let txt=LIV[liv]||'';
        if(txt && val && val[CHIAVE[liv]]) txt+='  '+val[CHIAVE[liv]];
        cart.querySelector('.premio').textContent=txt;
        if(LIV[liv]) parla(LIV[liv]);
      }}
    }});
  }}
  aggiorna(); setInterval(aggiorna,1500);
</script></body></html>'''


class _Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, addr, tombola, pool):
        super().__init__(addr, _Handler)
        self.tombola = tombola
        self.pool = pool
        self.claimed = set()        # indici cartelle in gioco
        self.giocatori = {}         # indice cartella -> nome giocatore
        self.valori = {}            # premio -> "X,XX €"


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

    def _nome(self, u):
        q = parse_qs(u.query)
        return (q.get("n", [""])[0] or "").strip()[:20]

    def do_GET(self):
        u = urlparse(self.path)
        pool = self.server.pool
        if u.path in ("/", ""):
            self._invia(_pagina_nome())
        elif u.path == "/scegli":
            nome = self._nome(u)
            if not nome:
                self._invia(_pagina_nome())
            else:
                self._invia(_pagina_scelta(len(pool), nome))
        elif u.path.startswith("/c/"):
            nome = self._nome(u)
            ids = _parse_ids(u.path[3:], len(pool))
            if not ids:
                self._invia("<h1>Cartella non trovata</h1>", codice=404)
                return
            for i in ids:
                self.server.claimed.add(i)
                if nome:
                    self.server.giocatori[i] = nome
            self._invia(_pagina_cartelle(ids, pool, nome))
        elif u.path == "/api/estratti":
            est = list(getattr(self.server.tombola, "estratti", []))
            self._invia(json.dumps({"estratti": est, "valori": self.server.valori}),
                        tipo="application/json")
        else:
            self._invia("<h1>Pagina non trovata</h1>", codice=404)


def avvia(tombola, n_serie=12):
    """Avvia il server in un thread. n_serie serie da 6 cartelle (default 12 = 72).
    Restituisce (url, porta, server)."""
    pool = []
    for _ in range(n_serie):
        pool.extend(cart_mod.genera_serie())
    porta = _porta_libera()
    srv = _Server(("0.0.0.0", porta), tombola, pool)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://{ip_locale()}:{porta}"
    return url, porta, srv
