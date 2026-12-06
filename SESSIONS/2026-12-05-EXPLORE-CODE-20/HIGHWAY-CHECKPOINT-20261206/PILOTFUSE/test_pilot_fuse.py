"""Browser tests for the GridAtlas <-> Drone View hand-off (theme/pilot-fuse.js, TWINLINK-48, Grid Highway lane PILOTFUSE).

Builds pilot/ the way inject.py publishes it into a temp site and serves it on 127.0.0.1. Grid files are SYNTHETIC
fixtures served through the ?ga= localhost override; every other external host is aborted (or answered by a route
in the fallback test), so nothing leaves the machine. Covers: a GridAtlas hand-off URL opens at that view centre and
zoom (north-up), applies exactly the listed layers without overwriting the saved choice, mode=highway, node= through
window.gridatlas.navigate and without it, #at precedence, the opening orbit staying away, "Open in GridAtlas 2D" in the
GO sheet and on a node card (custom domain, same parameters, untouched view hands back the same zoom), the zoom maths
round trip, and the PILOT.data.GA custom-domain fetch with its GitHub Pages fallback.
Skips without Playwright/Chromium. Run: python3 -m pytest -q theme/test_pilot_fuse.py
"""
from __future__ import annotations

import functools, http.server, importlib.util, json, shutil, socketserver, tempfile, threading
from pathlib import Path
from urllib.parse import urlparse, parse_qs

import pytest

HERE = Path(__file__).resolve().parent
GA = 'https://gridatlas.globalgrid2050.com/'
GA_OLD = 'https://ventusltd.github.io/gridatlas/'
LAT, LON = 52.73, 0.20   # a fixture point (Walpole area); names below are invented


def _chromium():
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except Exception:
        return None
    for c in sorted(Path('/opt/pw-browsers').glob('chromium-*/chrome-linux64/chrome')):
        return str(c)
    return ''


CH = _chromium()
pytestmark = pytest.mark.skipif(CH is None or not (HERE / 'pilot-fuse.js').is_file(), reason='Playwright or pilot-fuse.js unavailable')

FC = lambda feats: json.dumps({'type': 'FeatureCollection', 'features': feats})
SUBS = [{'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [LON, LAT]},
         'properties': {'name': 'Fixture 400kV Substation', 'voltage': '400000;132000', 'operator': 'Fixture Grid'}}]
LINE = [{'type': 'Feature', 'geometry': {'type': 'LineString', 'coordinates': [[LON - 0.05, LAT], [LON + 0.05, LAT]]},
         'properties': {'name': 'Fixture line', 'voltage': '400000'}}]


@pytest.fixture(scope='module')
def served():
    spec = importlib.util.spec_from_file_location('inject', HERE / 'inject.py')
    inj = importlib.util.module_from_spec(spec); spec.loader.exec_module(inj)
    tmp = Path(tempfile.mkdtemp(prefix='pilot-fuse-test-'))
    vers = inj.copy_assets(tmp)
    inj.sync_pilot(tmp, vers)
    (tmp / 'index.html').write_text('<!doctype html><title>Explore Code</title><p>hub</p>')
    (tmp / 'favicon.ico').write_bytes(b'')
    (tmp / 'theme' / 'play-index.json').write_text('{}')
    fx = tmp / 'fx'; fx.mkdir()
    (fx / 'grid_substations.geojson').write_text(FC(SUBS))
    for k in ('400', '275', '132', '66'):
        (fx / f'grid_{k}kv.geojson').write_text(FC(LINE if k == '400' else []))
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp))
    handler.log_message = lambda *a, **k: None
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{srv.server_address[1]}/pilot/index.html'
    srv.shutdown(); shutil.rmtree(tmp, ignore_errors=True)


@pytest.fixture(scope='module')
def browser():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(**({'executable_path': CH} if CH else {}))
        yield b
        b.close()


def _open(browser, url, query='', hash_='', w=390, h=844, reduced=True, ga='/fx/', init='', routes=None):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, has_touch=w < 900, is_mobile=w < 900,
                              reduced_motion='reduce' if reduced else 'no-preference')
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page(); errs, hits = [], []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))

    def router(route):
        u = route.request.url
        if u.startswith('http://127.0.0.1'):
            return route.continue_()
        hits.append(u)
        if routes:
            r = routes(u)
            if r is not None:
                return route.fulfill(**r) if r else route.abort()
        return route.abort()
    pg.route('**/*', router)
    q = query + (('&' if query else '?') + 'ga=' + ga if ga else '')
    pg.goto(url + q + hash_, wait_until='load')
    pg.wait_for_function('window.PILOT && PILOT.fuse && document.body.classList.contains("ready")', timeout=20000)
    return ctx, pg, errs, hits


