"""Browser tests for Drone View "Jump to node" (theme/pilot-jump.js + .css, Grid Highway lane JUMPUI).

Checks, at 390x844 and 1366x768:
- the bottom row is still exactly GO | VIEW | SUBS | GRID | MORE (no new permanent buttons), PREV / NEXT hidden at rest;
- the GO field is an ARIA combobox: substation names and ids, REPD sites, postcodes, coordinates and OS grid references
  are suggested; choosing one calls window.gridatlas.navigate(target, { speed: 'hyper' });
- the GO button jumps for an exact node / coordinate and keeps the old place search otherwise;
- Escape with suggestions open closes only the list; '/' opens GO with the field focused; no key conflicts;
- recent jumps are listed in GO, survive a reload, jump again on tap and can be cleared;
- REPD is never loaded unasked ("Search REPD sites too" row instead), a REPD answer is merged when present;
- Highway mode (body.p-highway or the 'highway' event) shows see-through PREV / NEXT in the right-hand cluster
  (#p-stick-r), 44 px, clear of the stick disc and the category row; they call the step API with speed hyper and hide
  again outside Highway mode, and stay hidden when no step API exists;
- without window.gridatlas the jump falls back to PILOT.flyTo (fast) and says so.

Serves pilot/ as inject.py publishes it, with ?offline=1, aborting every non-local request; window.gridatlas and the
substation list are stubs (the navigate implementation is another lane's). Skips without Playwright/Chromium.
Theme dir: this file's folder when it holds inject.py, else $PILOT_THEME (default: the JUMPUI scratch tree).
Run: python3 -m pytest -q test_pilot_jump.py
"""
from __future__ import annotations

import functools, http.server, importlib.util, os, shutil, socketserver, tempfile, threading
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
THEME = HERE if (HERE / 'inject.py').exists() else Path(os.environ.get('PILOT_THEME', '/tmp/vk/hwy/JUMPUI/work/tools/explore/theme'))
SIZES = [(390, 844), (1366, 768)]
IDS = ['390x844', '1366x768']


def _chromium():
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except Exception:
        return None
    for c in sorted(Path('/opt/pw-browsers').glob('chromium-*/chrome-linux64/chrome')):
        return str(c)
    return ''


CH = _chromium()
READY = (THEME / 'pilot-jump.js').is_file() and (THEME / 'pilot-sheet.js').is_file()
pytestmark = pytest.mark.skipif(CH is None or not READY, reason='Playwright, pilot-jump.js or pilot-sheet.js unavailable')


@pytest.fixture(scope='module')
def served():
    spec = importlib.util.spec_from_file_location('inject_jump', THEME / 'inject.py')
    inj = importlib.util.module_from_spec(spec); spec.loader.exec_module(inj)
    tmp = Path(tempfile.mkdtemp(prefix='pilot-jump-test-'))
    vers = inj.copy_assets(tmp)
    inj.sync_pilot(tmp, vers)
    (tmp / 'index.html').write_text('<!doctype html><title>Explore Code</title><p>hub</p>')
    (tmp / 'favicon.ico').write_bytes(b'')
    (tmp / 'theme' / 'play-index.json').write_text('{}')
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k):
            pass
    handler = functools.partial(Quiet, directory=str(tmp))
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{srv.server_address[1]}/pilot/index.html', tmp
    srv.shutdown(); shutil.rmtree(tmp, ignore_errors=True)


@pytest.fixture(scope='module')
def browser():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(**({'executable_path': CH} if CH else {}))
        yield b
        b.close()


