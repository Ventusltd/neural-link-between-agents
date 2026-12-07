"""TF7 walk navigation in Chromium at 390x844 with touch: the build as published (orig) against the TF7 fix (fixed).
Grid Explorer energy-transition-simulator/202612062324 served from local copies; network routed locally as GE1's
test_walk.py does (MapLibre 4.7.1 from npm, GridAtlas from the clone, a synthetic DEM tile); everything else aborted.
Checks, per variant, by touch taps on the real buttons: Drone pressed while walking leaves the walk; leaving the walk
(FPS tapped again) returns to the drone view walked in from. Prints one JSON line per probe and a summary line;
the fixed variant must pass, the orig variant is expected to fail (control on the old build). Exit 1 if fixed fails.
"""
import json, pathlib, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ML = pathlib.Path('/tmp/vk/build/GE1/dl/maplibre/package/dist')
GA = pathlib.Path('/home/claude/gridatlas')
DEM = pathlib.Path('/tmp/vk/build/GE1/walk/slope.png').read_bytes()
BUILD = '202612062324'
CT = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.geojson': 'application/json', '.css': 'text/css'}
PRE = f'https://globalgrid2050.com/energy-transition-simulator/{BUILD}/'


def serve(route, path, cors=False):
    if not path.is_file():
        return route.fulfill(status=404, body='')
    h = {'content-type': CT.get(path.suffix, 'application/octet-stream')}
    if cors:
        h['access-control-allow-origin'] = '*'
    route.fulfill(status=200, headers=h, body=path.read_bytes())


def router(root):
    def handle(route):
        u = route.request.url.split('?')[0]
        if u.startswith(PRE):
            return serve(route, root / u[len(PRE):])
        if u.startswith('https://cdn.jsdelivr.net/npm/maplibre-gl@4.7.1/dist/'):
            return serve(route, ML / u.rsplit('/', 1)[1])
        if u.startswith('https://gridatlas.globalgrid2050.com/'):
            return serve(route, GA / u[len('https://gridatlas.globalgrid2050.com/'):], cors=True)
        if u.startswith('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/'):
            return route.fulfill(status=200, headers={'content-type': 'image/png', 'access-control-allow-origin': '*'}, body=DEM)
        return route.abort('blockedbyclient')
    return handle


CAM = "() => ({ on: walkFps.state().on, pitch: SIM.map.getPitch(), zoom: SIM.map.getZoom(), lit: ['walk','drone','map2d','walk-fps'].filter(i => document.getElementById(i) && document.getElementById(i).classList.contains('on')) })"


def tap(p, sel):
    b = p.locator(sel).bounding_box()
    p.touchscreen.tap(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2)


def variant(b, name):
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.route('**/*', router(HERE / 'site' / name))
    p.goto(PRE + 'overlay.html', wait_until='load')
    p.wait_for_function('window.SIM && window.SIM.map && window.walkFps && SIM.map.loaded()', timeout=60000)
    res = {}
    tap(p, '#drone'); p.wait_for_function('Math.abs(SIM.map.getPitch() - 60) < 1 && !SIM.map.isMoving()', timeout=10000)
    tap(p, '#walk-fps'); p.wait_for_function('walkFps.state().on && SIM.map.getPitch() > 80', timeout=10000)
    tap(p, '#drone')
    try:
        p.wait_for_function('!walkFps.state().on && Math.abs(SIM.map.getPitch() - 60) < 1 && !SIM.map.isMoving()', timeout=4000); res['drone_leaves_walk'] = True
    except Exception:
        res['drone_leaves_walk'] = False
    res['after_drone'] = p.evaluate(CAM)
    # the way back: from the drone view, FPS, walk 3 s, FPS again
    if p.evaluate('walkFps.state().on'):
        p.evaluate('walkFps.leave()'); p.wait_for_timeout(1200)
        p.evaluate("SIM.map.jumpTo({ pitch: 60, zoom: 16.5 })")
    tap(p, '#walk-fps'); p.wait_for_function('walkFps.state().on && SIM.map.getPitch() > 80', timeout=10000)
    p.evaluate("walkFps.press('w')"); p.wait_for_timeout(3000); p.evaluate("walkFps.release('w')")
    tap(p, '#walk-fps')
    try:
        p.wait_for_function('!walkFps.state().on && Math.abs(SIM.map.getPitch() - 60) < 1 && Math.abs(SIM.map.getZoom() - 16.5) < 0.2 && !SIM.map.isMoving()', timeout=4000); res['way_back_to_drone_view'] = True
    except Exception:
        res['way_back_to_drone_view'] = False
    res['after_leave'] = p.evaluate(CAM)
    res['errors'] = errs[:3]
    p.screenshot(path=str(HERE / f'shot-{name}-after-leave-390x844.png'))
    ctx.close()
    return res


def main():
    out = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for name in ('orig', 'fixed'):
            out[name] = variant(b, name)
            print(json.dumps({'variant': name, **out[name]}), flush=True)
        b.close()
    f, o = out['fixed'], out['orig']
    fixed_ok = f['drone_leaves_walk'] and f['way_back_to_drone_view'] and not f['errors']
    orig_red = not (o['drone_leaves_walk'] and o['way_back_to_drone_view'])
    print(f"walk switch browser: fixed {'PASS' if fixed_ok else 'FAIL'}, orig {'FAILS as expected' if orig_red else 'PASSES (control did not fail)'}")
    sys.exit(0 if fixed_ok and orig_red else 1)


main()
