#!/usr/bin/env python3
"""SS-3: Drone View substation records against See Through rows, by position, every row.

Inputs (all read from git blobs; paths are arguments):
  ga   GridAtlas atlas-v9 grid_substations.geojson (Drone View's source; blob 242a6346)
  gg   globalgrid2050 grid_substations.geojson (See Through's stated source; blob 11c68163)
  dj   kuiper-belt see-through/202611020012/descent.js (SUB table; blob 5a81bceb)
  gd   grid-data.js parsed to JSON (substations.names, substations.xy)
Writes a JSON of results to the out path.
"""
import json
import math
import re
import sys
from collections import Counter, defaultdict

ga_p, gg_p, dj_p, gd_p, out_p = sys.argv[1:6]
R = 6371008.8
RAD = math.pi / 180


def hav(la1, lo1, la2, lo2):
    p1, p2 = la1 * RAD, la2 * RAD
    dp, dl = p2 - p1, (lo2 - lo1) * RAD
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(min(1, math.sqrt(a)))


def brg(la1, lo1, la2, lo2):
    y = math.sin((lo2 - lo1) * RAD) * math.cos(la2 * RAD)
    x = math.cos(la1 * RAD) * math.sin(la2 * RAD) - math.sin(la1 * RAD) * math.cos(la2 * RAD) * math.cos((lo2 - lo1) * RAD)
    return (math.atan2(y, x) / RAD + 360) % 360


def volts(v):  # as pilot-grid.js voltages(): split on ; , :, parseFloat > 0
    out = []
    for t in re.split(r'[;,:]', '' if v is None else str(v)):
        m = re.match(r'\s*([+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?)', t)
        if m:
            x = float(m.group(1))
            if x > 0:
                out.append(x)
    return out


def cls_of(v):  # pilot-grid.js clsOf on the highest voltage; 33 when none (drawn as unknown)
    vs = volts(v)
    if not vs:
        return 0
    mx = max(vs)
    return 400 if mx >= 350000 else 275 if mx >= 200000 else 132 if mx >= 100000 else 66 if mx >= 50000 else 33


# ---- Drone View records: GridAtlas atlas-v9, Point features in file order (pilot-grid.js packSubs)
def geo(p):
    d = json.load(open(p, encoding='utf-8'))
    fs = [f for f in d['features'] if f.get('geometry') and f['geometry'].get('type') == 'Point']
    rows = []
    for f in fs:
        pr = f.get('properties') or {}
        c = f['geometry']['coordinates']
        rows.append({'lat': c[1], 'lon': c[0], 'name': pr.get('name') or '', 'op': pr.get('operator') or '',
                     'volt': pr.get('voltage') or ''})
    return rows, len(d['features'])


DV, dv_all = geo(ga_p)
GG, gg_all = geo(gg_p)

# ---- See Through rows: descent.js SUB (lon/lat deltas, base 36, /1e5), names from grid-data.js
src = open(dj_p, encoding='utf-8').read()
m = re.search(r'/\*DATA-BEGIN\*/(.*?)/\*DATA-END\*/', src, re.S)
SUB = json.loads(m.group(1))
gd = json.load(open(gd_p, encoding='utf-8'))
names = gd['substations']['names']


def arr(s):
    return [int(x, 36) for x in s.split(',')]


dl, da, vv, oo = arr(SUB['lon']), arr(SUB['lat']), arr(SUB['v']), arr(SUB['o'])
n = SUB['n']
ST = []
L = A = 0
for i in range(n):
    L += dl[i]
    A += da[i]
    ST.append({'lat': A / 1e5, 'lon': L / 1e5, 'name': names.get(str(i), ''), 'volt': SUB['vd'][vv[i]] or '',
               'op': SUB['od'][oo[i]] or ''})
# grid-data.js frame positions (the stars' landing places), for completeness
f = [0.09964309, 0.31622146, 0.16536946, -9.15422211]
xy = gd['substations']['xy']
GDP = [((xy[2 * i + 1] / 1e4 - f[3]) / f[2], (xy[2 * i] / 1e4 - f[1]) / f[0]) for i in range(n)]

res = {'counts': {'dv_features': dv_all, 'dv_points': len(DV), 'gg_features': gg_all, 'gg_points': len(GG),
                  'st_rows': n, 'st_named': sum(1 for r in ST if r['name']), 'dv_named': sum(1 for r in DV if r['name'])}}

# ---- 1. index-aligned comparison (Drone View i against See Through row i)
TH = [1, 2, 5, 10, 50, 200, 1000]


def aligned(A_, B_):
    ds = [hav(a['lat'], a['lon'], b['lat'], b['lon']) for a, b in zip(A_, B_)]
    return ds


d_al = aligned(DV, ST)
res['aligned_dv_st'] = {'max_m': max(d_al), 'within': {str(t): sum(1 for d in d_al if d <= t) for t in TH},
                        'argmax': max(range(n), key=lambda i: d_al[i])}