# window.gridatlas stub (the navigate lane's contract): records calls, resolves on "arrival" with a node record
STUB = r'''
window.__calls = [];
window.__stub = function (withSteps) {
  window.gridatlas = {
    navigate: function (t, o) { __calls.push({ fn: 'navigate', t: t, o: o });
      var rec = typeof t === 'object' && t ? { id: t.id || null, name: t.name || 'Point', kind: t.kind || 'point', lat: t.lat, lon: t.lon }
        : { id: null, name: String(t), kind: 'postcode', lat: 51.501, lon: -0.1416 };
      return Promise.resolve(rec); }
  };
  if (withSteps) {
    gridatlas.next = function (o) { __calls.push({ fn: 'next', o: o }); return Promise.resolve({ id: 'osm-sub:51.60000,0.10000', name: 'Next Node 132kV', kind: 'substation', lat: 51.6, lon: 0.1 }); };
    gridatlas.prev = function (o) { __calls.push({ fn: 'prev', o: o }); return Promise.resolve({ id: 'osm-sub:51.40000,0.10000', name: 'Prev Node', kind: 'substation', lat: 51.4, lon: 0.1 }); };
  }
};
if (!/nostub=1/.test(location.search)) __stub(!/nosteps=1/.test(location.search));
'''

SUBS = r'''() => {
  PILOT.subfind.all = () => Promise.resolve([
    { kind: 'grid', name: 'Barking 400kV', named: true, operator: 'National Grid', kvs: [400, 132], lat: 51.5235, lon: 0.1036, id: 'osm-sub:51.52350,0.10360' },
    { kind: 'grid', name: 'Barkingside', named: true, operator: 'UK Power Networks', kvs: [33], lat: 51.585, lon: 0.085, id: 'osm-sub:51.58500,0.08500' },
    { kind: 'grid', name: 'Substation (unnamed in OpenStreetMap)', named: false, operator: '', kvs: [], lat: 51.7, lon: 0.2, id: 'osm-sub:51.70000,0.20000' },
    { kind: 'grid', name: 'Sellindge', named: true, operator: 'National Grid', kvs: [], lat: 51.106, lon: 0.976, id: 'osm-sub:51.10600,0.97600' }
  ]);
}'''


def _open(browser, url, w, h, q=''):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, has_touch=w < 900, is_mobile=w < 900, reduced_motion='reduce')
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort())
    ctx.add_init_script(STUB)
    pg = ctx.new_page()
    pg.set_default_timeout(60000)   # a loaded machine: slow, not broken
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url + '?offline=1' + q, wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function('window.PILOT && PILOT.jump && document.querySelector("#p-sheet-dock")', timeout=120000)
    pg.wait_for_timeout(300)
    pg.evaluate(SUBS)
    return ctx, pg, errs


def _go(pg):
    if pg.evaluate("document.getElementById('p-cat-go').getAttribute('aria-expanded')") != 'true':
        pg.click('#p-cat-go')
    pg.wait_for_selector('#p-sheet-q', state='visible')


def _type(pg, text):
    pg.fill('#p-sheet-q', '')
    pg.focus('#p-sheet-q')
    pg.type('#p-sheet-q', text, delay=5)
    pg.wait_for_timeout(450)


def _opts(pg):
    return pg.evaluate("[...document.querySelectorAll('#p-jump-list [role=option]')].map(o => ({ k: o.dataset.kind, t: o.querySelector('.p-jump-t').firstChild.textContent }))")


@pytest.mark.parametrize('size', SIZES, ids=IDS)
def test_row_unchanged_and_steps_hidden_at_rest(served, browser, size):
    ctx, pg, errs = _open(browser, served[0], *size)
    try:
        cats = pg.evaluate("[...document.querySelectorAll('#p-sheet-dock button')].map(b => b.textContent)")
        assert cats == ['GO', 'VIEW', 'SUBS', 'GRID', 'MORE']
        assert pg.evaluate("document.querySelector('.p-jump-steps').hidden")
        assert not pg.is_visible('#p-jump-next') and not pg.is_visible('#p-jump-prev')
        assert pg.evaluate("PILOT.keys.conflicts()") == []
        assert 'jump' in pg.evaluate("document.getElementById('p-cat-go').getAttribute('aria-label')").lower()
        assert not errs, errs
    finally:
        ctx.close()


