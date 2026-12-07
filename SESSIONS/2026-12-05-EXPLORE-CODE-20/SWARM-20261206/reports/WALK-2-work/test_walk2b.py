"""WALK-2 browser run 2: what stops the walker, and the nearest line, on the real GridAtlas data, before and after:
202612070054 (merged candidate, frozen) against 202612070220. Headless Chromium 390x844, touch; network routed as in
test_walk2.py (GE1's routing): both builds from a frozen copy, MapLibre 4.7.1, GridAtlas atlas-v9 from the clone, GE1's
synthetic sloped DEM; imagery, EA WCS and Overpass refused.
Place: a mapped 132 kV vertex (GE1's pylon probe), lon -1.7611949, lat 51.1871717, walk=1 (first person on arrival).
Probes (each build):
  LEG   the nearest drawn tower; the walker put 2.5 m before one of its legs, facing it, running: where it stops, and the
        word under the cross. Then put on the line's axis 3 m before the tower, running along it: it passes between the legs.
  FENCE Substations on; the nearest compound; the walker put 2 m outside its box on the long axis, facing its centre,
        running: it stops at the fence, and the word under the cross.
  NEAR  (202612070220) the line under the cross against the nearest drawn tower's own distance, worked out in the page.
  B2    (202612070220) a cancelled run in first person (as run 1), on this folder.
Prints one JSON line per probe, then PASS/FAIL lines. Exit 0 only if every check passes.
"""
import json, pathlib, sys, time
from playwright.sync_api import sync_playwright

SITE = pathlib.Path('/tmp/vk/build/WALK-2/snap2')
ML = pathlib.Path('/tmp/vk/build/GE1/dl/maplibre/package/dist')
GA = pathlib.Path('/home/claude/gridatlas')
DEM = pathlib.Path('/tmp/vk/build/GE1/walk/slope.png').read_bytes()
OLD, NEW = '202612070054', '202612070220'
CT = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
      '.geojson': 'application/json', '.css': 'text/css'}
OUT = pathlib.Path('/tmp/vk/build/WALK-2/walk')
Q = '?lon=-1.7611949&lat=51.1871717&bearing=0&walk=1'
R = {}


def serve(route, path, cors=False):
    if not path.is_file():
        return route.fulfill(status=404, body='')
    h = {'content-type': CT.get(path.suffix, 'application/octet-stream')}
    if cors:
        h['access-control-allow-origin'] = '*'
    route.fulfill(status=200, headers=h, body=path.read_bytes())


def handle(route):
    u = route.request.url.split('?')[0]
    if u.startswith('https://globalgrid2050.com/energy-transition-simulator/'):
        return serve(route, SITE / u[len('https://globalgrid2050.com/'):])
    if u.startswith('https://cdn.jsdelivr.net/npm/maplibre-gl@4.7.1/dist/'):
        return serve(route, ML / u.rsplit('/', 1)[1])
    if u.startswith('https://gridatlas.globalgrid2050.com/'):
        return serve(route, GA / u[len('https://gridatlas.globalgrid2050.com/'):], cors=True)
    if u.startswith('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/'):
        return route.fulfill(status=200, headers={'content-type': 'image/png', 'access-control-allow-origin': '*'}, body=DEM)
    return route.abort('blockedbyclient')


class Page:
    def __init__(self, b, build):
        self.ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        self.p = self.ctx.new_page()
        self.errs = []
        self.p.on('pageerror', lambda e: self.errs.append(str(e)[:200]))
        self.p.route('**/*', handle)
        self.p.goto(f'https://globalgrid2050.com/energy-transition-simulator/{build}/overlay.html' + Q, wait_until='load')
        self.p.wait_for_function('window.SIM && window.SIM.map && window.walkFps && window.walkFps.state().on', timeout=60000)
        self.p.wait_for_function('window.__pylonsReal && window.__pylonsReal.live.size > 0', timeout=60000)
        self.p.wait_for_timeout(1000)

    def ev(self, js, arg=None):
        return self.p.evaluate(js, arg) if arg is not None else self.p.evaluate(js)

    def frames(self, n, timeout=8000):
        self.p.evaluate("""([n, ms]) => new Promise(res => { let k = 0; setTimeout(res, ms); const f = () => { if (++k >= n) res(); else requestAnimationFrame(f); }; requestAnimationFrame(f); })""", [n, timeout])