res['aligned_dv_gg'] = {'max_m': max(aligned(DV, GG))}
d_gd = [hav(GDP[i][0], GDP[i][1], ST[i]['lat'], ST[i]['lon']) for i in range(n)]
res['aligned_gridxy_st'] = {'max_m': max(d_gd), 'median_m': sorted(d_gd)[n // 2],
                            'within': {str(t): sum(1 for d in d_gd if d <= t) for t in TH}}
res['name_equal'] = sum(1 for a, b in zip(DV, ST) if a['name'] == b['name'])
res['volt_equal'] = sum(1 for a, b in zip(DV, ST) if str(a['volt']) == str(b['volt']))
res['op_equal'] = sum(1 for a, b in zip(DV, ST) if a['op'] == b['op'])
res['name_diff_examples'] = [(i, DV[i]['name'], ST[i]['name']) for i in range(n) if DV[i]['name'] != ST[i]['name']][:10]
res['volt_diff_examples'] = [(i, DV[i]['volt'], ST[i]['volt']) for i in range(n) if str(DV[i]['volt']) != str(ST[i]['volt'])][:10]
res['op_diff_examples'] = [(i, DV[i]['op'], ST[i]['op']) for i in range(n) if DV[i]['op'] != ST[i]['op']][:10]

# ---- spatial index on See Through rows (0.01 degree cells)
CELL = 100
grid = defaultdict(list)
for j, r in enumerate(ST):
    grid[(math.floor(r['lat'] * CELL), math.floor(r['lon'] * CELL))].append(j)


def near(la, lo, rad_m):
    """See Through rows within rad_m metres, sorted by distance."""
    dla = rad_m / 111000 * CELL
    dlo = rad_m / (111000 * max(0.2, math.cos(la * RAD))) * CELL
    a0, a1 = math.floor(la * CELL - dla), math.floor(la * CELL + dla)
    o0, o1 = math.floor(lo * CELL - dlo), math.floor(lo * CELL + dlo)
    out = []
    for a in range(a0, a1 + 1):
        for o in range(o0, o1 + 1):
            for j in grid.get((a, o), ()):
                d = hav(la, lo, ST[j]['lat'], ST[j]['lon'])
                if d <= rad_m:
                    out.append((d, j))
    out.sort()
    return out


# ---- 2. every Drone View record matched by position alone (index ignored)
pos = {'nearest_is_same_index': 0, 'within': {str(t): 0 for t in TH}, 'none_within_1000': [],
       'nearest_other_index': [], 'ties_at_nearest': 0}
for i, r in enumerate(DV):
    cand = near(r['lat'], r['lon'], 1000)
    for t in TH:
        if cand and cand[0][0] <= t:
            pos['within'][str(t)] += 1
    if not cand:
        pos['none_within_1000'].append(i)
        continue
    best = cand[0]
    tied = [j for d, j in cand if d - best[0] <= 0.01]
    if len(tied) > 1:
        pos['ties_at_nearest'] += 1
    if i in tied:
        pos['nearest_is_same_index'] += 1
    else:
        pos['nearest_other_index'].append((i, best[1], round(best[0], 3)))
res['by_position'] = pos

# ---- 3. duplicates: rows at the same position, and rows close together
exact = defaultdict(list)
for j, r in enumerate(ST):
    exact[(round(r['lat'], 5), round(r['lon'], 5))].append(j)
dup_groups = [g for g in exact.values() if len(g) > 1]
res['exact_same_position'] = {'groups': len(dup_groups), 'rows': sum(len(g) for g in dup_groups),
                              'examples': [[(j, ST[j]['name'], ST[j]['volt']) for j in g] for g in dup_groups[:12]]}
# nearest other row for every row
nn = []
for j, r in enumerate(ST):
    c = [x for x in near(r['lat'], r['lon'], 5000) if x[1] != j]
    nn.append(c[0] if c else (None, None))
NT = [0.5, 5, 25, 50, 100, 200, 500, 1000]
res['nearest_other_row'] = {'within': {str(t): sum(1 for d, _ in nn if d is not None and d <= t) for t in NT},
                            'none_within_5km': sum(1 for d, _ in nn if d is None),
                            'median_m': sorted(d for d, _ in nn if d is not None)[len([1 for d, _ in nn if d is not None]) // 2]}
# pairs closer than 50 m: same name? same class?
pairs = []
for j, r in enumerate(ST):
    for d, k in near(r['lat'], r['lon'], 200):
        if k > j:
            pairs.append((d, j, k))
pairs.sort()


def pinfo(j):
    return {'row': j, 'name': ST[j]['name'], 'volt': ST[j]['volt'], 'cls': cls_of(ST[j]['volt'])}


res['pairs_under'] = {}
for lim in (5, 25, 50, 100, 200):
    ps = [p for p in pairs if p[0] <= lim]
    res['pairs_under'][str(lim)] = {
        'pairs': len(ps),
        'same_name': sum(1 for d, j, k in ps if ST[j]['name'] and ST[j]['name'].lower() == ST[k]['name'].lower()),
        'one_or_both_unnamed': sum(1 for d, j, k in ps if not ST[j]['name'] or not ST[k]['name']),
        'same_class': sum(1 for d, j, k in ps if cls_of(ST[j]['volt']) == cls_of(ST[k]['volt'])),
    }
res['closest_pairs'] = [{'d': round(d, 2), 'a': pinfo(j), 'b': pinfo(k)} for d, j, k in pairs[:15]]

# ---- 4. names that repeat (exact, case-insensitive), and how far apart the copies are
by_name = defaultdict(list)
for j, r in enumerate(ST):
    if r['name']:
        by_name[r['name'].strip().lower()].append(j)
rep = {k: v for k, v in by_name.items() if len(v) > 1}
spread = []
for k, v in rep.items():
    mx = max(hav(ST[a]['lat'], ST[a]['lon'], ST[b]['lat'], ST[b]['lon']) for a in v for b in v if a < b)
    spread.append((mx, k, v))
spread.sort()
res['repeated_names'] = {
    'names': len(rep), 'rows': sum(len(v) for v in rep.values()),
    'distinct_named': len(by_name),
    'max_copies': max(len(v) for v in rep.values()),
    'top': sorted(((len(v), k) for k, v in rep.items()), reverse=True)[:15],
    'copies_all_within_1km': sum(1 for mx, k, v in spread if mx <= 1000),
    'copies_over_10km_apart': sum(1 for mx, k, v in spread if mx > 10000),
    'drax': [(j, ST[j]['name'], ST[j]['volt'], round(ST[j]['lat'], 5), round(ST[j]['lon'], 5)) for j in by_name.get('drax', [])],
    'drax_apart_m': round(hav(ST[1182]['lat'], ST[1182]['lon'], ST[1368]['lat'], ST[1368]['lon']), 1),
}
# a #sub=<name> search lands on the first exact (lower-case) match among the first cap contains-matches; how many
# named rows can a name search never reach (another row with the same exact name comes first)?
first_exact = {}
for j, r in enumerate(ST):
    if r['name']:
        first_exact.setdefault(r['name'].lower(), j)
res['search_unreachable_rows'] = sum(1 for j, r in enumerate(ST) if r['name'] and first_exact[r['name'].lower()] != j)
res['unnamed_rows'] = sum(1 for r in ST if not r['name'])

# ---- 5. sites: rows linked within 300 m (single linkage); multi-compound sites
LINK = 300
parent = list(range(n))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


for d, j, k in pairs:
    if d <= LINK:
        parent[find(j)] = find(k)
sites = defaultdict(list)
for j in range(n):
    sites[find(j)].append(j)
multi = [sorted(v) for v in sites.values() if len(v) > 1]
res['sites_300m'] = {'sites': len(sites), 'multi_sites': len(multi), 'rows_in_multi': sum(len(v) for v in multi),
                     'size_hist': dict(Counter(len(v) for v in multi)),
                     'multi_class_sites': sum(1 for v in multi if len(set(cls_of(ST[j]['volt']) for j in v)) > 1)}

# Thorpe Marsh and named examples
def rows_named(sub):
    return [j for j, r in enumerate(ST) if sub in r['name'].lower()]


tm = rows_named('thorpe marsh')
tmc = (ST[530]['lat'], ST[530]['lon'])
around = near(tmc[0], tmc[1], 1500)
res['thorpe_marsh'] = {'named_rows': [pinfo(j) | {'lat': round(ST[j]['lat'], 5), 'lon': round(ST[j]['lon'], 5)} for j in tm],
                       'within_1500m_of_530': [(round(d), j, ST[j]['name'], ST[j]['volt']) for d, j in around]}
for j in (3446, 3458, 3459, 530, 3138):
    res.setdefault('rows', {})[str(j)] = pinfo(j) | {'lat': ST[j]['lat'], 'lon': ST[j]['lon'], 'site': sorted(sites[find(j)])}

# ---- 6. the owner's pose: #at=53.57809,-1.08390,68,300
la0, lo0, hdg0 = 53.57809, -1.08390, 300
op = []
for d, j in near(la0, lo0, 3000)[:12]:
    b = brg(la0, lo0, ST[j]['lat'], ST[j]['lon'])
    off = (b - hdg0 + 540) % 360 - 180
    op.append({'row': j, 'name': ST[j]['name'], 'volt': ST[j]['volt'], 'd': round(d, 1), 'brg': round(b, 1), 'off': round(off, 1)})
res['owner_pose'] = op

json.dump(res, open(out_p, 'w'), indent=1, default=str)
print(json.dumps({k: res[k] for k in ('counts', 'aligned_dv_st', 'aligned_dv_gg', 'aligned_gridxy_st', 'name_equal',
                                      'volt_equal', 'op_equal')}, indent=1, default=str))
