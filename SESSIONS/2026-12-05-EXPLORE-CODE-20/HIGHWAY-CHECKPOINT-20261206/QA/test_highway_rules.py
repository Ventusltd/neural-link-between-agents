"""Drone View "Grid Highway": the owner's asks as Playwright checks (BEACONWATCH-52, HWY lane QA).

Source: /tmp/vk/hwy/BRIEF.md (owner request 2026-12-06 14:45 Europe/London, binding) and the v2 UI rules in
/tmp/vk/ui2/BRIEF.md. Helpers (CENSUS, bottom_row, is_flight ...) come from a frozen copy of the UI v2 owner-rule test
(_v2rules.py, from /tmp/vk/ui2/qa/test_owner_rules_v2.py).

  H0 (addendum 1) Grid Highway is the DEFAULT view at load (no tap); satellite and street stay as options in VIEW.
  H1 dark with all grid layers on: Highway on -> canvas dark (mean / median luminance), grid lines, substations,
     UKPN secondaries and REPD layers visible, a voltage-glow layer on; at street level in London the line,
     substation and UKPN layers actually draw.
  H2 wireframe to the horizon, no hard edge: at street level, mid-air and national height the ground below the
     horizon carries wireframe/terrain detail in every cell of a 3-column grid, from the bottom up to the horizon
     band (a lit LiDAR square in a black void fails), never disappearing.
  H3 zoom out to the whole network: a VIEW/GO command (or climbing) takes the camera to national height with Great
     Britain (Land's End, Thurso, Kent, Anglesey, Lowestoft) inside the view; transmission still draws; UKPN
     secondaries do not draw that high (level of detail).
  H4 jump node A to B fast: gridatlas.navigate(B, {speed:'hyper'}) over ~260 km resolves within HYPER_MAX_S, by an
     arc (peak well above both ends; long jumps peak higher than short hops), arriving near B; next/previous node
     along the network exists (API or control).
  H5 navigate API: window.gridatlas.navigate and the app alias (PILOT.gridatlas / node.gridatlas) are functions,
     return a Promise resolving with a node record; targets: {lat,lon}, node name, node id, OS grid ref, postcode
     (online only); speeds hyper|fast|normal and via arc|network accepted; nonsense target rejects (no hang, no
     page error).
  H6 Pilot <-> GridAtlas hand-off: Drone View offers a GridAtlas URL carrying the current place; opening Drone View
     with the same parameters lands at the same place; the GridAtlas preview tree (GATLAS_WT) implements the same
     navigate contract and links back to Drone View.
  H7 not-live label: with Highway on, a visible label says "not live" and "illustrative"/"public data" (and not a
     connection study) at every height; no wording claims live telemetry.
  H8 v2 UI unchanged: the bottom category row and the set of controls at rest match the pre-Highway baseline with
     Highway off AND on (no new permanent buttons); Highway is a toggle inside VIEW and jump-to-node is inside GO.
  H9 (addendum 1) LiDAR: after arrival a 5 s countdown ("LiDAR in 5...") shows; no LiDAR tile is fetched before it ends;
     tiles load after it; jumping away cancels it (no tiles for the left site); a skip/cancel control works.
     Uses a synthetic flat LiDAR fixture square served at /lidar/ (as lane ARRIVAL; not real data).
  H10 (addendum 1) a clear compass that turns with the heading, its code vendored from GridAtlas SatNav (unified SatNav
     dock / orientation modules) with gridatlas@<sha> recorded.
  H11 (addendum 1) GPS from GridAtlas SatNav (watchPosition, vendored with repo@sha): no geolocation call on load; a
     "my location" control flies to the (mocked) device position and offers follow (desktop, permission granted);
     without permission it says "location unknown" (phone).
  H12 (addendum 1) "Make available offline" in MORE/GO: size before download, progress, remove option, service worker
     + Cache Storage; with the network off navigate/hyperjump between cached points works, and the page reloads offline.

Build: read-only from a cosmic tree (COSMIC env, any dir containing tools/explore/theme), served from a temp dir;
online by default (data from the public sources through HTTPS_PROXY); QA_OFFLINE=1 adds ?offline=1.
PILOT_URL tests a deployed page instead. BASELINE (dir of <size>.json rest censuses) is made by
`python3 test_highway_rules.py baseline <outdir>` against a pre-Highway tree.
Results JSON -> $QA_OUT, screenshots -> $QA_SHOTS.

Run:  COSMIC=/path/to/tree python3 -m pytest -q test_highway_rules.py
"""
import functools, http.server, importlib.util, io, json, math, os, re, shutil, socketserver, sys, tempfile, threading, time
from pathlib import Path

import pytest

try:
    from playwright.sync_api import sync_playwright
except Exception:   # pragma: no cover
    sync_playwright = None
try:
    from PIL import Image, ImageFilter
except Exception:   # pragma: no cover
    Image = None

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('_v2rules', HERE / '_v2rules.py')
V2 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(V2)

pytestmark = pytest.mark.skipif(sync_playwright is None or Image is None, reason='Playwright/PIL unavailable')

COSMIC = Path(os.environ.get('COSMIC', '/home/claude/cosmic'))
THEME = COSMIC / 'tools/explore/theme'
LIVE = os.environ.get('PILOT_URL')
OFFLINE = os.environ.get('QA_OFFLINE') == '1'
BASELINE = Path(os.environ.get('BASELINE', str(HERE / 'baseline')))
GATLAS_WT = Path(os.environ.get('GATLAS_WT', '/tmp/vk/hwy/GATLAS/wt'))
SHOTS = Path(os.environ.get('QA_SHOTS', str(HERE / 'shots')))
OUT = Path(os.environ.get('QA_OUT', str(HERE / 'highway_results.json')))
SIZES = [(390, 844), (1366, 768)]
IDS = [f'{w}x{h}' for w, h in SIZES]
SETTLE = 6000 if (LIVE or not OFFLINE) else 2500
HYPER_MAX_S = float(os.environ.get('HYPER_MAX_S', '8'))
R_KM = 6378.137                                     # shared geodesy (grid-distance-maths)
RESULTS = {}

A = {'lat': 51.5079, 'lon': -0.0990}                # central London (UKPN area, dense grid)
B = {'lat': 53.7360, 'lon': -0.9960}                # Drax, ~260 km north
HOP = {'lat': 51.5450, 'lon': -0.0300}              # ~6 km from A
GRIDREF = ('TQ 30000 80000', 51.5040, -0.1186)
POSTCODE = ('SW1A 1AA', 51.5010, -0.1416)
GB_POINTS = {"Land's End": (50.066, -5.714), 'Thurso': (58.594, -3.527), 'Kent (North Foreland)': (51.375, 1.446),
             'Anglesey': (53.30, -4.55), 'Lowestoft': (52.48, 1.75)}
HWY = re.compile(r'highway', re.I)


def km(a_lat, a_lon, b_lat, b_lon):
    p1, p2 = math.radians(a_lat), math.radians(b_lat)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b_lon - a_lon) / 2) ** 2
    return 2 * R_KM * math.asin(min(1, math.sqrt(h)))


def latlon_of(rec):
    """lat/lon from a node record (flat or nested)"""
    if not isinstance(rec, dict): return None
    for la, lo in (('lat', 'lon'), ('lat', 'lng'), ('latitude', 'longitude')):
        if isinstance(rec.get(la), (int, float)) and isinstance(rec.get(lo), (int, float)): return rec[la], rec[lo]
    for k in ('ll', 'coords', 'coordinates', 'position', 'at', 'node', 'target', 'place'):
        v = rec.get(k)
        if isinstance(v, dict):
            r = latlon_of(v)
            if r: return r
        if isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
            a, b = v
            return (a, b) if 49 < a < 61 else (b, a)
    return None


# ---------------------------------------------------------------- JS snippets
STATE = r"""
() => {
  const P = window.PILOT || {}, g = window.gridatlas || {};
  const hw = P.highway || g.highway || null;
  const vals = [];
  if (hw && typeof hw === 'object') for (const k of ['on', 'active', 'enabled', 'visible']) if (typeof hw[k] === 'boolean') vals.push(hw[k]);
  if (hw && typeof hw.isOn === 'function') try { vals.push(!!hw.isOn()); } catch (e) {}
  if (typeof hw === 'function' && hw.length === 0) { /* setter-style; do not call */ }
  const cls = (document.documentElement.className + ' ' + document.body.className);
  const sw = [...document.querySelectorAll('[aria-pressed],[aria-checked],input[type=checkbox]')].filter(e =>
      /highway/i.test((e.getAttribute('aria-label') || '') + ' ' + (e.textContent || '') + ' ' + (e.title || '') + ' ' + (e.id || '')));
  const swOn = sw.some(e => e.getAttribute('aria-pressed') === 'true' || e.getAttribute('aria-checked') === 'true' || e.checked);
  const mode = P.mode ? P.mode() : null;
  return { api: vals.length ? vals.some(Boolean) : null, cls: /highway/i.test(cls), switchOn: sw.length ? swOn : null,
           mode, hash: location.hash, on: (vals.length ? vals.some(Boolean) : false) || /highway/i.test(cls) || swOn || /highway/i.test(mode || '') };
}
"""

PROBE = r"""
() => {
  if (window.__qa) return true;
  const P = window.PILOT; if (!P || !P.addLayer) return false;
  const Q = window.__qa = { counts: {}, cur: null, view: null, frames: 0, errors: [] };
  P.addLayer({ id: 'qa-probe', title: 'qa probe', order: 9999, visible: true, draw(g, v) {
    Q.view = { w: v.w, h: v.h, f: v.f, cam: v.cam, lod: v.lod, mode: v.mode }; Q.project = v.project; Q.frames++; } });
  const wrap = () => P.layers().forEach(l => {
    if (l.__qaw === l.draw || !l.draw || l.id === 'qa-probe') return;
    const d = l.draw; l.draw = function () { const prev = Q.cur; Q.cur = l.id; try { return d.apply(this, arguments); } finally { Q.cur = prev; } };
    l.__qaw = l.draw; });
  wrap(); setInterval(wrap, 400);
  const C = CanvasRenderingContext2D.prototype;
  for (const m of ['stroke', 'fill', 'fillText', 'drawImage', 'fillRect', 'strokeRect']) {
    const o = C[m]; C[m] = function () { if (Q.cur) Q.counts[Q.cur] = (Q.counts[Q.cur] || 0) + 1; return o.apply(this, arguments); }; }
  return true;
}
"""

