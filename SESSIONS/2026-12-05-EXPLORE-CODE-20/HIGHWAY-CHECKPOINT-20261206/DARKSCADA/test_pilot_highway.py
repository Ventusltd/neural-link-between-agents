"""Tests for the Grid Highway visual mode (theme/pilot-highway.js + pilot-highway.css; HWY DARKSCADA / PYLON-52).

Static: contract shell, GridAtlas voltage colours pinned (and equal to pilot-dark.js), honesty wording, VIEW route in
pilot-sheet.js, inject order and page tags, the pilot-dark mask/quiet hooks.
Browser (Playwright, skipped without Chromium): builds pilot/ as inject.py publishes it, serves GridAtlas grid GeoJSON
from a local checkout through the grid module's ?ga= override (every other host blocked), then checks ?mode=highway,
VIEW > Grid Highway, key Y, all grid layers on and restored, DARK reused with no vignette, the not-live line, the
SCADA readout (ID, NAME, kV, LINKS, DIST; unknown never zero), beacons, the national transmission view, 44 px and no
sideways scroll at 390 px. Screenshots: $HWY_SHOTS (default /tmp/vk/hwy/DARKSCADA/shots).
Run: python3 -m pytest -q tools/explore/theme/test_pilot_highway.py
"""
from __future__ import annotations

import functools, http.server, importlib.util, os, re, shutil, socketserver, subprocess, tempfile, threading
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
JS = HERE / 'pilot-highway.js'
CSS = HERE / 'pilot-highway.css'
SHOTS = Path(os.environ.get('HWY_SHOTS', '/tmp/vk/hwy/DARKSCADA/shots'))
GA = Path(os.environ.get('GRIDATLAS_DIR', '/home/claude/gridatlas'))
GA_REL = GA / 'atlas/releases/202608300453-atlas-v9'
ORIGIN = (51.5072, -0.1276)
TAG = 'Illustrative network model from public data · not live'
GA_COLS = {'400': '#0054ff', '275': '#ff0000', '220': '#ff9900', '132': '#00cc00', '66': '#b200ff'}


def js():
    return JS.read_text()


# ---------------------------------------------------------------- static
def test_module_shell():
    s = re.sub(r'/\*.*?\*/', '', js(), flags=re.S).lstrip()
    assert s.startswith('(function () {')
    assert s.index('if (!window.PILOT) return;') < s.index("P.module('highway'")
    assert 'document.write' not in s and 'eval(' not in s and not re.search(r'\bimport\s+[\w{]', s)
    assert not re.search(r'window\.\w+\s*=', s), 'no globals'
    assert 'fetch' not in s, 'owns no data: every layer comes from its own module'


def test_js_parses():
    if not shutil.which('node'):
        pytest.skip('node not installed')
    for f in (JS, HERE / 'pilot-dark.js', HERE / 'pilot-sheet.js'):
        r = subprocess.run(['node', '--check', str(f)], capture_output=True, text=True)
        assert r.returncode == 0, (f.name, r.stderr)


def test_palette_is_gridatlas_and_matches_dark():
    s = js()
    for k, c in GA_COLS.items():
        assert f"'{k}': '{c}'" in s, k
    dark = (HERE / 'pilot-dark.js').read_text()
    for k, c in GA_COLS.items():
        assert re.search(rf"'{k}': \{{ col: '{c}'", dark), f'pilot-dark disagrees on {k}'
    assert "UKPN_COL = '#ff00ff'" in s
    idx = GA_REL / 'index.html'
    if idx.is_file():
        h = idx.read_text()
        for k, c in GA_COLS.items():
            assert re.search(rf'id: "{k}",\s+label: "{k}kV",\s+color: "{c}", type: "line"', h), k
        assert re.search(r'id: "11kv",\s+label: "11kV \(UKPN\)", color: "#ff00ff"', h)
    css = CSS.read_text()
    for frag in ('#00ffff', '#66ccff', "'Courier New'", '#0b0e14'):
        assert frag in css, frag