def say(build, name, **kw):
    R.setdefault(build, {})[name] = kw
    print(json.dumps({'build': build, 'probe': name, **kw}), flush=True)


# helpers in the page: metres per degree (WGS84, as walk-fps), the word under the cross, run along a heading until still
HELP = """() => { const A = 6378137, E2 = 0.00669437999014;
  window.__mpd = lat => { const s = Math.sin(lat * Math.PI / 180), w = 1 - E2 * s * s;
    return { y: A * (1 - E2) / Math.pow(w, 1.5) * Math.PI / 180, x: A / Math.sqrt(w) * Math.cos(lat * Math.PI / 180) * Math.PI / 180 }; };
  window.__word = () => { const d = [...document.querySelectorAll('div')].find(e => !e.children.length && /^(table|fence|pylon leg)$/.test(e.textContent)); return d ? d.textContent : null; };
  window.__near = () => { const d = [...document.querySelectorAll('div')].find(e => !e.children.length && /^nearest /.test(e.textContent)); return d ? d.textContent : null; };
  return true; }"""
# run from (lon, lat) along heading yaw for up to `ms` (running), sampling the word; returns the end position and words seen
RUN = """async ([lon, lat, yaw, ms]) => { walkFps.release('w'); walkFps.release('shift'); walkFps.set({ lon, lat, yaw });
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  const words = new Set(), t0 = performance.now(); walkFps.press('shift'); walkFps.press('w');
  while (performance.now() - t0 < ms) { await new Promise(r => setTimeout(r, 200)); const w = window.__word(); if (w) words.add(w); }
  walkFps.release('w'); walkFps.release('shift'); await new Promise(r => setTimeout(r, 1200));
  const s = walkFps.state(); return { lon: s.lon, lat: s.lat, words: [...words] }; }"""


def guard(build, name, fn):
    if ONLY and name not in ONLY:
        return
    try:
        fn()
    except Exception as e:
        say(build, name + ' ERROR', error=str(e)[:300])


def probes(b, build):
    def LEG():
        P = Page(b, build); P.ev(HELP)
        # the drawn tower nearest the walker, its along-line direction u, base half-width B (pylons-real's KV table)
        T = P.ev("""() => { const s = walkFps.state(), m = __mpd(s.lat); let best = null;
          for (const bk of __pylonsReal.live.values()) { const d = Math.hypot((bk.lon - s.lon) * m.x, (bk.lat - s.lat) * m.y); if (!best || d < best.d) best = { d, bk }; }
          const bk = best.bk; return { lon: bk.lon, lat: bk.lat, kv: bk.kv, est: bk.est, u: bk.t.u, B: __pylonsReal.KV[bk.kv].base, d: best.d }; }""")
        m = P.ev('(lat) => __mpd(lat)', T['lat'])
        u, B = T['u'], T['B']; v = [-u[1], u[0]]
        import math
        yaw = math.degrees(math.atan2(u[0], u[1]))
        off = lambda a, l: (T['lon'] + (u[0] * a + v[0] * l) / m['x'], T['lat'] + (u[1] * a + v[1] * l) / m['y'])
        corner = off(B, B)                       # one leg: +B along the line, +B to its left
        start = off(B - 2.5, B)                  # 2.5 m before it, on the leg's line, facing along u
        r1 = P.ev(RUN, [start[0], start[1], yaw, 6000])
        along = lambda p: ((p['lon'] - T['lon']) * m['x'] * u[0] + (p['lat'] - T['lat']) * m['y'] * u[1])   # metres along u from the tower
        leg_gap = B - along(r1)                  # how far short of the leg's centre it stopped (the footing edge is 0.5 m from it)
        mid = off(-3, 0)                         # on the line's axis, 3 m before the tower, between the legs
        r2 = P.ev(RUN, [mid[0], mid[1], yaw, 8000])
        say(build, 'LEG', what='run into a pylon leg, then between the legs', tower={k: T[k] for k in ('kv', 'est', 'B')}, tower_from_walker_m=round(T['d'], 2),
            leg_gap_m=round(leg_gap, 2), leg_words=r1['words'], between_along_m=round(along(r2), 2), between_words=r2['words'], errors=P.errs[:3])
        P.p.screenshot(path=str(OUT / f'{build}-pylon-leg.png'))
        P.ctx.close()
    guard(build, 'LEG', LEG)

    def FENCE():
        P = Page(b, build); P.ev(HELP)
        P.ev('SUBS.show(true)'); P.p.wait_for_function('SIM.blocks.some(b => b.substation !== undefined && b.f)', timeout=30000)
        S = P.ev("""() => { const s = walkFps.state(); let best = null;
          for (const b of SIM.blocks) { if (b.substation === undefined || !b.f) continue; const m = __mpd(b.lat), f = b.f;
            const clon = b.lon + f.cx / m.x, clat = b.lat + f.cy / m.y, d = Math.hypot((clon - s.lon) * m.x, (clat - s.lat) * m.y);
            if (!best || d < best.d) best = { d, clon, clat, f: { ux: f.ux, uy: f.uy, hw: f.hw, hd: f.hd }, est: b.est }; }
          return best; }""")
        import math
        m = P.ev('(lat) => __mpd(lat)', S['clat'])
        f = S['f']
        start = (S['clon'] + f['ux'] * (f['hw'] + 2) / m['x'], S['clat'] + f['uy'] * (f['hw'] + 2) / m['y'])
        yaw = math.degrees(math.atan2(-f['ux'], -f['uy']))        # facing the compound's centre
        r = P.ev(RUN, [start[0], start[1], yaw, 7000])
        inward = (f['hw'] + 2) - (((r['lon'] - S['clon']) * m['x']) * f['ux'] + ((r['lat'] - S['clat']) * m['y']) * f['uy'])
        say(build, 'FENCE', what='run at a substation fence from outside', compound={'hw': round(f['hw'], 1), 'hd': round(f['hd'], 1), 'dashed_estimate': S['est']},
            compound_from_walker_m=round(S['d'], 1), walked_in_m=round(inward, 2), words=r['words'], errors=P.errs[:3])
        P.ctx.close()
    guard(build, 'FENCE', FENCE)