LAYERS = r"""
async (ms) => {
  const Q = window.__qa; Q.counts = {}; await new Promise(r => setTimeout(r, ms));
  const L = (window.PILOT.layers ? PILOT.layers() : []).filter(l => l.id !== 'qa-probe')
     .map(l => ({ id: l.id, title: String(l.title || ''), visible: l.visible !== false, ops: Q.counts[l.id] || 0 }));
  return { layers: L, frames: Q.frames, view: Q.view, cam: PILOT.camLL() };
}
"""

# flat-ground horizon row from two far projections (y(d) ~ hy + k/d) plus the curvature dip
HORIZON = r"""
() => {
  const Q = window.__qa, v = Q && Q.view; if (!v || !Q.project) return null;
  const c = PILOT.camLL(), R = 6378137, RAD = Math.PI / 180;
  const ahead = d => { const b = c.hdg * RAD, dd = d / R, p1 = c.lat * RAD;
    const p2 = Math.asin(Math.sin(p1) * Math.cos(dd) + Math.cos(p1) * Math.sin(dd) * Math.cos(b));
    return [p2 / RAD, c.lon + Math.atan2(Math.sin(b) * Math.sin(dd) * Math.cos(p1), Math.cos(dd) - Math.sin(p1) * Math.sin(p2)) / RAD]; };
  const y = d => { const p = ahead(d), s = Q.project(p[0], p[1], 0); return s ? s.y : null; };
  const d1 = 60000, d2 = 240000, y1 = y(d1), y2 = y(d2);
  let hy = null; if (y1 != null && y2 != null) hy = (y2 * d2 - y1 * d1) / (d2 - d1);
  if (hy == null) hy = v.h / 2 - Math.tan(c.pitch) * v.f;
  const dip = Math.acos(R / (R + Math.max(0, c.alt)));
  return { hy, dipPx: Math.tan(dip) * v.f, w: v.w, h: v.h, f: v.f, pitch: c.pitch, alt: c.alt, agl: c.agl };
}
"""

GBFIT = r"""
(pts) => { const Q = window.__qa; if (!Q || !Q.project) return null; const v = Q.view;
  const out = {}; for (const [k, [la, lo]] of Object.entries(pts)) { const s = Q.project(la, lo, 0);
    out[k] = s ? { x: Math.round(s.x), y: Math.round(s.y), inside: s.x >= 0 && s.x <= v.w && s.y >= 0 && s.y <= v.h } : null; }
  return out; }
"""

NAV = r"""
async ([t, o, tmo]) => {
  const g = window.gridatlas; if (!g || typeof g.navigate !== 'function') return { err: 'no window.gridatlas.navigate' };
  const t0 = performance.now(); let maxAlt = -1e9; const pos = new Set();
  const iv = setInterval(() => { const c = PILOT.camLL(); maxAlt = Math.max(maxAlt, c.alt); pos.add(c.lat.toFixed(3) + ',' + c.lon.toFixed(3)); }, 80);
  let p; try { p = g.navigate(t, o); } catch (e) { clearInterval(iv); return { err: 'threw: ' + e, threw: true }; }
  const isP = !!(p && typeof p.then === 'function');
  let r, err = null, code = null, cands = null;
  try { r = await Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('qa-timeout')), tmo))]); }
  catch (e) { err = String((e && e.message) || e); code = (e && e.code) || null;
    if (e && Array.isArray(e.candidates)) cands = e.candidates.slice(0, 10).map(c => ({ id: c.id, name: c.name, kind: c.kind, kv: c.kv })); }
  clearInterval(iv);
  const seen = new WeakSet();
  let rec = null; try { rec = JSON.parse(JSON.stringify(r === undefined ? null : r, (k, v) => {
      if (typeof v === 'function') return undefined;
      if (v && typeof v === 'object') { if (seen.has(v)) return undefined; seen.add(v); if (Array.isArray(v) && v.length > 12) return v.slice(0, 12); }
      return v; })); } catch (e) { rec = String(r); }
  return { ms: Math.round(performance.now() - t0), isPromise: isP, rec, err, code, candidates: cands, cam: PILOT.camLL(), maxAlt, distinct: pos.size };
}
"""

STEP = NAV.replace("g.navigate(t, o)", "g.step(t, o)").replace("typeof g.navigate !== 'function'", "typeof g.step !== 'function'").replace("no window.gridatlas.navigate", "no window.gridatlas.step")

LABEL = r"""
() => { const vw = innerWidth, vh = innerHeight;
  const shown = el => { const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return false;
    for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e);
      if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity < 0.3 || e.hidden) return false; }
    return r.right > 0 && r.bottom > 0 && r.left < vw && r.top < vh; };
  const hits = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) { const t = n.textContent.replace(/\s+/g, ' ').trim(); if (!t) continue;
    const el = n.parentElement; if (!el || !shown(el)) continue;
    if (/not live|illustrative|public data|connection study|scada|telemetry|real.?time/i.test(t)) {
      const r = el.getBoundingClientRect(); hits.push({ t: t.slice(0, 160), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height),
        fs: parseFloat(getComputedStyle(el).fontSize), sel: el.id ? '#' + el.id : el.tagName.toLowerCase() + '.' + String(el.className || '').split(' ')[0] }); } }
  // also the closest container text (label may be split over spans)
  const block = hits.map(h => h.t).join(' | ');
  return { hits, block }; }
"""

LINKS = r"""
() => { const out = [];
  for (const a of document.querySelectorAll('a[href]')) { const h = a.href; if (!/gridatlas/i.test(h)) continue;
    out.push({ href: h, text: (a.textContent || a.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim().slice(0, 60) }); }
  const g = window.gridatlas || {}, extra = {};
  for (const k of ['url', 'link', 'handoff', 'handoffURL', 'toGridAtlas', 'gridatlasURL', 'gridAtlasURL', 'shareURL', 'href']) {
    if (typeof g[k] === 'function') { try { const v = g[k](); if (typeof v === 'string') extra[k] = v; else if (v && typeof v.href === 'string') extra[k] = v.href; } catch (e) { extra[k] = 'threw ' + e; } }
    else if (typeof g[k] === 'string') extra[k] = g[k]; }
  return { anchors: out, api: extra, keys: Object.keys(g) }; }
"""


def params_latlon(url):
    """lat/lon carried by a URL (query or hash): lat/lon, latitude/longitude, lng, ll|at|center|c=lat,lon, map=z/lat/lon"""
    from urllib.parse import urlsplit, parse_qsl
    u = urlsplit(url)
    pairs = dict(parse_qsl(u.query)); pairs.update(dict(parse_qsl(u.fragment.lstrip('/'))))
    f = lambda k: float(pairs[k]) if k in pairs and re.fullmatch(r'[-+]?\d+(\.\d+)?', pairs[k].strip()) else None
    for la, lo in (('lat', 'lon'), ('lat', 'lng'), ('latitude', 'longitude'), ('y', 'x')):
        if f(la) is not None and f(lo) is not None: return f(la), f(lo), pairs
    for k in ('ll', 'at', 'center', 'c', 'pos', 'node_at'):
        if k in pairs:
            m = re.findall(r'[-+]?\d+(?:\.\d+)?', pairs[k])
            if len(m) >= 2:
                a, b = float(m[0]), float(m[1])
                return ((a, b) if 49 < a < 61 else (b, a)) + (pairs,)
    m = re.search(r'map=\d+(?:\.\d+)?/([-+]?\d+\.\d+)/([-+]?\d+\.\d+)', u.fragment + '&' + u.query)
    if m: return float(m.group(1)), float(m.group(2)), pairs
    return None, None, pairs


# ---------------------------------------------------------------- pixel analysis
def canvas_png(pg):
    """screenshot of the 3D canvas alone (all chrome made invisible for the shot)"""
    pg.add_style_tag(content='*{visibility:hidden !important} canvas, canvas *{visibility:visible !important}', )
    pg.wait_for_timeout(250)
    png = pg.screenshot()
    pg.evaluate("() => { for (const s of [...document.querySelectorAll('style')]) if (s.textContent.startsWith('*{visibility:hidden !important}')) s.remove(); }")
    return png


def luminance_stats(png):
    im = Image.open(io.BytesIO(png)).convert('L')
    h = im.histogram(); n = sum(h)
    mean = sum(i * c for i, c in enumerate(h)) / n
    acc, med, p90 = 0, None, None
    for i, c in enumerate(h):
        acc += c
        if med is None and acc >= n / 2: med = i
        if p90 is None and acc >= n * 0.9: p90 = i
    return {'mean': round(mean, 1), 'median': med, 'p90': p90}


