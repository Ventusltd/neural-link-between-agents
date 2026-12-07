"""TF20 labels in a phone-sized browser (Playwright Chromium, 390x844, touch, mobile), on two trees, one browser run.

What the headless harness cannot prove and this measures (owner, 23:28: pictures, touch and layout in headless mobile
browsers; VR-1 lane B: measured / LiDAR-derived / procedural clear on every view; unknown never zero):
  A. train/4c-pre (the pylons): at Thorpe Marsh with pylons standing, can a person read that their positions are
     estimated without opening anything? The words are in the credit line (one nowrap 10 px line); the harness put
     them at character 651 of 827. Measured here: the box of those words against the credit line's visible box, and
     whether any other visible text on screen says "estimated".
  B. pkg/TF20 (train/5-pre + TF20's two fixes): the substation card at Thorpe Marsh shows "Illustrative public-data
     model; not live." inside the screen at 390x844 (not cut off below the fold), and Go to's "Where am I" says the
     ground height is unknown when no terrain loads (every outside host is aborted here, so none does).
Real data: GridAtlas atlas-v9 release files read with `git show origin/main:...` from the local clone
(© OpenStreetMap contributors, ODbL), served through the ?ga= localhost override. Every outside host is aborted.
Screenshots and the numbers: $TF20_OUT (default /tmp/vk/build/TF20/browser/out).
Run (browser slot only): /tmp/vk/build/bin/brun.sh --all TF20 python3 -m pytest -q /tmp/vk/build/TF20/browser/test_tf20_labels_browser.py
"""
from __future__ import annotations

import functools, http.server, importlib.util, json, os, shutil, socketserver, subprocess, tempfile, threading
from pathlib import Path

import pytest

OUT = Path(os.environ.get('TF20_OUT', '/tmp/vk/build/TF20/browser/out'))
TREES = {'4c': Path(os.environ.get('TF20_4C', '/tmp/vk/build/TF20/trees/4c/tools/explore/theme')),
         'tf20': Path(os.environ.get('TF20_PKG', '/tmp/vk/build/wt/TF20/tools/explore/theme'))}
GA = os.environ.get('GA_REPO', '/home/claude/gridatlas')
REL = 'atlas/releases/202608300453-atlas-v9/data/'
FILES = ['grid_400kv.geojson', 'grid_275kv.geojson', 'grid_132kv.geojson', 'grid_66kv.geojson', 'grid_substations.geojson']
THORPE = (53.5755438, -1.0894264)     # Thorpe Marsh Substation, atlas-v9 grid_substations.geojson
REPD = 'data/repd_browser_registry_202611132345.json'   # the registry Drone View loads (GridAtlas)
import re as _re0
LP_PIN, LP_REL = 'e8a8017981609e0ef990207596a90a1194ad032a', '202612061900'   # pilot-pylons.js LP_PIN and LP_RELEASE (GridAtlas PR 173)
LP_RX = _re0.compile(r'(gridatlas[^/]*/|Ventusltd/gridatlas/[0-9a-f]{40}/)(?:.*?)data/line-points/' + LP_REL + r'/([\w.]+)$')
GA_HOSTS = ('https://gridatlas.globalgrid2050.com/', 'https://ventusltd.github.io/gridatlas/', 'https://raw.githubusercontent.com/Ventusltd/gridatlas/')
_MIRROR = {}
def ga_mirror(url):
    """The bytes a GridAtlas host would serve for url, read from the local clone with git show (origin/main, or the commit a raw
    URL names); None when the URL is not a GridAtlas host's or the file is not there. As A2's harness mirror does (run 3 showed
    that a ?ga= fixture keeps real-data pylons down by design: PILOT.seen trusts the release only from its own hosts)."""
    u = url.split('?', 1)[0].split('#', 1)[0]
    for h in GA_HOSTS:
        if not u.startswith(h):
            continue
        rest, ref = u[len(h):], 'origin/main'
        if h.startswith('https://raw.'):
            ref, _, rest = rest.partition('/')
            if not _re0.fullmatch(r'[0-9a-f]{40}|main', ref):
                return None
            ref = 'origin/main' if ref == 'main' else ref
        key = ref + ':' + rest
        if key not in _MIRROR:
            r = subprocess.run(['git', '-C', GA, 'show', key], capture_output=True)
            _MIRROR[key] = r.stdout if r.returncode == 0 else None
        return _MIRROR[key]
    return None
