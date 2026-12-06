#!/usr/bin/env python3
"""SEETHROUGH-STUDY checks (read only; no network, no browser). Prints five sections; the study cites them as
results.txt [rows], [props], [nodes], [subtags], [same].

Usage: python3 -I checks.py KUIPER_BELT_DIR GRIDATLAS_V9_DATA_DIR GG2050_V7_DATA_DIR
  KUIPER_BELT_DIR        clone of Ventusltd/kuiper-belt (see-through/202611020012, learn-the-kuiper/202610050609)
  GRIDATLAS_V9_DATA_DIR  gridatlas atlas/releases/202608300453-atlas-v9/data (what See Through and Drone View stream)
  GG2050_V7_DATA_DIR     globalgrid2050 repd_grid_atlasv7/data (the same ways with their OpenStreetMap tags)
Data: (c) OpenStreetMap contributors, ODbL 1.0."""
import collections
import json
import os
import re
import sys

kb, v9d, v7d = sys.argv[1], sys.argv[2], sys.argv[3]
ST = os.path.join(kb, 'see-through/202611020012/descent.js')
LK = os.path.join(kb, 'learn-the-kuiper/202610050609/modules/descent.js')
KVS = ['400', '275', '220', '132', '66']


def load(d, name):
    with open(os.path.join(d, name), encoding='utf-8') as f:
        return json.load(f)['features']


# ---------------------------------------------------------------- [rows]
print('[rows] See Through substation table (descent.js:22) against the release grid_substations.geojson')
with open(ST, encoding='utf-8') as f:
    st_lines = f.read().split('\n')
SUB = json.loads(re.search(r'/\*DATA-BEGIN\*/(\{.*\})/\*DATA-END\*/', st_lines[21]).group(1))
dl = [int(x, 36) for x in SUB['lon'].split(',')]
da = [int(x, 36) for x in SUB['lat'].split(',')]
vi = [int(x, 36) for x in SUB['v'].split(',')]
lon, lat, a, b = [], [], 0, 0
for i in range(SUB['n']):
    a += dl[i]; b += da[i]; lon.append(a / 1e5); lat.append(b / 1e5)
subs = load(v9d, 'grid_substations.geojson')
same = sum(1 for i, ft in enumerate(subs) if abs(ft['geometry']['coordinates'][0] - lon[i]) <= 1.0001e-5 and abs(ft['geometry']['coordinates'][1] - lat[i]) <= 1.0001e-5)
vsame = sum(1 for i, ft in enumerate(subs) if (ft['properties'].get('voltage') or '') == SUB['vd'][vi[i]])
print('  table rows %d; release features %d; row i within 1e-5 deg of feature i: %d; same voltage string: %d; rows with no voltage: %d; features with a name: %d'
      % (SUB['n'], len(subs), same, vsame, sum(1 for i in range(SUB['n']) if not SUB['vd'][vi[i]]), sum(1 for ft in subs if (ft['properties'].get('name') or '').strip())))
print('  table fields: %s' % ', '.join(sorted(SUB.keys())))

# ---------------------------------------------------------------- [props]
print('[props] property keys carried by the release files (no power, location, line, cables, substation or building key means no overhead / underground / outdoor evidence)')
for name in ['grid_%skv.geojson' % k for k in KVS] + ['grid_substations.geojson']:
    feats = load(v9d, name)
    keys = collections.Counter(k for ft in feats for k in (ft.get('properties') or {}))
    print('  %s: %d features; keys %s' % (name, len(feats), dict(sorted(keys.items()))))

