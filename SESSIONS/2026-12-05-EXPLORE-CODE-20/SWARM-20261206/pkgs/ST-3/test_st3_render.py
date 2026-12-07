"""ST-3 renders (one browser run): Drone View at the owner's pose over Thorpe Marsh (53.57809, -1.08390, 68 m, heading 300),
phone profile 390x844 at 2x with touch, Chromium. Four pages: the base slice d027a44 (before), the ST-3 tree with the
Substation detail layer in WebGL (with build-up frames), the same with ?subgl=0 (the 2D fallback), and the layer switched
off. Data from local copies (GridAtlas clone, the line-points release, the outline file, See Through's saved detail);
every other host is aborted, so the ground is the dark view navigator (imagery refused). Prints one JSON line per page:
WebGL available and its renderer, the layer's state, frame intervals, page errors. Lane ST-3. Apache-2.0."""
import hashlib, http.server, importlib.util, json, os, shutil, socketserver, statistics, tempfile, threading, time
from pathlib import Path

POSE = '#at=53.57809,-1.08390,68,300'
OUT = Path('/tmp/vk/build/ST-3/shots')
GA = Path('/home/claude/gridatlas')
LP = Path(os.environ.get('LINE_POINTS', '/tmp/vk/build/I3/lp/data/line-points/202612061900'))
FP = Path(os.environ.get('PYLONS_FP', '/home/claude/src/globalgrid2050/energy-transition-simulator/202609282123/mod/substations-footprints.odbl.json'))
OSM = Path('/tmp/vk/build/ST-3/fixtures/osm')
TREES = {'base': Path('/tmp/vk/build/wt/I5-dv5b/tools/explore/theme'), 'st3': Path('/tmp/vk/build/wt/ST-3-ci/tools/explore/theme')}


def build(theme: Path) -> Path:
    site = Path(tempfile.mkdtemp(prefix='st3-site-'))
    (site / 'index.html').write_text('<!doctype html><title>Explore Code</title>')
    spec = importlib.util.spec_from_file_location('inject_' + theme.parent.parent.parent.name.replace('-', '_'), theme / 'inject.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.run(site, quiet=True)
    return site


def serve(site: Path):
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k): super().__init__(*a, directory=str(site), **k)
        def log_message(self, *a): pass
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), H); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def local_for(url: str):
    u = url.split('?')[0].split('#')[0]
    for pre in ('https://gridatlas.globalgrid2050.com/', 'https://ventusltd.github.io/gridatlas/'):
        if u.startswith(pre):
            rest = u[len(pre):]
            if rest.startswith('data/line-points/202612061900/'): return LP / rest.split('/')[-1]
            return GA / rest
    if u.startswith('https://raw.githubusercontent.com/Ventusltd/gridatlas/'):
        rest = u.split('/', 6)[6]
        if rest.startswith('data/line-points/202612061900/'): return LP / rest.split('/')[-1]
        return GA / rest
    if u.endswith('/mod/substations-footprints.odbl.json') and 'globalgrid2050' in u: return FP
    if u.startswith('https://ventusltd.github.io/kuiper-belt/see-through/202611020012/data/osm/'): return OSM / u.split('/')[-1]
    return None