LP_FILES = {}
for _f in ('grid_400kv.points.json', 'grid_275kv.points.json', 'grid_220kv.points.json', 'grid_132kv.points.json', 'grid_66kv.points.json', 'manifest.json'):
    try:
        LP_FILES[_f] = subprocess.run(['git', '-C', GA, 'show', f'{LP_PIN}:data/line-points/{LP_REL}/{_f}'], check=True, capture_output=True).stdout
    except Exception:
        pass
CH = next((str(c) for c in sorted(Path('/opt/pw-browsers').glob('chromium-*/chrome-linux64/chrome'))), None)
RESULTS: dict = {}


def _site(theme: Path) -> tuple[str, callable]:
    spec = importlib.util.spec_from_file_location('inject_' + theme.parent.parent.parent.name.replace('-', '_'), theme / 'inject.py')
    inj = importlib.util.module_from_spec(spec); spec.loader.exec_module(inj)
    tmp = Path(tempfile.mkdtemp(prefix='tf20-labels-'))
    vers = inj.copy_assets(tmp)
    inj.sync_pilot(tmp, vers)
    (tmp / 'index.html').write_text('<!doctype html><title>Explore Code</title>')
    (tmp / 'favicon.ico').write_bytes(b'')
    (tmp / 'theme' / 'play-index.json').write_text('{}')
    (tmp / 'fx').mkdir()
    for f in FILES:
        (tmp / 'fx' / f).write_bytes(subprocess.run(['git', '-C', GA, 'show', 'origin/main:' + REL + f], check=True, capture_output=True).stdout)
    (tmp / 'fx' / 'repd.json').write_bytes(subprocess.run(['git', '-C', GA, 'show', 'origin/main:' + REPD], check=True, capture_output=True).stdout)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp))
    handler.log_message = lambda *a, **k: None
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), handler); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    def stop():
        srv.shutdown(); shutil.rmtree(tmp, ignore_errors=True)
    return f'http://127.0.0.1:{srv.server_address[1]}/pilot/index.html', stop


@pytest.fixture(scope='module')
def browser():
    if CH is None:
        pytest.skip('no Playwright Chromium in /opt/pw-browsers')
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CH)
        yield b
        b.close()


def _open(browser, url, lat, lon, alt, query='', mirror=False):
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    def _route(r):
        u = r.request.url
        if u.startswith('http://127.0.0.1'):
            return r.continue_()
        m = LP_RX.search(u)
        if m and m.group(2) in LP_FILES:   # GridAtlas's pinned line-points release, from the local clone (the harness's mirror does the same)
            return r.fulfill(status=200, content_type='application/json', body=LP_FILES[m.group(2)])
        if mirror:
            b = ga_mirror(u)
            if b is not None:
                return r.fulfill(status=200, content_type='application/json' if not u.split('?')[0].endswith('.png') else 'image/png', body=b)
            if any(u.startswith(h) for h in GA_HOSTS):
                return r.fulfill(status=404, body=b'')
        return r.abort()
    pg.route('**/*', _route)
    pg.add_init_script("try { localStorage.setItem('p-grid-on', JSON.stringify({'400': true, '275': true, '132': true, '66': true, subs: true})); sessionStorage.setItem('p-pylons-note', '1'); } catch (e) {}")
    q = (('?' + query.lstrip('&')) if query else '') if mirror else f'?ga=/fx/{query}'
    pg.goto(url + f'{q}#at={lat:.6f},{lon:.6f},{alt}', wait_until='load')
    pg.wait_for_function('window.PILOT && PILOT.layer && PILOT.layer("grid") && PILOT.layer("grid")._api', timeout=30000)
    pg.evaluate("Promise.all(['400','275','132','66','subs'].map(k => PILOT.layer('grid')._api.load(k)))")
    pg.wait_for_function('PILOT.debug().ready && !PILOT.debug().flight', timeout=30000)
    return ctx, pg, errs


