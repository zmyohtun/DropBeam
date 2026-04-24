#!/usr/bin/env python3
"""
DropBeam v2.0 — iPhone ↔ Mac High-Speed File Transfer
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  iPhone → Mac : Tap Upload in Safari
  Mac → iPhone : Drop files into ~/Desktop/DropBeam/
                 → auto-downloads on iPhone instantly

  Open Safari on iPhone → MacBook-Pro.local:7070
  Optimised for maximum throughput on local WiFi.
  Created by Dr. ZinMyoTun
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import os, sys, json, socket, threading, time, signal, queue
import pathlib, mimetypes, urllib.parse, subprocess
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime

# ── Config ────────────────────────────────────────────────────────────────────
PORT      = 7070
CHUNK     = 4 * 1024 * 1024   # 4 MB — big chunks = fast transfers
SHARE_DIR = pathlib.Path.home() / "Desktop" / "DropBeam"
AUTHOR    = "Dr. ZinMyoTun"
HOSTNAME  = socket.gethostname().replace(".local", "")

# ── Terminal colours ──────────────────────────────────────────────────────────
RST  = "\033[0m"; BOLD = "\033[1m"; DIM = "\033[2m"
BL   = "\033[38;5;39m";  BLL = "\033[38;5;75m"
GR   = "\033[92m";       AM  = "\033[38;5;214m"
CY   = "\033[96m";       RD  = "\033[91m"
def c(col, txt): return f"{col}{txt}{RST}"

# ── SSE broadcast (Mac → iPhone push) ────────────────────────────────────────
_clients       = []
_clients_lock  = threading.Lock()
_uploaded      = set()
_uploaded_lock = threading.Lock()

def _broadcast(event, data):
    msg = f"event: {event}\ndata: {json.dumps(data)}\n\n".encode()
    with _clients_lock:
        dead = []
        for q in _clients:
            try:    q.put_nowait(msg)
            except: dead.append(q)
        for q in dead:
            _clients.remove(q)

# ── Folder watcher ────────────────────────────────────────────────────────────
def _watch():
    SHARE_DIR.mkdir(parents=True, exist_ok=True)
    seen = {f.name for f in SHARE_DIR.iterdir() if f.is_file()}
    while True:
        try:
            now = {f.name for f in SHARE_DIR.iterdir() if f.is_file()}
            for name in now - seen:
                with _uploaded_lock:
                    if name in _uploaded:
                        _uploaded.discard(name)
                        continue
                time.sleep(0.5)
                size = (SHARE_DIR / name).stat().st_size
                _broadcast("push", {"name": name, "size": size})
                print(f"  {c(GR,'⚡')} Mac→iPhone  {c(BOLD,name)}  ({_sz(size)})")
            seen = now
        except Exception:
            pass
        time.sleep(0.8)

# ── Web UI ────────────────────────────────────────────────────────────────────
_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<title>DropBeam · {HOSTNAME}</title>
<style>
:root{{--bg:#07080f;--card:#0f1320;--bd:#1c2338;
  --bl:#2d7ef7;--bll:#5a9fff;--bld:#1a4fa0;
  --tx:#ccd6f6;--dm:#4a5580;--ok:#3ddc84;--er:#ff4757;
  --am:#ffa94d;--r:14px}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:var(--bg);color:var(--tx);
  font-family:-apple-system,BlinkMacSystemFont,'SF Pro Display',sans-serif;
  min-height:100vh;padding-bottom:64px}}
header{{background:linear-gradient(160deg,#0b0f1e,#0f1628,#0b0f1e);
  border-bottom:1px solid var(--bd);padding:14px 18px;
  display:flex;align-items:center;gap:12px;
  position:sticky;top:0;z-index:10;backdrop-filter:blur(16px)}}
.logo{{width:42px;height:42px;border-radius:11px;flex-shrink:0;
  background:linear-gradient(135deg,var(--bld),var(--bl),var(--bll));
  display:flex;align-items:center;justify-content:center;
  font-size:20px;box-shadow:0 0 20px rgba(45,126,247,.4)}}
.ht h1{{font-size:19px;font-weight:700;letter-spacing:-.3px;
  background:linear-gradient(90deg,var(--bl),var(--bll));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
  background-clip:text}}
.ht p{{font-size:11px;color:var(--dm);margin-top:1px}}
.badge{{margin-left:auto;display:flex;align-items:center;gap:6px;
  padding:5px 11px;border-radius:99px;font-size:11px;font-weight:600;
  border:1px solid;transition:.4s}}
.badge.on{{color:var(--ok);border-color:var(--ok);
  box-shadow:0 0 10px rgba(61,220,132,.25)}}
.badge.off{{color:var(--er);border-color:var(--er)}}
.dot{{width:7px;height:7px;border-radius:50%;background:currentColor}}
.dot.pulse{{animation:pulse 1.8s infinite}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}

.sec{{padding:20px 15px 0}}
.sec-t{{font-size:10.5px;font-weight:700;letter-spacing:.1em;color:var(--bll);
  text-transform:uppercase;margin-bottom:11px;
  display:flex;align-items:center;gap:8px}}
.sec-t::after{{content:'';flex:1;height:1px;background:var(--bd)}}

/* Upload zone */
.zone{{background:var(--card);border:2px dashed var(--bd);
  border-radius:var(--r);padding:26px 16px;text-align:center;
  cursor:pointer;transition:.18s;position:relative;overflow:hidden}}
.zone:active,.zone.over{{border-color:var(--bl);background:#0c1428;
  box-shadow:0 0 24px rgba(45,126,247,.15) inset}}
.zone input{{position:absolute;inset:0;opacity:0;cursor:pointer;
  width:100%;height:100%}}
.zi{{font-size:38px;margin-bottom:7px}}
.zl{{font-size:16px;font-weight:600;color:var(--bll)}}
.zs{{font-size:12px;color:var(--dm);margin-top:3px}}

/* Progress */
.prg{{display:none;margin-top:12px}}
.prg.show{{display:block}}
.pb{{background:var(--bd);border-radius:99px;height:6px;overflow:hidden}}
.pf{{height:100%;border-radius:99px;width:0%;transition:width .12s;
  background:linear-gradient(90deg,var(--bld),var(--bl),var(--bll))}}
.pr{{font-size:11px;color:var(--dm);margin-top:4px;
  display:flex;justify-content:space-between}}
.spd{{color:var(--bll);font-weight:600}}

/* Queue */
.queue{{display:flex;flex-direction:column;gap:7px;margin-top:10px}}
.qi{{background:#0c1428;border:1px solid var(--bd);border-radius:10px;
  padding:8px 12px;font-size:13px;display:flex;align-items:center;gap:9px}}
.qs{{font-size:14px;flex-shrink:0}}
.qn{{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;
  font-size:13px}}
.qz{{color:var(--dm);flex-shrink:0;font-size:11px}}

/* File cards */
.feed{{display:flex;flex-direction:column;gap:9px}}
.fi{{background:var(--card);border:1px solid var(--bd);
  border-radius:var(--r);padding:12px 14px;
  display:flex;align-items:center;gap:12px;
  animation:popIn .35s cubic-bezier(.34,1.56,.64,1)}}
@keyframes popIn{{from{{opacity:0;transform:translateY(8px) scale(.95)}}
  to{{opacity:1;transform:translateY(0) scale(1)}}}}
.fic{{width:40px;height:40px;border-radius:9px;flex-shrink:0;
  background:linear-gradient(135deg,#141c30,#0f1628);
  border:1px solid var(--bd);
  display:flex;align-items:center;justify-content:center;font-size:20px}}
.fin{{flex:1;min-width:0}}
.fnm{{font-size:14px;font-weight:500;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.fme{{font-size:11px;color:var(--dm);margin-top:2px}}
.dl{{background:linear-gradient(135deg,var(--bld),var(--bl));
  border:none;border-radius:99px;color:#fff;
  font-weight:700;font-size:12px;padding:6px 14px;
  cursor:pointer;flex-shrink:0;white-space:nowrap;
  -webkit-tap-highlight-color:transparent;
  box-shadow:0 2px 10px rgba(45,126,247,.35)}}
.dl:active{{opacity:.75}}

.empty{{text-align:center;padding:32px 16px;color:var(--dm)}}
.eic{{font-size:38px;margin-bottom:8px}}
.et{{font-size:14px;font-weight:600;color:var(--tx);margin-bottom:4px}}
.es{{font-size:12px;line-height:1.6}}
.es strong{{color:var(--bll)}}

/* Toast */
#toast{{position:fixed;bottom:26px;left:50%;
  transform:translateX(-50%) translateY(110px);
  background:var(--card);border:1px solid var(--bd);
  border-radius:99px;padding:9px 20px;font-size:13px;font-weight:500;
  transition:transform .32s cubic-bezier(.34,1.56,.64,1);
  z-index:999;white-space:nowrap;box-shadow:0 4px 28px rgba(0,0,0,.8)}}
#toast.show{{transform:translateX(-50%) translateY(0)}}
#toast.ok{{color:var(--ok);border-color:var(--ok)}}
#toast.info{{color:var(--bll);border-color:var(--bll)}}
#toast.err{{color:var(--er);border-color:var(--er)}}

footer{{text-align:center;margin-top:32px;font-size:11px;color:var(--dm)}}
footer b{{color:var(--bll)}}
</style>
</head>
<body>
<header>
  <div class="logo">⚡</div>
  <div class="ht">
    <h1>DropBeam</h1>
    <p>High-speed transfer · <strong>{HOSTNAME}</strong></p>
  </div>
  <div class="badge off" id="badge">
    <div class="dot" id="dot"></div>
    <span id="btext">Connecting</span>
  </div>
</header>

<!-- iPhone → Mac -->
<div class="sec">
  <div class="sec-t">📤 Send to Mac</div>
  <div class="zone" id="zone">
    <input type="file" id="fi" multiple accept="*/*">
    <div class="zi">📁</div>
    <div class="zl">Tap to choose files</div>
    <div class="zs">Photos · Videos · Documents · Anything</div>
  </div>
  <div class="prg" id="prg">
    <div class="pb"><div class="pf" id="pf"></div></div>
    <div class="pr">
      <span id="pn">Uploading…</span>
      <span><span id="pp">0%</span> &nbsp;<span class="spd" id="spd"></span></span>
    </div>
  </div>
  <div class="queue" id="queue"></div>
</div>

<!-- Mac → iPhone -->
<div class="sec" style="margin-top:24px">
  <div class="sec-t">⚡ Received from Mac</div>
  <div class="feed" id="feed">
    <div class="empty">
      <div class="eic">📂</div>
      <div class="et">Waiting for files…</div>
      <div class="es">Copy any file into<br>
        <strong>~/Desktop/DropBeam/</strong><br>
        on your Mac — it downloads here instantly</div>
    </div>
  </div>
</div>

<footer>DropBeam v2.0 &nbsp;·&nbsp; <b>Created by {AUTHOR}</b></footer>
<div id="toast"></div>

<script>
const badge = document.getElementById('badge');
const dot   = document.getElementById('dot');
const btext = document.getElementById('btext');
const feed  = document.getElementById('feed');
const zone  = document.getElementById('zone');
const fi    = document.getElementById('fi');
const prg   = document.getElementById('prg');
const pf    = document.getElementById('pf');
const pn    = document.getElementById('pn');
const pp    = document.getElementById('pp');
const spd   = document.getElementById('spd');
const queue = document.getElementById('queue');
let feedCount = 0;

function toast(m, t='ok') {{
  const e = document.getElementById('toast');
  e.textContent = m; e.className = 'show ' + t;
  clearTimeout(e._t); e._t = setTimeout(() => e.className='', 3200);
}}

function sz(n) {{
  if (n < 1024) return n + ' B';
  if (n < 1048576) return (n/1024).toFixed(1) + ' KB';
  if (n < 1073741824) return (n/1048576).toFixed(1) + ' MB';
  return (n/1073741824).toFixed(2) + ' GB';
}}

function emoji(name) {{
  const e = (name.split('.').pop()||'').toLowerCase();
  return {{jpg:'🖼',jpeg:'🖼',png:'🖼',gif:'🖼',heic:'🖼',heif:'🖼',webp:'🖼',
    mp4:'🎬',mov:'🎬',avi:'🎬',mkv:'🎬',m4v:'🎬',
    mp3:'🎵',m4a:'🎵',wav:'🎵',aac:'🎵',flac:'🎵',
    pdf:'📄',doc:'📝',docx:'📝',txt:'📄',pages:'📄',
    zip:'📦',rar:'📦',gz:'📦',tar:'📦',
    xls:'📊',xlsx:'📊',csv:'📊',numbers:'📊',
    ppt:'📊',pptx:'📊',key:'📊',
    dmg:'💿',pkg:'📦',app:'🖥'}}[e] || '📎';
}}

// ── Save via iOS native share sheet ───────────────────────────────────────
async function saveFile(name, url, btn) {{
  btn.textContent = '…';
  btn.disabled = true;
  try {{
    const res  = await fetch(url);
    const blob = await res.blob();
    const file = new File([blob], name,
                   {{type: blob.type || 'application/octet-stream'}});
    // Web Share API — opens iOS native share/save sheet
    if (navigator.canShare && navigator.canShare({{files:[file]}})) {{
      await navigator.share({{files:[file], title: name}});
      btn.textContent = '✅';
      toast('Saved: ' + name, 'ok');
    }} else {{
      // Fallback: direct navigation triggers Safari download prompt
      const a = document.createElement('a');
      a.href = url; a.download = name;
      document.body.appendChild(a); a.click();
      document.body.removeChild(a);
      btn.textContent = '↓';
      toast('Check your Downloads: ' + name, 'info');
    }}
  }} catch(e) {{
    if (e.name !== 'AbortError') {{
      // User cancelled share — still offer direct link
      location.href = url;
    }}
    btn.textContent = '↓ Save';
  }} finally {{
    btn.disabled = false;
  }}
}}

// ── Mac → iPhone received file ─────────────────────────────────────────────
function addReceived(name, size) {{
  feedCount++;
  if (feedCount === 1) feed.innerHTML = '';
  const url = '/download/' + encodeURIComponent(name);
  const div = document.createElement('div');
  div.className = 'fi';
  div.innerHTML = `
    <div class="fic">${{emoji(name)}}</div>
    <div class="fin">
      <div class="fnm">${{name}}</div>
      <div class="fme">${{sz(size)}} · just now</div>
    </div>
    <button class="dl" id="btn-${{encodeURIComponent(name)}}"
      onclick="saveFile('${{name}}','${{url}}',this)">↓ Save</button>`;
  feed.prepend(div);
  toast('⚡ ' + name + ' — tap Save to download', 'ok');
}}

// ── iPhone → Mac upload ────────────────────────────────────────────────────
fi.addEventListener('change', () => upload(Array.from(fi.files)));
zone.addEventListener('dragover',  e => {{ e.preventDefault(); zone.classList.add('over'); }});
zone.addEventListener('dragleave', ()  => zone.classList.remove('over'));
zone.addEventListener('drop', e => {{
  e.preventDefault(); zone.classList.remove('over');
  upload(Array.from(e.dataTransfer.files));
}});

async function upload(files) {{
  if (!files.length) return;
  queue.innerHTML = '';
  const items = files.map((f, i) => {{
    const d = document.createElement('div');
    d.className = 'qi'; d.id = 'qi' + i;
    d.innerHTML = `<span class="qs">⏳</span>
      <span class="qn">${{f.name}}</span>
      <span class="qz">${{sz(f.size)}}</span>`;
    queue.appendChild(d); return d;
  }});
  prg.classList.add('show');
  for (let i = 0; i < files.length; i++) {{
    const f = files[i], it = items[i];
    it.querySelector('.qs').textContent = '🔄';
    pn.textContent = f.name;
    const t0 = Date.now();
    try {{
      await uploadOne(f, (p, loaded) => {{
        pf.style.width = p + '%';
        pp.textContent = Math.round(p) + '%';
        const elapsed = (Date.now() - t0) / 1000;
        if (elapsed > 0.5)
          spd.textContent = sz(loaded / elapsed) + '/s';
      }});
      it.querySelector('.qs').textContent = '✅';
    }} catch {{
      it.querySelector('.qs').textContent = '❌';
      toast('Failed: ' + f.name, 'err');
    }}
  }}
  pf.style.width = '100%'; pp.textContent = '100%'; spd.textContent = '';
  toast('✅ ' + files.length + ' file' + (files.length>1?'s':'') + ' sent to Mac!', 'info');
  setTimeout(() => {{
    prg.classList.remove('show');
    queue.innerHTML = '';
    pf.style.width = '0%';
  }}, 3500);
  fi.value = '';
}}

function uploadOne(file, onProg) {{
  return new Promise((res, rej) => {{
    const x = new XMLHttpRequest();
    x.open('POST', '/upload');
    x.setRequestHeader('X-Filename', encodeURIComponent(file.name));
    x.upload.onprogress = e => {{
      if (e.lengthComputable) onProg(e.loaded/e.total*100, e.loaded);
    }};
    x.onload  = () => x.status === 200 ? res() : rej(x.status);
    x.onerror = () => rej('network');
    x.send(file);
  }});
}}

// ── Live connection: SSE + polling fallback ───────────────────────────────
let _live = false;
let _lastSeen = {{}};   // name→size, for polling diff

function setLive() {{
  if (_live) return;
  _live = true;
  badge.className   = 'badge on';
  dot.className     = 'dot pulse';
  btext.textContent = 'Live';
  toast('Connected to ' + location.hostname, 'info');
}}

// Polling fallback — checks /files every 2 s, shows new arrivals
async function pollFiles() {{
  try {{
    const r  = await fetch('/files');
    const fs = await r.json();
    setLive();
    fs.forEach(f => {{
      if (!_lastSeen[f.name]) addReceived(f.name, f.size);
    }});
    _lastSeen = Object.fromEntries(fs.map(f => [f.name, f.size]));
  }} catch {{}}
}}

// SSE — preferred, instant push
function connect() {{
  const es = new EventSource('/stream');

  // Safari sometimes skips onopen — treat first event as confirmation too
  const _setLiveOnce = () => setLive();
  es.onopen = _setLiveOnce;

  es.addEventListener('ready', _setLiveOnce);   // server sends this on connect

  es.addEventListener('push', e => {{
    const f = JSON.parse(e.data);
    _lastSeen[f.name] = f.size;      // prevent poll from re-showing it
    addReceived(f.name, f.size);
  }});

  es.onerror = () => {{
    badge.className   = 'badge off';
    dot.className     = 'dot';
    btext.textContent = 'Reconnecting…';
    _live = false;
    es.close();
    setTimeout(connect, 4000);
  }};
}}

connect();
// Polling runs always — instant backup if SSE stalls on iOS Safari
setInterval(pollFiles, 2000);
pollFiles();
</script>
</body>
</html>"""