def test_honesty_wording():
    s = js()
    assert f"TAG = '{TAG}'" in s
    assert 'not a connection study' in s and 'unknown, never zero' in s and 'not operational telemetry' in s
    low = re.sub(r'/\*.*?\*/', '', s, flags=re.S).lower()
    for bad in ('real-time', 'realtime', 'live data', 'live feed', 'telemetry feed', 'power flow:', ' mw '):
        assert bad not in low, bad
    # the status slot flashes text matching core ALERT_RX: the readout must not trip it
    rx = re.compile(r'unavailable|offline|could not|cannot|failed|error|not loaded', re.I)
    assert not rx.search(TAG) and not rx.search(re.search(r"NOTE = '([^']*)'", s).group(1))
    assert not re.search(r'\b(god|holy|divine|sacred|temple|heaven|prayer)\b', s + CSS.read_text(), re.I)


def test_view_route_inject_order_and_page_tags():
    sh = (HERE / 'pilot-sheet.js').read_text()
    assert "P.hudRoute('top:highway', hostOf('highway'))" in sh
    assert re.search(r'data-p-sheet-cat="view"[^>]*><h3[^>]*>Grid Highway</h3>', sh)
    assert sh.index('p-sheet-h-hwy') < sh.index('p-sheet-h-view'), 'Grid Highway is the first VIEW group'
    inj = (HERE / 'inject.py').read_text()
    assert "'dark', 'darkfx', 'highway'," in inj
    page = (HERE / 'pilot.html').read_text()
    assert page.count('<script src="pilot-highway.js"></script>') == 1 and page.count('href="pilot-highway.css"') == 1
    assert page.index('pilot-darkfx.js') < page.index('pilot-highway.js')


def test_dark_hooks_for_highway():
    d = (HERE / 'pilot-dark.js').read_text()
    assert 'if (d.mask != null)' in d and 'if (d.quiet != null)' in d
    assert 'maskLayer.visible = on && S.mask' in d and 'if (!S.on || S.quiet)' in d


def test_css_prefixed():
    css = re.sub(r'/\*.*?\*/', '', CSS.read_text(), flags=re.S)
    core = {'hud', 'hud-x', 'pv', 'ro', 'rt', 'h-tape'}
    for sel in re.findall(r'([^{}@;]+)\{', css):
        for tok in re.findall(r'[.#]([a-zA-Z][\w-]*)', sel):
            assert tok.startswith('p-') or tok in core, tok


# ---------------------------------------------------------------- browser
def _chromium():
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except Exception:
        return None
    for c in sorted(Path('/opt/pw-browsers').glob('chromium-*/chrome-linux64/chrome')):
        return str(c)
    return ''


CH = _chromium()
browser_only = pytest.mark.skipif(CH is None, reason='Playwright unavailable')


@pytest.fixture(scope='module')
def served():
    spec = importlib.util.spec_from_file_location('inject', HERE / 'inject.py')
    inj = importlib.util.module_from_spec(spec); spec.loader.exec_module(inj)
    tmp = Path(tempfile.mkdtemp(prefix='pilot-hwy-'))
    vers = inj.copy_assets(tmp)
    inj.sync_pilot(tmp, vers)
    (tmp / 'index.html').write_text('<!doctype html><title>Explore Code</title><p>hub</p>')
    (tmp / 'favicon.ico').write_bytes(b'')
    (tmp / 'theme' / 'play-index.json').write_text('{}')
    ga = tmp / 'ga'
    have_ga = (GA_REL / 'data' / 'grid_400kv.geojson').is_file()
    if have_ga:   # real GridAtlas files served locally, never copied into cosmic
        ga.mkdir()
        for f in ('grid_400kv.geojson', 'grid_275kv.geojson', 'grid_132kv.geojson', 'grid_66kv.geojson', 'grid_substations.geojson'):
            if (GA_REL / 'data' / f).is_file():
                shutil.copyfile(GA_REL / 'data' / f, ga / f)

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k):
            pass
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(tmp)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}'
    yield {'url': base + '/pilot/index.html', 'ga': base + '/ga/' if have_ga else None}
    srv.shutdown(); shutil.rmtree(tmp, ignore_errors=True)


