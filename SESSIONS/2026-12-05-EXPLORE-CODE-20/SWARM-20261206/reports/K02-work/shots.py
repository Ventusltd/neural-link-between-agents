#!/usr/bin/env python3
"""K02 (a): start substations for the flight testers by Vogel shots. Read-only; prints a table and checks.

Space: the 5,800 substations of the GridAtlas atlas-v9 release, in the numeric order of N in their feature id
`grid_substations:N` (gridatlas atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson,
sha256 87976435..., blob 242a6346). Sorting those ids as text gives another order and another sample.
Campaign: flight testers F01 to F20, seed 20261206 (written in the order). One shot per agent: tester F<n> holds shot
n-1 of the campaign's one draw, whether or not it has flown. Nothing depends on who is waiting.
Arithmetic: vedic-@1c95ee78 tools/estate_crib_search.py:273-291 = neural.py vogel_shots (ops/bin/neural.py:222-236).
Node ids: computed by the estate's loader (cosmic origin/main 1b975ca tools/explore/theme/pilot-graph.js, nidOf) through
nids.js; this script reads that output and re-derives each id by the written rule as a second check.

Usage: python3 -I shots.py
"""
import json
import math
import os
import random
import re
import subprocess
import sys

REL = '/home/claude/gridatlas/atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson'
HERE = os.path.dirname(os.path.abspath(__file__))
NIDS = HERE + '/cache/nids-main.json'                    # node nids.js <loader> <graph> <release file> > this
GRAPH = HERE + '/cache/pilot-graph.main-1b975ca.json'    # git -C cosmic show origin/main:tools/explore/theme/pilot-graph.json
NEURAL = '/tmp/vk/build/bin/neural.py'
SEED, AGENTS, SIZE = 20261206, 20, 5800
STEP, MASK = 0x9E3779B97F4A7C15, (1 << 64) - 1
R_KM = 6378.137


def shots(count, size, seed):
    rotation = random.Random(seed).getrandbits(64)
    out = {}
    for k in range(size * 4):
        if len(out) == count:
            break
        out[(((rotation + k * STEP) & MASK) * size) >> 64] = None
    assert len(out) == count
    return list(out)


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R_KM * math.asin(math.sqrt(h))


def slug(t):
    t = str(t or '').lower().replace('&', ' and ')
    return re.sub(r'^-+|-+$', '', re.sub(r'[^a-z0-9]+', '-', t))[:120]


def cls_of(v):
    mx = 0.0
    for t in re.split(r'[;,:]', str(v or '')):
        try:
            mx = max(mx, float(t))
        except ValueError:
            pass
    return 400 if mx >= 350000 else 275 if mx >= 200000 else 132 if mx >= 100000 else 66 if mx >= 50000 else 33 if mx > 0 else None


def kv_text(v):
    xs = []
    for t in re.split(r'[;,:]', str(v or '')):
        try:
            x = float(t)
        except ValueError:
            continue
        if x > 0:
            xs.append(x / 1000.0)
    if not xs:
        return 'kV unknown'
    return '/'.join(('%g' % x) for x in sorted(set(xs), reverse=True)) + ' kV'


feats = json.load(open(REL, encoding='utf-8'))['features']
assert len(feats) == SIZE, len(feats)
ns = [int(str(f['id']).split(':')[-1]) for f in feats]
print('# K02 (a): flight start table')
print('substations %d; ids grid_substations:N with N from %d to %d; N equals row number for %d of %d; distinct %d' % (
    len(feats), min(ns), max(ns), sum(1 for i, n in enumerate(ns) if i == n), len(ns), len(set(ns))))
order = sorted(range(len(feats)), key=lambda i: ns[i])          # numeric order
text_order = sorted(range(len(feats)), key=lambda i: str(feats[i]['id']))
print('numeric order equals file order: %s; text order equals numeric order at %d of %d places' % (
    order == list(range(len(feats))), sum(1 for a, b in zip(order, text_order) if a == b), len(order)))

mine = shots(AGENTS, SIZE, SEED)
tool = json.loads(subprocess.run([sys.executable, '-I', NEURAL, 'shots', str(AGENTS), str(SIZE), '--seed', str(SEED)],
                                 capture_output=True, text=True, check=True).stdout)
print('20 shots, seed %d: %s' % (SEED, mine))
print('same as neural.py shots: %s; first 8 as NEURAL-FIRST.md:46 (4842, 2626, 411, 3996, 1780, 5365, 3149, 934): %s; distinct: %s' % (
    mine == tool, mine[:8] == [4842, 2626, 411, 3996, 1780, 5365, 3149, 934], len(set(mine)) == AGENTS))
print('16 shots drawn alone would be the first 16 of these (a prefix): %s' % (shots(16, SIZE, SEED) == mine[:16]))

nid = json.load(open(NIDS, encoding='utf-8'))['subs']
clash = set(json.load(open(GRAPH, encoding='utf-8')).get('id_clash') or [])
rule_ok = 0
for i in range(SIZE):
    p = feats[i].get('properties') or {}
    nm = (p.get('name') or '').strip() or None
    sl, kv = slug(nm), cls_of(p.get('voltage'))
    want = ('sub:ga-%d' % ns[i]) if not sl else 'sub:%s%s%s' % (sl, ('-%d' % kv) if kv else '', ('~%d' % ns[i]) if ns[i] in clash else '')
    rule_ok += (want == nid['s%d' % ns[i]]['nid'])