# the box of a substring of an element's text, against the element's own visible box (overflow hidden clips the rest)
SPAN = """([sel, rx]) => { const el = document.querySelector(sel); if (!el) return { found: false, why: 'no element' };
  const box = el.getBoundingClientRect(), cs = getComputedStyle(el), text = el.textContent, m = new RegExp(rx, 'i').exec(text);
  const out = { found: !!m, chars: text.length, at: m ? m.index : -1, box: [box.left, box.top, box.right, box.bottom], whiteSpace: cs.whiteSpace,
    overflow: cs.overflow, fontPx: parseFloat(cs.fontSize), open: el.classList.contains('open') };
  if (!m) return out;
  const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n, pos = 0, start = null, end = null;
  while ((n = walker.nextNode())) { const L = n.textContent.length;
    if (start == null && m.index < pos + L) start = [n, m.index - pos];
    if (start && m.index + m[0].length <= pos + L) { end = [n, m.index + m[0].length - pos]; break; } pos += L; }
  if (!start || !end) return out;
  const r = document.createRange(); r.setStart(start[0], start[1]); r.setEnd(end[0], end[1]); const q = r.getBoundingClientRect();
  out.span = [q.left, q.top, q.right, q.bottom];
  out.visible = q.left >= box.left - 1 && q.right <= box.right + 1 && q.top >= Math.max(0, box.top) - 1 && q.bottom <= Math.min(innerHeight, box.bottom) + 1 && q.width > 0;
  return out; }"""
# visible text outside the credit line that says the pylon positions are estimated (innerText leaves out display:none)
OTHER = """() => { const c = document.getElementById('credit'); const keep = c ? c.style.display : null; if (c) c.style.display = 'none';
  const t = document.body.innerText; if (c) c.style.display = keep; const m = t.match(/.{0,60}estimat.{0,60}/gi); return m || []; }"""


def test_a_4c_pylon_estimate_label_readable_at_rest(browser):
    url, stop = _site(TREES['4c'])
    try:
        ctx, pg, errs = _open(browser, url, THORPE[0] - 0.002, THORPE[1], 233)
        stood = True
        try:   # run 1 timed out at 30 s on a machine at load 16 (the frame-time governor may hold the towers back): 60 s, then measure anyway
            pg.wait_for_function('PILOT.pylons && PILOT.pylons.stats().frame && PILOT.pylons.stats().frame.towers > 0', timeout=60000)
        except Exception:
            stood = False
        diag = pg.evaluate("""(() => { const f = PILOT.pylons && PILOT.pylons.stats ? (PILOT.pylons.stats().frame || {}) : {}, b = PILOT.budget && PILOT.budget.stats ? PILOT.budget.stats() : {};
          return { why: f.why, towers: f.towers, want: f.want, granted: f.granted, q: b.q, workP95: b.workP95, frames: b.frames, dpr: b.dpr }; })()""")
        registered = False
        if not stood:   # register the label as the module does while towers stand (say(): P.credit('pylons', LABEL)), to measure the line's layout
            registered = pg.evaluate("(() => { if (!PILOT.pylons || !PILOT.pylons.LABEL) return false; PILOT.credit('pylons', PILOT.pylons.LABEL); return true; })()")
        pg.wait_for_timeout(2500)
        OUT.mkdir(parents=True, exist_ok=True)
        pg.screenshot(path=str(OUT / '4c-thorpe-233m.png'))
        towers = pg.evaluate('PILOT.pylons.stats().frame.towers')
        cred = pg.evaluate(SPAN, ['#credit', 'estimated positions'])
        other = pg.evaluate(OTHER)
        RESULTS['4c'] = {'tree': str(TREES['4c']), 'towers': towers, 'stood': stood, 'label_registered_by_test': registered, 'diag': diag, 'credit': cred, 'other_visible_estimate_text': other, 'errors': errs[:5]}
        (OUT / 'results.json').write_text(json.dumps(RESULTS, indent=1))
        ctx.close()
        assert stood or registered, f'no pylons stood at Thorpe Marsh at 233 m and the label could not be registered: {diag}'
        assert cred['found'], 'the credit line does not carry the pylon label at all'
        assert cred.get('visible') or other, (f"pylons stand ({towers}) but no visible words say their positions are estimated: in the credit line "
                                              f"they start at character {cred['at']} of {cred['chars']}, box {cred.get('span')} against the line's {cred['box']} "
                                              f"(white-space {cred['whiteSpace']}, overflow {cred['overflow']})")
    finally:
        stop()