@pytest.mark.parametrize('size', SIZES, ids=IDS)
def test_typeahead_substation_hyper_jump_and_recent(served, browser, size):
    ctx, pg, errs = _open(browser, served[0], *size)
    try:
        _go(pg)
        q = pg.locator('#p-sheet-q')
        assert q.get_attribute('role') == 'combobox' and q.get_attribute('aria-controls') == 'p-jump-list'
        _type(pg, 'bark')
        o = _opts(pg)
        assert [x['t'] for x in o if x['k'] == 'substation'] == ['Barking 400kV', 'Barkingside'], o
        assert q.get_attribute('aria-expanded') == 'true'
        sub = pg.evaluate("document.querySelector('#p-jump-list [data-kind=substation] small').textContent")
        assert '400 / 132 kV' in sub
        # rows are 44 px tap targets
        assert pg.evaluate("Math.min(...[...document.querySelectorAll('#p-jump-list [role=option]')].map(o => o.getBoundingClientRect().height))") >= 43.5
        # REPD is not loaded unasked: an explicit row instead
        assert any(x['k'] == 'more' for x in o)
        pg.keyboard.press('ArrowDown')
        assert q.get_attribute('aria-activedescendant') == 'p-jump-o0'
        pg.keyboard.press('Enter')
        pg.wait_for_function('__calls.length > 0')
        c = pg.evaluate('__calls[0]')
        assert c['fn'] == 'navigate' and c['o']['speed'] == 'hyper'
        assert c['t']['ref'] == 'osm-sub:51.52350,0.10360' and 'id' not in c['t'] and c['t']['kind'] == 'substation' and abs(c['t']['lat'] - 51.5235) < 1e-9
        pg.wait_for_selector('.p-jump-recent:not([hidden])')
        assert 'Barking 400kV' in pg.text_content('.p-jump-rl')
        assert 'not live' in pg.text_content('.p-jump-status')
        # recent survives a reload and jumps again on tap
        pg.reload(wait_until='domcontentloaded', timeout=120000); pg.wait_for_function('window.PILOT && PILOT.jump', timeout=120000); pg.wait_for_timeout(300)
        _go(pg)
        pg.wait_for_selector('.p-jump-recent:not([hidden])')
        pg.click('[data-p-jump-r="0"]')
        pg.wait_for_function('__calls.length > 0')
        c = pg.evaluate('__calls[0]')
        assert c['o']['speed'] == 'hyper' and abs(c['t']['lat'] - 51.5235) < 1e-9 and c['t']['name'] == 'Barking 400kV'
        pg.click('[data-p-jump-clear]')
        assert pg.evaluate("document.querySelector('.p-jump-recent').hidden")
        assert not errs, errs
    finally:
        ctx.close()


def test_substation_id_and_unnamed_rules(served, browser):
    ctx, pg, errs = _open(browser, served[0], 390, 844)
    try:
        _go(pg)
        _type(pg, 'osm-sub:51.585')
        assert [x['t'] for x in _opts(pg) if x['k'] == 'substation'] == ['Barkingside']
        _type(pg, 'unnamed')
        assert not [x for x in _opts(pg) if x['k'] == 'substation'], 'unnamed sites are reached by id, not by the placeholder name'
        _type(pg, 'sellindge')
        assert 'kV unknown' in pg.evaluate("document.querySelector('#p-jump-list [data-kind=substation] small').textContent")
    finally:
        ctx.close()


@pytest.mark.parametrize('text,kind', [('51.5, -0.1', 'coord'), ('TQ 30 80', 'gridref'), ('SW1A 1AA', 'postcode')])
def test_go_button_jumps_for_coordinates_grid_refs_postcodes(served, browser, text, kind):
    ctx, pg, errs = _open(browser, served[0], 390, 844)
    try:
        _go(pg)
        _type(pg, text)
        o = _opts(pg)
        assert o and o[0]['k'] == kind, o
        pg.click('.p-sheet-go')
        pg.wait_for_function('__calls.length > 0')
        c = pg.evaluate('__calls[0]')
        assert c['o']['speed'] == 'hyper'
        if kind == 'postcode':
            assert c['t'] == 'SW1A 1AA'
        else:
            assert isinstance(c['t'], dict) and 49 < c['t']['lat'] < 61 and -9 < c['t']['lon'] < 2.5
        if kind == 'coord':
            assert abs(c['t']['lat'] - 51.5) < 1e-9 and abs(c['t']['lon'] + 0.1) < 1e-9
        assert not errs, errs
    finally:
        ctx.close()