@pytest.fixture(scope='module')
def browser():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(**({'executable_path': CH} if CH else {}))
        yield b
        b.close()


USER_GRID = "{'400':true,'275':true,'132':false,'66':false,subs:true}"


def _open(browser, served, w, h, query='', hash_=''):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, has_touch=w < 900, is_mobile=w < 900)
    ctx.route(re.compile(r'^https?://(?!127\.0\.0\.1).*'), lambda r: r.abort())
    ctx.add_init_script("try{if(!sessionStorage.getItem('hwy-seeded')){sessionStorage.setItem('hwy-seeded','1');"
                        f"localStorage.setItem('p-grid-on',JSON.stringify({USER_GRID}))}}}}catch(e){{}}")
    pg = ctx.new_page(); errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'net::ERR' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    q = ('?ga=' + served['ga']) if served['ga'] else '?offline=1'
    pg.goto(served['url'] + q + query + f'#at={ORIGIN[0]},{ORIGIN[1]},600' + hash_, wait_until='load')
    pg.wait_for_function('window.PILOT && PILOT.highway && PILOT.modules().some(m => m.name === "dark")', timeout=10000)
    pg.wait_for_timeout(1500)
    return ctx, pg, errs


def _st(pg):
    return pg.evaluate('''() => { const g = PILOT.layer('grid'), on = g && g._api ? Object.assign({}, g._api.on) : null;
      let d = null; PILOT.emit('dark:debug', {reply: x => d = x});
      return { hwy: PILOT.highway.state(), cls: document.documentElement.classList.contains('p-highway-on'), grid: on,
               ukpn: PILOT.layer('ukpn') ? PILOT.layer('ukpn').visible !== false : null,
               repd: PILOT.layer('repd') ? PILOT.layer('repd').visible !== false : null,
               dark: d && { on: d.on, km: d.km, ground: d.ground, mask: d.mask, quiet: d.quiet },
               mask: PILOT.layer('dark-mask').visible, hash: location.hash, search: location.search }; }''')


def _readout(pg):
    pg.evaluate('PILOT.hudDetails(true)')
    pg.wait_for_function("document.querySelector('.p-highway-dl [data-p-highway=\"dist\"]')", timeout=5000)
    return pg.evaluate('''() => Object.fromEntries([...document.querySelectorAll('.p-highway-dl dd')].map(d => [d.dataset.pHighway, d.textContent.trim()]))''')


@browser_only
@pytest.mark.parametrize('w,h', [(390, 844), (1366, 768)])
def test_url_mode_layers_dark_tag_readout(served, browser, w, h):
    SHOTS.mkdir(parents=True, exist_ok=True)
    ctx, pg, errs = _open(browser, served, w, h, query='&mode=highway')
    st = _st(pg)
    assert st['hwy']['on'] and st['cls']
    assert st['grid'] and all(st['grid'][k] for k in ('400', '275', '132', '66', 'subs')), st['grid']
    assert st['ukpn'] is True and st['repd'] is True
    assert st['dark'] == {'on': True, 'km': 10, 'ground': 'wire', 'mask': False, 'quiet': True}, st['dark']
    assert st['mask'] is False, 'no focus vignette in Grid Highway'
    assert 'hwy=' not in st['hash']
    tag = pg.locator('.p-highway-tag')
    assert tag.is_visible() and tag.inner_text().strip() == TAG
    tb, hb = tag.bounding_box(), pg.locator('.hud-strip').bounding_box()
    assert tb['y'] >= hb['y'] + hb['height'] - 2 and tb['y'] < 140, 'right under the HUD strip'
    assert pg.evaluate("(() => { const t = document.querySelector('.p-highway-tag'); return t.scrollWidth <= t.clientWidth + 1; })()"), 'tag never cut'
    assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth')
    pg.wait_for_timeout(2500)
    pg.screenshot(path=str(SHOTS / f'highway-street-{w}x{h}.png'))
    r = _readout(pg)
    assert set(r) == {'id', 'name', 'kv', 'links', 'dist'}
    for k, v in r.items():
        assert v, k
        assert not re.fullmatch(r'0( m| km)?|0 kV.*|0', v), f'{k} reads zero: {v}'
    assert 'straight line' in r['dist']
    note = pg.locator('.p-highway-note').inner_text()
    assert TAG in note and 'not a connection study' in note
    if served['ga']:
        pg.wait_for_function('PILOT.highway.state().subs > 0', timeout=20000)
        assert r['id'] != 'unknown' and 'kV' in r['kv']
        assert not re.search(r'\b(750|400000|11000) kV', r['kv']), r['kv']
        pg.wait_for_timeout(800)
        assert pg.evaluate('PILOT.highway.state().beacons') > 0
    pg.screenshot(path=str(SHOTS / f'highway-readout-{w}x{h}.png'))
    assert not errs, errs
    ctx.close()