def test_b_tf20_card_not_live_line_on_screen_and_where_am_i(browser):
    url, stop = _site(TREES['tf20'])
    try:
        ctx, pg, errs = _open(browser, url, THORPE[0] - 0.004, THORPE[1], 400)
        # frame the substation the core's own way (an instant flight to it, as ENGINE-1's facade does): camera 300 m off, 400 m up
        pg.evaluate(f"PILOT.flyTo({THORPE[0]}, {THORPE[1]}, {{ alt: 400, dist: 300, hdg: 0, instant: true, beacon: false, source: 'test' }}).then(() => 1)")
        pg.wait_for_timeout(1500)
        # the substation's screen point from the view the layers draw with (a probe layer, as N4's browser test does), then a real tap
        opened = pg.evaluate(f"""new Promise(res => {{ PILOT.addLayer({{ id: 'tf20probe', order: 99, draw: (g, v) => {{ window.__tf20v = v; }} }});
          requestAnimationFrame(() => requestAnimationFrame(() => {{ const v = window.__tf20v; PILOT.removeLayer('tf20probe');
            const q = v && v.project({THORPE[0]}, {THORPE[1]}); const r = document.getElementById('pv').getBoundingClientRect();
            res(q ? {{ x: q.x + r.left, y: q.y + r.top, w: v.w, h: v.h }} : null); }})); }})""")
        if opened:
            pg.touchscreen.tap(opened['x'], opened['y'])
        pg.wait_for_timeout(1200)
        OUT.mkdir(parents=True, exist_ok=True)
        pg.screenshot(path=str(OUT / 'tf20-thorpe-card.png'))
        cap = pg.evaluate("(() => { const c = document.getElementById('card'); return c ? ((c.querySelector('.cap') || {}).textContent || '') + ' | ' + (document.getElementById('c-name') || {}).textContent : ''; })()")
        line = pg.evaluate(SPAN, ['#card', 'Illustrative public-data model; not live'])
        pg.evaluate("PILOT.openPanel('goto')"); pg.wait_for_timeout(400)
        pg.evaluate("document.querySelector('.p-goto-here').click()"); pg.wait_for_timeout(300)
        where = pg.evaluate("(document.querySelector('.p-goto-status') || {}).textContent || ''")
        pg.screenshot(path=str(OUT / 'tf20-where-am-i.png'))
        RESULTS['tf20'] = {'tap_point': opened, 'card': cap, 'not_live_line': line, 'where_am_i': where, 'errors': errs[:5]}
        (OUT / 'results.json').write_text(json.dumps(RESULTS, indent=1))
        ctx.close()
        assert 'SUBSTATION' in cap and 'Thorpe Marsh' in cap, f'the tap did not open the Thorpe Marsh card: {cap!r} (tap point {opened})'
        assert line['found'], f'the card has no "not live" line: {line}'
        assert line.get('visible'), f'the "not live" line is outside the card or the screen at 390x844: {line}'
        assert 'above ground' not in where and 'ground height unknown' in where, f'Where am I: {where!r}'
        assert not errs, f'page errors: {errs[:3]}'
    finally:
        stop()


