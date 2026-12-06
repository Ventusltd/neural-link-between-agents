"""Tests for the HWY EXPLORE lane (SEXTET-19): techniques lifted from Explore Code's Kuiper into Drone View.

1. pilot_api.py: static agent API (pilot/api/index.json + lookup.json + llms-pilot.txt, llms.txt block), navigate ids
   identical to pilot-graph.js nidOf, keys on every substation, no copied coordinates (photon rule), idempotent.
2. pilot-provenance.js: "no claim without a key" line on substation cards; never attached by proximity alone.
3. pilot-pace.js + core hook: idle pacing policy (0 / 33 / 100 ms), camera motion and holds keep full rate.
4. apply_explore.py on a scratch copy of the theme dir: pilot.js/inject.py/pilot.html patched once (idempotent),
   pilot.js still parses, inject.sync_pilot writes the API into a site.
No browser, no network. Run only this file:   python3 -m pytest -q test_pilot_explore.py
THEME (default: this file's directory, or /tmp/vk/hwy/wt/tools/explore/theme when the theme files are not beside it).
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
LANE = Path(os.environ.get('EXPLORE_LANE') or (HERE if (HERE / 'apply_explore.py').is_file() else '/tmp/vk/hwy/EXPLORE'))
THEME = Path(os.environ.get('THEME') or (HERE if (HERE / 'pilot-graph.json').is_file() else '/tmp/vk/hwy/wt/tools/explore/theme'))
SRC = HERE if (HERE / 'pilot-pace.js').is_file() else LANE   # drop-in sources (lane dir before integration)
GRAPH, PLACES = THEME / 'pilot-graph.json', THEME / 'pilot-places.json'


def _mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope='module')
def api():
    return _mod('pilot_api', SRC / 'pilot_api.py')


@pytest.fixture(scope='module')
def graph():
    return json.loads(GRAPH.read_text())


@pytest.fixture(scope='module')
def built(api, graph):
    places = json.loads(PLACES.read_text()) if PLACES.is_file() else None
    return api.build(graph, places, 'g' * 64, 'p' * 64, 'https://code.globalgrid2050.com/explore-code/')


# ------------------------------------------------------------------ 1. static agent API
def test_index_contract(built, graph):
    index, lookup, text = built
    assert index['schema'] == 'pilot-api-v1'
    assert index['counts']['nodes'] == len(graph['nodes']) and index['counts']['edges'] == len(graph['edges'])
    assert index['sources']['gridatlas']['gridatlas_commit'] == graph['src']['gridatlas_commit']
    assert index['files'] == {'lookup': 'api/lookup.json', 'graph': 'graph.json', 'places': 'places.json', 'guide': 'llms-pilot.txt'}
    t = index['templates']
    assert t['view'] == 'index.html?node={nid}' and '{feature}' in t['key'] and t['gridatlas'].startswith('https://gridatlas.globalgrid2050.com/')
    blob = json.dumps(index)
    assert re.search(r'not live', blob, re.I) and 'unknown' in blob and 'gridatlas.navigate' in blob
    assert 'telemetry' in index['caveat']


def test_lookup_has_no_copied_data(built, graph):
    _, lookup, _ = built
    assert set(lookup) == {'schema', 'ids', 'names', 'places'}
    assert all(isinstance(v, int) for v in lookup['ids'].values())
    assert all(isinstance(v, list) and all(isinstance(x, str) for x in v) for v in lookup['names'].values())
    blob = re.sub(r'pt:-?[\d.]+,-?[\d.]+', '', json.dumps(lookup['ids']) + json.dumps(lookup['names']))
    assert not re.search(r'\d+\.\d{4,}', blob)   # no coordinates besides the pt: navigate ids themselves
    # every row reachable, ids resolve to the row they name
    rows = set(lookup['ids'].values())
    assert len(rows) >= len(graph['nodes']) - 5
    for nid, i in list(lookup['ids'].items())[:400]:
        r = graph['nodes'][i]
        if nid.startswith('pt:'):
            assert r[0].startswith('j')
        elif not nid.startswith('sub:ga-'):
            assert r[4] and nid in lookup['names'][r[4].lower()]


def test_guide_examples_checkable(built, graph, api):
    index, lookup, text = built
    assert text.startswith('# Drone View for agents')
    m = re.search(r'lookup\.ids\["([^"]+)"\] -> (\d+)', text)
    assert m and lookup['ids'][m.group(1)] == int(m.group(2))
    row = graph['nodes'][int(m.group(2))]
    assert json.dumps(row) in text
    assert api.key_of(row, graph['src']) in text
    assert 'index.html?node=' + m.group(1) in text
    assert 'never' in text and 'not live' in text.lower()


def test_nids_match_pilot_graph_js(tmp_path, api, graph):
    if not shutil.which('node'):
        pytest.skip('node not installed')
    h = tmp_path / 'h.js'
    h.write_text(r"""
