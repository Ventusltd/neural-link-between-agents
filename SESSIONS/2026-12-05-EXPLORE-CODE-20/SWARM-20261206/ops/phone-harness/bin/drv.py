"""T1 phone driver: builds pilot/ from a theme dir, serves it locally, opens it at a phone viewport with real
network (external requests fetched by Python through the agent proxy with normal TLS checks, cached on disk)."""
import sys as _sys; _sys.dont_write_bytecode = True   # never write __pycache__ into a tree under test
import functools, hashlib, http.server, importlib.util, json, os, shutil, socketserver, ssl, sys, tempfile, threading, time, urllib.request
from pathlib import Path

T1 = Path('/tmp/vk/review2/T1'); CACHE = T1 / 'cache'; SHOTS = Path(os.environ.get('PILOT_SHOTS', str(T1 / 'shots')))   # PILOT_SHOTS=<your folder> for your own screenshots
THEME = Path(os.environ.get('PILOT_THEME', str(T1 / 'wt/tools/explore/theme')))
NETLOG = []

def chromium():
    for c in sorted(Path('/opt/pw-browsers').glob('chromium-*/chrome-linux64/chrome')):
        return str(c)
    return None

def serve():
    spec = importlib.util.spec_from_file_location('inject_t1', THEME / 'inject.py')
    inj = importlib.util.module_from_spec(spec); spec.loader.exec_module(inj)
    tmp = Path(tempfile.mkdtemp(prefix='pilot-t1-'))
    vers = inj.copy_assets(tmp); inj.sync_pilot(tmp, vers)
    (tmp / 'index.html').write_text('<!doctype html><title>Explore Code</title><p>hub</p>')
    (tmp / 'favicon.ico').write_bytes(b'')
    (tmp / 'theme' / 'play-index.json').write_text('{}')
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp)); h.log_message = lambda *a, **k: None
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), h); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, tmp, f'http://127.0.0.1:{srv.server_address[1]}/pilot/index.html'

_ctx = ssl.create_default_context(cafile=os.path.expanduser('~/.ccr/ca-bundle.crt'))
def fetch(url):
    k = CACHE / hashlib.sha1(url.encode()).hexdigest()
    m = k.with_suffix('.json')
    if m.exists():
        meta = json.loads(m.read_text()); return meta['status'], meta['ct'], (k.read_bytes() if k.exists() else b'')
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (test client)'})
        with urllib.request.urlopen(req, timeout=25, context=_ctx) as r:
            body = r.read(); st = r.status; ct = r.headers.get('Content-Type', 'application/octet-stream')
    except urllib.error.HTTPError as e:
        body = b''; st = e.code; ct = 'text/plain'
    except Exception as e:
        return 0, str(e)[:120], b''
    k.write_bytes(body); m.write_text(json.dumps({'status': st, 'ct': ct, 'url': url})); return st, ct, body

def router(block=()):
    def handle(route):
        u = route.request.url
        if u.startswith('http://127.0.0.1') or u.startswith('data:') or u.startswith('blob:'):
            return route.continue_()
        if any(b in u for b in block):
            NETLOG.append((u, 'BLOCKED')); return route.abort()
        t = time.time(); st, ct, body = fetch(u)
        NETLOG.append((u, st, len(body), round(time.time() - t, 2)))
        if st == 0: return route.abort()
        route.fulfill(status=st, body=body, headers={'Content-Type': ct, 'Access-Control-Allow-Origin': '*'})
    return handle

def phone(p, block=()):
    b = p.chromium.launch(executable_path=chromium())
    c = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                      user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1')
    pg = c.new_page(); errs = []
    pg.on('console', lambda m: errs.append(('console.' + m.type, m.text[:300])) if m.type in ('error', 'warning') else None)
    pg.on('pageerror', lambda e: errs.append(('pageerror', str(e)[:300])))
    pg.route('**/*', router(block))
    return b, c, pg, errs

VIS = r'''() => { const vis = e => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > 0 && r.width > 0 && r.height > 0 && !e.closest('[hidden]') && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth; };
  return [...document.querySelectorAll('button, a[href], input, select, [role=button], [role=tab], [role=switch]')].filter(vis).map(e => { const r = e.getBoundingClientRect(); const x = r.left + r.width/2, y = r.top + r.height/2; const t = document.elementFromPoint(x, y);
    return { id: e.id || '', cls: (typeof e.className === 'string' ? e.className : ''), tag: e.tagName, txt: (e.textContent || e.value || e.placeholder || '').trim().slice(0, 40), aria: e.getAttribute('aria-label') || '', pressed: e.getAttribute('aria-pressed'), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), top: !!t && (t === e || e.contains(t)) }; }); }'''
