"""TF4 walk controls in Chromium 390x844 with touch: the dated build 202612062324 as served, then the same build with
TF4's walk-fps.js. Routing and DEM from GE1's study (test_walk.py, imported read-only). One line of JSON per probe.
Probes: (1) a real thumb on the joystick, FPS tapped off with the other thumb, the joystick thumb lifted, FPS on again,
untouched 3 s; (2) eye above ground with a slope DEM after walking east 3 s at full deflection (the GPU's frame rate)."""
import json, sys, pathlib
sys.path.insert(0, '/tmp/vk/build/GE1')
import test_walk as G
from playwright.sync_api import sync_playwright
FIXED = pathlib.Path('/tmp/vk/build/TF4/walk/fixed/walk-fps.js').read_bytes()
results = []

def run(b, which):
    ctx, p, errs = G.page_for(b) if which == 'served' else (None, None, None)
    if which == 'tf4':
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        base = G.router(True)
        def h(route):
            if route.request.url.split('?')[0].endswith('/202612062324/mod/walk-fps.js'):
                return route.fulfill(status=200, headers={'content-type': 'text/javascript'}, body=FIXED)
            return base(route)
        p.route('**/*', h); p.goto(G.URL, wait_until='load')
        p.wait_for_function('window.SIM && window.SIM.map && window.walkFps && window.SIM.menu', timeout=60000)
        p.wait_for_function('window.SIM.map.loaded()', timeout=60000); p.wait_for_timeout(1500)
    p.evaluate('walkFps.enter()'); p.wait_for_timeout(1500)
    r = p.evaluate("(() => { const a = document.getElementById('joy').getBoundingClientRect(), f = document.getElementById('walk-fps').getBoundingClientRect(); return [a.left + a.width / 2, a.top + a.height / 2, a.height, f.left + f.width / 2, f.top + f.height / 2]; })()")
    jx, jy, jh, fx, fy = r
    G.cdp_touch(p, 'touchStart', [(jx, jy - jh * 0.45)]); p.wait_for_timeout(600)
    G.cdp_touch(p, 'touchStart', [(jx, jy - jh * 0.45), (fx, fy)]); G.cdp_touch(p, 'touchEnd', [(jx, jy - jh * 0.45)])   # FPS tapped off by the other thumb
    p.wait_for_timeout(300); off = p.evaluate('walkFps.state().on')
    G.cdp_touch(p, 'touchEnd', []); p.wait_for_timeout(300)
    p.evaluate("document.getElementById('walk-fps').click()"); p.wait_for_timeout(300)
    a = p.evaluate('walkFps.state()'); p.wait_for_timeout(3000); c = p.evaluate('walkFps.state()')
    moved = p.evaluate(G.DIST, [a, c])
    print(json.dumps({'build': which, 'probe': 'thumb lifted while off, FPS on again, untouched 3 s', 'off_after_tap': not off, 'moved_m': round(moved, 2)}), flush=True)
    results.append((which, 'reenter', moved))
    p.evaluate("walkFps.set({ yaw: 90 })"); G.cdp_touch(p, 'touchStart', [(jx, jy - jh * 0.49)]); p.wait_for_timeout(3000)
    e = p.evaluate(G.ALT); G.cdp_touch(p, 'touchEnd', []); p.wait_for_timeout(1500); e2 = p.evaluate(G.ALT)
    print(json.dumps({'build': which, 'probe': 'eye above ground, running east up the slope DEM, then at rest', 'eye_running': e['eye'], 'eye_rest': e2['eye'], 'errors': errs[:3]}), flush=True)
    ctx.close()

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    for w in ('served', 'tf4'):
        try: run(b, w)
        except Exception as ex: print(json.dumps({'build': w, 'error': str(ex)[:300]}), flush=True); results.append((w, 'error', None))
    b.close()
bad = [r for r in results if r[0] == 'tf4' and (r[2] is None or r[2] > 0.05)]
print(f"walk browser: served moved {[round(r[2],2) for r in results if r[0]=='served' and r[2] is not None]} m, TF4 moved {[round(r[2],2) for r in results if r[0]=='tf4' and r[2] is not None]} m; {'TF4 RED' if bad else 'TF4 holds'}")
sys.exit(1 if bad else 0)
