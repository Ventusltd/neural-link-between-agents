#!/usr/bin/env python3
"""SS-3 part 2: link identity and the pick rule, tested on every row.
Args: ga.geojson descent.js grid-data.json footprints.json out.json"""
import json
import math
import random
import re
import sys
from collections import defaultdict

ga_p, dj_p, gd_p, fp_p, out_p = sys.argv[1:6]
R = 6371008.8
RAD = math.pi / 180


def hav(la1, lo1, la2, lo2):
    p1, p2 = la1 * RAD, la2 * RAD
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((lo2 - lo1) * RAD / 2) ** 2
    return 2 * R * math.asin(min(1, math.sqrt(a)))


def dest(la, lo, b, d):
    p1, l1, t, dr = la * RAD, lo * RAD, b * RAD, d / R
    p2 = math.asin(math.sin(p1) * math.cos(dr) + math.cos(p1) * math.sin(dr) * math.cos(t))
    l2 = l1 + math.atan2(math.sin(t) * math.sin(dr) * math.cos(p1), math.cos(dr) - math.sin(p1) * math.sin(p2))
    return p2 / RAD, l2 / RAD


def brg(la1, lo1, la2, lo2):
    y = math.sin((lo2 - lo1) * RAD) * math.cos(la2 * RAD)
    x = math.cos(la1 * RAD) * math.sin(la2 * RAD) - math.sin(la1 * RAD) * math.cos(la2 * RAD) * math.cos((lo2 - lo1) * RAD)
    return (math.atan2(y, x) / RAD + 360) % 360


def volts(v):
    out = []
    for t in re.split(r'[;,:]', '' if v is None else str(v)):
        m = re.match(r'\s*([+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?)', t)
        if m and float(m.group(1)) > 0:
            out.append(float(m.group(1)))
    return out


def cls_of(v):
    vs = volts(v)
    if not vs:
        return 33          # pilot-grid.js ranks "no voltage" with 33 for level of detail
    mx = max(vs)
    return 400 if mx >= 350000 else 275 if mx >= 200000 else 132 if mx >= 100000 else 66 if mx >= 50000 else 33


gj = json.load(open(ga_p, encoding='utf-8'))
DV = [f for f in gj['features'] if f['geometry']['type'] == 'Point']
src = open(dj_p, encoding='utf-8').read()
SUB = json.loads(re.search(r'/\*DATA-BEGIN\*/(.*?)/\*DATA-END\*/', src, re.S).group(1))
names = json.load(open(gd_p, encoding='utf-8'))['substations']['names']
n = SUB['n']
dl = [int(x, 36) for x in SUB['lon'].split(',')]
da = [int(x, 36) for x in SUB['lat'].split(',')]
LI, AI = [], []
L = A = 0
for i in range(n):
    L += dl[i]
    A += da[i]
    LI.append(L)
    AI.append(A)
lat = [a / 1e5 for a in AI]
lon = [o / 1e5 for o in LI]
name = [names.get(str(i), '') for i in range(n)]
vv = [int(x, 36) for x in SUB['v'].split(',')]
volt = [SUB['vd'][vv[i]] or '' for i in range(n)]
cls = [cls_of(volt[i]) for i in range(n)]
res = {}

# ---- rounding identity: does Drone View's full-precision point round to See Through's stored integer?
def r5(x):
    return math.floor(x * 1e5 + 0.5)


res['round_half_up_equal'] = sum(1 for i in range(n) if r5(DV[i]['geometry']['coordinates'][1]) == AI[i]
                                 and r5(DV[i]['geometry']['coordinates'][0]) == LI[i])
res['round_half_even_equal'] = sum(1 for i in range(n) if round(DV[i]['geometry']['coordinates'][1] * 1e5) == AI[i]
                                   and round(DV[i]['geometry']['coordinates'][0] * 1e5) == LI[i])
bad = [i for i in range(n) if not (r5(DV[i]['geometry']['coordinates'][1]) == AI[i] and r5(DV[i]['geometry']['coordinates'][0]) == LI[i])]
res['round_mismatch_examples'] = [(i, DV[i]['geometry']['coordinates'], LI[i], AI[i]) for i in bad[:5]]

# FNV-1a 32 over (lat5, lon5) int32 pairs, as JS would compute with Math.imul
def fnv(seq):
    h = 0x811c9dc5
    for x in seq:
        x &= 0xffffffff
        for k in range(4):
            h ^= (x >> (8 * k)) & 0xff
            h = (h * 0x01000193) & 0xffffffff
    return h