# ── HTTP Handler ──────────────────────────────────────────────────────────────
class _Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        p = urllib.parse.urlparse(self.path).path
        if   p == "/":        self._ui()
        elif p == "/stream":  self._sse()
        elif p == "/files":   self._file_list()
        elif p.startswith("/download/"):
            self._download(urllib.parse.unquote(p[10:]))
        else:
            self._send(404, "text/plain", b"Not found")

    def do_POST(self):
        if self.path == "/upload":
            self._upload()
        else:
            self._send(404, "text/plain", b"Not found")

    # ── UI ────────────────────────────────────────────────────────────────────
    def _ui(self):
        body = _HTML.encode()
        self.send_response(200)
        self.send_header("Content-Type",   "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control",  "no-cache")
        self.end_headers()
        self.wfile.write(body)

    # ── SSE ───────────────────────────────────────────────────────────────────
    def _sse(self):
        self.send_response(200)
        self.send_header("Content-Type",       "text/event-stream")
        self.send_header("Cache-Control",      "no-cache, no-store")
        self.send_header("Connection",         "keep-alive")
        self.send_header("X-Accel-Buffering",  "no")   # disable proxy buffering
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        # Send "ready" immediately so iOS Safari fires onopen/event
        self.wfile.write(b"event: ready\ndata: ok\n\n")
        self.wfile.flush()
        q = queue.Queue()
        with _clients_lock:
            _clients.append(q)
        try:
            while True:
                try:
                    self.wfile.write(q.get(timeout=5))  # 5s ping keeps iOS alive
                    self.wfile.flush()
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            with _clients_lock:
                if q in _clients: _clients.remove(q)

    # ── File list (for polling fallback) ──────────────────────────────────────
    def _file_list(self):
        SHARE_DIR.mkdir(parents=True, exist_ok=True)
        files = []
        for f in sorted(SHARE_DIR.iterdir(),
                        key=lambda x: x.stat().st_mtime, reverse=True):
            if f.is_file() and not f.name.startswith("."):
                files.append({"name": f.name, "size": f.stat().st_size})
        self._send(200, "application/json", json.dumps(files).encode())

    # ── Download (optimised) ──────────────────────────────────────────────────
    def _download(self, name):
        fp = SHARE_DIR / pathlib.Path(name).name
        if not fp.is_file():
            self._send(404, "text/plain", b"Not found"); return
        mime = mimetypes.guess_type(str(fp))[0] or "application/octet-stream"
        size = fp.stat().st_size
        self.send_response(200)
        self.send_header("Content-Type",        mime)
        self.send_header("Content-Length",      str(size))
        self.send_header("Content-Disposition", f'attachment; filename="{name}"')
        self.send_header("Connection",          "keep-alive")
        self.end_headers()
        t0   = time.time()
        sent = 0
        try:
            out_fd = self.wfile.fileno()
            with open(fp, "rb") as f:
                in_fd = f.fileno()
                while sent < size:
                    n = os.sendfile(out_fd, in_fd, sent,
                                    min(CHUNK, size - sent))
                    if n == 0: break
                    sent += n
        except (AttributeError, OSError):
            # sendfile not available — fall back to large-chunk read
            try:
                with open(fp, "rb") as f:
                    while True:
                        chunk = f.read(CHUNK)
                        if not chunk: break
                        self.wfile.write(chunk)
                        sent += len(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass
        elapsed = max(time.time() - t0, 0.001)
        print(f"  {c(BLL,'↓')} Mac→iPhone  {c(BOLD,name)}"
              f"  ({_sz(sent)} @ {_sz(sent/elapsed)}/s)")

    # ── Upload (optimised) ────────────────────────────────────────────────────
    def _upload(self):
        raw  = self.headers.get("X-Filename", "upload")
        name = pathlib.Path(urllib.parse.unquote(raw)).name or "upload"
        clen = int(self.headers.get("Content-Length", 0))
        SHARE_DIR.mkdir(parents=True, exist_ok=True)
        dest = SHARE_DIR / name
        i = 1
        while dest.exists():
            dest = SHARE_DIR / \
                   f"{pathlib.Path(name).stem}_{i}{pathlib.Path(name).suffix}"
            i += 1
        with _uploaded_lock:
            _uploaded.add(dest.name)
        recv = 0; t0 = time.time()
        try:
            with open(dest, "wb") as f:
                while recv < clen:
                    chunk = self.rfile.read(min(CHUNK, clen - recv))
                    if not chunk: break
                    f.write(chunk); recv += len(chunk)
        except Exception as e:
            self._send(500, "application/json",
                       json.dumps({"error": str(e)}).encode()); return
        elapsed = max(time.time() - t0, 0.001)
        print(f"  {c(CY,'↑')} iPhone→Mac  {c(BOLD,dest.name)}"
              f"  ({_sz(recv)} @ {_sz(recv/elapsed)}/s)")
        self._send(200, "application/json",
                   json.dumps({"ok": True, "saved": dest.name}).encode())

    def _send(self, code, ctype, body):
        self.send_response(code)
        self.send_header("Content-Type",   ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_): pass

# ── Optimised server with tuned socket ───────────────────────────────────────
class _Server(HTTPServer):
    def server_bind(self):
        # Maximise socket buffers for high throughput
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR,  1)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 8*1024*1024)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8*1024*1024)
        try:
            self.socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass
        super().server_bind()

    def process_request(self, req, addr):
        threading.Thread(target=self._safe_finish,
                         args=(req, addr), daemon=True).start()

    def _safe_finish(self, req, addr):
        try:
            self.finish_request(req, addr)
        except (ConnectionResetError, BrokenPipeError, OSError):
            pass

