"""TF4 walk controls in Chromium 390x844, run 2. The dated build 202612062324 as served, then the same build with TF4's
walk-fps.js. GE1's routing (test_walk.py, imported read-only), with one change: the terrain tiles come from a DEM that is
the same function of longitude at every zoom (2000 m + 0.30 m per metre east), so MapLibre's tiles agree with each other
and the eye height can be measured against the true ground. (GE1's synthetic tile is one PNG served for every z/x/y, so
tiles of different zooms disagree by tens of metres: run 1 read 56.7 m in both builds.)
Probe A, real input on the desktop path: the mouse holds the joystick forward, V leaves, the mouse is lifted, V enters,
then nothing for 3 s. Preconditions (walked, left, entered) are checked; a probe whose precondition fails is NOT RUN.
Probe B: eye above the true ground at rest and while running up and down the slope (full joystick by touch, 3 s)."""
import io, json, math, sys, pathlib
sys.path.insert(0, '/tmp/vk/build/GE1')
import test_walk as G
from PIL import Image
from playwright.sync_api import sync_playwright
FIXED = pathlib.Path('/tmp/vk/build/TF4/walk/fixed/walk-fps.js').read_bytes()
REF = {}
_tiles = {}
def dem_tile(z, x, y):
    k = (z, x, y)
    if k in _tiles: return _tiles[k]
    im = Image.new('RGB', (256, 256)); px = im.load(); n = 2 ** z
    lat0 = REF.get('lat', 52.0); kx = 111320 * math.cos(lat0 * math.pi / 180); lon0 = REF.get('lon', 0.0)
    for i in range(256):
        lon = (x + (i + 0.5) / 256) / n * 360 - 180
        h = 2000 + 0.30 * (lon - lon0) * kx
        v = h + 32768; r = int(v // 256); g = int(v) % 256; b = int((v - math.floor(v)) * 256)
        for j in range(256): px[i, j] = (r, g, b)
    buf = io.BytesIO(); im.save(buf, 'PNG'); _tiles[k] = buf.getvalue(); return _tiles[k]

def open_page(b, fixed):
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    base = G.router(True)
    def h(route):
        u = route.request.url.split('?')[0]
        if fixed and u.endswith('/202612062324/mod/walk-fps.js'):
            return route.fulfill(status=200, headers={'content-type': 'text/javascript'}, body=FIXED)
        if u.startswith('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/'):
            z, x, y = [int(s) for s in u.rsplit('.', 1)[0].split('/')[-3:]]
            return route.fulfill(status=200, headers={'content-type': 'image/png', 'access-control-allow-origin': '*'}, body=dem_tile(z, x, y))
        return base(route)
    p.route('**/*', h); p.goto(G.URL, wait_until='load')
    p.wait_for_function('window.SIM && window.SIM.map && window.walkFps && window.SIM.menu', timeout=60000)
    p.wait_for_function('window.SIM.map.loaded()', timeout=60000); p.wait_for_timeout(2000)
    return ctx, p, errs

EYE_JS = """([lon0, lat0]) => { const m = SIM.map, cp = m.transform.getCameraPosition ? m.transform.getCameraPosition() : null; const s = walkFps.state();
  const kx = 111320 * Math.cos(lat0 * Math.PI / 180), dem = 2000 + 0.30 * (s.lon - lon0) * kx;
  return { alt: cp ? cp.altitude : null, eye: cp ? cp.altitude - dem : null, groundErr: s.ground - dem, on: s.on, lon: s.lon, lat: s.lat }; }"""
SAMPLE_JS = """([lon0, lat0, ms]) => new Promise(res => { const out = [], t0 = performance.now(); let last = t0;
  const kx = 111320 * Math.cos(lat0 * Math.PI / 180);
  function f(t) { const cp = SIM.map.transform.getCameraPosition(), s = walkFps.state(); out.push({ dt: t - last, eye: cp.altitude - (2000 + 0.30 * (s.lon - lon0) * kx) }); last = t;
    if (t - t0 < ms) requestAnimationFrame(f); else res(out); } requestAnimationFrame(f); })"""
rows = []
def say(**kw): print(json.dumps(kw), flush=True); rows.append(kw)

def run(b, which):
    ctx, p, errs = open_page(b, which == 'tf4')
    c = p.evaluate('(() => { const c = SIM.map.getCenter(); return [c.lng, c.lat]; })()')
    if not REF: REF.update(lon=c[0], lat=c[1]); _tiles.clear()   # the DEM is anchored on the first page's centre
    p.evaluate('walkFps.enter()'); p.wait_for_timeout(1500)
    ref = [REF['lon'], REF['lat']]
    r = p.evaluate("(() => { const a = document.getElementById('joy').getBoundingClientRect(); return [a.left + a.width / 2, a.top + a.height / 2, a.height]; })()")
    jx, jy, jh = r
    # ---- B: eye at rest, then running up (east) and down (west) the slope by a touch on the joystick
    rest = p.evaluate(EYE_JS, ref)
    res = {}
    for name, yaw in (('uphill', 90), ('downhill', 270)):
        p.evaluate(f'walkFps.set({{ yaw: {yaw} }})')
        G.cdp_touch(p, 'touchStart', [(jx, jy - jh * 0.49)]); p.wait_for_timeout(2000)
        smp = p.evaluate(SAMPLE_JS, ref + [1000]); G.cdp_touch(p, 'touchEnd', []); p.wait_for_timeout(1500)
        e = [s['eye'] for s in smp[2:]]; dts = sorted(s['dt'] for s in smp[2:])
        res[name] = {'eye_min': round(min(e), 3), 'eye_max': round(max(e), 3), 'fps_median': round(1000 / dts[len(dts) // 2], 1) if dts else None}
    after = p.evaluate(EYE_JS, ref)
    say(build=which, probe='B eye above the true ground', rest=round(rest['eye'], 3) if rest['eye'] is not None else None,
        ground_error_m=round(rest['groundErr'], 3), uphill=res['uphill'], downhill=res['downhill'], rest_after=round(after['eye'], 3) if after['eye'] is not None else None)
    # ---- A: the mouse holds the joystick forward, V leaves, the mouse is lifted, V enters, then nothing for 3 s
    p.evaluate('walkFps.set({ yaw: 0 })')
    p.mouse.move(jx, jy); p.mouse.down(); p.mouse.move(jx, jy - jh * 0.45, steps=3)
    a0 = p.evaluate('walkFps.state()'); p.wait_for_timeout(800); a1 = p.evaluate('walkFps.state()')
    walked = p.evaluate(G.DIST, [a0, a1])
    p.keyboard.press('v'); p.wait_for_timeout(200); left = not p.evaluate('walkFps.state().on')
    p.mouse.up(); p.wait_for_timeout(900)          # leave() eases the map for 700 ms
    p.keyboard.press('v'); p.wait_for_timeout(200); entered = p.evaluate('walkFps.state().on')
    s0 = p.evaluate('walkFps.state()'); p.wait_for_timeout(3000); s1 = p.evaluate('walkFps.state()')
    moved = p.evaluate(G.DIST, [s0, s1])
    pre = walked > 0.3 and left and entered
    say(build=which, probe='A mouse on the joystick, V off, mouse lifted, V on, untouched 3 s', walked_before_m=round(walked, 2),
        left=left, entered=entered, moved_m=round(moved, 2), verdict=('NOT RUN: precondition' if not pre else ('walks by itself' if moved > 0.05 else 'stays')), errors=errs[:3])
    ctx.close()

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    for w in ('served', 'tf4'):
        try: run(b, w)
        except Exception as ex: say(build=w, error=str(ex)[:400])
    b.close()
A = {r['build']: r for r in rows if r.get('probe', '').startswith('A')}
B = {r['build']: r for r in rows if r.get('probe', '').startswith('B')}
okA = A.get('tf4', {}).get('verdict') == 'stays' and A.get('served', {}).get('verdict') == 'walks by itself'
eyeok = lambda r: r and r.get('rest') is not None and abs(r['rest'] - 1.7) <= 0.05 and all(abs((r[k]['eye_min'] + r[k]['eye_max']) / 2 - 1.7) <= 0.15 for k in ('uphill', 'downhill'))
print(f"walk browser 2: A served {A.get('served', {}).get('verdict')}, TF4 {A.get('tf4', {}).get('verdict')}; "
      f"B eye served {'ok' if eyeok(B.get('served')) else 'off'}, TF4 {'ok' if eyeok(B.get('tf4')) else 'off'}; "
      f"{'TF4 fixes A' if okA else 'A not shown'}")
sys.exit(0 if okA and eyeok(B.get('tf4')) else 1)