def test_renders():
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    sites = {k: build(t) for k, t in TREES.items()}
    srvs = {k: serve(s) for k, s in sites.items()}
    report = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        def page_for(tree, query='', storage=None, pose=POSE, reduced=False):
            ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, reduced_motion='reduce' if reduced else 'no-preference')
            if storage:
                ctx.add_init_script('(function(){' + ''.join(f'localStorage.setItem({json.dumps(k)},{json.dumps(v)});' for k, v in storage.items()) + '})();')
            asked = []
            def route(r):
                url = r.request.url
                if url.startswith('http://127.0.0.1'): return r.continue_()
                f = local_for(url)
                if f is not None and Path(f).is_file():
                    asked.append(url.split('?')[0]); return r.fulfill(path=str(f), headers={'access-control-allow-origin': '*', 'content-type': 'application/json'})
                return r.abort()
            ctx.route('**/*', route)
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
            pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:300]) if m.type == 'error' else None)
            pg.on('response', lambda r: errs.append('http ' + str(r.status) + ': ' + r.url.split('?')[0][-120:]) if r.status >= 400 else None)
            port = srvs[tree].server_address[1]
            pg.goto(f'http://127.0.0.1:{port}/pilot/index.html{query}{pose}', wait_until='load')
            return ctx, pg, errs, asked
        def shot(pg, name):
            p = OUT / name; pg.screenshot(path=str(p)); h = hashlib.sha256(p.read_bytes()).hexdigest(); return {'file': str(p), 'sha256': h}
        def frames(pg):
            iv = pg.evaluate('''() => new Promise(res => { const t = []; let last = 0, n = 0; function f(now) { if (last) t.push(now - last); last = now; if (++n < 120) requestAnimationFrame(f); else res(t); } requestAnimationFrame(f); })''')
            iv = sorted(iv); return {'frames': len(iv), 'p50_ms': round(statistics.median(iv), 1), 'p90_ms': round(iv[int(len(iv) * 0.9) - 1], 1)} if iv else {}
        gl_info = '''() => { const c = document.createElement('canvas'), g = c.getContext('webgl'); if (!g) return { webgl: false };
            const d = g.getExtension('WEBGL_debug_renderer_info'); return { webgl: true, renderer: d ? g.getParameter(d.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER) }; }'''
        ready = '''() => { const a = PILOT.layer('grid') && PILOT.layer('grid')._api; return !!(a && a.state.subs.state === 'ready' && a.state['400'].state === 'ready'); }'''
        # 1. base slice (before)
        ctx, pg, errs, asked = page_for('base')
        pg.wait_for_function(ready, timeout=60000); pg.wait_for_timeout(9000)
        r = {'page': 'base d027a44 (before)', 'gl': pg.evaluate(gl_info), 'shot': shot(pg, 'st3-base-thorpe.png'), 'time': frames(pg), 'errors': errs[:8]}
        report.append(r); ctx.close()
        # 2. ST-3, WebGL, with build-up frames
        ctx, pg, errs, asked = page_for('st3')
        pg.wait_for_function(ready, timeout=60000)
        pg.wait_for_function('() => PILOT.subdetail && PILOT.subdetail.stats().standing.some(s => s.phase !== "loading")', timeout=60000)
        anim = []
        for want in (1.6, 2.6, 3.8, 5.0):
            pg.wait_for_function(f'() => Math.max(...PILOT.subdetail.stats().standing.map(s => s.t)) >= {want}', timeout=30000)
            a = shot(pg, f'st3-webgl-anim-{want:.1f}s.png'); a['t_after_shot'] = round(pg.evaluate('() => Math.max(...PILOT.subdetail.stats().standing.map(s => s.t))'), 2); a['t'] = want; anim.append(a)
        pg.wait_for_timeout(8000)
        st = pg.evaluate('() => PILOT.subdetail.stats()')
        r = {'page': 'ST-3 WebGL', 'gl': pg.evaluate(gl_info), 'mode': st['mode'], 'sites': st['sites'], 'refused': st['refused'],
             'standing': [{k: s[k] for k in ('i', 'name', 'kv', 'fence', 'busbars', 'transformers', 'bays', 'towers', 'towersInfill', 'osm', 'phase', 'segs')} for s in st['standing']],
             'cablesOut': st.get('cablesOut'), 'row': pg.evaluate('() => PILOT.subdetail.row()'),
             'canvas': pg.evaluate('() => { const c = document.querySelector("canvas.p-subdetail-gl"); return c ? { w: c.width, h: c.height, display: c.style.display, prev: c.previousElementSibling && c.previousElementSibling.id } : null; }'),
             'shot': shot(pg, 'st3-webgl-thorpe.png'), 'anim': anim, 'time': frames(pg), 'errors': errs[:8], 'asked': sorted(set(a for a in asked if 'kuiper-belt' in a or 'footprints' in a))}
        report.append(r); ctx.close()
        # 3. ST-3, the 2D fallback
        ctx, pg, errs, asked = page_for('st3', '?subgl=0')
        pg.wait_for_function(ready, timeout=60000)
        pg.wait_for_function('() => PILOT.subdetail && PILOT.subdetail.stats().standing.some(s => s.phase === "orbit")', timeout=60000); pg.wait_for_timeout(1500)
        st = pg.evaluate('() => PILOT.subdetail.stats()')
        r = {'page': 'ST-3 2D fallback (?subgl=0)', 'mode': st['mode'], 'frame': st['frame'], 'shot': shot(pg, 'st3-2d-thorpe.png'), 'time': frames(pg), 'errors': errs[:8]}
        report.append(r); ctx.close()
        # 3b. ST-3, reduced motion: every model standing at once
        ctx, pg, errs, asked = page_for('st3', '', None, POSE, True)
        pg.wait_for_function(ready, timeout=60000)
        pg.wait_for_function('() => PILOT.subdetail && PILOT.subdetail.stats().standing.length >= 3 && PILOT.subdetail.stats().standing.every(s => s.phase !== "loading")', timeout=60000); pg.wait_for_timeout(600)
        st = pg.evaluate('() => PILOT.subdetail.stats()')
        r = {'page': 'ST-3 WebGL, reduced motion', 'reduced': st['reduced'], 'phases': [[s['i'], s['phase'], round(s['t'], 2), s['end']] for s in st['standing']], 'shot': shot(pg, 'st3-webgl-reduced.png'), 'errors': errs[:8]}
        report.append(r); ctx.close()
        # 3c. ST-3, turned to heading 232: row 530 (Thorpe Marsh Substation, 400 kV) and row 3459 in view
        ctx, pg, errs, asked = page_for('st3', '', None, '#at=53.57809,-1.08390,68,232')
        pg.wait_for_function(ready, timeout=60000)
        pg.wait_for_function('() => PILOT.subdetail && PILOT.subdetail.stats().standing.some(s => s.i === 530 && s.phase === "orbit")', timeout=90000); pg.wait_for_timeout(1000)
        st = pg.evaluate('() => PILOT.subdetail.stats()')
        r = {'page': 'ST-3 WebGL, heading 232', 'sites': st['sites'], 'standing': [[s['i'], s['name'], s['bays'], s['towers'], s['busbars']] for s in st['standing']], 'shot': shot(pg, 'st3-webgl-thorpe-hdg232.png'), 'time': frames(pg), 'errors': errs[:8]}
        report.append(r); ctx.close()
        # 4. ST-3, the layer switched off (the look as before)
        ctx, pg, errs, asked = page_for('st3', '', {'p-subdetail-on': '0'})
        pg.wait_for_function(ready, timeout=60000); pg.wait_for_timeout(9000)
        r = {'page': 'ST-3 layer off', 'row': pg.evaluate('() => PILOT.subdetail ? PILOT.subdetail.row() : null'), 'shot': shot(pg, 'st3-off-thorpe.png'), 'time': frames(pg), 'errors': errs[:8]}
        report.append(r); ctx.close()
        br.close()
    for s in srvs.values(): s.shutdown()
    for s in sites.values(): shutil.rmtree(s, ignore_errors=True)
    (OUT / 'report.json').write_text(json.dumps(report, indent=1))
    for r in report: print(json.dumps(r)[:1500])
    assert report[1]['mode'] in ('webgl', '2d') and report[1]['standing'], report[1]