@browser_only
def test_view_switch_key_and_restore(served, browser):
    ctx, pg, errs = _open(browser, served, 390, 844, query='&hwy=0')
    st0 = _st(pg)
    assert not st0['hwy']['on'] and st0['grid'] == {'400': True, '275': True, '132': False, '66': False, 'subs': True}
    pg.locator('[data-p-cat="view"]').click()
    sw = pg.locator('[data-p-highway-toggle]')
    sw.wait_for(state='visible', timeout=3000)
    bb = sw.bounding_box(); assert bb['height'] >= 44
    assert sw.get_attribute('role') == 'switch' and sw.get_attribute('aria-checked') == 'false'
    assert pg.evaluate("document.querySelector('#p-sheet-h-hwy').closest('section').querySelector('[data-p-highway-toggle]') !== null")
    sw.click()
    st = _st(pg)
    assert st['hwy']['on'] and all(st['grid'].values()) and st['repd'] and sw.get_attribute('aria-checked') == 'true'
    sw.click()
    st = _st(pg)
    assert not st['hwy']['on'] and not st['cls']
    assert st['grid'] == st0['grid'], 'user layer choices put back'
    assert st['repd'] == st0['repd'] and st['ukpn'] == st0['ukpn']
    assert st['dark']['on'] == st0['dark']['on'] and st['dark']['mask'] is True and st['dark']['quiet'] is False
    assert 'hwy=0' in st['hash'] and not pg.locator('.p-highway-tag').is_visible()
    assert pg.evaluate("localStorage.getItem('p-highway')") == '0'
    # key Y (from the map, sheet closed)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.locator('#pv').focus() if pg.locator('#pv').count() else None
    pg.keyboard.press('y')
    assert _st(pg)['hwy']['on']
    pg.keyboard.press('y')
    assert not _st(pg)['hwy']['on']
    assert not errs, errs
    ctx.close()


