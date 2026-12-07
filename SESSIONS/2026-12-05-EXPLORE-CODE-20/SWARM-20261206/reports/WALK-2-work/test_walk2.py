"""WALK-2 walk probes, before and after: 202612070054 (merged candidate, frozen) against 202612070220 (WALK-2's candidate).
Headless Chromium, 390x844 (and 430x932 for the eye), touch. Network routed locally (the proxy blocks the real hosts):
both builds from the WALK-2 worktree, MapLibre 4.7.1 from npm, GridAtlas data from the gridatlas clone, the Terrarium DEM
from GE1's synthetic tile (50 m rising 0.25 m a pixel eastward); everything else refused (imagery, EA WCS, Overpass).
Based on GE1's /tmp/vk/build/GE1/test_walk.py (same routing and page set-up).
Probes:
  B2   first person: a touch at the top of the joystick (a run) for 600 ms, cancelled by the browser; the walker's
       position sampled every 250 ms for 4 s; distance moved 2.0 to 3.5 s after the cancel (GE1's B2), and the last move.
  EYE  first person at requested pitches 55, 60, 62, 65, 70, 82 on 390x844 and 430x932: the camera's height over the
       ground (MapLibre's own getCameraPosition), the pitch the map shows, and the words under the cross.
  BACK Drone, then first person, 2 s of W, then V: the view after leaving (pitch, zoom, centre) and the zoom limit.
  H    walk=1 with bearing and back (GE1's probe H, regression), and a foreign back address refused.
  A    the bar's Walk after a cancelled touch (GE1's probe A, regression).
Prints one JSON line per probe, then PASS/FAIL lines. Exit 0 only if every check passes.
"""
import json, pathlib, sys, time
from urllib.parse import quote
from playwright.sync_api import sync_playwright

SITE = pathlib.Path('/tmp/vk/build/wt/WALK-2')
ML = pathlib.Path('/tmp/vk/build/GE1/dl/maplibre/package/dist')
GA = pathlib.Path('/home/claude/gridatlas')
DEM = pathlib.Path('/tmp/vk/build/GE1/walk/slope.png').read_bytes()
OLD, NEW = '202612070054', '202612070220'
CT = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
      '.geojson': 'application/json', '.css': 'text/css'}
OUT = pathlib.Path('/tmp/vk/build/WALK-2/walk')
R = {}


def serve(route, path, cors=False):
    if not path.is_file():
        return route.fulfill(status=404, body='')
    h = {'content-type': CT.get(path.suffix, 'application/octet-stream')}
    if cors:
        h['access-control-allow-origin'] = '*'
    route.fulfill(status=200, headers=h, body=path.read_bytes())


def router(dem=True):
    def handle(route):
        u = route.request.url.split('?')[0]
        if u.startswith('https://globalgrid2050.com/energy-transition-simulator/'):
            return serve(route, SITE / u[len('https://globalgrid2050.com/'):])
        if u.startswith('https://cdn.jsdelivr.net/npm/maplibre-gl@4.7.1/dist/'):
            return serve(route, ML / u.rsplit('/', 1)[1])
        if u.startswith('https://gridatlas.globalgrid2050.com/'):
            return serve(route, GA / u[len('https://gridatlas.globalgrid2050.com/'):], cors=True)
        if u.startswith('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/') and dem:
            return route.fulfill(status=200, headers={'content-type': 'image/png', 'access-control-allow-origin': '*'}, body=DEM)
        return route.abort('blockedbyclient')
    return handle


