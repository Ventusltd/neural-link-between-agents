"""MOD-1: map pilot.js (cosmic a3a7650) into sections: PILOT names each defines, events it emits and listens to, DOM
events, and who calls into it (other pilot-*.js files by PILOT name; other sections of pilot.js by function name)."""
import re, json, sys, subprocess
from pathlib import Path
REPO = '/home/claude/cosmic'; REF = sys.argv[1] if len(sys.argv) > 1 else 'a3a7650'
src = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:tools/explore/theme/pilot.js'], capture_output=True, text=True).stdout.split('\n')
mods = {}
for name in subprocess.run(['git', '-C', REPO, 'ls-tree', '--name-only', REF, 'tools/explore/theme/'], capture_output=True, text=True).stdout.split():
    b = name.rsplit('/', 1)[-1]
    if re.fullmatch(r'pilot-[a-z0-9]+\.js', b):
        mods[b] = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:{name}'], capture_output=True, text=True).stdout
# (id, first line, last line, title, tier, cartridge)
S = [
 ('prelude', 1, 36, 'header, constants (tiles, credits, offline flag), ease/turn', 'shell', 'core'),
 ('towers', 38, 64, 'KV voltage table, lattice/attach tower geometry', 'cart', 'places'),
 ('contract', 66, 82, 'window.PILOT bus: on/off/emit/onFrame/ready/module', 'shell', 'loader'),
 ('state', 84, 100, 'shared state: canvas, camera, flight, tiles, modes, layers', 'shell', 'core'),
 ('origin', 102, 116, 'floating origin, toLatLon/fromLatLon', 'shell', 'core'),
 ('terrain', 118, 179, 'AWS terrain tiles, groundSource, ground, groundKnown', 'shell', 'core-ground'),
 ('helpers', 181, 199, 'dist, bearing, ground, camLL, dest', 'shell', 'core'),
 ('tiles', 201, 341, 'imagery tile cache, windows, prefetch, sweep, heal', 'cart', 'sat'),
 ('projection', 343, 362, 'camera basis, cam3, scr, seg, line3', 'shell', 'core'),
 ('view', 364, 395, 'view handed to layers: project, line, lod, wide box', 'shell', 'core'),
 ('placebuild', 397, 414, 'build the tour place: routes, substations', 'cart', 'places'),
 ('flights', 416, 520, 'flyTo, flyStep, flyToPlace, stop, setSpeed', 'shell', 'core-flight'),
 ('fast', 522, 553, 'FAST hold button, setFast, boost', 'cart', 'fast'),
 ('hudcard', 555, 663, 'HUD strip readout, credits, place card, module card, note', 'mixed', 'core-hud + tour'),
 ('hudslots', 665, 729, 'HUD slots, details toggle, alerts, hudRoute', 'shell', 'core-hud'),
 ('dock', 731, 790, 'panel dock: panel, tabs, open/close', 'shell', 'core-ui'),
 ('data', 792, 910, 'fetchAny; GridAtlas host walk, failure box, PILOT.data', 'mixed', 'core + gadata'),
 ('hash', 912, 926, 'URL hash keys', 'shell', 'core'),
 ('pose', 927, 954, 'pose in the address (#at=)', 'shell', 'core'),
 ('registry', 956, 976, 'addLayer, layers, registerMode, setMode', 'shell', 'loader'),
 ('ground', 978, 1005, 'resize, sky, the navigator grid', 'shell', 'core'),
 ('drawsat', 1006, 1092, 'satellite ground: vertex grid, levels, litExtent', 'cart', 'sat'),
 ('places', 1094, 1141, 'places layer (routes, substations), beacon layer', 'cart', 'places + beacon'),
 ('streaks', 1143, 1150, 'FAST speed streaks', 'cart', 'streaks'),
 ('labels', 1151, 1221, 'label placer for every layer', 'shell', 'core-labels'),
 ('drawlayers', 1223, 1234, 'layer loop, zoom-out level of detail', 'shell', 'loader'),
 ('law', 1236, 1291, 'speed law (pure), hovering', 'shell', 'core-law'),
 ('frame', 1293, 1347, 'frame loop, climb, settle, floating origin follow', 'shell', 'core'),
 ('steer', 1349, 1361, 'steer hook for modules', 'shell', 'core-flight'),
 ('keymap', 1363, 1429, 'one key registry, keydown/keyup', 'shell', 'core-ui'),
 ('corekeys', 1430, 1464, 'core keys, Esc back chain', 'mixed', 'core + tour (N/P/H)'),
 ('pointer', 1466, 1538, 'tap pick, drag look, wheel, pinch zoom', 'shell', 'core'),
 ('touchtour', 1540, 1569, 'stick channels, card buttons, card close, tour API, back link', 'mixed', 'core + tour'),
 ('debug', 1571, 1593, 'debug(), tiles helpers', 'shell', 'core (+ sat)'),
 ('start', 1595, 1650, 'start: #at, hand-off, place pick, begin', 'mixed', 'core + tour'),
 ('hudfold', 1651, 1658, 'phone tap folds the flight details', 'cart', 'hudfold (moved: MOD-1)'),
 ('boot', 1659, 1696, 'first resize, places.json fetch, late tour, retry', 'mixed', 'core + tour'),
]
assert S[-1][2] == len(src) - 1 or S[-1][2] == len(src), (S[-1][2], len(src))
text = lambda a, b: '\n'.join(src[a - 1:b])
def defs(t): return sorted(set(re.findall(r'PILOT\.(\w+(?:\.\w+)?)\s*=(?!=)', t)) | set(re.findall(r"Object\.defineProperty\(PILOT,\s*'(\w+)'", t)))
def fnames(t): return set(re.findall(r'^\s*function\s+(\w+)', t, re.M)) | set(re.findall(r'^\s*var\s+(\w+)\s*=\s*function', t, re.M))
def vnames(t):
    out = set()
    for m in re.finditer(r'^\s*var\s+([^;]*);', t, re.M):
        for part in re.split(r',(?![^()\[\]{}]*[)\]}])', m.group(1)):
            n = re.match(r'\s*(\w+)', part)
            if n: out.add(n.group(1))
    return out - fnames(t)