def controls(pg): return pg.evaluate(VIS)
def show(pg, label):
    print(f'--- {label}')
    for c in controls(pg):
        print(f"  {c['tag'][:3]} #{c['id']:<22} {c['txt'][:28]!r:<32} aria={c['aria'][:34]!r:<38} pr={c['pressed']} @{c['x']},{c['y']} {c['w']}x{c['h']}{'' if c['top'] else ' COVERED'}")
def shot(pg, name): SHOTS.mkdir(exist_ok=True); pg.screenshot(path=str(SHOTS / (name + '.png'))); print('shot', name)

# ---- helpers for flight testers (real touch events; PILOT is only read, never driven) ----
import math as _math
def hav_km(lat1, lon1, lat2, lon2, R=6378.137):
    """Great-circle distance in km (the estate's shared haversine radius)."""
    p1, p2 = _math.radians(lat1), _math.radians(lat2); dp = p2 - p1; dl = _math.radians(lon2 - lon1)
    h = _math.sin(dp / 2) ** 2 + _math.cos(p1) * _math.cos(p2) * _math.sin(dl / 2) ** 2
    return 2 * R * _math.asin(_math.sqrt(h))

READ_STATE = r'''() => { const P = window.PILOT; const c = typeof P.camLL === 'function' ? P.camLL() : P.camLL;
  const on = e => { if (!e) return false; const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.height > 0 && r.width > 0 && s.display !== 'none' && s.visibility !== 'hidden' && !e.closest('[hidden]'); };
  const txt = e => (e.innerText || '').replace(/\s+/g, ' ').trim();
  const card = document.querySelector('#card'), chip = document.querySelector('.p-goto-chip'), note = document.querySelector('#note');
  return { lat: +c.lat.toFixed(5), lon: +c.lon.toFixed(5), alt_m: Math.round(c.alt), hdg_deg: Math.round(c.hdg), pitch_rad: +(+c.pitch).toFixed(2), speed_kmh: Math.round(c.speed * 3.6),
    panel: P.openPanelName ? P.openPanelName() : null, hash: location.hash, card: on(card) ? txt(card).slice(0, 110) : null,
    chip: on(chip) ? txt(chip).slice(0, 70) : null, note: on(note) ? txt(note).slice(0, 110) : null, hud: txt(document.querySelector('#b-hudx') || document.body).slice(0, 70) }; }'''
def read_state(pg):
    """Where the aircraft is and what is on screen (camera, open panel, card, tap chip, note, HUD text)."""
    return pg.evaluate(READ_STATE)

def touch_drag(ctx, pg, x1, y1, x2, y2, hold_ms=1500, steps=8):
    """One finger: down at (x1, y1), slide to (x2, y2), hold there, lift. CSS pixels."""
    s = ctx.new_cdp_session(pg); pt = lambda x, y: [{'x': x, 'y': y, 'id': 1}]
    s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': pt(x1, y1)})
    for i in range(1, steps + 1):
        s.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': pt(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps)}); pg.wait_for_timeout(30)
    pg.wait_for_timeout(hold_ms); s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); s.detach()

def stick(ctx, pg, right=0.0, up=0.0, hold_ms=3000):
    """Left stick: right and up are -1..1 fractions of the disc radius (up = faster, right = turn right)."""
    b = pg.evaluate("(() => { const r = document.querySelector('#joy').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r.width / 2]; })()")
    touch_drag(ctx, pg, b[0], b[1], b[0] + right * b[2] * 0.9, b[1] - up * b[2] * 0.9, hold_ms)

def rail(ctx, pg, up=1.0, hold_ms=3000):
    """Right climb rail: up = 1 climbs, up = -1 descends, held for hold_ms."""
    b = pg.evaluate("(() => { const r = document.querySelector('#joy-rail').getBoundingClientRect(); return [r.left + r.width / 2, r.top, r.bottom]; })()")
    mid = (b[1] + b[2]) / 2; touch_drag(ctx, pg, b[0], mid, b[0], mid - up * (b[2] - b[1]) / 2 + (2 if up > 0 else -2), hold_ms)

def pinch(ctx, pg, start_px=140, end_px=20, y=330):
    """Two fingers on the map, moving together (start > end) or apart (start < end)."""
    s = ctx.new_cdp_session(pg); P2 = lambda d: [{'x': 195 - d, 'y': y, 'id': 1}, {'x': 195 + d, 'y': y, 'id': 2}]
    s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': P2(start_px)}); n = 10
    for i in range(1, n + 1): s.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': P2(start_px + (end_px - start_px) * i / n)}); pg.wait_for_timeout(40)
    s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); s.detach()