# ── Helpers ───────────────────────────────────────────────────────────────────
def _sz(n):
    for u in ("B","KB","MB","GB"):
        if n < 1024: return f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} TB"

def _bonjour():
    try:
        subprocess.Popen(
            ["dns-sd", "-R", "DropBeam", "_http._tcp", ".", str(PORT)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

# ── Banner ────────────────────────────────────────────────────────────────────
BANNER = f"""
{c(BL,BOLD+'╔══════════════════════════════════════════════════════╗')}
{c(BL,'║')}   {c(BOLD+BLL,'⚡  DropBeam v2.0')}  ·  iPhone ↔ Mac Transfer      {c(BL,'║')}
{c(BL,'║')}   {c(DIM,      '  4 MB chunks · TCP tuned · sendfile()        ')} {c(BL,'║')}
{c(BL,'║')}   {c(DIM,      '  Created by Dr. ZinMyoTun                    ')} {c(BL,'║')}
{c(BL,'╚══════════════════════════════════════════════════════╝')}
"""

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    SHARE_DIR.mkdir(parents=True, exist_ok=True)

    def _quit(sig, frame):
        print(f"\n{c(AM,'  Stopping DropBeam…')}\n"); sys.exit(0)
    signal.signal(signal.SIGINT,  _quit)
    signal.signal(signal.SIGTERM, _quit)

    _bonjour()
    threading.Thread(target=_watch, daemon=True, name="watcher").start()

    server = _Server(("", PORT), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    url = f"http://{HOSTNAME}.local:{PORT}"
    print(BANNER)
    print(f"  {c(DIM,'Share folder :')} {c(BOLD, str(SHARE_DIR))}")
    print(f"  {c(DIM,'Optimisations:')} 4 MB chunks · 8 MB socket buffers · TCP_NODELAY · sendfile()")
    print()
    print(f"  {c(BLL+BOLD,'📱  Open on iPhone Safari:')}")
    print(f"  {c(AM+BOLD,'      '+url)}")
    print()
    print(f"  {c(GR,'⚡')} Mac→iPhone : copy files to DropBeam folder")
    print(f"  {c(CY,'↑')} iPhone→Mac : tap Upload in Safari")
    print(f"  {c(DIM,'Speed shown per transfer. Ctrl+C to stop.')}")
    print(f"\n  {'─'*54}")

    try:
        while True: time.sleep(1)
    except KeyboardInterrupt:
        _quit(None, None)

if __name__ == "__main__":
    main()
