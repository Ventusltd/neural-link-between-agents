"""V2-G browser probes: Grid Explorer 202612070939 (the bar's Walk labelled "Glide", words only) against its parent
202612070220 (the control). Headless Chromium, 390x844 (the bar also at 360x800, 430x932 and 844x390), touch
(is_mobile, has_touch; taps are touch taps). Network routed locally as in GE1's /tmp/vk/build/GE1/test_walk.py: both
builds from a read-only snapshot of the branch head's committed bytes (git archive), MapLibre 4.7.1 from npm, GridAtlas
data from the gridatlas clone, the Terrarium DEM from GE1's synthetic sloped tile; everything else refused (imagery,
EA WCS, Overpass).
Probes, on each build:
  L  words and layout, then the glide: the bar's view buttons, the View menu, the Controls help, first person's button;
     the bar at four sizes; Glide tapped (camera, lit button, speed line, the LiDAR arrival line); the glide's speed with
     W held (each frame's move over its capped frame time); key 3 then 1; key 2 then View > Glide (1); View > First
     person (first person on, eye height, its help); Glide tapped while walking.
  H  Drone View's Walk here: walk=1, bearing 90 and a back address: first person, facing 90, eye 1.7 m; the glide not
     lit and the page still in its map view (speed line "map ·"); the back link.
Prints one JSON line per probe, then PASS/FAIL lines and "N passed, M failed". Exit 0 only if every check passes.
Lesson kept (WALK-2): a measured 0.0 is a result; missing values are tested with `is None`, never with `or`.
"""
import hashlib, json, pathlib, sys, time
from urllib.parse import quote
from playwright.sync_api import sync_playwright

SNAP = pathlib.Path('/tmp/vk/build/V2-G/snap')
ML = pathlib.Path('/tmp/vk/build/GE1/dl/maplibre/package/dist')
GA = pathlib.Path('/home/claude/gridatlas')
DEM = pathlib.Path('/tmp/vk/build/GE1/walk/slope.png').read_bytes()
OLD, NEW = '202612070220', '202612070939'
OUT = pathlib.Path('/tmp/vk/build/V2-G/shots')
CT = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
      '.geojson': 'application/json', '.css': 'text/css'}
R = {}
T0 = time.time()


def serve(route, path, cors=False):
    if not path.is_file():
        return route.fulfill(status=404, body='')
    h = {'content-type': CT.get(path.suffix, 'application/octet-stream')}
    if cors:
        h['access-control-allow-origin'] = '*'
    route.fulfill(status=200, headers=h, body=path.read_bytes())


def router(route):
    u = route.request.url.split('?')[0]
    if u.startswith('https://globalgrid2050.com/energy-transition-simulator/'):
        return serve(route, SNAP / u[len('https://globalgrid2050.com/'):])
    if u.startswith('https://cdn.jsdelivr.net/npm/maplibre-gl@4.7.1/dist/'):
        return serve(route, ML / u.rsplit('/', 1)[1])
    if u.startswith('https://gridatlas.globalgrid2050.com/'):
        return serve(route, GA / u[len('https://gridatlas.globalgrid2050.com/'):], cors=True)
    if u.startswith('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/'):
        return route.fulfill(status=200, headers={'content-type': 'image/png', 'access-control-allow-origin': '*'}, body=DEM)
    return route.abort('blockedbyclient')


class Page:
    def __init__(self, b, build, q='', walking=False):
        self.ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        self.p = self.ctx.new_page()
        self.errs = []
        self.p.on('pageerror', lambda e: self.errs.append(str(e)[:200]))
        self.p.route('**/*', router)
        self.p.goto(f'https://globalgrid2050.com/energy-transition-simulator/{build}/overlay.html' + q, wait_until='load')
        self.p.wait_for_function('window.SIM && window.SIM.map && window.walkFps && window.SIM.menu', timeout=60000)
        # a page that starts walking (walk=1) moves the camera every frame, so the map never reports loaded(): wait for the walk
        self.p.wait_for_function('window.walkFps.state().on' if walking else 'window.SIM.map.loaded()', timeout=60000)
        # Headless Chromium keeps an emulated mouse pointer at (0, 0), over the menu bar's "File" title (run 1's picture shows
        # File in its hover look before any tap). After a touch tap opened View, a fake mouse move from that pointer
        # "entered" File, and the menu's desktop hover-to-switch opened File instead (run 1, in both builds). A phone has
        # no resting pointer: park it over the map, clear of every control, before anything is tapped.
        self.p.mouse.move(195, 420)
        self.p.wait_for_timeout(1500)

    def ev(self, js, arg=None):
        return self.p.evaluate(js, arg) if arg is not None else self.p.evaluate(js)

    def wait(self, ms):
        self.p.wait_for_timeout(ms)

    def tap(self, sel):
        self.p.tap(sel, timeout=15000)