print('node ids: loader (origin/main 1b975ca) against the written rule (CONTRACT 3.3, build_graph.py:367-373): %d of %d agree' % (rule_ok, SIZE))
novolt = sum(1 for f in feats if cls_of((f.get('properties') or {}).get('voltage')) is None)
noname = sum(1 for f in feats if not ((f.get('properties') or {}).get('name') or '').strip())
print('rows with no mapped voltage: %d; rows with no name: %d (id sub:ga-N); rows with a clash suffix: %d' % (novolt, noname, len(clash)))

rows = []
print()
print('| Tester | Shot | Row N | Name | Voltage (as mapped) | Lat, lon | Node id | Inferred links |')
print('|---|---|---|---|---|---|---|---|')
for a in range(1, AGENTS + 1):
    k = mine[a - 1]
    i = order[k]
    f = feats[i]
    p = f.get('properties') or {}
    lo, la = f['geometry']['coordinates'][:2]
    d = nid['s%d' % ns[i]]
    r = {'tester': 'F%02d' % a, 'shot': a - 1, 'n': ns[i], 'name': (p.get('name') or '').strip() or None,
         'voltage': p.get('voltage'), 'kv': cls_of(p.get('voltage')), 'lat': la, 'lon': lo, 'nid': d['nid'],
         'links': d['links'], 'operator': p.get('operator')}
    rows.append(r)
    print('| %s%s | %d | %d | %s | %s | %.5f, %.5f | `%s` | %s |' % (
        r['tester'], '' if a > 4 else ' (flown; shot kept)', r['shot'], r['n'], r['name'] or 'not recorded', kv_text(r['voltage']),
        la, lo, r['nid'], r['links'] if r['links'] else 'unknown'))

wait = rows[4:]
pts = [(r['lat'], r['lon']) for r in wait]


def nn(ps):
    ds = []
    for i, a in enumerate(ps):
        ds.append(min(hav(a, b) for j, b in enumerate(ps) if j != i))
    return ds


d16 = nn(pts)
print()
print('## Spread of the sixteen (F05 to F20)')
idx = sorted(r['n'] for r in wait)
gaps = [b - a for a, b in zip(idx, idx[1:])]
print('along the id order: gaps between neighbours min %d, max %d (even would be %.1f)' % (min(gaps), max(gaps), SIZE / 16.0))
print('on the ground: nearest pair %.1f km; mean distance to nearest other start %.1f km; farthest-apart pair %.0f km' % (
    min(d16), sum(d16) / len(d16), max(hav(a, b) for a in pts for b in pts)))
print('latitude %.2f to %.2f; longitude %.2f to %.2f' % (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)))
allpts = [(f['geometry']['coordinates'][1], f['geometry']['coordinates'][0]) for f in feats]
rng = random.Random(1)
TRIALS = 20000
beat_mean = beat_min = 0
for _ in range(TRIALS):
    s = rng.sample(range(SIZE), 16)
    d = nn([allpts[i] for i in s])
    beat_mean += (sum(d) / 16.0 < sum(d16) / 16.0)
    beat_min += (min(d) < min(d16))
print('against %d random draws of 16: wider mean nearest distance than %.1f%% of them; wider nearest pair than %.1f%%' % (
    TRIALS, 100.0 * beat_mean / TRIALS, 100.0 * beat_min / TRIALS))
d20 = nn([(r['lat'], r['lon']) for r in rows])
b20 = 0
rng = random.Random(2)
for _ in range(TRIALS):
    s = rng.sample(range(SIZE), 20)
    d = nn([allpts[i] for i in s])
    b20 += (sum(d) / 20.0 < sum(d20) / 20.0)
print('all twenty shots: mean nearest distance %.1f km, wider than %.1f%% of %d random draws of 20' % (sum(d20) / 20.0, 100.0 * b20 / TRIALS, TRIALS))
by = {}
for r in wait:
    by[r['kv']] = by.get(r['kv'], 0) + 1
allby = {}
for f in feats:
    k = cls_of((f.get('properties') or {}).get('voltage'))
    allby[k] = allby.get(k, 0) + 1
print('classes among the sixteen: %s; in the whole file: %s' % (
    ', '.join('%s kV: %d' % (k, by[k]) for k in sorted(by, key=lambda x: -(x or 0))),
    ', '.join('%s kV: %d' % (k, allby[k]) for k in sorted(allby, key=lambda x: -(x or 0)))))
print('with inferred links: %d of 16; named: %d of 16' % (sum(1 for r in wait if r['links']), sum(1 for r in wait if r['name'])))

# what sorting ids as text would have done
tx = [ns[text_order[k]] for k in mine]
print()
print('if the ids were sorted as text, the same shots would pick rows %s: %d of 20 differ' % (tx, sum(1 for a, b in zip(tx, [r['n'] for r in rows]) if a != b)))