# ---------------------------------------------------------------- [nodes]
print('[nodes] release line vertices against the tagged v7 way of the same number')
tot = collections.Counter()
for kv in KVS:
    g9, g7 = load(v9d, 'grid_%skv.geojson' % kv), load(v7d, 'grid_%skv.geojson' % kv)
    c = collections.Counter(features=len(g9), tagged=len(g7))
    for x, y in zip(g9, g7):
        ca, cb = x['geometry']['coordinates'], y['geometry']['coordinates']
        pw = (y.get('properties') or {}).get('power')
        c['cable' if pw == 'cable' else 'line' if pw == 'line' else 'other'] += 1
        c['vertices'] += len(ca)
        if pw == 'cable':
            c['cable_vertices'] += len(ca)
        if len(ca) == len(cb):
            c['same_count'] += 1
            c['identical'] += sum(1 for p, q in zip(ca, cb) if abs(p[0] - q[0]) <= 1e-7 and abs(p[1] - q[1]) <= 1e-7)
            c['within_1e-5'] += sum(1 for p, q in zip(ca, cb) if abs(p[0] - q[0]) <= 1.0001e-5 and abs(p[1] - q[1]) <= 1.0001e-5)
        if abs(ca[0][0] - cb[0][0]) < 0.002 and abs(ca[0][1] - cb[0][1]) < 0.002 and abs(ca[-1][0] - cb[-1][0]) < 0.002 and abs(ca[-1][1] - cb[-1][1]) < 0.002:
            c['ends_within_0.002'] += 1
    tot.update(c)
    print('  %s kV: %s' % (kv, dict(c)))
print('  ALL: %s' % dict(tot))
print('  ALL: %.2f%% of release vertices are identical to the source node at the same index; %.2f%% lie within 1e-5 degrees'
      % (100.0 * tot['identical'] / tot['vertices'], 100.0 * tot['within_1e-5'] / tot['vertices']))

# ---------------------------------------------------------------- [subtags]
print('[subtags] what the tagged v7 substations file records about being seen (the release file See Through reads drops these keys)')
s7 = load(v7d, 'grid_substations.geojson')
print('  tagged features %d; identical coordinates to the release feature of the same number: %d'
      % (len(s7), sum(1 for x, y in zip(s7, subs) if x['geometry']['coordinates'] == y['geometry']['coordinates'])))
for k in ('location', 'building', 'layer', 'gas_insulated'):
    c = collections.Counter(str((ft.get('properties') or {}).get(k)) for ft in s7)
    print('  %s: %s' % (k, dict(c.most_common(9))))
for i in (303, 1182, 1368):
    pr = s7[i].get('properties') or {}
    print('  row %d: %s' % (i, {k: pr.get(k) for k in ('name', 'voltage', 'location', 'building', 'substation') if pr.get(k) is not None}))

# ---------------------------------------------------------------- [same]
print('[same] See Through descent.js (CERN-OHL-S v2 "here", see-through/202611020012/NOTICE.md:10) against Learn the Kuiper')
print('       modules/descent.js (Apache-2.0 by learn-the-kuiper/202610050609/NOTICE.md:7-11): line blocks compared with trailing space ignored')
with open(LK, encoding='utf-8') as f:
    lk_lines = f.read().split('\n')
norm = lambda s: s.rstrip()
index = collections.defaultdict(list)
for i, l in enumerate(lk_lines, 1):
    index[norm(l)].append(i)
BLOCKS = [('wedge gradient', 192, 198), ('camera', 261, 273), ('setTarget', 274, 283), ('search (doSearch, bestMatch, goSearch)', 399, 425),
          ('flyTo', 427, 435), ('flightDepth', 438, 447), ('arm angle', 558, 558), ('star positions and gather', 600, 609),
          ('star layer and sweep light, whole', 621, 675), ('star layer: cache test', 625, 631), ('star layer: halo and core', 634, 646),
          ('sweep light: bearing buckets', 648, 675), ('search lights', 676, 681), ('instruments: rings and ticks', 688, 697), ('sweep', 700, 713),
          ('drawLines', 715, 737), ('rimLights', 739, 757), ('drawTarget', 759, 771), ('drawSpider', 773, 810), ('tower glyph', 811, 818),
          ('pick, whole', 1026, 1034), ('pick: nearest star within reach', 1026, 1030), ('pointer handlers (tap, pinch, grab)', 1117, 1142), ('wheel', 1143, 1148), ('haversine km', 113, 117)]
for name, a, b in BLOCKS:
    block = [norm(l) for l in st_lines[a - 1:b]]
    hit = next((s for s in index.get(block[0], []) if [norm(x) for x in lk_lines[s - 1:s - 1 + len(block)]] == block), None)
    if hit:
        print('  %-40s ST %d-%d = LK %d-%d identical' % (name, a, b, hit, hit + len(block) - 1))
    else:
        print('  %-40s ST %d-%d: %d of %d lines also occur in LK; not one identical block' % (name, a, b, sum(1 for l in block if l in index), len(block)))