def test_go_keeps_place_search_for_free_text(served, browser):
    ctx, pg, errs = _open(browser, served[0], 390, 844)
    try:
        _go(pg)
        _type(pg, 'Some Village Name')
        pg.click('.p-sheet-go')
        pg.wait_for_timeout(300)
        assert pg.evaluate('__calls.length') == 0
        assert pg.evaluate("PILOT.openPanelName()") == 'goto'
    finally:
        ctx.close()


def test_escape_closes_list_first_and_slash_key(served, browser):
    ctx, pg, errs = _open(browser, served[0], 1366, 768)
    try:
        pg.keyboard.press('/')
        pg.wait_for_timeout(200)
        assert pg.evaluate("document.activeElement.id") == 'p-sheet-q'
        _type(pg, 'bark')
        assert pg.is_visible('#p-jump-list')
        pg.keyboard.press('Escape')
        assert not pg.is_visible('#p-jump-list')
        assert pg.evaluate("PILOT.openPanelName()") == 'menu', 'the sheet stays open'
        pg.keyboard.press('Escape')
        assert pg.evaluate("PILOT.openPanelName()") is None
    finally:
        ctx.close()


def test_repd_answer_is_merged_and_load_on_request(served, browser):
    ctx, pg, errs = _open(browser, served[0], 390, 844)
    try:
        pg.evaluate("""() => { window.__repdAsk = [];
          PILOT.on('repd:find', q => { __repdAsk.push(!!q.load);
            if (q.load) { q.pending(); setTimeout(() => q.reply([{ ref: '4321', name: 'Barking Reach Solar', tech: 'Solar Photovoltaics', status: 'operational', mw: null, lat: 51.52, lon: 0.12 }], { loaded: true, state: 'ok' }), 50); }
          }); }""")
        _go(pg)
        _type(pg, 'bark')
        assert pg.evaluate('__repdAsk').count(True) == 0, 'typing never loads the REPD register'
        pg.click('#p-jump-list [data-kind=more]')
        pg.wait_for_selector('#p-jump-list [data-kind=repd]')
        sub = pg.evaluate("document.querySelector('#p-jump-list [data-kind=repd] small').textContent")
        assert 'REPD site 4321' in sub and 'MW unknown' in sub
        pg.click('#p-jump-list [data-kind=repd]')
        pg.wait_for_function('__calls.length > 0')
        c = pg.evaluate('__calls[0]')
        assert c['t']['id'] == 'repd:4321' and c['o']['speed'] == 'hyper'
    finally:
        ctx.close()


@pytest.mark.parametrize('size', SIZES, ids=IDS)
def test_highway_steps_see_through_in_right_cluster(served, browser, size):
    ctx, pg, errs = _open(browser, served[0], *size)
    try:
        pg.evaluate("document.body.classList.add('p-highway')")
        pg.wait_for_selector('#p-jump-next', state='visible')
        info = pg.evaluate("""() => { const n = document.getElementById('p-jump-next'), p = document.getElementById('p-jump-prev');
          const r = n.getBoundingClientRect(), s = getComputedStyle(n), rp = p.getBoundingClientRect();
          const bg = s.backgroundColor.match(/[\\d.]+/g).map(Number);
          const disc = document.querySelector('#p-bl .p-stick-joy'), dock = document.getElementById('p-sheet-dock');
          const ov = (a, b) => !(a.right <= b.left || b.right <= a.left || a.bottom <= b.top || b.bottom <= a.top);
          return { inCluster: !!n.closest('#p-stick-r'), w: r.width, h: r.height, hp: rp.height, alpha: bg.length > 3 ? bg[3] : (bg.every(v => v === 0) ? 0 : 1),
            rightHalf: r.left > innerWidth / 2, disc: disc ? ov(r, disc.getBoundingClientRect()) || ov(rp, disc.getBoundingClientRect()) : false,
            dock: ov(r, dock.getBoundingClientRect()) || ov(rp, dock.getBoundingClientRect()), label: n.getAttribute('aria-label') }; }""")
        assert info['inCluster'] and info['rightHalf'], info
        assert info['w'] >= 43.5 and info['h'] >= 43.5 and info['hp'] >= 43.5, info
        assert info['alpha'] <= 0.2, 'see-through: no solid fill'
        assert not info['disc'] and not info['dock'], info
        assert 'next connected node' in info['label'].lower()
        pg.click('#p-jump-next')
        pg.wait_for_function("__calls.some(c => c.fn === 'next')")
        c = [x for x in pg.evaluate('__calls') if x['fn'] == 'next'][0]
        assert c['o']['speed'] == 'hyper' and c['o']['via'] == 'network'
        pg.click('#p-jump-prev')
        pg.wait_for_function("__calls.some(c => c.fn === 'prev')")
        pg.evaluate("document.body.classList.remove('p-highway')")
        pg.wait_for_timeout(50)
        assert not pg.is_visible('#p-jump-next')
        # the mode event works too
        pg.evaluate("PILOT.emit('highway', { on: true })")
        assert pg.is_visible('#p-jump-next')
        pg.evaluate("PILOT.emit('highway', { on: false })")
        assert not pg.is_visible('#p-jump-next')
        assert pg.evaluate("[...document.querySelectorAll('#p-sheet-dock button')].length") == 5
        assert not errs, errs
    finally:
        ctx.close()