def wire_cells(png, hz, cols=3, bands=6):
    """edge density per cell of the ground region (below the horizon band); rows that are >55 % edge
    (the horizon line itself, fog boundary) are dropped so a single horizontal edge cannot pass a cell"""
    im = Image.open(io.BytesIO(png)).convert('L')
    W, H = im.size; s = W / hz['w']
    ed = im.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 18 else 0)
    px = ed.load()
    top_flat = max(0, hz['hy']) * s
    top = min(H - 10, max(0, hz['hy'] + hz['dipPx']) * s + 6 * s)     # just below the true horizon
    if top >= H * 0.92:
        return {'note': 'horizon below the view', 'cells': [], 'ok': None}
    rows = []
    for y in range(int(top), H, max(1, int(s))):
        row = [1 if px[x, y] else 0 for x in range(0, W, max(1, int(s)))]
        rows.append((y, row))
    keep = [(y, r) for y, r in rows if sum(r) / len(r) <= 0.55]
    gh = H - top; bh = gh / bands
    cells = []
    for bi in range(bands):
        y0, y1 = top + bi * bh, top + (bi + 1) * bh
        br = [r for y, r in keep if y0 <= y < y1]
        for ci in range(cols):
            if not br: cells.append({'band': bi, 'col': ci, 'frac': None}); continue
            n = len(br[0]); a, b = int(ci * n / cols), int((ci + 1) * n / cols)
            tot = sum(sum(r[a:b]) for r in br); cnt = len(br) * (b - a)
            cells.append({'band': bi, 'col': ci, 'frac': round(tot / max(1, cnt), 4)})
    # topmost row (closest to the horizon) with detail in each column third
    reach = []
    for ci in range(cols):
        ys = [y for y, r in keep if sum(r[int(ci * len(r) / cols):int((ci + 1) * len(r) / cols)]) >= 2]
        reach.append(round((min(ys) - top) / s, 1) if ys else None)
    empty = [c for c in cells if c['frac'] is not None and c['frac'] < 0.002]
    near_gap = [r for r in reach if r is None or r > max(24, 0.10 * gh / s)]
    return {'top_px': round(top / s), 'flat_horizon_px': round(top_flat / s), 'ground_h_px': round(gh / s),
            'cells': cells, 'empty_cells': [(c['band'], c['col']) for c in empty],
            'gap_to_horizon_px_by_column': reach, 'ok': not empty and not near_gap}


# ---------------------------------------------------------------- build + browser
def _serve():
    if LIVE:
        yield LIVE; return
    spec = importlib.util.spec_from_file_location('inject', THEME / 'inject.py')
    inj = importlib.util.module_from_spec(spec); spec.loader.exec_module(inj)
    tmp = Path(tempfile.mkdtemp(prefix='hwy-qa-'))
    vers = inj.copy_assets(tmp); inj.sync_pilot(tmp, vers)
    (tmp / 'index.html').write_text('<!doctype html><title>Explore Code</title><p>hub</p>')
    (tmp / 'favicon.ico').write_bytes(b'')
    (tmp / 'theme' / 'play-index.json').write_text('{}')
    lidar_fixture(tmp)

    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(H, directory=str(tmp)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{srv.server_address[1]}/pilot/index.html' + ('?offline=1' if OFFLINE else '')
    srv.shutdown(); shutil.rmtree(tmp, ignore_errors=True)


@pytest.fixture(scope='session')
def base_url():
    yield from _serve()


def launch(p):
    ch = sorted(Path('/opt/pw-browsers').glob('chromium-*/chrome-linux64/chrome'))
    kw = {'executable_path': str(ch[0])} if ch else {}
    if not OFFLINE and os.environ.get('HTTPS_PROXY'):
        kw['proxy'] = {'server': os.environ['HTTPS_PROXY'], 'bypass': '127.0.0.1,localhost'}
    return p.chromium.launch(**kw)


@pytest.fixture(scope='session')
def browser():
    with sync_playwright() as p:
        b = launch(p)
        yield b
        b.close()
    OUT.write_text(json.dumps(RESULTS, indent=1, default=str))


GA_MIRROR = Path(os.environ.get('GA_MIRROR', '/home/claude/gridatlas'))   # local GridAtlas checkout: the sandbox proxy blocks ventusltd.github.io
MIME = {'.geojson': 'application/geo+json', '.json': 'application/json', '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.png': 'image/png', '.csv': 'text/csv'}


def mirror_route(route):
    from urllib.parse import urlsplit, unquote
    rel = unquote(urlsplit(route.request.url).path.split('/gridatlas/', 1)[-1])
    f = (GA_MIRROR / rel).resolve()
    if rel.endswith('/') or not rel: f = f / 'index.html'
    if str(f).startswith(str(GA_MIRROR.resolve())) and f.is_file():
        route.fulfill(status=200, body=f.read_bytes(), headers={'content-type': MIME.get(f.suffix, 'application/octet-stream'), 'access-control-allow-origin': '*'})
    else:
        route.fulfill(status=404, body='not in local mirror', headers={'access-control-allow-origin': '*'})


def new_view(browser, url, w, h):
    v = V2.View(browser, url, w, h)
    v.errors = []
    if not LIVE and GA_MIRROR.exists():
        v.ctx.route('https://ventusltd.github.io/gridatlas/**', mirror_route)
    return v


def open_page(v, url=None):
    if v.pg: v.pg.close()
    v.pg = v.ctx.new_page()
    v.pg.on('pageerror', lambda e: v.errors.append(str(e)[:200]))
    v.pg.goto(url or v.url, wait_until='load')
    try:
        v.pg.wait_for_function("window.PILOT && PILOT.modules && PILOT.modules().length >= 3", timeout=SETTLE * 3)
    except Exception:
        pass
    v.pg.wait_for_timeout(SETTLE // 2)
    return v.census()


def rest_census(v):
    """rest census twice 4 s apart (drops transient toasts)"""
    v.pg.wait_for_timeout(4000)
    return v.census()


def btn_key(c):
    """a stable name for a control: HUD tap targets by element (their text is live numbers), others by name without digits"""
    if c['inHud']: return 'hud:' + c['sel']
    m = re.match(r'^\s*([A-Z]{2,5})\s*:', c['name'] or c['text'] or '')
    if m: return 'cat:' + m.group(1)
    return re.sub(r'\d+', '', V2.norm(c['name'] or c['text']))


def btn_names(census, vw):
    return sorted({btn_key(c) for c in census['controls']
                   if V2.is_buttonlike(c) and not V2.is_flight(c, vw) and not c['inTicker'] and not c['inCredit']
                   and not c['inSheet'] and not (c['href'] and c['inCredit'])} - {''})


def find_cat(census, rx, desktop):
    cats, _ = V2.bottom_row(census['controls'], census['vw'], census['vh'], desktop)
    return next((c for c in cats if re.search(rx, c['name'] or c['text'], re.I)), None), cats


def open_sheet(v, census, rx, desktop):
    cat, cats = find_cat(census, rx, desktop)
    if not cat: return None, [], cats
    after = v.click(cat['qa'], 800)
    rest_q = {c['qa'] for c in census['controls']}
    return cat, [x for x in after['controls'] if x['qa'] not in rest_q], cats


def close_sheets(v):
    v.pg.keyboard.press('Escape'); v.pg.wait_for_timeout(400)
    c = v.census()
    if c['sheets']:
        cl = next((x for x in c['controls'] if V2.is_close(x)), None)
        if cl: c = v.click(cl['qa'], 400)
    return c


def highway_on(v, desktop):
    """turn Highway on the way the owner would (VIEW sheet toggle); fall back to URL / API and say so"""
    rest = v.census()
    cat, new, _ = open_sheet(v, rest, r'^view\b', desktop)
    sw = next((x for x in new if HWY.search(V2.label(x))), None)
    info = {'view_category': bool(cat), 'view_items': [V2.label(x)[:40] for x in new][:30], 'toggle': sw and V2.label(sw)}
    if sw:
        v.click(sw['qa'], 900)
        close_sheets(v)
        st = v.pg.evaluate(STATE)
        if st['on']:
            info.update(method='VIEW toggle', state=st); return info
    else:
        close_sheets(v)
    for js in ("() => { const h = (window.PILOT && PILOT.highway) || (window.gridatlas && gridatlas.highway); if (!h) return 0;"
               " if (typeof h === 'function') { h(true); return 1; } for (const k of ['on','enable','start','set','toggle']) if (typeof h[k] === 'function') { h[k](true); return 2; } return 0; }",
               "() => { try { return PILOT.setMode('highway') === 'highway' ? 3 : 0; } catch (e) { return 0; } }"):
        try:
            if v.pg.evaluate(js):
                v.pg.wait_for_timeout(800)
                st = v.pg.evaluate(STATE)
                if st['on']:
                    info.update(method='JS API fallback', state=st); return info
        except Exception:
            pass
    info.update(method=None, state=v.pg.evaluate(STATE))
    return info


def layer_check(snap):
    vis = [l for l in snap['layers'] if l['visible']]
    def has(rx, rx_not=None):
        return [l['id'] for l in vis if re.search(rx, l['id'] + ' ' + l['title'], re.I) and not (rx_not and re.search(rx_not, l['id'] + ' ' + l['title'], re.I))]
    return {'lines': has(r'^(grid|dark-grid|highway[-\w]*)\b.*(line|kv|voltage|glow)|lines? .*kv|kv .*lines?|transmission'),
            'substations': has(r'substation|grid-subs|node', r'ukpn|secondar|find substations'),
            'ukpn': has(r'ukpn|secondar'), 'repd': has(r'\brepd\b|renewable'),
            'glow': has(r'glow|voltage')}


def ops_of(snap, rx, rx_not=None):
    return sum(l['ops'] for l in snap['layers'] if l['visible'] and re.search(rx, l['id'] + ' ' + l['title'], re.I)
               and not (rx_not and re.search(rx_not, l['id'] + ' ' + l['title'], re.I)))


def shot(v, name):
    SHOTS.mkdir(parents=True, exist_ok=True)
    try:
        v.pg.screenshot(path=str(SHOTS / f'{v.w}x{v.h}-{name}.png'))
    except Exception:
        pass


def wait_still(pg, tries=20):
    for _ in range(tries):
        a = pg.evaluate("() => PILOT.camLL()"); pg.wait_for_timeout(300); b = pg.evaluate("() => PILOT.camLL()")
        if abs(a['alt'] - b['alt']) < 2 and km(a['lat'], a['lon'], b['lat'], b['lon']) < 0.01: return b
    return b


def height_view(v, name):
    """state at the current height: canvas shot, darkness, wireframe cells, layers, label, UI shot"""
    pg = v.pg
    wait_still(pg); pg.wait_for_timeout(2500 if not OFFLINE else 800)
    snap = pg.evaluate(LAYERS, 1500)
    hz = pg.evaluate(HORIZON)
    png = canvas_png(pg)
    SHOTS.mkdir(parents=True, exist_ok=True)
    (SHOTS / f'{v.w}x{v.h}-{name}-canvas.png').write_bytes(png)
    shot(v, name)
    return {'cam': snap['cam'], 'lod': snap['view'] and snap['view']['lod'], 'layers': snap['layers'],
            'lum': luminance_stats(png), 'wire': wire_cells(png, hz) if hz else {'ok': None, 'note': 'no view'},
            'horizon': hz, 'label': pg.evaluate(LABEL), 'gb': pg.evaluate(GBFIT, GB_POINTS)}


def zoom_national(v, desktop):
    """the owner's 'zoom out to the whole transmission network': a VIEW/GO command, else climb (E key / rail)"""
    pg = v.pg; how = None
    rx = r'whole (gb|network|grid)|national|zoom out|all of gb|transmission network|overview|\bgb\b'
    for cat_rx in (r'^view\b', r'^go\b'):
        c0 = close_sheets(v)
        cat, new, _ = open_sheet(v, c0, cat_rx, desktop)
        cmd = next((x for x in new if re.search(rx, V2.label(x), re.I) and V2.is_buttonlike(x) and not x['href']), None)
        if cmd:
            v.click(cmd['qa'], 600); close_sheets(v); how = f'{cat and (cat["name"] or cat["text"])} > {V2.label(cmd)[:40]}'
            break
        close_sheets(v)
    if not how:
        pg.mouse.click(v.w / 2, v.h / 3)
        pg.keyboard.down('e'); pg.wait_for_timeout(12000); pg.keyboard.up('e'); how = 'hold E 12 s (no national command found)'
        if pg.evaluate("() => PILOT.camLL().alt") < 100000 and pg.evaluate("() => !!(window.gridatlas && gridatlas.navigate)"):
            pg.evaluate("() => { const c = PILOT.camLL(); return gridatlas.navigate({ lat: 54.2, lon: -2.5 }, { alt: 900000, speed: 'hyper' }).then(() => 1, () => 0); }")
            how += '; then API navigate alt 900 km (shots only, not an owner route)'
    peak = 0
    for _ in range(40):
        c = pg.evaluate("() => PILOT.camLL()"); peak = max(peak, c['alt']); pg.wait_for_timeout(500)
        c2 = pg.evaluate("() => PILOT.camLL()")
        if abs(c2['alt'] - c['alt']) < 50 and c2['alt'] > 50000: break
    return how, peak


# ---------------------------------------------------------------- addendum 1 helpers
LSITE = (51.3330, 0.9130)        # synthetic LiDAR fixture square (FIXTURE, flat 50 m, not real data), as lane ARRIVAL
LSITE_B = (51.3400, 0.9230)      # ~1 km away, same square
GPS_AT = (52.2053, 0.1218)       # mocked device position (Cambridge)


def _txy(lat, lon, z):
    n = 2 ** z; r = math.radians(lat)
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n


def _ll(x, y, z):
    n = 2 ** z
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n)))), x / n * 360 - 180