def test_c_4c_repd_card_not_stated_on_screen(browser):
    """4c after pkg/TF20-3 (merged as 6405368): a project the registry gives as 0.0 MW reads "not stated" on its card."""
    import json as _j
    reg = _j.loads(subprocess.run(['git', '-C', GA, 'show', 'origin/main:' + REPD], check=True, capture_output=True).stdout)
    zero = next(r for r in reg['records'] if r.get('capacity_mw') in (0, 0.0) and r.get('latitude') and r.get('longitude'))
    url, stop = _site(TREES['4c'])
    try:
        ctx, pg, errs = _open(browser, url, THORPE[0] - 0.004, THORPE[1], 400, query='&repdsrc=/fx/repd.json')
        n = pg.evaluate("(async () => { PILOT.setLayerVisible('repd', true); return await PILOT.layer('repd')._api.load(); })()")
        pg.evaluate(f"(() => {{ const a = PILOT.layer('repd')._api; a.show(a.byRef({_j.dumps(str(zero['repd_ref']))}), true); return 1; }})()")
        pg.wait_for_timeout(1500)
        OUT.mkdir(parents=True, exist_ok=True)
        pg.screenshot(path=str(OUT / '4c-repd-zero-card.png'))
        card = pg.evaluate("(document.getElementById('card') || {}).textContent || ''")
        span = pg.evaluate(SPAN, ['#card', 'not stated'])
        RESULTS['4c_repd'] = {'records': n, 'ref': zero['repd_ref'], 'name': zero.get('name'), 'card': card[:400], 'not_stated': span, 'errors': errs[:5]}
        (OUT / 'results.json').write_text(json.dumps(RESULTS, indent=1))
        ctx.close()
        import re as _re
        assert not _re.search(r'(^|[^\d.])0(\.0+)? ?MW', card), card[:300]
        assert span['found'] and span.get('visible'), f'"not stated" is not on screen: {span}'
    finally:
        stop()


def test_d_4c_pylon_words_on_screen_beside_the_pylons(browser):
    """4c d84fb97 (ART-1 4306fdc, after TF20's finding): 'Pylons: estimated positions' is drawn on screen beside standing pylons.
    NOT YET RUN in this form: run 3 used ?ga= and no pylons stood (by design, see ga_mirror); this version mirrors the hosts."""
    url, stop = _site(TREES['4c'])
    try:
        ctx, pg, errs = _open(browser, url, THORPE[0] - 0.004, THORPE[1], 300, mirror=True)   # real hosts mirrored: PILOT.seen trusts only the release
        pg.evaluate(f"PILOT.flyTo({THORPE[0]}, {THORPE[1]}, {{ alt: 233, dist: 250, hdg: 0, instant: true, beacon: false, source: 'test' }}).then(() => 1)")
        stood = True
        try:
            pg.wait_for_function('PILOT.pylons && PILOT.pylons.stats().frame && PILOT.pylons.stats().frame.towers > 0', timeout=60000)
        except Exception:
            stood = False
        found = None
        if stood:
            try:
                pg.wait_for_function("PILOT.labels && (PILOT.labels().drawn || []).some(l => /^Pylons: estimated positions/.test(l.t))", timeout=30000)
            except Exception:
                pass
            found = pg.evaluate("((PILOT.labels && PILOT.labels().drawn) || []).filter(l => /^Pylons: estimated positions/.test(l.t))[0] || null")
        OUT.mkdir(parents=True, exist_ok=True)
        pg.screenshot(path=str(OUT / '4c-d84fb97-pylon-words.png'))
        diag = pg.evaluate("""(() => { const f = PILOT.pylons && PILOT.pylons.stats ? (PILOT.pylons.stats().frame || {}) : {}, L = PILOT.labels ? PILOT.labels() : {};
          return { towers: f.towers, lattice: f.lattice, frame: f.frame, bars: f.bars, tagged: f.tagged, why: f.why, culled: L.culled, cap: L.cap,
                   drawn: (L.drawn || []).map(l => l.t).slice(0, 12) }; })()""")
        RESULTS['4c_d84fb97_words'] = {'stood': stood, 'label': found, 'diag': diag, 'errors': errs[:5]}
        (OUT / 'results.json').write_text(json.dumps(RESULTS, indent=1))
        ctx.close()
        assert stood, f'no pylons stood at Thorpe Marsh in 60 s: {diag}'
        assert found, f'pylons stand but "Pylons: estimated positions" is not among the drawn labels: {diag}'
        x0, y0, x1, y1 = found['box']
        assert 0 <= x0 and x1 <= 390 and 0 <= y0 and y1 <= 844, f'the words are drawn outside the 390x844 screen: {found}'
        assert not errs, f'page errors: {errs[:3]}'
    finally:
        stop()