rows = []
for sid, a, b, title, tier, cart in S:
    t = text(a, b)
    d = defs(t)
    emits = sorted(set(re.findall(r"PILOT\.emit\('([\w:]+)'", t)))
    hears = sorted(set(re.findall(r"PILOT\.on\('([\w:]+)'", t)))
    dom = sorted(set(re.findall(r"addEventListener\('(\w+)'", t)))
    ext = {}
    for k in d:
        base = k.split('.')[0]
        users = sorted(f[6:-3] for f, js in mods.items() if re.search(r'\b(?:P|PILOT|pilot|window\.PILOT)\.' + re.escape(base) + r'\b', js))
        if users: ext[k] = users
    fn = fnames(t); inner = []
    for f in sorted(fn):
        rest = '\n'.join(src[:a - 1] + src[b:])
        callers = [s2 for s2, a2, b2, *_ in S if s2 != sid and re.search(r'\b' + f + r'\s*\(', text(a2, b2))]
        if callers: inner.append((f, callers))
    rows.append({'id': sid, 'lines': f'{a}-{b}', 'n': b - a + 1, 'title': title, 'tier': tier, 'cartridge': cart, 'defines': d,
                 'state': sorted(vnames(t)), 'emits': emits, 'listens': hears, 'dom': dom,
                 'external_callers': {k: v for k, v in ext.items()}, 'n_external_modules': len(set(x for v in ext.values() for x in v)),
                 'core_callers': inner})
json.dump({'ref': REF, 'lines': len(src), 'modules': len(mods), 'sections': rows}, open('/tmp/vk/build/MOD-1/sections.json', 'w'), indent=1)
for r in rows:
    print(f"{r['id']:11s} {r['lines']:>10s} {r['n']:4d} {r['tier']:5s} mods={r['n_external_modules']:2d} defs={len(r['defines']):2d} emits={','.join(r['emits'])[:40]:40s} dom={','.join(r['dom'])[:50]}")