def lidar_fixture(root):
    val = 50 + 32768
    a = Image.new('RGBA', (256, 256), (int(val) // 256, int(val) % 256, 0, 255))
    b = io.BytesIO(); a.save(b, 'PNG'); png = b.getvalue()
    tx, ty = _txy(*LSITE, 16); cx, cy = int(tx), int(ty)
    tiles = {}
    for y in range(cy - 6, cy + 7):
        for x in range(cx - 6, cx + 7):
            f = root / 'lidar' / 'fx' / '16' / str(x) / f'{y}.png'
            f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(png); tiles[f'16/{x}/{y}'] = len(png)
    n_, w_ = _ll(cx - 6, cy - 6, 16); s_, e_ = _ll(cx + 7, cy + 7, 16)
    idx = {'schema': 'cosmic.lidar-index.v1', 'generated_utc': 'fixture', 'squares': [{
        'id': 'FX', 'bbox': [w_, s_, e_, n_], 'zooms': [16], 'encoding': 'terrarium', 'format': 'png',
        'tiles_url': 'fx/{z}/{x}/{y}.png', 'tiles': tiles,
        'stats': {'16': {'count': len(tiles), 'bytes_total': len(png) * len(tiles), 'bytes_mean': len(png)}},
        'licence': 'OGL-3.0', 'source': {'source': 'FIXTURE (synthetic flat 50 m, not real data)'}}]}
    (root / 'lidar' / 'index.json').write_text(json.dumps(idx))


GEO_SPY = r"""
(() => { window.__geo = { calls: 0, first: null, perm: 0 };
  const G = navigator.geolocation;
  if (G) for (const m of ['getCurrentPosition', 'watchPosition']) { const o = G[m].bind(G);
    G[m] = function () { __geo.calls++; if (__geo.first == null) __geo.first = Math.round(performance.now()); return o.apply(null, arguments); }; }
  if (navigator.permissions && navigator.permissions.query) { const q = navigator.permissions.query.bind(navigator.permissions);
    navigator.permissions.query = function (d) { if (d && d.name === 'geolocation') __geo.perm++; return q(d); }; }
})();
"""

VTEXT = r"""
(rx) => { const re = new RegExp(rx, 'i'), vw = innerWidth, vh = innerHeight, out = [];
  const shown = el => { const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return false;
    for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity < 0.2 || e.hidden) return false; }
    return r.right > 0 && r.bottom > 0 && r.left < vw && r.top < vh; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { const t = n.textContent.replace(/\s+/g, ' ').trim(); if (t && re.test(t) && n.parentElement && shown(n.parentElement)) out.push(t.slice(0, 120)); }
  for (const e of document.querySelectorAll('[aria-label]')) { const t = e.getAttribute('aria-label'); if (re.test(t) && shown(e)) out.push('[aria] ' + t.slice(0, 100)); }
  return [...new Set(out)]; }
"""

WATCH = r"""
async (ms) => { const out = [], t0 = performance.now(), re = /lidar/i;
  const shown = el => { const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return false;
    for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity < 0.2 || e.hidden) return false; } return true; };
  while (performance.now() - t0 < ms) {
    const txt = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { const t = n.textContent.replace(/\s+/g, ' ').trim(); if (t && re.test(t) && n.parentElement && shown(n.parentElement)) txt.push(t.slice(0, 80)); }
    out.push({ t: Math.round(performance.now() - t0), txt: [...new Set(txt)].slice(0, 4) });
    await new Promise(r => setTimeout(r, 200)); }
  return out; }
"""

SKIP = r"""
() => { const shown = el => { const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return false;
    for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity < 0.2 || e.hidden) return false; } return true; };
  const bs = [...document.querySelectorAll('button,[role=button],a[href]')].filter(shown).filter(b => {
    const l = ((b.getAttribute('aria-label') || '') + ' ' + b.textContent).replace(/\s+/g, ' ');
    let ctx = ''; for (let e = b; e && e !== document.body && ctx.length < 400; e = e.parentElement) ctx = e.textContent;
    return /skip|cancel|load now|now|not now|stop/i.test(l) && /lidar/i.test(l + ' ' + ctx); });
  const names = bs.map(b => ((b.getAttribute('aria-label') || b.textContent) || '').replace(/\s+/g, ' ').trim().slice(0, 40));
  return names; }
"""

CD = re.compile(r'lidar\D{0,20}?([1-5])\b|([1-5])\s*(s|…|\.\.\.)\D{0,20}lidar', re.I)


def countdown_digits(watch):
    seq = []
    for smp in watch:
        for t in smp['txt']:
            m = CD.search(t)
            if m: seq.append((smp['t'], int(m.group(1) or m.group(2)))); break
    return seq


def lidar_tiles(v, t0, t1):
    return [u for t, u in v.reqs if t0 <= t <= t1 and '/lidar/' in u and not u.endswith('index.json')]


def lidar_probe(v, nav):
    """owner addendum: 5 s countdown after arrival before LiDAR loads; moving on cancels it; skip/cancel exists"""
    pg, out = v.pg, {}
    T = lambda: round(time.time() - v._t0, 2)
    r1 = nav({'lat': LSITE[0], 'lon': LSITE[1]}); a1 = T()
    w1 = pg.evaluate(WATCH, 2400)
    out['arrive1'] = {'err': r1.get('err'), 'countdown': countdown_digits(w1), 'texts': sorted({t for s_ in w1 for t in s_['txt']})[:6]}
    out['skip_controls'] = pg.evaluate(SKIP)
    r2 = nav(A); a2 = T()                         # move on before the countdown ends
    pg.wait_for_timeout(6000)
    out['moved_on'] = {'err': r2.get('err'), 'tiles_for_site_after_leaving': len(lidar_tiles(v, a1, T()))}
    r3 = nav({'lat': LSITE_B[0], 'lon': LSITE_B[1]}); a3 = T()
    w3 = pg.evaluate(WATCH, 1200)
    sk = pg.evaluate(SKIP)
    clicked = None
    if sk:
        clicked = pg.evaluate("""(name) => { const b = [...document.querySelectorAll('button,[role=button],a[href]')].find(b => ((b.getAttribute('aria-label') || b.textContent) || '').replace(/\\s+/g, ' ').trim().startsWith(name)); if (b) { b.click(); return true; } return false; }""", sk[0])
    ks = T()
    w4 = pg.evaluate(WATCH, 2000)
    out['skip'] = {'controls': sk, 'clicked': clicked, 'before': countdown_digits(w3), 'after_skip': countdown_digits(w4)[-3:],
                   'tiles_within_3s_of_skip': len(lidar_tiles(v, ks, ks + 3))}
    r5 = nav({'lat': LSITE[0], 'lon': LSITE[1]}); a5 = T()
    w5 = pg.evaluate(WATCH, 9000)
    out['full'] = {'countdown': countdown_digits(w5), 'tiles_before_4.5s': len(lidar_tiles(v, a5, a5 + 4.5)),
                   'tiles_4.5_to_9s': len(lidar_tiles(v, a5 + 4.5, a5 + 9.5)), 'texts_end': w5[-1]['txt'] if w5 else []}
    out['tiles_total'] = len(lidar_tiles(v, 0, 1e9))
    return out


def find_control(v, rx, cats=(r'^go\b', r'^more\b', r'^view\b')):
    desk = v.w >= 900
    for cat_rx in cats:
        c0 = close_sheets(v); cat, new, _ = open_sheet(v, c0, cat_rx, desk)
        hit = next((x for x in new if re.search(rx, V2.label(x), re.I) and not x['href']), None)
        if hit: return hit, (cat['name'] or cat['text']) if cat else cat_rx
    close_sheets(v)
    return None, None


def gps_probe(v, desk):
    pg, out = v.pg, {}
    out['calls_before_tap'] = pg.evaluate("() => window.__geo && __geo.calls")
    if desk:
        v.ctx.grant_permissions(['geolocation']); v.ctx.set_geolocation({'latitude': GPS_AT[0], 'longitude': GPS_AT[1], 'accuracy': 20})
    ctl, where = find_control(v, r'my location|you are here|locate me|\bgps\b|fly to me|current location|my position')
    out['control'] = ctl and f'{where} > {V2.label(ctl)[:50]}'
    if not ctl: return out
    v.click(ctl['qa'], 600)
    if desk:
        c = None
        for _ in range(40):
            c = pg.evaluate("() => PILOT.camLL()")
            if km(c['lat'], c['lon'], *GPS_AT) < 5: break
            pg.wait_for_timeout(400)
        wait_still(pg)
        c = pg.evaluate("() => PILOT.camLL()")
        out['granted'] = {'cam_km_from_device': round(km(c['lat'], c['lon'], *GPS_AT), 2),
                          'you_are_here': pg.evaluate(VTEXT, r'you are here|your location|accuracy|±\s*\d+\s*m'),
                          'follow': pg.evaluate(VTEXT, r'follow') + [V2.label(x) for x in v.census()['controls'] if re.search(r'follow', V2.label(x), re.I)]}
        if not out['granted']['follow']:
            f, w_ = find_control(v, r'follow')
            out['granted']['follow'] = [f'{w_} > {V2.label(f)}'] if f else []
        close_sheets(v)
        v.ctx.clear_permissions()
    else:
        pg.wait_for_timeout(2500)
        out['denied'] = {'texts': pg.evaluate(VTEXT, r'location unknown|location (is )?unavailable|permission|denied')}
        close_sheets(v)
    out['calls_after_tap'] = pg.evaluate("() => window.__geo && __geo.calls")
    return out


COMPASS = r"""
() => { const vw = innerWidth, vh = innerHeight;
  const shown = el => { const r = el.getBoundingClientRect(); if (r.width < 8 || r.height < 8) return false;
    for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity < 0.2 || e.hidden) return false; }
    return r.right > 0 && r.bottom > 0 && r.left < vw && r.top < vh; };
  const els = [...document.querySelectorAll('[aria-label*="compass" i],[class*="compass" i],[id*="compass" i],[data-compass]')].filter(shown)
     .filter((e, i, a) => !a.some(o => o !== e && o.contains(e)));
  const sig = e => [e, ...e.querySelectorAll('*')].slice(0, 80).map(x => getComputedStyle(x).transform + '|' + (x.getAttribute && (x.getAttribute('transform') || '')) + '|' + (x.children.length ? '' : x.textContent.trim())).join(';');
  return els.map(e => { const r = e.getBoundingClientRect(); return { sel: e.id ? '#' + e.id : e.tagName.toLowerCase() + '.' + String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className).split(' ')[0],
    label: e.getAttribute('aria-label') || '', x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), sig: sig(e) }; }); }
"""


def theme_provenance():
    """addendum: SatNav compass/orientation and GPS code vendored verbatim from GridAtlas with repo@sha"""
    js = {f.name: f.read_text(errors='ignore') for f in THEME.glob('*.js')}
    sha = re.compile(r'gridatlas@[0-9a-f]{7,40}', re.I)
    comp = [n for n, t in js.items() if re.search(r'unified-satnav-dock|satnav[-\w]*(compass|orientation|camera)', t, re.I) and sha.search(t)]
    gps = [n for n, t in js.items() if 'watchPosition' in t]
    gps_prov = [n for n in gps if re.search(r'satnav', js[n], re.I) and sha.search(js[n])]
    on_load = [n for n in gps if re.search(r"^(?!.*(click|tap|addEventListener|function)).*navigator\.geolocation\.(watchPosition|getCurrentPosition)", js[n], re.M)]
    return {'compass_vendored_in': comp, 'watchPosition_in': gps, 'gps_vendored_with_sha_in': gps_prov,
            'compass_shas': sorted({m for n in comp for m in sha.findall(js[n])})[:4], 'gps_shas': sorted({m for n in gps_prov for m in sha.findall(js[n])})[:4]}


def compass_probe(v):
    pg = v.pg
    before = pg.evaluate(COMPASS)
    pg.evaluate("() => { PILOT.stop && PILOT.stop(); PILOT.cam.yaw += 1.2; }"); pg.wait_for_timeout(700)
    after = pg.evaluate(COMPASS)
    pg.evaluate("() => { PILOT.cam.yaw -= 1.2; }")
    turned = [b['sel'] for b in before for a in after if a['sel'] == b['sel'] and a['sig'] != b['sig']]
    return {'elements': [{k: b[k] for k in ('sel', 'label', 'x', 'y', 'w', 'h')} for b in before], 'turns_with_heading': turned, 'static': theme_provenance()}


def offline_probe(v, nav, url, desk):
    """'Make available offline': size before download, progress, remove, service worker + Cache Storage, and
    navigate/hyperjump between cached points with the network off (also a reload with the network off)"""
    pg, out = v.pg, {}
    nav(A); wait_still(pg)
    ctl, where = find_control(v, r'make available offline|available offline|offline copy|save for offline|download for offline', (r'^more\b', r'^go\b'))
    out['entry'] = ctl and f'{where} > {V2.label(ctl)[:60]}'
    if not ctl: return out
    after = v.click(ctl['qa'], 1500)
    out['size_text'] = pg.evaluate(VTEXT, r'\b\d+(\.\d+)?\s*(KB|MB|GB)\b|size[: ]+unknown|unknown \(not downloaded\)')[:6]
    out['panel_controls'] = [V2.label(x)[:50] for x in after['controls'] if x['inSheet'] or re.search(r'offline|download|remove|region|km', V2.label(x), re.I)][:20]
    go = next((x for x in after['controls'] if re.search(r'^(make available offline|download|save)', (x['name'] or x['text']).strip(), re.I) and x['qa'] != ctl['qa']), None) \
        or next((x for x in after['controls'] if re.search(r'make available offline', V2.label(x), re.I)), None)
    out['go_button'] = go and V2.label(go)[:50]
    prog = []
    if go:
        v.click(go['qa'], 500)
        for i in range(75):            # up to ~150 s
            t = pg.evaluate(VTEXT, r'\d+\s*%|\d+\s*(of|/)\s*\d+|saved for offline|downloading|could not|failed|error')
            if t and (not prog or prog[-1] != t[:2]): prog.append(t[:2])
            if any(re.search(r'saved for offline', x, re.I) for x in t): break
            pg.wait_for_timeout(2000)
    out['progress_seen'] = prog[:12]
    out['saved'] = any(re.search(r'saved for offline', x, re.I) for p_ in prog for x in p_)
    out['remove_control'] = [V2.label(x)[:40] for x in v.census()['controls'] if re.search(r'remove|delete offline|clear offline', V2.label(x), re.I)]
    out['sw'] = pg.evaluate("async () => { const r = navigator.serviceWorker ? await navigator.serviceWorker.getRegistrations() : []; return { regs: r.map(x => x.scope), controller: !!(navigator.serviceWorker && navigator.serviceWorker.controller) }; }")
    out['caches'] = pg.evaluate("async () => { if (!window.caches) return null; const ks = await caches.keys(); const o = {}; for (const k of ks) o[k] = (await (await caches.open(k)).keys()).length; return o; }")
    close_sheets(v)
    if out['saved']:
        v.ctx.set_offline(True)
        try:
            out['offline_hop'] = {k: x for k, x in nav(HOP).items() if k in ('ms', 'err', 'code')}
            out['offline_back'] = {k: x for k, x in nav(A).items() if k in ('ms', 'err', 'code')}
            pg2 = v.ctx.new_page(); e2 = []
            pg2.on('pageerror', lambda e: e2.append(str(e)[:160]))
            try:
                pg2.goto(url, wait_until='load', timeout=30000)
                pg2.wait_for_function("window.PILOT && window.gridatlas && gridatlas.navigate", timeout=30000)
                pg2.wait_for_timeout(3000)
                r = pg2.evaluate(NAV, [HOP, {'speed': 'hyper'}, 30000])
                out['offline_reload'] = {'loaded': True, 'nav_err': r.get('err'), 'ms': r.get('ms'), 'errors': e2[:4]}
            except Exception as e:
                out['offline_reload'] = {'loaded': False, 'why': str(e)[:200]}
            pg2.close()
        finally:
            v.ctx.set_offline(False)
    return out


SCEN = {}


def scenario(browser, url, w, h):
    key = (w, h)
    if key in SCEN: return SCEN[key]
    desk = w >= 900
    v = new_view(browser, url, w, h); out = {'errors': v.errors}
    v.ctx.add_init_script(GEO_SPY)
    v.reqs = []; t_start = time.time(); v._t0 = t_start
    v.ctx.on('request', lambda r: v.reqs.append((round(time.time() - t_start, 2), r.url)))
    open_page(v); rest0 = rest_census(v); out['rest_default'] = rest0
    out['default_state'] = v.pg.evaluate(STATE)
    out['geo_calls_on_load'] = v.pg.evaluate("() => window.__geo ? __geo.calls : null")
    shot(v, 'rest-default')
    # GO sheet: jump to node, my location, offline entries
    _, go_new, cats = open_sheet(v, rest0, r'^go\b', desk)
    out['cats_default'] = [c['name'] or c['text'] for c in cats]
    out['go_items'] = [V2.label(x)[:50] for x in go_new][:40]
    out['go_jump'] = [V2.label(x)[:50] for x in go_new if re.search(r'node|jump|highway|substation|postcode|grid ref', V2.label(x), re.I)
                      or x['tag'] in ('input', 'textarea')]
    close_sheets(v)
    c0 = v.census(); _, view_new, _ = open_sheet(v, c0, r'^view\b', desk)
    out['view_items_default'] = [V2.label(x)[:50] for x in view_new][:40]
    close_sheets(v)
    c0 = v.census(); _, more_new, _ = open_sheet(v, c0, r'^more\b', desk)
    out['more_items'] = [V2.label(x)[:50] for x in more_new][:40]
    close_sheets(v)
    if out['default_state']['on']:
        out['enable'] = {'method': 'default', 'state': out['default_state'], 'view_items': out['view_items_default']}
        rest_on = rest0
    else:
        out['enable'] = highway_on(v, desk)
        rest_on = rest_census(v)
    out['rest_on'] = rest_on
    out['cats_on'] = [c['name'] or c['text'] for c in V2.bottom_row(rest_on['controls'], rest_on['vw'], rest_on['vh'], desk)[0]]
    shot(v, 'rest-highway-on')
    v.pg.evaluate(PROBE)
    api = v.pg.evaluate("() => ({ g: typeof (window.gridatlas && gridatlas.navigate), p: typeof (window.PILOT && PILOT.gridatlas && PILOT.gridatlas.navigate),"
                        " n: typeof (window.node && node.gridatlas && node.gridatlas.navigate), same: !!(window.gridatlas && window.PILOT && PILOT.gridatlas && PILOT.gridatlas.navigate === gridatlas.navigate),"
                        " keys: window.gridatlas ? Object.keys(gridatlas) : [] })")
    out['api'] = api
    nav = lambda t, o=None, tmo=30000: v.pg.evaluate(NAV, [t, o or {'speed': 'hyper'}, tmo])
    if api['g'] != 'function':      # still measure the views: place the camera with the core
        place = lambda p, alt=230, pitch=None: v.pg.evaluate("([p, a, pi]) => PILOT.flyTo(p.lat, p.lon, { alt: a, pitch: pi, instant: true }).then(() => 1, () => 0)", [p, alt, pitch])
    else:
        place = None
    # street level, London
    out['navA'] = nav(A) if not place else (place(A), {'err': 'no navigate; placed by PILOT.flyTo'})[1]
    out['street'] = height_view(v, 'street')
    out['compass'] = compass_probe(v)
    out['gps'] = gps_probe(v, desk)
    if desk and not place:
        out['lidar'] = lidar_probe(v, nav)
        out['offline'] = offline_probe(v, nav, url, desk)
    if desk:
        out['hop'] = nav(HOP) if not place else None
        out['navB'] = nav(B) if not place else None
        out['navB_back'] = nav(A, {'speed': 'fast'}) if not place else None
        if not place:
            out['nav_name'] = nm = nav('Drax')
            if nm.get('code') == 'AMBIGUOUS' and nm.get('candidates'):
                out['nav_name_pick'] = nm = nav(nm['candidates'][0]['id'])
            rid = nm.get('rec', {}).get('id') if isinstance(nm.get('rec'), dict) else None
            out['nav_id'] = nav(rid) if rid else {'err': 'name lookup gave no record id'}
            out['step_next'] = v.pg.evaluate(STEP, [1, {'speed': 'hyper'}, 20000])
            out['step_prev'] = v.pg.evaluate(STEP, [-1, {'speed': 'hyper'}, 20000])
            out['nav_gridref'] = nav(GRIDREF[0])
            out['nav_postcode'] = nav(POSTCODE[0]) if not OFFLINE else {'err': 'offline: skipped'}
            out['nav_bad'] = nav('zzqq-no-such-node-999', {'speed': 'hyper'}, 12000)
            out['nav_opts'] = {s: nav(A if i % 2 else HOP, {'speed': s, 'via': via}) for i, (s, via) in enumerate((('fast', 'arc'), ('normal', 'arc'), ('hyper', 'network')))}
            out['nextprev_api'] = v.pg.evaluate("() => { const g = window.gridatlas || {}, P = window.PILOT || {}; return ['step','next','prev','previous','nextNode','prevNode','neighbours','neighbors','along']"
                                                ".filter(k => typeof g[k] === 'function' || (P.gridatlas && typeof P.gridatlas[k] === 'function') || (P.highway && typeof P.highway[k] === 'function')); }")
        # hand-off: at B
        if not place: nav(B)
        else: place(B)
        wait_still(v.pg)
        out['links_at_B'] = v.pg.evaluate(LINKS)
        out['cam_at_B'] = v.pg.evaluate("() => PILOT.camLL()")
    # mid-air over B (or A on phone)
    tgt = B if desk else A
    v.pg.evaluate("([p]) => PILOT.flyTo(p.lat, p.lon, { alt: 4000, dist: 9000, pitch: -0.32, instant: true }).then(() => 1, () => 0)", [tgt])
    out['mid'] = height_view(v, 'midair')
    how, peak = zoom_national(v, desk)
    out['national_how'], out['national_peak_alt'] = how, peak
    out['national'] = height_view(v, 'national')
    # next/previous controls in the sheets (owner route); reported with the API
    nx = []
    for cat_rx in (r'^go\b', r'^view\b'):
        c0 = close_sheets(v); _, new, _ = open_sheet(v, c0, cat_rx, desk)
        nx += [V2.label(x)[:40] for x in new if re.search(r'next|prev', V2.label(x), re.I) and re.search(r'node|substation|highway|›|‹|→|←|along', V2.label(x), re.I)]
        if cat_rx == r'^view\b':
            out['view_items_on'] = [V2.label(x)[:40] for x in new][:40]
    close_sheets(v)
    out['nextprev_ui'] = nx
    # reverse hand-off: open Drone View with the GridAtlas link's parameters
    if desk:
        cands = []
        for a in out['links_at_B']['anchors'] + [{'href': x, 'text': k} for k, x in out['links_at_B']['api'].items() if isinstance(x, str) and x.startswith('http')]:
            la, lo, pr = params_latlon(a['href'])
            if la is not None:
                cands.append({**a, 'lat': la, 'lon': lo, 'km_to_B': round(km(la, lo, B['lat'], B['lon']), 2), 'params': pr})
        cands.sort(key=lambda c: c['km_to_B'])
        out['handoff_candidates'] = cands[:6]
        if cands and cands[0]['km_to_B'] <= 3:
            from urllib.parse import urlsplit
            u = urlsplit(cands[0]['href'])
            base = url.split('#')[0]
            q = u.query + (('&' if u.query else '') + u.fragment.lstrip('#/') if u.fragment and '=' in u.fragment else '')
            back = base + ('&' if '?' in base else '?') + q
            pg2 = v.ctx.new_page(); errs2 = []
            pg2.on('pageerror', lambda e: errs2.append(str(e)[:200]))
            pg2.goto(back, wait_until='load')
            try:
                pg2.wait_for_function("window.PILOT && PILOT.camLL", timeout=SETTLE * 3)
            except Exception:
                pass
            pg2.wait_for_timeout(SETTLE)
            c = None
            for _ in range(30):
                c = pg2.evaluate("() => PILOT.camLL()"); pg2.wait_for_timeout(400)
                c2 = pg2.evaluate("() => PILOT.camLL()")
                if km(c['lat'], c['lon'], c2['lat'], c2['lon']) < 0.01 and abs(c['alt'] - c2['alt']) < 2: break
            out['reverse'] = {'url': back, 'cam': c, 'km_to_link_place': round(km(c['lat'], c['lon'], cands[0]['lat'], cands[0]['lon']), 2),
                              'highway_state': pg2.evaluate(STATE), 'errors': errs2}
            pg2.close()
    v.ctx.close()
    SCEN[key] = out
    return out


@pytest.fixture(params=SIZES, ids=IDS)
def sc(request, browser, base_url):
    w, h = request.param
    s = scenario(browser, base_url, w, h)
    s['_size'] = f'{w}x{h}'; s['_w'] = w
    return s


def record(rule, size, ok, detail):
    RESULTS.setdefault(rule, {})[size] = {'pass': bool(ok), 'detail': detail}
    assert ok, f'{rule} @ {size}: {json.dumps(detail, default=str)[:1800]}'


def desktop_only(sc):
    if sc['_w'] < 900: pytest.skip('API / timing / hand-off measured once, at 1366x768')


# ---------------------------------------------------------------- H0 Highway is the default (addendum 1)
def test_h0_highway_default(sc):
    st = sc['default_state']; items = sc['view_items_default']
    sat = any(re.search(r'satellite|\bsat\b', x, re.I) for x in items)
    street = any(re.search(r'street', x, re.I) for x in items)
    record('H0 Grid Highway is the default view; satellite/street stay in VIEW', sc['_size'], st['on'] and sat and street,
           {'highway_on_at_load': st['on'], 'state': st, 'view_items': items, 'satellite_in_VIEW': sat, 'street_in_VIEW': street,
            'how_highway_was_reached': sc['enable'].get('method')})


# ---------------------------------------------------------------- H1 dark + all layers on
def test_h1_dark_all_layers(sc):
    s = sc['street']; m = sc['mid']
    lc = layer_check({'layers': s['layers']})
    dark = all(x['lum']['mean'] <= 60 and x['lum']['median'] <= 40 for x in (s, m))
    groups = {k: bool(v) for k, v in lc.items()}
    draws = {'lines': ops_of({'layers': s['layers']}, r'^(grid|dark-grid|lines3d)$|highway.*line|kv lines?', r'ukpn|secondar|beacon'),
             'substations': ops_of({'layers': s['layers']}, r'grid-subs|substation|node|beacon', r'ukpn|secondar|find substations'),
             'ukpn': ops_of({'layers': s['layers']}, r'ukpn|secondar'), 'repd': ops_of({'layers': s['layers']}, r'repd')}
    need_draw = ('lines', 'substations') + (() if OFFLINE else ('ukpn',))
    ok = sc['enable'].get('state', {}).get('on') and dark and all(groups.values()) and all(draws[k] > 0 for k in need_draw)
    record('H1 dark with all grid layers on', sc['_size'], ok, {
        'luminance_street': s['lum'], 'luminance_midair': m['lum'], 'limits': 'mean<=60 median<=40 of 255',
        'visible_layer_groups': lc, 'draw_ops_street_1.5s': draws, 'must_draw': need_draw,
        'all_visible_layers': [l['id'] for l in s['layers'] if l['visible']]})


# ---------------------------------------------------------------- H2 wireframe to the horizon
def test_h2_wireframe_horizon(sc):
    res = {k: sc[k]['wire'] for k in ('street', 'mid', 'national')}
    alts = {k: round(sc[k]['cam']['alt']) for k in ('street', 'mid', 'national')}
    ok = all(r.get('ok') in (True, None) for r in res.values()) and any(r.get('ok') for r in res.values())
    record('H2 wireframe reaches the horizon (no hard edge, never disappears)', sc['_size'], ok, {
        'camera_alt_m': alts,
        **{k: {kk: r.get(kk) for kk in ('ok', 'top_px', 'flat_horizon_px', 'ground_h_px', 'empty_cells', 'gap_to_horizon_px_by_column', 'note')} for k, r in res.items()},
        'rule': 'every cell of 6 bands x 3 columns below the horizon has >=0.2% edge pixels; detail reaches within max(24px,10%) of the horizon in each third'})


# ---------------------------------------------------------------- H3 whole network
def test_h3_zoom_out_whole_network(sc):
    n = sc['national']; gb = n['gb'] or {}
    inside = {k: bool(v and v['inside']) for k, v in gb.items()}
    tx = ops_of({'layers': n['layers']}, r'^(grid|dark-grid|lines3d)$|highway.*line|kv lines?|transmission', r'ukpn|secondar')
    uk = ops_of({'layers': n['layers']}, r'ukpn|secondar')
    alt = n['cam']['alt']
    ok = alt >= 150000 and all(inside.values()) and tx > 0 and uk == 0 and 'not an owner route' not in (sc['national_how'] or '')
    record('H3 zoom out to the whole GB transmission network', sc['_size'], ok, {
        'how': sc['national_how'], 'alt_km': round(alt / 1000, 1), 'peak_alt_km': round(sc['national_peak_alt'] / 1000, 1),
        'gb_points_in_view': inside, 'gb_screen': gb, 'transmission_draw_ops': tx, 'ukpn_draw_ops_at_height': uk,
        'lod': n['lod'], 'rule': 'alt >= 150 km, the five GB extremity points on screen, lines drawing, UKPN not drawing'})


# ---------------------------------------------------------------- H4 fast A -> B
def test_h4_fast_jump(sc):
    desktop_only(sc)
    b, hop = sc.get('navB') or {}, sc.get('hop') or {}
    if b.get('err') and 'no window.gridatlas' in b['err']:
        record('H4 jump node A to B fast (arc, next/previous)', sc['_size'], False, {'navB': b}); return
    rec_ll = latlon_of(b.get('rec'))
    cam = b.get('cam') or {}
    dist_cam = km(cam.get('lat', 0), cam.get('lon', 0), B['lat'], B['lon']) if cam else None
    d_ab = km(A['lat'], A['lon'], B['lat'], B['lon'])
    start_end = max(sc['navA'].get('cam', {}).get('alt', 0) if isinstance(sc['navA'], dict) else 0, cam.get('alt', 0))
    arc = b.get('maxAlt', 0) > start_end + 1000
    scales = b.get('maxAlt', 0) > (hop.get('maxAlt', 0) or 0) * 1.5
    stp = [sc.get('step_next') or {}, sc.get('step_prev') or {}]
    step_ok = any(isinstance(x.get('rec'), dict) and latlon_of(x['rec']) and not x.get('err') for x in stp)
    nextprev = (bool(sc.get('nextprev_api')) and step_ok) or bool(sc.get('nextprev_ui')) and step_ok
    ok = (not b.get('err') and b.get('ms', 1e9) <= HYPER_MAX_S * 1000 and dist_cam is not None and dist_cam <= 5
          and arc and scales and b.get('distinct', 0) >= 5 and bool(nextprev))
    record('H4 jump node A to B fast (arc, next/previous)', sc['_size'], ok, {
        'A_to_B_km': round(d_ab, 1), 'hyper_s': b.get('ms') and round(b['ms'] / 1000, 2), 'limit_s': HYPER_MAX_S, 'err': b.get('err'),
        'arrival_cam_km_from_B': dist_cam and round(dist_cam, 2), 'record_latlon': rec_ll,
        'peak_alt_m_long': round(b.get('maxAlt', 0)), 'peak_alt_m_short_hop': round(hop.get('maxAlt', 0) or 0), 'hop_s': hop.get('ms') and round(hop['ms'] / 1000, 2),
        'arc_flight': arc, 'altitude_scales_with_distance': scales, 'distinct_positions_sampled': b.get('distinct'),
        'fast_back_s': (sc.get('navB_back') or {}).get('ms'), 'next_prev_api': sc.get('nextprev_api'), 'next_prev_controls': sc.get('nextprev_ui'),
        'step_from_name_node': [{k: x.get(k) for k in ('ms', 'err', 'code')} | {'to': (x.get('rec') or {}).get('name') if isinstance(x.get('rec'), dict) else None,
                                 'id': (x.get('rec') or {}).get('id') if isinstance(x.get('rec'), dict) else None} for x in stp]})


# ---------------------------------------------------------------- H5 navigate API contract
def test_h5_navigate_api(sc):
    desktop_only(sc)
    api = sc['api']
    if api['g'] != 'function':
        record('H5 gridatlas.navigate API contract', sc['_size'], False, {'api': api}); return
    def chk(r, la=None, lo=None, tol=5):
        if not isinstance(r, dict): return {'ok': False, 'why': 'not run'}
        ll = latlon_of(r.get('rec')); cam = r.get('cam') or {}
        near = None
        if la is not None:
            dr = km(ll[0], ll[1], la, lo) if ll else 1e9
            dc = km(cam['lat'], cam['lon'], la, lo) if cam else 1e9
            near = round(min(dr, dc), 2)
        ok = r.get('isPromise') and not r.get('err') and isinstance(r.get('rec'), dict) and bool(ll) and (near is None or near <= tol)
        return {'ok': bool(ok), 'ms': r.get('ms'), 'err': r.get('err'), 'km_off': near, 'rec_keys': sorted(r['rec'].keys())[:14] if isinstance(r.get('rec'), dict) else r.get('rec')}
    recA = sc['navA'].get('rec') if isinstance(sc['navA'].get('rec'), dict) else {}
    la_A = latlon_of(recA)
    checks = {
        'coords {lat,lon}': chk(sc['navA'], A['lat'], A['lon']),
        'node name "Drax"': chk(sc.get('nav_name_pick') or sc['nav_name'], B['lat'], B['lon'], tol=8),
        'node id (from the name record)': chk(sc['nav_id'], B['lat'], B['lon'], tol=8),
        'OS grid ref': chk(sc['nav_gridref'], GRIDREF[1], GRIDREF[2]),
    }
    if not OFFLINE:
        pc = chk(sc['nav_postcode'], POSTCODE[1], POSTCODE[2])
        if not pc['ok'] and (sc['nav_postcode'] or {}).get('code') == 'UNAVAILABLE':
            pc = {'ok': True, 'note': 'postcodes.io blocked by the sandbox proxy; rejected UNAVAILABLE (honest, contract 7)', 'err': sc['nav_postcode'].get('err')}
        checks['postcode'] = pc
    for k, r in sc['nav_opts'].items():
        checks[f'opts speed={k}'] = chk(r)
    bad = sc['nav_bad']
    bad_ok = bad.get('isPromise') and bad.get('err') not in (None, 'qa-timeout') or (bad.get('rec') in (None, {}) and bad.get('err') != 'qa-timeout' and not bad.get('threw'))
    alias = api['p'] == 'function' or api['n'] == 'function'
    ok = alias and all(c['ok'] for c in checks.values()) and bad_ok and not sc['errors']
    record('H5 gridatlas.navigate API contract', sc['_size'], ok, {
        'window.gridatlas.navigate': api['g'], 'PILOT.gridatlas.navigate': api['p'], 'node.gridatlas.navigate': api['n'],
        'alias_same_function': api['same'], 'gridatlas_keys': api['keys'], 'targets': checks,
        'nonsense_target': {'ok': bool(bad_ok), 'err': bad.get('err'), 'rec': bad.get('rec'), 'ms': bad.get('ms')},
        'name_lookup_raw': {k: (sc.get(k) or {}).get('code') or (sc.get(k) or {}).get('err') for k in ('nav_name', 'nav_name_pick')},
        'name_candidates': (sc.get('nav_name') or {}).get('candidates'),
        'record_A': recA, 'page_errors': sc['errors'][:6]})


# ---------------------------------------------------------------- H6 Pilot <-> GridAtlas hand-off
def gatlas_static():
    """the GridAtlas preview tree: navigate contract + a link back to Drone View (changed files only)"""
    import subprocess
    if not GATLAS_WT.exists(): return {'tree': None}
    try:
        files = subprocess.run(['git', '-C', str(GATLAS_WT), 'diff', '--name-only', 'HEAD'], capture_output=True, text=True, timeout=30).stdout.split()
        files += subprocess.run(['git', '-C', str(GATLAS_WT), 'ls-files', '--others', '--exclude-standard'], capture_output=True, text=True, timeout=30).stdout.split()
        base = subprocess.run(['git', '-C', str(GATLAS_WT), 'merge-base', 'HEAD', 'origin/main'], capture_output=True, text=True, timeout=30).stdout.strip()
        if base:
            files += subprocess.run(['git', '-C', str(GATLAS_WT), 'diff', '--name-only', base, 'HEAD'], capture_output=True, text=True, timeout=30).stdout.split()
    except Exception as e:
        return {'tree': str(GATLAS_WT), 'error': str(e)}
    files = sorted({f for f in files if re.search(r'\.(m?js|html)$', f)})
    nav, back = [], []
    for f in files:
        try:
            t = (GATLAS_WT / f).read_text(errors='ignore')
        except Exception:
            continue
        if re.search(r'gridatlas\s*\.\s*navigate\s*=|navigate\s*[:=]\s*(async\s*)?function|navigate\s*\(\s*target', t): nav.append(f)
        if re.search(r'explore-code/pilot|/pilot/', t): back.append(f)
    return {'tree': str(GATLAS_WT), 'changed_files': files[:30], 'navigate_defined_in': nav, 'links_to_drone_view_in': back}


def test_h6_handoff(sc):
    desktop_only(sc)
    c = sc.get('handoff_candidates') or []
    rev = sc.get('reverse') or {}
    ga = gatlas_static()
    fwd_ok = bool(c) and c[0]['km_to_B'] <= 3
    want_hwy = bool(c) and (c[0].get('params') or {}).get('mode') == 'highway'
    rev_ok = bool(rev) and rev.get('km_to_link_place', 1e9) <= 3 and not rev.get('errors') and (not want_hwy or rev.get('highway_state', {}).get('on'))
    ga_ok = bool(ga.get('navigate_defined_in')) and bool(ga.get('links_to_drone_view_in'))
    record('H6 Pilot <-> GridAtlas hand-off at the same place', sc['_size'], fwd_ok and rev_ok and ga_ok, {
        'pilot_to_gridatlas_best': c[:3], 'gridatlas_anchor_count': len(sc['links_at_B']['anchors']), 'gridatlas_api_links': sc['links_at_B']['api'],
        'drone_view_from_same_params': rev, 'gridatlas_preview_tree': ga,
        'forward_ok': fwd_ok, 'reverse_ok': rev_ok, 'gridatlas_side_ok': ga_ok})


# ---------------------------------------------------------------- H7 not-live label
def test_h7_not_live_label(sc):
    per = {}
    for k in ('street', 'mid', 'national'):
        L = sc[k]['label']; txt = L['block']
        per[k] = {'not_live': bool(re.search(r'not live', txt, re.I)),
                  'illustrative_or_public': bool(re.search(r'illustrative|public data', txt, re.I)),
                  'not_connection_study': bool(re.search(r'not a connection study', txt, re.I)),
                  'min_font_px': min([h['fs'] for h in L['hits'] if re.search(r'not live', h['t'], re.I)] or [0]),
                  'live_claim': [h['t'] for h in L['hits'] if re.search(r'live (telemetry|data|scada)|real.?time', h['t'], re.I) and not re.search(r'not live|not real.?time', h['t'], re.I)],
                  'texts': [h['t'][:90] for h in L['hits']][:5]}
    ok = all(p['not_live'] and p['illustrative_or_public'] and p['min_font_px'] >= 10 and not p['live_claim'] for p in per.values())
    record('H7 not-live label visible with Highway on', sc['_size'], ok, per)


# ---------------------------------------------------------------- H8 v2 UI unchanged
def test_h8_v2_ui_unchanged(sc):
    size = sc['_size']; f = BASELINE / f'{size}.json'
    base = json.loads(f.read_text()) if f.exists() else None
    vw = sc['_w']
    d, on = btn_names(sc['rest_default'], vw), btn_names(sc['rest_on'], vw)
    b = base['buttons'] if base else []
    new_d, new_on = sorted(set(d) - set(b)), sorted(set(on) - set(b))
    ignore = {n for n in new_d + new_on if re.fullmatch(r'\d+', n)}
    short = lambda L: [re.split(r'\s*:', x, maxsplit=1)[0].strip().upper() for x in L]
    cats_same = base is not None and short(sc['cats_default']) == short(base['cats']) and short(sc['cats_on']) == short(base['cats'])
    in_view = any(HWY.search(x) for x in sc['view_items_default'])
    ok = base is not None and not (set(new_d) - ignore) and not (set(new_on) - ignore) and cats_same and len(sc['cats_on']) <= 5 and in_view and bool(sc['go_jump'])
    record('H8 v2 UI unchanged (no new permanent buttons; Highway in VIEW, jump in GO)', size, ok, {
        'baseline': base and base.get('sha'), 'categories_baseline': base and base['cats'], 'categories_now': sc['cats_default'], 'categories_highway_on': sc['cats_on'],
        'new_rest_buttons_default': new_d, 'new_rest_buttons_highway_on': new_on, 'removed_rest_buttons': sorted(set(b) - set(d)),
        'highway_toggle_in_VIEW': in_view, 'view_items': sc['view_items_default'], 'go_jump_entries': sc['go_jump'], 'go_items': sc['go_items'],
        'more_items': sc['more_items']})


# ---------------------------------------------------------------- H9 LiDAR countdown (addendum 1)
def test_h9_lidar_countdown(sc):
    desktop_only(sc)
    L = sc.get('lidar')
    if not L:
        record('H9 LiDAR waits for a 5 s countdown, cancels on move, can be skipped', sc['_size'], False, {'lidar': None, 'api': sc['api']}); return
    cd1 = [d for _, d in L['arrive1']['countdown']]
    full = [d for _, d in L['full']['countdown']]
    shows = bool(cd1) and max(cd1) >= 4 and (len(set(full)) >= 3 and full == sorted(full, reverse=True))
    no_early = L['full']['tiles_before_4.5s'] == 0
    loads_after = L['full']['tiles_4.5_to_9s'] > 0
    cancels = L['moved_on']['tiles_for_site_after_leaving'] == 0
    skip = bool(L['skip']['controls']) and L['skip']['clicked'] and not L['skip']['after_skip']
    record('H9 LiDAR waits for a 5 s countdown, cancels on move, can be skipped', sc['_size'], shows and no_early and loads_after and cancels and skip, {
        'countdown_shown': shows, 'no_lidar_tiles_before_countdown_ends': no_early, 'lidar_loads_after_countdown': loads_after,
        'moving_on_cancels (no tiles fetched for the left site)': cancels, 'skip_or_cancel_works': skip, **L,
        'fixture': 'synthetic flat 50 m LiDAR square at %s served at /lidar/ (not real data)' % (LSITE,)})


# ---------------------------------------------------------------- H10 compass (addendum 1)
def test_h10_compass_from_satnav(sc):
    c = sc['compass']; st = c['static']
    ok = bool(c['elements']) and bool(c['turns_with_heading']) and bool(st['compass_vendored_in'])
    record('H10 clear compass, vendored from GridAtlas SatNav (repo@sha)', sc['_size'], ok, c)


# ---------------------------------------------------------------- H11 GPS (addendum 1)
def test_h11_gps(sc):
    g = sc['gps']; st = sc['compass']['static']
    no_load = sc['geo_calls_on_load'] in (0, None) and (g.get('calls_before_tap') in (0, None))
    if sc['_w'] >= 900:
        gr = g.get('granted') or {}
        use = bool(g.get('control')) and gr.get('cam_km_from_device', 1e9) <= 5 and bool(gr.get('follow'))
    else:
        use = bool(g.get('control')) and any(re.search(r'location unknown', t, re.I) for t in (g.get('denied') or {}).get('texts', []))
    ok = no_load and use and bool(st['gps_vendored_with_sha_in'])
    record('H11 GPS: you are here / fly to me / follow; permission only on tap; "location unknown" if denied', sc['_size'], ok, {
        'geolocation_calls_on_load': sc['geo_calls_on_load'], 'never_on_load': no_load, **g,
        'gps_code_vendored_from_satnav_in': st['gps_vendored_with_sha_in'], 'watchPosition_in': st['watchPosition_in'], 'shas': st['gps_shas'],
        'case': 'granted (mocked Cambridge position)' if sc['_w'] >= 900 else 'not granted -> must say location unknown'})


# ---------------------------------------------------------------- H12 offline (addendum 1)
def test_h12_offline(sc):
    desktop_only(sc)
    o = sc.get('offline')
    if not o:
        record('H12 Make available offline; navigate/hyperjump offline', sc['_size'], False, {'offline': None}); return
    size = bool(o.get('size_text')); sw = bool((o.get('sw') or {}).get('regs')); cache = bool(o.get('caches'))
    off_nav = not (o.get('offline_hop') or {'err': 'not run'}).get('err') and not (o.get('offline_back') or {'err': 'not run'}).get('err')
    reload_ok = (o.get('offline_reload') or {}).get('loaded') and not (o.get('offline_reload') or {}).get('nav_err')
    ok = bool(o.get('entry')) and size and o.get('saved') and bool(o.get('progress_seen')) and bool(o.get('remove_control')) and sw and cache and off_nav and reload_ok
    record('H12 Make available offline; navigate/hyperjump offline', sc['_size'], ok, {
        'size_shown_before_download': size, 'service_worker': sw, 'cache_storage': cache, 'navigate_offline': off_nav, 'reload_offline': reload_ok, **o})


# ---------------------------------------------------------------- baseline maker
def make_baseline(outdir):
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    gen = _serve()
    url = next(gen)
    with sync_playwright() as p:
        b = launch(p)
        for w, h in SIZES:
            v = new_view(b, url, w, h); open_page(v); r = rest_census(v)
            cats = [c['name'] or c['text'] for c in V2.bottom_row(r['controls'], r['vw'], r['vh'], w >= 900)[0]]
            (out / f'{w}x{h}.json').write_text(json.dumps({'sha': os.environ.get('BASE_SHA', ''), 'cats': cats, 'buttons': btn_names(r, w),
                                                           'controls': [V2.label(c)[:50] for c in r['controls']]}, indent=1))
            v.pg.screenshot(path=str(out / f'{w}x{h}-rest.png'))
            print(w, h, cats, len(r['controls']))
            v.ctx.close()
        b.close()
    try: next(gen)
    except StopIteration: pass


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'baseline':
    make_baseline(sys.argv[2])