res['fnv_st'] = '%08x' % fnv(v for i in range(n) for v in (AI[i], LI[i]))
res['fnv_dv_round_half_up'] = '%08x' % fnv(v for f in DV for v in (r5(f['geometry']['coordinates'][1]), r5(f['geometry']['coordinates'][0])))

# ---- keys: floor((j + 0.5) * SPACE / 20000), JS double arithmetic (Python floats are the same IEEE doubles)
NR = 20000
FROZEN, LIVE = 63340120796, 123012491777


def key(j, sp):
    return math.floor((j + 0.5) * sp / NR)


def link_key(k, sv, SPACE, subkey):    # descent.js linkKey, the remap branch included
    if sv != SPACE and sv > 0:
        j = math.floor(k * NR / sv)
        hit = -1
        for d in (-1, 0, 1):
            if 0 <= j + d < NR and math.floor((j + d + 0.5) * sv / NR) == k:
                hit = j + d
        if hit >= 0:
            k = math.floor((hit + 0.5) * SPACE / NR)
    if k >= SPACE:
        return -1
    return subkey.get(k, -1)


res['keys'] = {}
for nm_, sp_page in (('page_frozen', FROZEN), ('page_live', LIVE)):
    subkey = {}
    for j in range(n):
        subkey[key(j, sp_page)] = j
    ok = sum(1 for j in range(n) if link_key(key(j, FROZEN), FROZEN, sp_page, subkey) == j)
    res['keys'][nm_] = {'distinct': len(subkey), 'link_space_frozen_lands_right': ok}
res['key_examples'] = {str(j): {'frozen': key(j, FROZEN), 'live': key(j, LIVE)} for j in (530, 3138, 3446, 3458, 3459, 1182, 1368)}

# ---- link strategies against See Through's readLink (search: contains, cap 200, first exact else first lit)
low = [s.lower() for s in name]


def search(q):
    q = q[:80].strip().lower()
    if not q:
        return -1
    lit = []
    for i in range(n):
        if low[i] and q in low[i]:
            if len(lit) < 200:
                lit.append(i)
    if not lit:
        return -1
    for i in lit:
        if low[i] == q:
            return i
    return lit[0]


PH = 'Substation (unnamed in OSM)'
A_ok = B_ok = C_ok = 0
A_wrong, A_none = [], 0
for j in range(n):
    # A: #sub=<name> alone
    t = search(name[j]) if name[j] else -1
    if t == j:
        A_ok += 1
    elif t < 0:
        A_none += 1
    else:
        A_wrong.append(j)
    # B: #key&space&sub=<name> (empty for unnamed: f.sub falsy, no flight)
    if name[j]:
        B_ok += 1
    # C: #key&space&sub=<name or placeholder>: f.sub truthy and linkSub = j, so flyTo(j)
    C_ok += 1
res['links'] = {'A_sub_only': {'right': A_ok, 'wrong_row': len(A_wrong), 'no_flight': A_none, 'wrong_examples': [(j, name[j], search(name[j])) for j in A_wrong[:8]]},
                'B_key_name_maybe_empty': {'right': B_ok, 'no_flight_unnamed': n - B_ok},
                'C_key_name_or_placeholder': {'right': C_ok},
                'placeholder_matches_a_name': search(PH) >= 0}

# ---- footprint radius by class (max distance from the row point to its ring's vertices)
fp = json.load(open(fp_p, encoding='utf-8'))['f']
rad_by = defaultdict(list)
has_fp = set()
for idx, kind, ring in fp:
    has_fp.add(idx)
    rmax = max(hav(lat[idx], lon[idx], p[1], p[0]) for p in ring)
    rad_by[cls[idx]].append(rmax)


def pct(a, q):
    a = sorted(a)
    return round(a[min(len(a) - 1, int(q * len(a)))])


res['footprint_radius_m'] = {str(c): {'n': len(v), 'p50': pct(v, 0.5), 'p90': pct(v, 0.9), 'p99': pct(v, 0.99), 'max': round(max(v))}
                             for c, v in sorted(rad_by.items(), reverse=True)}
res['rows_with_footprint'] = len(has_fp)

# ---- spatial index
CELL = 100
grid = defaultdict(list)
for j in range(n):
    grid[(math.floor(lat[j] * CELL), math.floor(lon[j] * CELL))].append(j)


def near(la, lo, rm):
    dla = rm / 111000 * CELL
    dlo = rm / (111000 * max(0.2, math.cos(la * RAD))) * CELL
    out = []
    for a in range(math.floor(la * CELL - dla), math.floor(la * CELL + dla) + 1):
        for o in range(math.floor(lo * CELL - dlo), math.floor(lo * CELL + dlo) + 1):
            for j in grid.get((a, o), ()):
                d = hav(la, lo, lat[j], lon[j])
                if d <= rm:
                    out.append((d, j))
    return out