@browser_only
def test_focus_event_readout_and_url_strip(served, browser):
    ctx, pg, errs = _open(browser, served, 1366, 768, hash_='&mode=highway')
    assert _st(pg)['hwy']['on']
    pg.wait_for_function('!PILOT.debug().flight', timeout=15000)   # opening swoop over: the camera holds still
    pg.evaluate("PILOT.emit('highway:focus', {id: 'TEST-NODE-1', name: 'Test node <b>x</b>', kv: 275, lat: 51.52, lon: -0.10, connections: 3})")
    pg.wait_for_timeout(500)
    r = _readout(pg)
    assert r['id'] == 'TEST-NODE-1' and r['name'] == 'Test node <b>x</b>', 'names escaped, shown as text'
    assert r['kv'] == '275 kV class' and r['links'].startswith('3 ') and 'network model' in r['links']
    m = re.match(r'([\d.]+) (m|km)', r['dist']); assert m, r['dist']
    want = pg.evaluate('(() => { const c = PILOT.camLL(); return PILOT.dist(c.lat, c.lon, 51.52, -0.10); })()')
    got = float(m.group(1)) * (1000 if m.group(2) == 'km' else 1)
    assert abs(got - want) <= max(15, want * 0.01)
    assert pg.evaluate("document.querySelector('.p-highway-scada').textContent.includes('selected node')")
    # a node with nothing known reads unknown, never zero
    pg.evaluate("PILOT.highway.focus({lat: 51.53, lon: -0.11, kind: 'REPD site'})")
    pg.wait_for_timeout(400)
    r = _readout(pg)
    assert r['name'] == 'unknown REPD site' and r['kv'] == 'unknown' and r['links'] == 'unknown'
    pg.evaluate("PILOT.emit('highway:set', {on: false})")
    st = _st(pg)
    assert 'mode=highway' not in st['hash'] and 'hwy=0' in st['hash']
    assert not errs, errs
    ctx.close()


@browser_only
def test_default_view_and_opt_out(served, browser):
    """Owner addendum 1: Grid Highway is the default Drone View; the user's off choice sticks; base views still work."""
    ctx, pg, errs = _open(browser, served, 390, 844)
    st = _st(pg)
    assert st['hwy']['on'] and st['cls'] and pg.locator('.p-highway-tag').is_visible(), 'on with a plain URL'
    pg.evaluate("PILOT.highway.set(false)")
    assert pg.evaluate("localStorage.getItem('p-highway')") == '0'
    pg.goto(pg.url.split('#')[0].replace('&hwy=0', '') + f'#at={ORIGIN[0]},{ORIGIN[1]},600', wait_until='load')
    pg.wait_for_function('window.PILOT && PILOT.highway', timeout=10000); pg.wait_for_timeout(1200)
    assert not _st(pg)['hwy']['on'], 'off choice remembered'
    pg.evaluate("PILOT.highway.set(true)"); pg.wait_for_timeout(1700)
    # choosing another base view in VIEW leaves Grid Highway so that view shows
    pg.evaluate("PILOT.setMode ? PILOT.setMode('map') : PILOT.emit('mode', {name: 'map'})")
    pg.wait_for_timeout(300)
    assert not _st(pg)['hwy']['on']
    ctx.close()
    ctx, pg, errs2 = _open(browser, served, 390, 844, hash_='&mode=sat')
    assert not _st(pg)['hwy']['on'], 'explicit base view in the URL wins'
    ctx.close()
    ctx, pg, errs3 = _open(browser, served, 390, 844, query='&view=sat')
    assert not _st(pg)['hwy']['on'], '?view=sat (HWY-LEAD note) opens satellite'
    errs2 += errs3
    assert not errs and not errs2, errs + errs2
    ctx.close()


@browser_only
def test_national_transmission_view(served, browser):
    if not served['ga']:
        pytest.skip('GridAtlas checkout not present')
    ctx, pg, errs = _open(browser, served, 1366, 768, query='&mode=highway')
    pg.wait_for_function("(() => { const a = PILOT.layer('grid')._api; return a.lines('400') && a.lines('275'); })()", timeout=30000)
    # core flyTo caps at 6 km and flight at 14 km AGL (the national zoom lane lifts that); climb to 13.5 km by hand
    pg.evaluate('PILOT.flyTo(52.4, -1.5, {alt: 6000, pitch: -1.0, instant: true, source: "test"}).then(() => { PILOT.cam.z = PILOT.ground(52.4, -1.5) + 13500; })')
    pg.wait_for_timeout(1500)
    st = pg.evaluate('PILOT.highway.state()')
    assert st['national'] > 50, st
    pg.screenshot(path=str(SHOTS / 'highway-national-1366x768.png'))
    assert not errs, errs
    ctx.close()