def say(build, name, **kw):
    R.setdefault(build, {})[name] = kw
    print(json.dumps({'build': build, 'probe': name, 't': round(time.time() - T0), **kw}), flush=True)


WORDS = """async () => {
  const t = e => e ? e.textContent.trim() : null, w = document.getElementById('walk'), fps = document.getElementById('walk-fps');
  const item = k => t(SIM.menu.element(k));
  const html = await (await fetch('overlay.html')).text(), m = html.match(/<div id="info">([^<]*)</);
  return { bar: t(w), bar_title: w.getAttribute('title'), bar_aria: w.getAttribute('aria-label'), in_views: !!w.closest('#sim-menu .gm-views'),
    views: [...document.querySelectorAll('#sim-menu .gm-views button')].map(t),
    view_items: [item('walk-item'), item('drone-item'), item('map-item')], fps_item: t(fps), fps_title: fps ? fps.getAttribute('title') : null,
    help_served: m ? m[1] : null, help_live: t(document.getElementById('info')), spd: t(document.getElementById('spd')) };
}"""
LAYOUT = """() => {
  const r = e => { const b = e.getBoundingClientRect(); return [+b.left.toFixed(1), +b.top.toFixed(1), +b.right.toFixed(1), +b.bottom.toFixed(1)]; };
  const nav = document.getElementById('sim-menu'), titles = [...nav.querySelectorAll('.gm-title')], views = [...nav.querySelectorAll('.gm-views button')];
  return { w: innerWidth, h: innerHeight, views: views.map(b => [b.textContent.trim(), r(b)]), about_right: r(titles[titles.length - 1])[2],
    first_view_left: r(views[0])[0], last_view_right: r(views[views.length - 1])[2], nav_scroll: nav.scrollWidth, nav_client: nav.clientWidth,
    texts_fit: views.every(b => b.scrollWidth <= b.clientWidth + 0.5) };
}"""
STATE = """() => { const m = SIM.map, lit = id => { const e = document.getElementById(id); return !!(e && e.classList.contains('on')); };
  return { pitch: +m.getPitch().toFixed(2), zoom: +m.getZoom().toFixed(3), lit: ['walk', 'drone', 'map2d', 'walk-fps'].filter(lit),
    spd: document.getElementById('spd').textContent, fps_on: walkFps.state().on }; }"""
ALT = """() => { const m = SIM.map, cp = m.transform.getCameraPosition(), s = walkFps.state();
  return { on: s.on, yaw: s.yaw, eye: s.ground == null ? null : +(cp.altitude - s.ground).toFixed(3), ground: s.ground, pitch: +m.getPitch().toFixed(2),
    info: document.getElementById('info').textContent.slice(0, 400) }; }"""
ARRIVED = "() => window.__lidarStream ? [...window.__lidarStream.tiles.values()].map(t => t.arrived || null).filter(v => v !== null) : null"
REC_START = """() => { const rec = []; let stop = false;
  const f = t => { const c = SIM.map.getCenter(); rec.push([t, c.lng, c.lat]); if (!stop) requestAnimationFrame(f); };
  requestAnimationFrame(f); window.__v2g = { rec, end() { stop = true; } }; }"""
REC_END = """() => { const r = __v2g.rec; __v2g.end(); const v = []; let total = 0;
  for (let i = 1; i < r.length; i++) {
    const k = 111320 * Math.cos(r[i - 1][2] * Math.PI / 180), d = Math.hypot((r[i][1] - r[i - 1][1]) * k, (r[i][2] - r[i - 1][2]) * 111320);
    const dt = Math.min(0.1, (r[i][0] - r[i - 1][0]) / 1000); total += d; if (d > 1e-6 && dt > 0) v.push(d / dt); }
  v.sort((a, b) => a - b);
  return { frames: r.length, moving_frames: v.length, median_mps: v.length ? +v[v.length >> 1].toFixed(3) : null,
    min_mps: v.length ? +v[0].toFixed(3) : null, max_mps: v.length ? +v[v.length - 1].toFixed(3) : null, total_m: +total.toFixed(2) }; }"""