class Page:
    def __init__(self, b, build, q='', walking=False, size=(390, 844)):
        self.ctx = b.new_context(viewport={'width': size[0], 'height': size[1]}, device_scale_factor=2, is_mobile=True, has_touch=True)
        self.p = self.ctx.new_page()
        self.errs = []
        self.p.on('pageerror', lambda e: self.errs.append(str(e)[:200]))
        self.p.route('**/*', router(True))
        self.p.goto(f'https://globalgrid2050.com/energy-transition-simulator/{build}/overlay.html' + q, wait_until='load')
        self.p.wait_for_function('window.SIM && window.SIM.map && window.walkFps && window.SIM.menu', timeout=60000)
        self.p.wait_for_function('window.walkFps.state().on' if walking else 'window.SIM.map.loaded()', timeout=60000)
        self.p.wait_for_timeout(1500)
        self.cdp = None

    def touch(self, typ, pts):
        if self.cdp is None:
            self.cdp = self.ctx.new_cdp_session(self.p)
        self.cdp.send('Input.dispatchTouchEvent', {'type': typ, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})

    def joy(self):
        r = self.p.evaluate("(() => { const r = document.getElementById('joy').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
        return r[0] + r[2] / 2, r[1] + r[3] * 0.08

    def ev(self, js, arg=None):
        return self.p.evaluate(js, arg) if arg is not None else self.p.evaluate(js)

    def wait(self, ms):
        self.p.wait_for_timeout(ms)

    def frames(self, n, timeout=8000):
        """wait until the page has drawn n more animation frames (software GL draws about one a second)"""
        self.p.evaluate("""([n, ms]) => new Promise(res => { let k = 0; setTimeout(res, ms); const f = () => { if (++k >= n) res(); else requestAnimationFrame(f); }; requestAnimationFrame(f); })""", [n, timeout])


def say(build, name, **kw):
    R.setdefault(build, {})[name] = kw
    print(json.dumps({'build': build, 'probe': name, **kw}), flush=True)


DIST = """([a, b]) => { const k = 111320 * Math.cos(a.lat * Math.PI / 180); return Math.hypot((b.lon - a.lon) * k, (b.lat - a.lat) * 111320); }"""
CEN = "(() => { const c = SIM.map.getCenter(); return { lon: c.lng, lat: c.lat }; })()"
EYE = """() => { const m = SIM.map, cp = m.transform.getCameraPosition(), s = walkFps.state();
  const hud = [...document.querySelectorAll('div')].reverse().find(e => !e.children.length && e.textContent.includes('m/s'));
  return { eye: s.ground == null ? null : cp.altitude - s.ground, mapPitch: m.getPitch(), walkPitch: s.pitch, zoom: m.getZoom(), hud: hud ? hud.textContent.slice(0, 160) : null }; }"""


def guard(build, name, fn):
    if ONLY and name not in ONLY:
        return
    try:
        fn()
    except Exception as e:
        say(build, name + ' ERROR', error=str(e)[:300])


def probes(b, build):
    def B2():
        P = Page(b, build)
        P.ev('walkFps.enter()'); P.frames(3); P.wait(500)
        # sample the walker in the page, every 250 ms, from the cancel on, with the frame count, so Python's round trips do not blur it
        x, y = P.joy(); P.touch('touchStart', [(x, y)]); P.wait(600); P.touch('touchCancel', [])
        P.ev("""() => { window.__s = []; window.__f = 0; const t0 = performance.now(); (function f() { window.__f++; if (performance.now() - t0 < 4200) requestAnimationFrame(f); })();
          const id = setInterval(() => { const s = walkFps.state(); window.__s.push({ t: performance.now() - t0, lon: s.lon, lat: s.lat });
          if (performance.now() - t0 > 4000) clearInterval(id); }, 250); }""")
        P.wait(4600)
        S = P.ev('window.__s'); nf = P.ev('window.__f')
        d = lambda a, c: P.ev(DIST, [a, c])
        at = lambda t: min(S, key=lambda s: abs(s['t'] - t))
        last = 0.0
        for a, c in zip(S, S[1:]):
            if d(a, c) > 1e-4:
                last = c['t'] / 1000
        say(build, 'B2', what='first person: a run cancelled by the browser', window_m=round(d(at(2000), at(3500)), 3),
            coast_m=round(d(S[0], S[-1]), 3), last_move_s=round(last, 2), frames_in_4s=nf, samples=len(S), errors=P.errs[:3])
        P.ctx.close()
    guard(build, 'B2', B2)

    def EYEP():
        for size in ((390, 844), (430, 932)):
            P = Page(b, build, size=size)
            P.ev('walkFps.enter()'); P.frames(3)
            rows = []
            for pitch in (55, 60, 62, 65, 70, 82):
                P.ev(f'walkFps.set({{ pitch: {pitch} }})'); P.frames(2)
                e = P.ev(EYE)
                rows.append({'asked': pitch, 'eye': None if e['eye'] is None else round(e['eye'], 3), 'map_pitch': round(e['mapPitch'], 2),
                             'zoom': round(e['zoom'], 3), 'hud': e['hud']})
                if pitch == 55 and size == (390, 844):
                    P.p.screenshot(path=str(OUT / f'{build}-pitch55-390x844.png'))
            say(build, f'EYE{size[1]}', what=f'eye at each asked pitch, {size[0]}x{size[1]}', rows=rows, errors=P.errs[:3])
            P.ctx.close()
    guard(build, 'EYE', EYEP)

    def BACK():
        P = Page(b, build)
        P.ev("document.getElementById('drone').click()"); P.wait(1200); P.frames(3); P.wait(600)
        before = P.ev('({ pitch: SIM.map.getPitch(), zoom: SIM.map.getZoom(), maxZoom: SIM.map.getMaxZoom() })')
        P.ev('walkFps.enter()'); P.frames(3)
        P.ev("walkFps.press('w')"); P.wait(2000); P.ev("walkFps.release('w')"); P.frames(3)
        w = P.ev('(() => { const s = walkFps.state(); return { lon: s.lon, lat: s.lat }; })()')
        P.p.keyboard.press('v'); P.wait(900); P.frames(3); P.wait(2200)
        after = P.ev('({ on: walkFps.state().on, pitch: SIM.map.getPitch(), zoom: SIM.map.getZoom(), maxZoom: SIM.map.getMaxZoom() })')
        c = P.ev(CEN)
        say(build, 'BACK', what='Drone, first person, 2 s of W, then V', before={k: round(v, 2) for k, v in before.items()},
            after={k: (round(v, 2) if isinstance(v, (int, float)) and not isinstance(v, bool) else v) for k, v in after.items()},
            centre_from_walker_m=round(P.ev(DIST, [w, c]), 2), drone_lit=P.ev("document.getElementById('drone').classList.contains('on')"), errors=P.errs[:3])
        P.ctx.close()
    guard(build, 'BACK', BACK)


def new_only(b):
    def A():
        P = Page(b, NEW)
        P.ev("document.getElementById('walk').click()"); P.wait(1200)
        x, y = P.joy(); P.touch('touchStart', [(x, y)]); P.wait(400); P.touch('touchCancel', [])
        P.wait(200); c0 = P.ev(CEN); P.wait(1500); c1 = P.ev(CEN)
        say(NEW, 'A', what='bar Walk: moved after a cancelled touch', moved_m=round(P.ev(DIST, [c0, c1]), 2),
            knob_top=P.ev("document.getElementById('knob').style.top"), spd=P.ev("document.getElementById('spd').textContent"), errors=P.errs[:3])
        P.ctx.close()
    guard(NEW, 'A', A)

    def H():
        back = 'https://code.globalgrid2050.com/explore-code/pilot/?lat=51.1871717&lon=-1.7611949&h=90'
        P = Page(b, NEW, q=f'?lon=-1.7611949&lat=51.1871717&bearing=90&walk=1&back={quote(back, safe="")}', walking=True)
        P.frames(2)
        s = P.ev('walkFps.state()'); e = P.ev(EYE)
        say(NEW, 'H', what='walk=1 with bearing and back', on=s['on'], yaw=round(s['yaw'], 1), lon=s['lon'], lat=s['lat'],
            eye=None if e['eye'] is None else round(e['eye'], 2),
            back_href=P.ev("(document.getElementById('walk-here-back') || {}).href || null"),
            back_text=P.ev("(document.getElementById('walk-here-back') || {}).textContent || null"), errors=P.errs[:3])
        P.p.screenshot(path=str(OUT / 'walk-here-202612070220.png'))
        P.ctx.close()
        P = Page(b, NEW, q='?walk=1&back=https%3A%2F%2Fexample.com%2F', walking=True)
        P.wait(800)
        say(NEW, 'H2', what='a foreign back address', link=P.ev("!!document.getElementById('walk-here-back')"), refused=P.ev('SIM.walkHere.refused'), errors=P.errs[:3])
        P.ctx.close()
    guard(NEW, 'H', H)


ONLY = set(a for a in sys.argv[1:] if a in ('B2', 'EYE', 'BACK', 'A', 'H'))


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

    def eyes_ok(d, probe):
        rows = g(d, probe, 'rows') or []
        return bool(rows) and all(r['eye'] is not None and abs(r['eye'] - 1.7) <= 0.05 for r in rows)

    def eye_said(d, probe):   # where the eye is not 1.7 m, the words under the cross say the real height (202612070054's honesty)
        rows = g(d, probe, 'rows') or []
        return all(r['eye'] is None or abs(r['eye'] - 1.7) <= 0.1 or ('eye ' in (r['hud'] or '')) for r in rows)
    nb, ob = n.get('BACK', {}).get('after', {}), o.get('BACK', {}).get('after', {})
    checks = [
        ('B2 a cancelled run: nothing moves 2 to 3.5 s after the cancel (under 0.01 m)', (g(n, 'B2', 'window_m', 99)) < 0.01),
        ('B2 a cancelled run: last move within 1.5 s plus one frame', g(n, 'B2', 'last_move_s', 99) <= 1.5 + 4.2 / max(1, g(n, 'B2', 'frames_in_4s', 1))),
        ('EYE 390x844: eye 1.70 m (within 0.05) at every asked pitch', eyes_ok(n, 'EYE844')),
        ('EYE 430x932: eye 1.70 m (within 0.05) at every asked pitch', eyes_ok(n, 'EYE932')),
        ('EYE control: 202612070054 rose above 1.75 m at pitch 55 on 390x844 and said so', any(r['asked'] == 55 and r['eye'] and r['eye'] > 1.75 for r in (g(o, 'EYE844', 'rows') or [])) and eye_said(o, 'EYE844')),
        ('BACK leaving brings back the Drone view (pitch 60, zoom 16.5) over the walker', nb.get('on') is False and abs((nb.get('pitch') or 0) - 60) < 1.5 and abs((nb.get('zoom') or 0) - 16.5) < 0.15 and (99 if g(n, 'BACK', 'centre_from_walker_m') is None else g(n, 'BACK', 'centre_from_walker_m')) < 3),   # 0.0 is a value, not a missing one (run 1 read it as missing)
        ('BACK the zoom limit is back to 20 after leaving', nb.get('maxZoom') == 20),
        ('BACK control: 202612070054 landed at pitch 70, zoom 18.5', abs((ob.get('pitch') or 0) - 70) < 1.5 and abs((ob.get('zoom') or 0) - 18.5) < 0.15),
        ('A bar Walk lets go after a cancelled touch (regression)', g(n, 'A', 'moved_m', 99) < 0.05),
        ('H walk=1 arrives walking, facing the bearing (90), eye 1.7 m (regression)', g(n, 'H', 'on') is True and abs((g(n, 'H', 'yaw') or 0) - 90) < 1 and abs((g(n, 'H', 'eye') or 0) - 1.7) < 0.05),
        ('H back link shown for Drone View (regression)', (g(n, 'H', 'back_text') or '').endswith('Back to Drone View')),
        ('H2 a foreign back address is refused (regression)', g(n, 'H2', 'link') is False and g(n, 'H2', 'refused') is True),
        ('no page errors in the candidate', not any(v.get('errors') for v in n.values() if isinstance(v, dict)) and not any(k.endswith('ERROR') for k in n)),
    ]
    if ONLY:
        checks = [c for c in checks if c[0].split(' ')[0].rstrip('2') in ONLY or c[0].startswith('no page') or (c[0].startswith('H2') and 'H' in ONLY)]
    ok = True
    for label, good in checks:
        print(('PASS ' if good else 'FAIL ') + label, flush=True)
        ok = ok and good
    print(f'# {round(time.time() - t0)} s; {sum(1 for _, g_ in checks if g_)} passed, {sum(1 for _, g_ in checks if not g_)} failed', flush=True)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