def _applied(pg):
    pg.wait_for_function('window.__fuseDone', timeout=20000)


# fuse:applied can fire inside the ready callbacks; record it from as early as the core exists
EARLY = ('(function () { var t = setInterval(function () { if (window.PILOT && PILOT.on) { clearInterval(t);'
         ' PILOT.on("fuse:applied", function (d) { window.__fuseDone = d; }); } }, 0); })();')


def test_zoom_maths_round_trip(served, browser):
    ctx, pg, errs, _ = _open(browser, served)
    try:
        # the contract tie (GRIDNAV.zoomToAltitudeM) is used when the vendored core is loaded, and round-trips
        r = pg.evaluate('''() => [50, 52.73, 58.5].flatMap(lat => [3, 6, 9, 12, 15, 18].map(z => {
            const d = PILOT.fuse.zoomToDist(z, lat), v = PILOT.fuse.viewFor(lat, d);
            return [lat, z, PILOT.fuse.distToZoom(d, lat), d, window.GRIDNAV ? GRIDNAV.zoomToAltitudeM(z, lat) : d, v.alt, v.dist, v.pitch]; }))''')
        for lat, z, back, d, core, alt, dist, pitch in r:
            assert abs(back - z) < 1e-9 and abs(d - core) < 1e-6, (lat, z, back, d, core)
            assert alt > 0 and dist > 0 and -1.45 <= pitch <= -0.2 and abs((alt * alt + dist * dist) ** 0.5 - d) < 1e-6
        a, b = pg.evaluate('[PILOT.fuse.zoomToDist(12, 52), PILOT.fuse.zoomToDist(13, 52)]')
        assert abs(a / b - 2) < 1e-9                                   # one zoom step halves the distance
        L = pg.evaluate('PILOT.fuse.parseLayers("400, 275,subs,ukpn,bogus")')
        assert L['on'] == {'400': True, '275': True, 'subs': True, 'ukpn': True} and L['unknown'] == ['bogus'], L
        assert pg.evaluate('PILOT.fuse.parseLayers("all").on') == {k: True for k in ('400', '275', '132', '66', 'subs', 'ukpn', 'repd')}
        assert not errs, errs
    finally:
        ctx.close()


def test_handoff_opens_at_view_centre_with_exact_layers(served, browser):
    q = f'?latitude={LAT}&longitude={LON}&zoom=12&layers=400,ukpn&mode=highway'
    ctx, pg, errs, _ = _open(browser, served, q, init=EARLY)
    try:
        _applied(pg)
        v = pg.evaluate('PILOT.fuse.viewState()')
        d = pg.evaluate(f'PILOT.dist({LAT}, {LON}, {v["lat"]}, {v["lon"]})')
        assert d < 30, (v, d)                                          # the view centre is the hand-off point
        assert v['zoom'] == 12, v                                      # untouched view: same zoom back
        c = pg.evaluate('PILOT.camLL()')
        assert c['lat'] < LAT and (c['hdg'] < 1 or c['hdg'] > 359), c   # north-up, camera south of the point, as the 2D map
        on = pg.evaluate('PILOT.layer("grid")._api.on')
        assert on == {'400': True, '275': False, '132': False, '66': False, 'subs': False}, on   # exactly the layers listed
        assert pg.evaluate('PILOT.layer("ukpn").visible') is True
        assert pg.evaluate('PILOT.layer("repd").visible') is False
        assert pg.evaluate('localStorage.getItem("p-grid-on")') is None   # a link never overwrites the saved choice
        if pg.evaluate('PILOT.modules().some(m => m.name === "highway")'):
            assert 'mode=highway' in pg.evaluate('PILOT.fuse.gridatlasURL()')   # Highway on, and it hands back as such
        else:   # a build without the Highway module: the dark grid with the wireframe ground
            dk = pg.evaluate('new Promise(r => PILOT.emit("dark:debug", { reply: r }))')
            assert dk['on'] is True and dk['ground'] == 'wire', dk
        assert pg.locator('#p-open-cap').count() == 0                      # the opening orbit stays away from a hand-off
        assert not errs, errs
    finally:
        ctx.close()