def test_highway_without_step_api_keeps_steps_hidden(served, browser):
    ctx, pg, errs = _open(browser, served[0], 390, 844, '&nosteps=1')
    try:
        pg.evaluate("document.body.classList.add('p-highway')")
        pg.wait_for_timeout(50)
        assert not pg.is_visible('#p-jump-next')
    finally:
        ctx.close()


def test_fallback_without_navigate_api(served, browser):
    ctx, pg, errs = _open(browser, served[0], 390, 844, '&nostub=1')
    try:
        pg.evaluate("() => { window.__fly = []; const f = PILOT.flyTo; PILOT.flyTo = (a, b, o) => { __fly.push([a, b, o]); return Promise.resolve({ lat: a, lon: b }); }; }")
        _go(pg)
        _type(pg, '52.2, 0.12')
        pg.click('.p-sheet-go')
        pg.wait_for_function('__fly.length > 0')
        f = pg.evaluate('__fly[0]')
        assert abs(f[0] - 52.2) < 1e-9 and f[2]['fast'] is True
        pg.wait_for_function("document.querySelector('.p-jump-recent') && !document.querySelector('.p-jump-recent').hidden")
        assert not errs, errs
    finally:
        ctx.close()


# ---------------------------------------------------------------- static (no browser): module contract and wording
import re as _re


def test_static_module_contract_and_words():
    js = (THEME / 'pilot-jump.js').read_text(encoding='utf-8')
    css = _re.sub(r'/\*.*?\*/', '', (THEME / 'pilot-jump.css').read_text(encoding='utf-8'), flags=_re.S)
    assert js.lstrip().startswith('/*') and '(function () {' in js
    assert _re.search(r"if \(!P\) return;\s*\n\s*if \(P\.module\) P\.module\('jump'", js)
    assert 'https://' not in js and 'innerHTML' in js and 'esc(' in js
    assert not _re.search(r'\b(god|gods|goddess|holy|divine|sacred|temple|church|prayer|pray|blessed|heaven|hell|deity|worship|scripture)\b', js + css, _re.I)
    assert "speed: 'hyper'" in js and 'not live' in js
    for sel in _re.findall(r'([^{}@;]+)\{', css):
        for tok in _re.findall(r'[.#]([a-zA-Z][\w-]*)', _re.sub(r'url\([^)]*\)|\d+\.\d+', '', sel)):
            assert tok.startswith('p-'), tok
    html = (THEME / 'pilot.html').read_text(encoding='utf-8')
    assert html.index('pilot-stick.js') < html.index('pilot-jump.js') < html.index('pilot-opening.js')
    assert "'stick', 'jump', 'opening'" in (THEME / 'inject.py').read_text(encoding='utf-8')
    assert (THEME / 'pilot-jump.js').stat().st_size < 40_000