def new_only(b):
    def NEAR():
        P = Page(b, NEW); P.ev(HELP)
        # stand 25 m before the nearest drawn tower on its line's axis, facing it (towers are at least 60 m apart)
        P.ev("""() => { const s = walkFps.state(), m = __mpd(s.lat); let best = null;
          for (const bk of __pylonsReal.live.values()) { const d = Math.hypot((bk.lon - s.lon) * m.x, (bk.lat - s.lat) * m.y); if (!best || d < best.d) best = { d, bk }; }
          const u = best.bk.t.u; walkFps.set({ lon: best.bk.lon - u[0] * 25 / m.x, lat: best.bk.lat - u[1] * 25 / m.y, yaw: Math.atan2(u[0], u[1]) * 180 / Math.PI }); }""")
        P.frames(3); P.p.wait_for_timeout(1500); P.frames(2)
        # the nearest of all the towers pylons-real places within 3 km (its own towersOf), measured here independently
        n = P.ev("""() => { const s = walkFps.state(), m = __mpd(s.lat), P = __pylonsReal, rx = 3000 / m.x, ry = 3000 / m.y; let best = null, n = 0;
          for (const kv of Object.keys(P.lines)) P.lines[kv].forEach((ln, li) => { const b = ln.bbox; if (s.lon < b[0] - rx || s.lon > b[2] + rx || s.lat < b[1] - ry || s.lat > b[3] + ry) return;
            for (const t of P.towersOf(kv, li)) { n++; const d = Math.hypot((t.lon - s.lon) * m.x, (t.lat - s.lat) * m.y); if (!best || d < best.d) best = { d, kv: t.kv, est: t.est }; } });
          return { line: __near(), d: best && best.d, kv: best && best.kv, est: best && best.est, towers_within_3km: n, drawn: P.live.size }; }""")
        say(NEW, 'NEAR', what='the nearest line against the nearest drawn tower', **n, errors=P.errs[:3])
        P.p.screenshot(path=str(OUT / 'nearest-202612070220.png'))
        P.ctx.close()
    guard(NEW, 'NEAR', NEAR)

    def B2():
        P = Page(b, NEW)
        x, y = P.ev("(() => { const r = document.getElementById('joy').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height * 0.08]; })()")
        cdp = P.ctx.new_cdp_session(P.p)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y, 'id': 0}]}); P.p.wait_for_timeout(600)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchCancel', 'touchPoints': []})
        # sampled on every frame (run 1's 250 ms timer got only 2 or 3 samples under software GL, which draws about 2 a second)
        P.ev("""() => { window.__s = []; const t0 = performance.now(); (function f() { const s = walkFps.state();
          window.__s.push({ t: performance.now() - t0, lon: s.lon, lat: s.lat }); if (performance.now() - t0 < 4000) requestAnimationFrame(f); })(); }""")
        P.p.wait_for_timeout(4600)
        S = P.ev('window.__s')
        d = P.ev("""(S) => { const k = 111320 * Math.cos(S[0].lat * Math.PI / 180), D = (a, b) => Math.hypot((b.lon - a.lon) * k, (b.lat - a.lat) * 111320);
          const at = t => S.reduce((p, c) => Math.abs(c.t - t) < Math.abs(p.t - t) ? c : p); return D(at(2000), at(3500)); }""", S)
        say(NEW, 'B2', what='a cancelled run, this folder', window_m=round(d, 4), samples=len(S), last_sample_s=round(S[-1]['t'] / 1000, 2), errors=P.errs[:3])
        P.ctx.close()
    guard(NEW, 'B2', B2)