def test_open_in_gridatlas_2d_go_row_and_node_card(served, browser):
    q = f'?latitude={LAT}&longitude={LON}&zoom=11.5&layers=400,132,subs'
    ctx, pg, errs, _ = _open(browser, served, q, init=EARLY)
    try:
        _applied(pg)
        pg.click('#p-cat-go')
        a = pg.locator('[data-p-fuse="go"]')
        assert a.is_visible() and 'Open in GridAtlas 2D' in a.inner_text()
        box = a.bounding_box(); assert box['height'] >= 44, box          # mobile target
        a.focus()
        href = a.get_attribute('href'); u = urlparse(href); p = parse_qs(u.query)
        assert href.startswith(GA + '?'), href                       # GridAtlas custom domain root (contract section 6)
        assert abs(float(p['latitude'][0]) - LAT) < 3e-4 and abs(float(p['longitude'][0]) - LON) < 5e-4, p
        assert p['zoom'] == ['11.5'] and p['layers'] == ['400,132,subs'] and p['source_app'] == ['pilot'], p
        assert float(p['alt'][0]) > 0, p
        if pg.evaluate('!!window.GRIDNAV'):                            # decodes cleanly with the shared core
            dec = pg.evaluate('h => GRIDNAV.decodeParams(new URL(h).search)', href)
            assert dec['failures'] == [] and dec['zoom'] == 11.5 and dec['layers'] == ['400', '132', 'subs'], dec
        # a node card carries the node's own place and name
        pg.evaluate(f'PILOT.card({{ title: "Fixture 400kV Substation", cap: "SUBSTATION", lat: {LAT}, lon: {LON} }})')
        b = pg.locator('#card [data-p-fuse="card"]')
        assert b.count() == 1 and b.inner_text() == 'Open in GridAtlas 2D'
        p2 = parse_qs(urlparse(b.get_attribute('href')).query)
        assert p2['node'] == ['sub:fixture-400kv-substation'] and float(p2['latitude'][0]) == LAT and float(p2['zoom'][0]) >= 13, p2
        assert pg.evaluate('PILOT.fuse.nodeIdOf({ title: "UKPN-123", cap: "UKPN SECONDARY SUBSTATION" })') == 'ukpn:UKPN-123'
        assert pg.evaluate('PILOT.fuse.nodeIdOf({ title: "A headline", cap: "PIPELINE NEWS HEADLINE" })') == ''   # never invented
        assert pg.evaluate('PILOT.fuse.gridatlasURL({ lat: 51.5, lon: -2, zoom: 3, layers: ["repd"], node: "sub:x-400", highway: true })') == \
            GA + '?latitude=51.5&longitude=-2&zoom=3&node=sub%3Ax-400&layers=repd&mode=highway&source_app=pilot'
        assert not errs, errs
    finally:
        ctx.close()


def test_node_goes_through_gridatlas_navigate_when_present(served, browser):
    # record the call whoever installs navigate (pilot-hyperjump.js owns it in this build), then answer as a stub
    stub = EARLY + ('(function () { var ga = {}, nav = null; Object.defineProperty(ga, "navigate", { configurable: true, enumerable: true,'
                    ' get: function () { return function (t, o) { window.__nav = [t, o]; return Promise.resolve({ id: t }); }; },'
                    ' set: function (f) { nav = f; } }); window.gridatlas = ga; })();')
    q = f'?latitude={LAT}&longitude={LON}&zoom=13&node=sub:fixture-400kv-substation'
    ctx, pg, errs, _ = _open(browser, served, q, init=stub)
    try:
        _applied(pg)
        nav = pg.evaluate('window.__nav')
        assert nav[0] == 'sub:fixture-400kv-substation' and nav[1]['speed'] == 'hyper' and nav[1]['source'] == 'handoff', nav
        assert not errs, errs
    finally:
        ctx.close()


def test_node_without_navigate_api_full_motion(served, browser):
    q = f'?latitude={LAT}&longitude={LON}&zoom=13&node=sub:unknown-node-x'
    ctx, pg, errs, _ = _open(browser, served, q, reduced=False, init=EARLY)
    try:
        _applied(pg)                                                   # after the start flight lands
        # window.gridatlas.navigate (pilot-hyperjump.js) rejects UNKNOWN_TARGET asynchronously; then the honest card
        pg.wait_for_function('document.querySelector("#card .cap").innerText.indexOf("FROM GRIDATLAS") >= 0', timeout=15000)
        assert pg.inner_text('#c-name') == 'sub:unknown-node-x'
        assert 'FROM GRIDATLAS' in pg.inner_text('#card .cap')
        txt = pg.inner_text('#card')
        assert 'not live' in txt and 'Open in GridAtlas 2D' in txt, txt
        v = pg.evaluate('PILOT.fuse.viewState()')
        assert pg.evaluate(f'PILOT.dist({LAT}, {LON}, {v["lat"]}, {v["lon"]})') < 30, v
        assert not errs, errs
    finally:
        ctx.close()