const fs = require('fs'), vm = require('vm');
const [js, data] = process.argv.slice(2);
const PILOT = { module() { return this; }, emit() {}, data: { GA: 'https://ventusltd.github.io/gridatlas/', fetchJSON(url) {
  if (url === 'graph.json') return Promise.resolve(JSON.parse(fs.readFileSync(data, 'utf8')));
  return Promise.reject(new Error('offline')); } } };
const ctx = { window: { PILOT }, location: { search: '', href: 'http://localhost/pilot/' }, URL, Math, Promise, Float64Array, Int32Array, Uint8Array, console };
vm.createContext(ctx); vm.runInContext(fs.readFileSync(js, 'utf8'), ctx);
PILOT.graph.load({ all: false }).then(() => process.stdout.write(JSON.stringify(PILOT.graph.nodes.map(n => [n.id, n.nid]))),
  e => process.stdout.write(JSON.stringify({ error: String(e) })));
""")
    r = subprocess.run(['node', str(h), str(THEME / 'pilot-graph.js'), str(GRAPH)], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    js = json.loads(r.stdout)
    assert 'error' not in js, js
    clash = {str(n) for n in graph.get('id_clash') or []}
    py = {row[0]: api.nid_of(row, clash) for row in graph['nodes']}
    assert len(js) >= len(py)
    bad = [(gid, nid, py[gid]) for gid, nid in js if gid in py and py[gid] != nid]
    assert not bad, bad[:5]


def test_write_idempotent_and_linked(tmp_path, api):
    site = tmp_path / 'site'; (site / 'pilot').mkdir(parents=True)
    shutil.copyfile(GRAPH, site / 'pilot' / 'graph.json')
    if PLACES.is_file():
        shutil.copyfile(PLACES, site / 'pilot' / 'places.json')
    (site / 'llms.txt').write_text('# Explore Code\n\nindex\n')
    a = api.write(site)
    snap = {p.name: p.read_bytes() for p in (site / 'pilot').rglob('*') if p.is_file()}
    b = api.write(site)
    assert a == b and snap == {p.name: p.read_bytes() for p in (site / 'pilot').rglob('*') if p.is_file()}
    ll = (site / 'llms.txt').read_text()
    assert ll.count('<!-- pilot-api -->') == 1 and 'pilot/llms-pilot.txt' in ll and ll.startswith('# Explore Code')
    for f in ('api/index.json', 'api/lookup.json', 'llms-pilot.txt'):
        assert (site / 'pilot' / f).stat().st_size < 300_000
    assert api.write(tmp_path / 'empty') is None


# ------------------------------------------------------------------ 2 + 3. provenance and pacing drop-ins (node vm)
VM = r"""
const fs = require('fs'), vm = require('vm');
const [graphJs, provJs, paceJs, data] = process.argv.slice(2);
let now = 1000; const listeners = {};
const cards = [];
const PILOT = { mods: [], module(n) { this.mods.push(n); return this; }, emit() {}, on(n, f) { (listeners[n] = listeners[n] || []).push(f); },
  cam: { x: 0, y: 0, z: 400, yaw: 0, pitch: -0.3, speed: 0 }, card(o) { cards.push(o); return o; },
  data: { GA: 'https://ventusltd.github.io/gridatlas/', fetchJSON(url) {
    if (url === 'graph.json') return Promise.resolve(JSON.parse(fs.readFileSync(data, 'utf8')));
    return Promise.reject(new Error('offline')); } } };