def guard(build, name, fn):
    if time.time() - T0 > 470:   # brun stops a run at 600 s (a failure, not a retry): keep time to print the summary
        say(build, name + ' ERROR', error='not run: time budget (470 s) spent')
        return
    try:
        fn()
    except Exception as e:
        say(build, name + ' ERROR', error=str(e)[:400])


def probe_L(b, build):
    shot = build == NEW
    def L():
        P = Page(b, build)
        try:
            P.p.wait_for_function('window.__lidarStream', timeout=20000)
        except Exception:
            pass
        say(build, 'words', **P.ev(WORDS))
        sizes = {}
        for w, h in ((390, 844), (360, 800), (430, 932), (844, 390)):
            P.p.set_viewport_size({'width': w, 'height': h}); P.wait(400)
            sizes[f'{w}x{h}'] = P.ev(LAYOUT)
        P.p.set_viewport_size({'width': 390, 'height': 844}); P.wait(600)
        say(build, 'layout', sizes=sizes)
        P.p.screenshot(path=str(OUT / f'{build}-bar.png'), clip={'x': 0, 'y': 0, 'width': 390, 'height': 64})
        P.tap('#walk'); P.wait(2600)
        st = P.ev(STATE)
        say(build, 'glide tapped', **st, arrived=P.ev(ARRIVED))
        P.ev(REC_START); P.p.keyboard.down('w'); P.wait(3000); P.p.keyboard.up('w'); P.wait(700)
        say(build, 'glide speed (W held 3 s)', **P.ev(REC_END))
        P.p.keyboard.press('3'); P.wait(2600); s3 = P.ev(STATE)
        P.p.keyboard.press('1'); P.wait(2600)
        say(build, 'key 3 then 1', after3=s3, after1=P.ev(STATE))
        # From here each step is guarded on its own (run 1: one failed tap stopped every later step, in both builds).
        def open_view(tag):
            # the person's way: a touch tap on the "View" title; what it opened is recorded. If it opened anything else,
            # the menu's own hook opens View so that the steps after it still run (the check reads opened_by_tap).
            P.tap('#sim-menu .gm-title[data-menu="View"]'); P.wait(600)
            got = P.ev('SIM.menu.openName()')
            if got != 'View':
                P.ev("SIM.menu.open('View')"); P.wait(400)
            return got

        def view_item():
            P.p.keyboard.press('2'); P.wait(2600); s2 = P.ev(STATE)
            opened = open_view('item')
            if shot:
                P.p.screenshot(path=str(OUT / f'{build}-view-menu.png'))
            P.tap('.gm-panel[data-menu="View"] button[data-key="walk-item"]'); P.wait(2600)
            say(build, 'key 2 then View > Glide (1)', after2=s2, opened_by_tap=opened, after_item=P.ev(STATE), menu_open=P.ev('SIM.menu.openName()'))
        guard(build, 'L view item', view_item)
        P.ev('SIM.menu.close()'); P.wait(300)

        def controls():
            P.tap('#help-toggle'); P.wait(600)
            help_text = P.ev("document.getElementById('help').textContent")
            opened = P.ev('SIM.menu.openName()')
            if shot:
                P.p.screenshot(path=str(OUT / f'{build}-controls-help.png'))
            say(build, 'controls help', opened=opened, text=help_text[:300])
        guard(build, 'L controls', controls)
        P.ev('SIM.menu.close()'); P.wait(300)

        def first_person():
            opened = open_view('fps')
            P.tap('.gm-panel[data-menu="View"] #walk-fps'); P.wait(3000)
            a = P.ev(ALT); P.ev('SIM.menu.close()'); P.wait(300)
            say(build, 'View > First person', **a, opened_by_tap=opened, state=P.ev(STATE))
            if shot:
                P.p.screenshot(path=str(OUT / f'{build}-first-person.png'))
        guard(build, 'L first person', first_person)

        def glide_while_walking():
            if not P.ev('walkFps.state().on'):      # only if first person could not be entered above; the check reads that step
                P.ev('walkFps.enter()'); P.wait(3000)
            P.tap('#walk'); P.wait(2600)
            say(build, 'Glide tapped while walking', **P.ev(STATE))
        guard(build, 'L glide while walking', glide_while_walking)
        say(build, 'L page errors', errors=P.errs[:3])
        P.ctx.close()
    guard(build, 'L', L)