def test_at_hash_wins_when_the_view_moved_on(served, browser):
    q = f'?latitude={LAT}&longitude={LON}&zoom=12&layers=repd'
    ctx, pg, errs, _ = _open(browser, served, q, hash_='#at=51.50000,-0.12500', init=EARLY)
    try:
        pg.wait_for_timeout(600)
        c = pg.evaluate('PILOT.fuse.viewState()')
        assert abs(c['lat'] - 51.5) < 0.05, c                         # where the flight went since, not the hand-off
        assert pg.evaluate('window.__fuseDone') is None                # layers / node of the old hand-off not re-applied
        assert not errs, errs
    finally:
        ctx.close()


def test_data_base_is_custom_domain_with_github_pages_fallback(served, browser):
    def routes(u):
        if u.startswith(GA):
            return {}                                                  # custom domain unreachable: abort
        if u.startswith(GA_OLD + 'probe.json'):
            return {'status': 200, 'content_type': 'application/json', 'headers': {'access-control-allow-origin': '*'}, 'body': '{"ok":1}'}
        return None
    ctx, pg, errs, hits = _open(browser, served, routes=routes)
    try:
        assert pg.evaluate('PILOT.data.GA') == GA and pg.evaluate('PILOT.data.GA_FALLBACK') == GA_OLD
        r = pg.evaluate('PILOT.data.fetchJSON(PILOT.data.GA + "probe.json", { cache: false })')
        assert r == {'ok': 1}
        assert pg.evaluate('PILOT.data.gaFallbacks') == 1
        assert hits.index(GA + 'probe.json') < hits.index(GA_OLD + 'probe.json'), hits   # custom domain first
        # a URL outside the GridAtlas base never takes the fallback
        e = pg.evaluate('PILOT.data.fetchJSON("https://example.invalid/x.json", { cache: false }).then(() => "ok", e => "err")')
        assert e == 'err' and pg.evaluate('PILOT.data.gaFallbacks') == 1
    finally:
        ctx.close()


def test_round_trip_keeps_zoom_and_alt_beyond_the_camera_ceiling(served, browser):
    # a far view (whole-region zoom): the camera caps at the core ceiling but stays centred, and an untouched view
    # hands back exactly the zoom and alt it was given (contract: round trip lands within 1 m and the same zoom/alt)
    q = f'?latitude={LAT}&longitude={LON}&zoom=7&alt=150000&source_app=gridatlas'
    ctx, pg, errs, _ = _open(browser, served, q, init=EARLY)
    try:
        _applied(pg)
        v = pg.evaluate('PILOT.fuse.viewState()')
        assert pg.evaluate(f'PILOT.dist({LAT}, {LON}, {v["lat"]}, {v["lon"]})') < 30, v
        p = parse_qs(urlparse(pg.evaluate('PILOT.fuse.gridatlasURL()')).query)
        assert p['zoom'] == ['7'] and p['alt'] == ['150000'], p
        assert abs(float(p['latitude'][0]) - LAT) < 1e-5 and abs(float(p['longitude'][0]) - LON) < 1e-5, p   # about 1 m
        assert not errs, errs
    finally:
        ctx.close()


def test_bare_latitude_longitude_stays_a_satnav_link(served, browser):
    # pilot-nav.js owns ?latitude=&longitude=[&mode=compass] (SatNav destination); only a link with a hand-off key
    # (zoom, alt, node, layers, source_app or mode=highway) is a GridAtlas hand-off
    ctx, pg, errs, _ = _open(browser, served, f'?latitude={LAT}&longitude={LON}&name=Fixture', init=EARLY)
    try:
        pg.wait_for_timeout(800)
        assert pg.evaluate('window.__fuseDone') is None
        assert pg.evaluate('PILOT.openPanelName()') == 'nav', 'SatNav link no longer opens its route'
        assert not errs, errs
    finally:
        ctx.close()