let paceFn = null, paceCount = null; PILOT.setPace = (f, c) => { paceFn = f; paceCount = c; };
let flying = false; PILOT.flying = () => flying;
const win = { PILOT, addEventListener(t, f) { (listeners['w:' + t] = listeners['w:' + t] || []).push(f); } };
const ctx = { window: win, location: { search: '', href: 'http://localhost/pilot/' }, performance: { now: () => now },
  URL, Math, Promise, Float64Array, Int32Array, Uint8Array, console };
vm.createContext(ctx);
for (const f of [graphJs, provJs, paceJs]) vm.runInContext(fs.readFileSync(f, 'utf8'), ctx);
const R = { mods: PILOT.mods };
R.keyBefore = PILOT.provenance.key('s306');
PILOT.graph.load({ all: false }).then(() => {
  const G = PILOT.graph, P = PILOT.provenance;
  const n = G.nodes.find(x => x.name && /^s\d+$/.test(x.id) && x.kv === 400);
  R.node = [n.id, n.nid, n.name, n.lat, n.lon];
  R.key = P.key(n.id); R.keyNid = P.key(n.nid); R.keyObj = P.key(n); R.keyRec = P.key(G.record(n.id));
  const j = G.nodes.find(x => x.kind === 'junction'); R.keyJ = j ? P.key(j.id) : 'none';
  R.keyBad = P.key('sub:nope');
  PILOT.card({ title: n.name, lat: n.lat + 0.0003, lon: n.lon, html: '<b>x</b>' });
  PILOT.card({ title: 'Some UKPN secondary', lat: n.lat, lon: n.lon, cap: 'UKPN SECONDARY SUBSTATION' });
  PILOT.card({ title: 'x', id: n.nid });
  PILOT.card({ title: n.name, lat: n.lat + 0.01, lon: n.lon });   // ~1.1 km away: same name is not enough
  PILOT.card({ title: n.name, lat: n.lat, lon: n.lon, noKey: true });
  PILOT.card({ title: 'given', key: 'repo@abc path:1-2' });
  R.cards = cards.map(c => c.html || '');
  R.url = P.url(n.id);
  // pacing
  const S = PILOT.pace, g = [];
  g.push(paceFn(now));                    // just loaded: active
  now += 2000; g.push(paceFn(now));       // still 2 s: rest
  now += 14000; g.push(paceFn(now));      // still 16 s: deep
  PILOT.cam.x += 5; now += 16; g.push(paceFn(now));   // camera moved (a module orbit): active
  now += 20000; g.push(paceFn(now));      // deep again
  S.hold('countdown', true); g.push(paceFn(now)); S.hold('countdown', false);
  now += 20000; flying = true; g.push(paceFn(now)); flying = false;
  now += 20000; (listeners['w:keydown'] || []).forEach(f => f({})); g.push(paceFn(now));
  now += 20000; (listeners['w:pointermove'] || []).forEach(f => f({ buttons: 0, pointerType: 'mouse' })); g.push(paceFn(now));
  S.off(true); now += 20000; g.push(paceFn(now)); S.off(false);
  paceCount(true); paceCount(false); paceCount(false);
  R.gaps = g; R.stats = S.stats(); R.registered = typeof paceFn === 'function';
  process.stdout.write(JSON.stringify(R));
}, e => process.stdout.write(JSON.stringify({ error: String(e) })));
"""


@pytest.fixture(scope='module')
def vmres(tmp_path_factory):
    if not shutil.which('node'):
        pytest.skip('node not installed')
    h = tmp_path_factory.mktemp('vm') / 'h.js'
    h.write_text(VM)
    r = subprocess.run(['node', str(h), str(THEME / 'pilot-graph.js'), str(SRC / 'pilot-provenance.js'), str(SRC / 'pilot-pace.js'), str(GRAPH)],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert 'error' not in out, out
    return out


def test_provenance_keys(vmres, api, graph):
    assert 'provenance' in vmres['mods'] and 'pace' in vmres['mods']
    assert vmres['keyBefore'] is None                       # graph not loaded: no key, never a guess
    gid = vmres['node'][0]
    row = next(r for r in graph['nodes'] if r[0] == gid)
    k = api.key_of(row, graph['src'])                       # the same key the agent API publishes
    assert vmres['key'] == k == vmres['keyNid'] == vmres['keyObj'] == vmres['keyRec']
    assert re.fullmatch(r'gridatlas@[0-9a-f]{40} atlas/releases/[^ ]+/grid_substations\.geojson#\d+', k)
    assert vmres['keyJ'] is None and vmres['keyBad'] is None
    assert vmres['url'].startswith('https://github.com/ventusltd/gridatlas/blob/' + graph['src']['gridatlas_commit'])


def test_provenance_cards(vmres):
    named, ukpn, by_id, far, nokey, given = vmres['cards']
    k = vmres['key']
    assert named.startswith('<b>x</b>') and 'data-key="' + k + '"' in named and 'class="p-key"' in named
    assert 'p-key' not in ukpn and 'p-key' not in far and 'p-key' not in nokey   # never by proximity alone
    assert 'data-key="' + k + '"' in by_id
    assert 'data-key="repo@abc path:1-2"' in given
    assert re.search(r'<code title="[^"]+">gridatlas@[0-9a-f]{7} ', named)        # short commit shown, full key in title/data


def test_pacing_policy(vmres):
    assert vmres['registered']
    assert vmres['gaps'] == [0, 33, 100, 0, 100, 0, 0, 0, 100, 0], vmres['gaps']
    s = vmres['stats']
    assert s['painted'] == 1 and s['skipped'] == 2 and s['holds'] == [] and s['disabled'] is False


# ------------------------------------------------------------------ 4. integration on a scratch copy of the theme
def test_apply_on_scratch_theme(tmp_path):
    th = tmp_path / 'theme'
    shutil.copytree(THEME, th, ignore=shutil.ignore_patterns('__pycache__'))
    app = _mod('apply_explore', LANE / 'apply_explore.py')
    assert app.main(th) == 0
    js, inj, html = (th / 'pilot.js').read_text(), (th / 'inject.py').read_text(), (th / 'pilot.html').read_text()
    assert app.main(th) == 0                                 # idempotent
    assert (th / 'pilot.js').read_text() == js and (th / 'inject.py').read_text() == inj and (th / 'pilot.html').read_text() == html
    assert js.count('PILOT.setPace = ') == 1 and js.count('!paceGap) fps') == 1 and 'PILOT.flying = ' in js
    assert inj.count("'provenance', 'pace'") == 1 and inj.count('pilot_api.py') == 1
    assert html.count('pilot-provenance.js') == 1 and html.count('pilot-pace.js') == 1 and html.count('pilot-provenance.css') == 1
    if shutil.which('node'):
        r = subprocess.run(['node', '--check', str(th / 'pilot.js')], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
    # inject.sync_pilot writes the API next to the page
    inject = _mod('inject_scratch', th / 'inject.py')
    site = tmp_path / 'site'; site.mkdir()
    (site / 'index.html').write_text('<!DOCTYPE html><html><head></head><body></body></html>')
    (site / 'llms.txt').write_text('# Explore Code\n')
    inject.sync_pilot(site, {})
    for f in ('pilot/api/index.json', 'pilot/api/lookup.json', 'pilot/llms-pilot.txt', 'pilot/pilot-pace.js', 'pilot/pilot-provenance.js'):
        assert (site / f).is_file(), f
    page = (site / 'pilot' / 'index.html').read_text()
    assert re.search(r'pilot-graph\.js\?v=\w+"></script>\s*<script src="pilot-provenance\.js\?v=\w+"></script>\s*<script src="pilot-pace\.js', page)
    assert '<!-- pilot-api -->' in (site / 'llms.txt').read_text()


def test_dropins_shell():
    for f in ('pilot-provenance.js', 'pilot-pace.js'):
        s = (SRC / f).read_text()
        assert s.lstrip().startswith('/*') and re.search(r"\(function \(\) \{\s*'use strict';\s*if \(!window\.PILOT\) return;", s)
        assert 'eval(' not in s and 'import(' not in s and 'localStorage' not in s
        assert not re.search(r'\b(god|bless|pray|holy|divine|sacred|heaven)\b', s, re.I)
    css = (SRC / 'pilot-provenance.css').read_text()
    assert '#card .p-key' in css