# ---------------------------------------------------------------- Highway network graph + HYPERJUMP alignment
GRAPH = r'''() => {
  const recs = [{ id: 'sub:barking-400', name: 'Barking', kind: 'substation', kv: 400, lat: 51.5236, lon: 0.1037, neighbours: ['sub:west-ham-400'], source: 'test' },
                { id: 'sub:barking-west-132', name: 'Barking West', kind: 'substation', kv: null, lat: 51.53, lon: 0.07, neighbours: null, source: 'test' }];
  PILOT.graph = { ready: true, load: () => Promise.resolve(PILOT.graph),
    byName: q => recs.filter(r => r.name.toLowerCase().includes(String(q).toLowerCase())),
    byId: id => recs.find(r => r.id === id) || null };
}'''


def test_graph_nodes_suggested_with_contract_ids(served, browser):
    ctx, pg, errs = _open(browser, served[0], 390, 844)
    try:
        pg.evaluate(GRAPH)
        _go(pg)
        _type(pg, 'bark')
        subs = pg.evaluate("[...document.querySelectorAll('#p-jump-list [data-kind=substation]')].map(o => o.textContent)")
        assert subs[0].startswith('SUBBarking') and '400 kV' in subs[0] and '1 link' in subs[0], subs
        assert 'kV unknown' in subs[1] and 'links unknown' in subs[1], 'unknown, never zero'
        assert not any('Barking 400kV' in x for x in subs), 'the same site from the substations file is not listed twice'
        assert any('Barkingside' in x for x in subs)
        pg.keyboard.press('ArrowDown'); pg.keyboard.press('Enter')
        pg.wait_for_function('__calls.length > 0')
        c = pg.evaluate('__calls[0]')
        assert c['t'] == 'sub:barking-400' and c['o']['speed'] == 'hyper'
        # a node id typed in full
        _type(pg, 'sub:barking-west-132')
        assert _opts(pg)[0]['t'] == 'Barking West'
        # file-only substations go as {lat, lon, name}, never with a non-contract id
        pg.evaluate('__calls.length = 0')
        _type(pg, 'barkingside')
        pg.click('#p-jump-list [data-kind=substation]')
        pg.wait_for_function('__calls.length > 0')
        t = pg.evaluate('__calls[0].t')
        assert 'id' not in t and abs(t['lat'] - 51.585) < 1e-9 and t['name'] == 'Barkingside'
        assert not errs, errs
    finally:
        ctx.close()


def test_one_set_of_step_controls_and_prev_trail(served, browser):
    ctx, pg, errs = _open(browser, served[0], 390, 844)
    try:
        pg.evaluate("""() => { const d = document.createElement('div'); d.id = 'p-hj'; d.style.cssText = 'position:fixed;display:flex;bottom:112px;left:40%';
          d.innerHTML = '<button class="pbtn p-hj-next">x</button>'; document.body.appendChild(d);
          window.__trail = []; PILOT.hyperjump = { trail: () => __trail.slice() };
          PILOT.key(['.', '>'], 'next node on the network', () => {}, { owner: 'hyperjump' });
          PILOT.key([',', '<'], 'previous node on the network', () => {}, { owner: 'hyperjump' }); }""")
        pg.evaluate("document.body.classList.add('p-highway')")
        pg.wait_for_selector('#p-jump-next', state='visible')
        assert not pg.is_visible('#p-hj'), 'HYPERJUMP pill gives way: one set of step controls'
        assert pg.get_attribute('#p-jump-prev', 'aria-disabled') == 'true'
        assert '.' in (pg.get_attribute('#p-jump-next', 'aria-keyshortcuts') or '')
        pg.click('#p-jump-prev', force=True); pg.wait_for_timeout(100)
        assert not [c for c in pg.evaluate('__calls') if c['fn'] == 'prev'], 'no trail: PREV does nothing'
        pg.evaluate("__trail.push({ id: 'sub:a' }); PILOT.emit('arrive', {})"); pg.wait_for_timeout(50)
        assert pg.get_attribute('#p-jump-prev', 'aria-disabled') == 'false'
        pg.click('#p-jump-prev')
        pg.wait_for_function("__calls.some(c => c.fn === 'prev')")
        assert pg.evaluate("PILOT.keys.conflicts()") == []
    finally:
        ctx.close()