def probe_H(b, build):
    def H():
        back = 'https://code.globalgrid2050.com/explore-code/pilot/?lat=51.1871717&lon=-1.7611949&h=90'
        P = Page(b, build, q=f'?lon=-1.7611949&lat=51.1871717&bearing=90&walk=1&back={quote(back, safe="")}', walking=True)
        P.wait(1500)
        a = P.ev(ALT)
        say(build, 'Walk here (walk=1)', on=a['on'], yaw=None if a['yaw'] is None else round(a['yaw'], 2), eye=a['eye'], pitch=a['pitch'],
            state=P.ev(STATE), started=P.ev('SIM.walkHere.started'), bar=P.ev("document.getElementById('walk').textContent"),
            back_text=P.ev("(document.getElementById('walk-here-back') || {}).textContent || null"), errors=P.errs[:3])
        if build == NEW:
            P.p.screenshot(path=str(OUT / f'{build}-walk-here.png'))
        P.ctx.close()
    guard(build, 'H', H)


def main():
    files = {f: hashlib.sha256((SNAP / 'energy-transition-simulator' / NEW / f).read_bytes()).hexdigest()[:16]
             for f in ('overlay.html', 'mod/menu-bar.js', 'mod/walk-fps.js', 'mod/lidar-stream.js')}
    print(json.dumps({'snapshot': str(SNAP), 'child_sha256_16': files}), flush=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        for build in (NEW, OLD):
            probe_L(b, build)
        for build in (NEW, OLD):
            probe_H(b, build)
        b.close()
    checks = evaluate(R)
    passed = sum(1 for _, good in checks if good)
    for label, good in checks:
        print(('PASS ' if good else 'FAIL ') + label, flush=True)
    print(f'# {round(time.time() - T0)} s; {passed} passed, {len(checks) - passed} failed', flush=True)
    (OUT / 'results.json').write_text(json.dumps(R, indent=1))
    sys.exit(0 if passed == len(checks) else 1)


def evaluate(R):
    n, o = R.get(NEW, {}), R.get(OLD, {})
    g = lambda d, probe, key: (d.get(probe) or {}).get(key)
    near = lambda v, x, tol: v is not None and abs(v - x) <= tol
    W, Wo = n.get('words') or {}, o.get('words') or {}
    lay = (n.get('layout') or {}).get('sizes') or {}
    gt, gto = n.get('glide tapped') or {}, o.get('glide tapped') or {}
    sp, spo = n.get('glide speed (W held 3 s)') or {}, o.get('glide speed (W held 3 s)') or {}
    k31, k2 = n.get('key 3 then 1') or {}, n.get('key 2 then View > Glide (1)') or {}
    fp, gw = n.get('View > First person') or {}, n.get('Glide tapped while walking') or {}
    h, ho = n.get('Walk here (walk=1)') or {}, o.get('Walk here (walk=1)') or {}
    glide = lambda s: bool(s) and near(s.get('pitch'), 80, 0.5) and near(s.get('zoom'), 18.5, 0.05) and s.get('lit') == ['walk'] and s.get('spd') == 'glide · 10 m/s · 36 km/h'
    lay_ok = lambda L: bool(L) and L['last_view_right'] <= L['w'] + 0.5 and L['about_right'] <= L['first_view_left'] + 0.5 and L['nav_scroll'] <= L['nav_client'] + 1 and L['texts_fit']
    arrived = gt.get('arrived')
    help_panel = g(n, 'controls help', 'text')
    print(json.dumps({'note': 'Controls panel shows the default help', 'value': help_panel is not None and 'Glide (1), Drone (2), Map (3).' in help_panel}), flush=True)
    checks = [
        ('L the bar reads Glide, Drone, Map (control: Walk, Drone, Map), in the menu bar\'s view group',
         W.get('bar') == 'Glide' and W.get('views') == ['Glide', 'Drone', 'Map'] and W.get('in_views') is True and Wo.get('views') == ['Walk', 'Drone', 'Map']),
        ('L no tooltip or label on the button still says Walk', all(v is None or ('Walk' not in v) for v in (W.get('bar_title'), W.get('bar_aria')))),
        ('L View menu: "Glide (1)", "Drone (2)", "Map (3)"; first person keeps "First person" and its tooltip',
         W.get('view_items') == ['Glide (1)', 'Drone (2)', 'Map (3)'] and W.get('fps_item') == 'First person' and W.get('fps_title') == 'First-person walk, eye at 1.7 m (V)'),
        ('L Controls help: "Glide (1), Drone (2), Map (3)." as served (control: "Walk (1), ..."); the Controls panel shows no "Walk (1)"',
         (W.get('help_served') or '').startswith('Glide (1), Drone (2), Map (3).') and (Wo.get('help_served') or '').startswith('Walk (1), Drone (2), Map (3).')
         and help_panel is not None and 'Walk (1)' not in help_panel and g(n, 'controls help', 'opened') == 'Help'),
        ('L the bar fits at 390x844, 360x800, 430x932 and 844x390 (inside the screen, after About, no overflow, text not clipped)',
         len(lay) == 4 and all(lay_ok(L) for L in lay.values())),
        ('L Glide tapped: pitch 80, zoom 18.5, Glide lit, "glide · 10 m/s · 36 km/h"', glide(gt)),
        ('L Glide tapped: the same camera as the control\'s Walk (control said "walk · 10 m/s · 36 km/h")',
         near(gt.get('pitch'), gto.get('pitch') if gto.get('pitch') is not None else -99, 0.5) and near(gt.get('zoom'), gto.get('zoom') if gto.get('zoom') is not None else -99, 0.05)
         and gto.get('spd') == 'walk · 10 m/s · 36 km/h'),
        ('L glide speed with W: 10 m/s a frame (median), the same as the control', near(sp.get('median_mps'), 10, 0.2) and near(spo.get('median_mps'), sp.get('median_mps') if sp.get('median_mps') is not None else -99, 0.2)),
        ('L the LiDAR arrival line says "Arrived (Glide)" (control: "Arrived (Walk)")',
         arrived is not None and any(a.startswith('Arrived (Glide)') for a in arrived) and not any(a.startswith('Arrived (Walk)') for a in arrived)
         and gto.get('arrived') is not None and any(a.startswith('Arrived (Walk)') for a in gto.get('arrived'))),
        ('L key 1 is the glide (after key 3: map)', glide(k31.get('after1')) and (k31.get('after3') or {}).get('lit') == ['map2d']),
        ('L a touch tap on "View" opens View; its "Glide (1)" is the glide (after key 2: drone); the menu closes',
         k2.get('opened_by_tap') == 'View' and glide(k2.get('after_item')) and (k2.get('after2') or {}).get('lit') == ['drone'] and k2.get('menu_open') == ''),
        ('L View > First person (touch taps): first person on, eye 1.70 m (within 0.15)', fp.get('opened_by_tap') == 'View' and fp.get('on') is True and near(fp.get('eye'), 1.7, 0.15)),
        ('L first person\'s help: "First-person walk", "V, or Glide, Drone or Map, to leave"',
         (fp.get('info') or '').startswith('First-person walk.') and 'V, or Glide, Drone or Map, to leave' in (fp.get('info') or '')),
        ('L Glide tapped while walking (entered from View > First person): first person off, the glide on (as before)',
         fp.get('on') is True and gw.get('fps_on') is False and glide(gw)),
        ('H Walk here (walk=1): first person on, facing 90, eye 1.70 m (within 0.15)', h.get('on') is True and near(h.get('yaw'), 90, 1) and near(h.get('eye'), 1.7, 0.15) and h.get('started') is True),
        ('H Walk here lands in first person, not the glide: Glide not lit, the page in its map view ("map ·")',
         'walk' not in ((h.get('state') or {}).get('lit') or ['walk']) and 'walk-fps' in ((h.get('state') or {}).get('lit') or []) and ((h.get('state') or {}).get('spd') or '').startswith('map ·') and h.get('bar') == 'Glide'),
        ('H Walk here: the same as the control (on, facing, lit, view) and the back link', ho.get('on') is True and ho.get('yaw') == h.get('yaw')
         and (ho.get('state') or {}).get('lit') == (h.get('state') or {}).get('lit') and ((ho.get('state') or {}).get('spd') or '').startswith('map ·')
         and (h.get('back_text') or '').endswith('Back to Drone View')),
        ('no page errors and no probe errors in the candidate', not any(v.get('errors') for v in n.values() if isinstance(v, dict)) and not any(k.endswith('ERROR') for k in n)),
    ]
    return [(label, bool(good)) for label, good in checks]


if __name__ == '__main__':
    main()