RA = {400: 300, 275: 300, 132: 200, 66: 150, 33: 100}   # aim radius by class (see footprint percentiles)
RN = 1000                                                 # nearest-to-camera fallback radius
HFOV = 20                                                 # portrait phone half-angle (F = 0.62 max(W, H)); landscape is 39


def tiekey(d, j):            # smaller is better: distance, then higher class, then named, then lower index
    return (round(d), -cls[j], 0 if name[j] else 1, j)


def rule_nearest(cla, clo):
    c = near(cla, clo, RN)
    return min(c, key=lambda x: tiekey(*x))[1] if c else -1


def rule_aim(cla, clo, agl, hdg, pitch, norm=False):   # raw aim distance is the recommended form (jitter.py)
    if pitch >= -0.02:
        return -1
    da_ = agl / math.tan(-pitch)
    if da_ > 2000:
        return -1
    ala, alo = dest(cla, clo, hdg, da_)
    c = []
    for d, j in near(ala, alo, 300):
        if d > RA[cls[j]]:
            continue
        off = (brg(cla, clo, lat[j], lon[j]) - hdg + 540) % 360 - 180
        if hav(cla, clo, lat[j], lon[j]) > 30 and abs(off) > HFOV:
            continue
        c.append((d / RA[cls[j]] if norm else d, d, j))
    if not c:
        return -1
    return min(c, key=lambda x: (round(x[0], 3), -cls[x[2]], 0 if name[x[2]] else 1, x[2]))[2]


def rule(cla, clo, agl, hdg, pitch):
    a = rule_aim(cla, clo, agl, hdg, pitch)
    return a if a >= 0 else rule_nearest(cla, clo)


def hover(c):
    return (320, 900) if c >= 275 else (240, 700) if c >= 132 else (160, 450)


sim = {'poses': 0, 'nearest_right': 0, 'aim_norm_right': 0, 'aim_raw_right': 0, 'combined_right': 0, 'aim_none': 0}
miss_n = defaultdict(int)
rng = random.Random(20261207)
jit = {'50': [0, 0], '100': [0, 0]}
for j in range(n):
    agl, sd = hover(cls[j])
    for b in range(0, 360, 45):
        cla, clo = dest(lat[j], lon[j], b + 180, sd)
        pitch = -math.atan2(agl, sd)
        sim['poses'] += 1
        rn = rule_nearest(cla, clo)
        ra = rule_aim(cla, clo, agl, b, pitch, norm=True)
        rr = rule_aim(cla, clo, agl, b, pitch, norm=False)
        rc = rr if rr >= 0 else rn
        sim['nearest_right'] += rn == j
        sim['aim_norm_right'] += ra == j
        sim['aim_raw_right'] += rr == j
        sim['combined_right'] += rc == j
        sim['aim_none'] += rr < 0
        if rn != j:
            miss_n[j] += 1
        # the aim off the target by a random error (the visitor is not exactly centred)
        for e in (50, 100):
            ang, dist = rng.uniform(0, 360), e * math.sqrt(rng.uniform(0, 1))
            tla, tlo = dest(lat[j], lon[j], ang, dist)
            cla2, clo2 = dest(tla, tlo, b + 180, sd)
            r2 = rule(cla2, clo2, agl, b, pitch)
            jit[str(e)][0] += 1
            jit[str(e)][1] += r2 == j
sim['rows_where_nearest_ever_wrong'] = len(miss_n)
sim['aim_jitter'] = {k: {'poses': v[0], 'right': v[1]} for k, v in jit.items()}
res['flyhere_sim'] = sim

# owner's pose: #at=53.57809,-1.08390,68,300; pitch restored as cam.pitch -0.32
la0, lo0, agl0, h0, p0 = 53.57809, -1.08390, 68, 300, -0.32
aimd = agl0 / math.tan(-p0)
ala, alo = dest(la0, lo0, h0, aimd)
res['owner'] = {'aim_m_ahead': round(aimd, 1), 'aim': [round(ala, 6), round(alo, 6)],
                'rows_near_aim': sorted((round(d, 1), j, name[j], volt[j]) for d, j in near(ala, alo, 400)),
                'nearest_pick': rule_nearest(la0, lo0), 'aim_pick': rule_aim(la0, lo0, agl0, h0, p0), 'rule_pick': rule(la0, lo0, agl0, h0, p0)}
json.dump(res, open(out_p, 'w'), indent=1, default=str)
print(json.dumps(res, indent=1, default=str)[:6000])