ONLY = set(a for a in sys.argv[1:] if a in ('LEG', 'FENCE', 'NEAR', 'B2'))


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        for build in (OLD, NEW):
            probes(b, build)
        new_only(b)
        b.close()
    n, o = R.get(NEW, {}), R.get(OLD, {})
    g = lambda d, probe, key, default=None: d.get(probe, {}).get(key, default)
    has = lambda d, probe, key: isinstance(d.get(probe, {}).get(key), (int, float))   # 0.0 is a value (run 1's lesson: 'or' read it as missing)
    near = g(n, 'NEAR', 'line') or ''
    import re
    mm = re.search(r'nearest pylon (\S+) kV, (\d+) m ', near)
    checks = [
        ('LEG a pylon leg stops the run short of its footing (more than 0.8 m from the leg centre)', has(n, 'LEG', 'leg_gap_m') and g(n, 'LEG', 'leg_gap_m') > 0.8),
        ('LEG the word under the cross says "pylon leg"', 'pylon leg' in (g(n, 'LEG', 'leg_words') or [])),
        ('LEG between the legs the run passes under the tower', has(n, 'LEG', 'between_along_m') and g(n, 'LEG', 'between_along_m') > 0.5),
        ('LEG control: 202612070054 ran through the leg', has(o, 'LEG', 'leg_gap_m') and g(o, 'LEG', 'leg_gap_m') < 0.8),
        ('FENCE a substation fence stops the run from outside, and says "fence"', 'fence' in (g(n, 'FENCE', 'words') or []) and has(n, 'FENCE', 'walked_in_m') and g(n, 'FENCE', 'walked_in_m') < (g(n, 'FENCE', 'compound', {}).get('hw', 0) + 2)),
        ('FENCE control: 202612070054 ran on past where the fence stopped 202612070220', has(o, 'FENCE', 'walked_in_m') and has(n, 'FENCE', 'walked_in_m') and g(o, 'FENCE', 'walked_in_m') > g(n, 'FENCE', 'walked_in_m') + 1 and 'fence' not in (g(o, 'FENCE', 'words') or [])),
        ('NEAR the line names the nearest drawn tower: voltage, distance within 2 m, ahead', bool(mm) and mm.group(1) == str(g(n, 'NEAR', 'kv')) and has(n, 'NEAR', 'd') and abs(int(mm.group(2)) - g(n, 'NEAR', 'd')) <= 2 and ' m ahead (' in near),
        ('NEAR labelled straight-line, with how the position is known', near.endswith('straight-line distances') and ('assumed at a mapped vertex' in near or 'estimated position' in near)),
        ('B2 a cancelled run: nothing moves 2 to 3.5 s after the cancel (under 0.01 m)', has(n, 'B2', 'window_m') and g(n, 'B2', 'window_m') < 0.01),
        ('no page errors in the candidate', not any(v.get('errors') for v in n.values() if isinstance(v, dict)) and not any(k.endswith('ERROR') for k in n)),
    ]
    if ONLY:
        checks = [c for c in checks if c[0].split(' ')[0] in ONLY or c[0].startswith('no page')]
    ok = True
    for label, good in checks:
        print(('PASS ' if good else 'FAIL ') + label, flush=True)
        ok = ok and good
    print(f'# {round(time.time() - t0)} s; {sum(1 for _, g_ in checks if g_)} passed, {sum(1 for _, g_ in checks if not g_)} failed', flush=True)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
