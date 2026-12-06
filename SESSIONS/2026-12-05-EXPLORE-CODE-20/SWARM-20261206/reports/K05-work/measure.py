#!/usr/bin/env python3
"""K05 measurements (read only): what the Kuiper study did not measure for even level of detail.

The ordering itself is settled (reports/KUIPER-STUDY.md C1; KUIPER-STUDY-work/results.txt M2a, M2b) and is not
repeated. This script measures how the rule behaves inside Drone View's own views and caps: the cut, markers,
labels, the secondaries cloud and lines.

Usage: python3 -I measure.py REL_DIR SUBS_PARQUET UKPN_PARQUET STUDY_WORK_DIR
  REL_DIR         gridatlas atlas/releases/202608300453-atlas-v9/data (the files Drone View loads)
  SUBS_PARQUET    data-gridatlas .../data/partitions/grid_substations.parquet (the study's input, for the order check)
  UKPN_PARQUET    data-grid-gb ukpn-secondary/202612010912/grid_ukpn_secondary.parquet
  STUDY_WORK_DIR  reports/KUIPER-STUDY-work (its measure.py supplies the evenness measure, so M8 uses the study's own)
Deterministic; no network; writes nothing.

The camera is the core's own (cosmic@1b975ca3 tools/explore/theme/pilot.js:193-226,675): a 390 x 844 phone, focal
length 0.62 x 844 px, looking north, pitched 28 degrees down (the star pose), flat ground. "On screen" means a point
projects inside the screen with the layer's own margin. A model of the view, not a browser run."""
import hashlib, json, math, struct, sys

G32 = 2654435769            # floor(2^32 / golden ratio): kuiper-belt@2bc002f1 index.html:251
TWO32 = 4294967296
RAD = math.pi / 180
SW, SH = 390, 844
FOCAL = 0.62 * max(SW, SH)
PITCH = -28 * RAD


def rank(i):
    """Math.imul(i, 2654435769) >>> 0 in the browser."""
    return (i * G32) & 0xFFFFFFFF


def cut(ranks, cap):
    """The cut read from this frame's candidates: the largest T, a multiple of 2^22, with at most cap ranks under it.
    Draw item i when rank(i) < T. Never over the cap; 2^32 (everything) when the candidates fit."""
    if len(ranks) <= cap:
        return TWO32
    h = [0] * 1024
    for r in ranks:
        h[r >> 22] += 1
    c = 0
    for b in range(1024):
        if c + h[b] > cap:
            return b << 22
        c += h[b]
    return TWO32


def cls_of(v):
    mx = 0.0
    for t in str(v or '').replace(',', ';').replace(':', ';').split(';'):
        try:
            mx = max(mx, float(t))
        except ValueError:
            pass
    return 400 if mx >= 350000 else 275 if mx >= 200000 else 132 if mx >= 100000 else 66 if mx >= 50000 else 33


def approx_m(la1, lo1, la2, lo2):
    x = (lo2 - lo1) * math.cos((la1 + la2) * 0.5 * RAD) * 111320
    y = (la2 - la1) * 111320
    return math.hypot(x, y)


# ---------------------------------------------------------------- the core's own view
def lod_of(agl):
    return 5 if agl >= 150000 else 4 if agl >= 25000 else 0 if agl < 800 else 1 if agl < 2500 else 2 if agl < 6000 else 3


class View:
    def __init__(self, lat, lon, agl):
        self.lat, self.lon, self.agl, self.lod = lat, lon, agl, lod_of(agl)
        R = min(80000, 2500 + max(0, agl) * 6)
        clat = lat + R * 0.4 / 111320
        dlat, dlon = R / 111320, R / (111320 * math.cos(clat * RAD))
        dla, dlo = 0.9, 0.9 / max(0.2, math.cos(lat * RAD))            # pilot-grid.js clampBox
        self.box = (max(clat - dlat, lat - dla), min(clat + dlat, lat + dla), max(lon - dlon, lon - dlo), min(lon + dlon, lon + dlo))
        self.R = R
        self.kx = math.cos(lat * RAD) * 111320
        self.sp, self.cp = math.sin(PITCH), math.cos(PITCH)

    def in_box(self, la, lo):
        b = self.box
        return b[0] <= la <= b[1] and b[2] <= lo <= b[3]

    def project(self, la, lo):
        x, y, z = (lo - self.lon) * self.kx, (la - self.lat) * 111320, -self.agl
        c1 = y * -self.sp + z * self.cp
        c2 = y * self.cp + z * self.sp
        if c2 < 2:
            return None
        return (SW / 2 + x * FOCAL / c2, SH / 2 - c1 * FOCAL / c2, c2)

    def on_screen(self, la, lo, m=20):
        p = self.project(la, lo)
        return p is not None and -m <= p[0] <= SW + m and -m <= p[1] <= SH + m

    def cell(self, la, lo, k=6):
        """k x k cells of the screen: is every part of the picture still represented?"""
        p = self.project(la, lo)
        if p is None:
            return None
        return (min(k - 1, max(0, int(p[0] / SW * k))), min(k - 1, max(0, int(p[1] / SH * k))))


PLACES = [('London', 51.5074, -0.1278), ('Birmingham', 52.4862, -1.8904), ('Manchester', 53.4808, -2.2426),
          ('Glasgow', 55.8642, -4.2518), ('Norwich', 52.6309, 1.2974), ('Cardiff', 51.4816, -3.1791), ('Inverness', 57.4778, -4.2247)]
HEIGHTS = [300, 1500, 4000, 12000]                      # lod 0, 1, 2, 3
# cosmic@5a8ffe15 tools/explore/theme/pilot-budget.js:63-93 (TIERS, JUMP, QUALITY); labels are the phone values
TIER = {0: dict(seg=4000, thin=0, nodes=600, subsMin=33, labels=8, secMax=6000),
        1: dict(seg=4000, thin=0, nodes=500, subsMin=66, labels=6, secMax=8000),
        2: dict(seg=3500, thin=1000, nodes=400, subsMin=132, labels=5, secMax=12000),
        3: dict(seg=3000, thin=1000, nodes=300, subsMin=275, labels=4, secMax=16000),
        4: dict(seg=2500, thin=1500, nodes=250, subsMin=275, labels=4, secMax=20000),
        5: dict(seg=2500, thin=1500, nodes=150, subsMin=400, labels=3, secMax=3000)}
JUMP = dict(seg=1500, thin=600, nodes=80, subsMin=400, labels=1, secMax=1500)
SEGK = [1, 1, 0.75, 0.5]
CLASSES = [400, 275, 132, 66, 33]
KINDS = ['400', '275', '132', '66']


def sha_ranks(n):
    return hashlib.sha256(b''.join(struct.pack('<I', rank(i)) for i in range(n))).hexdigest()


def load_subs(rel):
    fs = [f for f in json.load(open(rel + '/grid_substations.geojson'))['features'] if f['geometry'] and f['geometry']['type'] == 'Point']
    return [(f['geometry']['coordinates'][1], f['geometry']['coordinates'][0], cls_of((f.get('properties') or {}).get('voltage')),
             bool((f.get('properties') or {}).get('name')), f.get('id')) for f in fs]


def load_lines(rel, kind):
    """As pilot-grid.js packLines: vertices in file order, and the 450 m coarse copy."""
    fs = json.load(open(rel + '/grid_%skv.geojson' % kind))['features']
    lat, lon, lines, clat, clon, clines = [], [], [], [], [], []
    for f in fs:
        g = f.get('geometry')
        if not g:
            continue
        parts = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []
        for c in parts:
            if not c or len(c) < 2:
                continue
            s = len(lat)
            for p in c:
                lat.append(p[1]); lon.append(p[0])
            lines.append((s, len(c)))
            cs = len(clat)
            la, lo = c[0][1], c[0][0]
            clat.append(la); clon.append(lo)
            for i in range(1, len(c)):
                a, b = c[i][1], c[i][0]
                if i == len(c) - 1 or approx_m(la, lo, a, b) >= 450:
                    clat.append(a); clon.append(b); la, lo = a, b
            clines.append((cs, len(clat) - cs))
    return dict(lat=lat, lon=lon, lines=lines, clat=clat, clon=clon, clines=clines)


def owners(lines, nvert):
    own = [0] * nvert
    for li, (s, n) in enumerate(lines):
        for i in range(s, s + n):
            own[i] = li
    return own


def seg_index(lat, lon, lines):
    """0.1 degree cells -> segment starts, as the grid module (start cell, and end cell when different)."""
    idx, first = {}, set()
    for (s, n) in lines:
        first.add(s)
        for i in range(s, s + n - 1):
            k1 = (math.floor(lat[i] * 10), math.floor(lon[i] * 10))
            k2 = (math.floor(lat[i + 1] * 10), math.floor(lon[i + 1] * 10))
            idx.setdefault(k1, []).append(i)
            if k2 != k1:
                idx.setdefault(k2, []).append(i)
    return idx, first


def segs_in(idx, b):
    """cellsOf(b): south to north, west to east; each segment once, in first-seen order."""
    seen, out = set(), []
    for a in range(math.floor(b[0] * 10), math.floor(b[1] * 10) + 1):
        for o in range(math.floor(b[2] * 10), math.floor(b[3] * 10) + 1):
            for s in idx.get((a, o), ()):
                if s not in seen:
                    seen.add(s); out.append(s)
    return out


def snap(lines_ll, m, lat0=54):
    """Port of pilot-budget.js snap() (cosmic@5a8ffe15 :162-178): unique segments between cells of an m-metre grid."""
    ky = 111320; kx = ky * math.cos(lat0 * RAD)
    seen, out = set(), []
    for pts in lines_ll:
        prev = None
        for (la, lo) in pts:
            c = (math.floor(lo * kx / m + 0.5), math.floor(la * ky / m + 0.5))
            if prev is not None and c != prev:
                a, b = '%d,%d' % prev, '%d,%d' % c
                key = a + '|' + b if a < b else b + '|' + a
                if key not in seen:
                    seen.add(key)
                    out.append((prev[1] * m / ky, prev[0] * m / kx, c[1] * m / ky, c[0] * m / kx))
            prev = c
    return out


def km_cell(la, lo, km):
    return (int(math.floor(lo * math.cos(52.5 * RAD) * 111.32 / km)), int(math.floor(la * 110.57 / km)))


def pct(a, p):
    a = sorted(a)
    return a[min(len(a) - 1, int(len(a) * p))] if a else float('nan')


def even_points(cand, cls, cap):
    """The rule for items: rank under the cut, and each class on screen keeps at least its lowest rank. The cut is
    read at the cap less one place for each class on screen, so the floors can never push the count over the cap."""
    if len(cand) <= cap:
        return list(cand), 0
    T = cut([rank(i) for i in cand], max(0, cap - len({cls[i] for i in cand})))
    out = [i for i in cand if rank(i) < T]
    floor = 0
    for c in CLASSES:
        mine = [i for i in cand if cls[i] == c]
        if mine and not any(cls[i] == c for i in out):
            out.append(min(mine, key=rank)); floor += 1
    return out, floor


def even_labels(named, cls, cap):
    """Labels: the lowest rank of each class first, highest voltage first, then the rest by rank."""
    if len(named) <= cap:
        return list(named)
    by = {c: sorted((i for i in named if cls[i] == c), key=rank) for c in CLASSES}
    out = [by[c][0] for c in CLASSES if by[c]][:cap]
    rest = sorted((i for c in CLASSES for i in by[c][1:]), key=rank)
    return out + rest[:cap - len(out)]


def main():
    rel, subs_pq, ukpn_pq, study = sys.argv[1:5]
    subs = load_subs(rel)
    N = len(subs)
    cls = [s[2] for s in subs]

    print('== M0 the law, and a parity vector for the browser test')
    print('  rank(i) = (i * 2654435769) mod 2^32 ; i = 0..7 ->', [rank(i) for i in range(8)])
    print('  rank(5799) =', rank(5799), '; rank(54557) =', rank(54557))
    print('  sha256 of ranks 0..5799 as little-endian uint32:', sha_ranks(5800)[:16], '; of 0..54557:', sha_ranks(54558)[:16])
    print('  ranks distinct below 54,558:', len({rank(i) for i in range(54558)}) == 54558)

    print('\n== M1 the order Drone View holds is the order the study measured')
    import pyarrow.parquet as pq
    t = pq.read_table(subs_pq, columns=['feature_index', 'geometry_json']).to_pylist()
    t.sort(key=lambda r: r['feature_index'])
    same = all(abs(json.loads(r['geometry_json'])['coordinates'][0] - subs[i][1]) < 1e-9 and
               abs(json.loads(r['geometry_json'])['coordinates'][1] - subs[i][0]) < 1e-9 for i, r in enumerate(t))
    print('  substations', N, '; release GeoJSON order equals the parquet feature_index order:', same and len(t) == N)
    print('  GeoJSON ids are "grid_substations:<row>" for every row:', all(s[4] == 'grid_substations:%d' % i for i, s in enumerate(subs)))
    cc = {c: cls.count(c) for c in CLASSES}
    print('  classes', cc)

    print('\n== M2 the cut never passes its cap (whole layer)')
    print('  plain: T = floor(2^32 x cap / n).  read: T read from the candidates in steps of 2^22 (1,024 steps)')
    for n, caps in ((5800, [80, 100, 150, 250, 300, 400, 500, 600, 2000]), (54558, [750, 1500, 3000, 4096, 6000, 8000, 10000, 12000, 15000, 16000, 20000])):
        rk = [rank(i) for i in range(n)]
        a, b = [], []
        for cap in caps:
            T = (TWO32 * cap) // n
            a.append('%d:%+d' % (cap, sum(1 for r in rk if r < T) - cap))
            T2 = cut(rk, cap)
            b.append('%d:%+d' % (cap, sum(1 for r in rk if r < T2) - cap))
        print('  n=%5d plain cap:drawn-cap  %s' % (n, ' '.join(a)))
        print('  n=%5d read  cap:drawn-cap  %s' % (n, ' '.join(b)))

    print('\n== M3 substation markers on screen (classes are listed 400/275/132/66/33)')
    print('  today = budget v2 as scoped (cosmic@5a8ffe15 pilot-budget.js:64-75; cosmic@f55b395 pilot-grid.js:253-264): classes under')
    print('          subsMin get no marker, then class first, nearest first')
    print('  even  = rank under the cut read from the markers on screen; each class on screen keeps at least its lowest rank')
    hid_t = hid_e = nv = 0; over = []
    for (pl, la0, lo0) in PLACES:
        for agl in HEIGHTS:
            v = View(la0, lo0, agl); tr = TIER[v.lod]
            cand = [i for i, s in enumerate(subs) if v.in_box(s[0], s[1]) and v.on_screen(s[0], s[1])]
            if not cand:
                continue
            inview = [sum(1 for i in cand if cls[i] == c) for c in CLASSES]
            el = sorted((i for i in cand if cls[i] >= tr['subsMin']), key=lambda i: (-cls[i], v.project(subs[i][0], subs[i][1])[2]))
            today = el[:tr['nodes']]
            even, floor = even_points(cand, cls, tr['nodes'])
            tc = [sum(1 for i in today if cls[i] == c) for c in CLASSES]; ec = [sum(1 for i in even if cls[i] == c) for c in CLASSES]
            ht = [c for k, c in enumerate(CLASSES) if inview[k] and not tc[k]]; he = [c for k, c in enumerate(CLASSES) if inview[k] and not ec[k]]
            occ = {v.cell(subs[i][0], subs[i][1]) for i in cand}
            kt = {v.cell(subs[i][0], subs[i][1]) for i in today}; ke = {v.cell(subs[i][0], subs[i][1]) for i in even}
            nv += 1; hid_t += bool(ht); hid_e += bool(he); over.append(len(even) - tr['nodes'])
            print('  %-10s %5d m lod %d: on screen %4d %-17s cap %3d | today %3d %-13s no marker for %-13s screen cells %2d/%2d | even %3d %-16s no marker for %s, floor %d, cells %2d/%2d'
                  % (pl, agl, v.lod, len(cand), '/'.join(map(str, inview)), tr['nodes'], len(today), '/'.join(map(str, tc)), ht or 'none', len(kt), len(occ),
                     len(even), '/'.join(map(str, ec)), he or 'none', floor, len(ke), len(occ)))
    print('  %d views: a class on screen with no marker: today %d views, even %d; even markers over the cap in %d views' % (nv, hid_t, hid_e, sum(1 for o in over if o > 0)))

    print('\n== M3b whole network on screen (5,800): markers at lod 4, lod 5 and in a jump')
    occ = {km_cell(s[0], s[1], 100) for s in subs}
    for name, tr in (('lod 4 region', TIER[4]), ('lod 5 national', TIER[5]), ('jump', JUMP)):
        el = [i for c in CLASSES for i in range(N) if cls[i] == c and c >= tr['subsMin']][:tr['nodes']]   # class first, then file order
        even, floor = even_points(list(range(N)), cls, tr['nodes'])
        tc = [sum(1 for i in el if cls[i] == c) for c in CLASSES]; ec = [sum(1 for i in even if cls[i] == c) for c in CLASSES]
        kt = {km_cell(subs[i][0], subs[i][1], 100) for i in el}; ke = {km_cell(subs[i][0], subs[i][1], 100) for i in even}
        print('  %-15s cap %3d: today (class first) %-13s 100 km cells %2d/%2d | even %3d: %-15s floor %d, 100 km cells %2d/%2d'
              % (name, tr['nodes'], '/'.join(map(str, tc)), len(kt), len(occ), len(even), '/'.join(map(str, ec)), floor, len(ke), len(occ)))

    print('\n== M4 labels under the phone cap (the order handed to the core placer; its overlap rejections are not modelled)')
    print('  today = named markers within 3 km (6 km for 275 kV class and above), priority 40 + class/100, then nearest')
    print('          (cosmic@f55b395 pilot-grid.js:272-276; cosmic@1b975ca3 pilot.js:850)')
    print('  even  = the same window; the lowest rank of each class first, highest voltage first, then the rest by rank')
    lt = le = lv = 0
    for (pl, la0, lo0) in PLACES:
        for agl in HEIGHTS[:3]:
            v = View(la0, lo0, agl); cap = TIER[v.lod]['labels']
            near = []
            for i, s in enumerate(subs):
                if s[3] and v.in_box(s[0], s[1]) and v.on_screen(s[0], s[1]):
                    d = v.project(s[0], s[1])[2]
                    if d < (6000 if cls[i] >= 275 else 3000):
                        near.append((i, d))
            if not near:
                continue
            dd = dict(near); named = [i for i, _ in near]
            today = sorted(named, key=lambda i: (-(40 + cls[i] / 100), dd[i]))[:cap]
            even = even_labels(named, cls, cap)
            present = [c for c in CLASSES if any(cls[i] == c for i in named)]
            tc = [sum(1 for i in today if cls[i] == c) for c in CLASSES]; ec = [sum(1 for i in even if cls[i] == c) for c in CLASSES]
            a = any(not tc[k] for k, c in enumerate(CLASSES) if c in present); b = any(not ec[k] for k, c in enumerate(CLASSES) if c in present)
            lv += 1; lt += a; le += b
            print('  %-10s %5d m lod %d cap %d: named in the window %3d, classes %d | today %-10s | even %s'
                  % (pl, agl, v.lod, cap, len(named), len(present), '/'.join(map(str, tc)), '/'.join(map(str, ec))))
    print('  %d views with a named marker in the window: a class there with no name: today %d, even %d' % (lv, lt, le))

    print('\n== M5 the secondaries cloud')
    uk = pq.read_table(ukpn_pq, columns=['feature_id', 'geometry_json']).to_pylist()
    U = len(uk)
    ids = [r['feature_id'] for r in uk]
    upts = [(json.loads(r['geometry_json'])['coordinates'][1], json.loads(r['geometry_json'])['coordinates'][0]) for r in uk]
    print('  UKPN sites', U, '; rows in site id order:', ids == sorted(ids))
    print('  even = rank under the cut read from the points on screen.  counter = stop at the cap in index-cell order, south to north')
    print('         (not in the tree: the cloud is not built; it is how the grid module cuts its segment list today)')
    views = [('whole footprint on screen', list(range(U)), None)]
    for (pl, la0, lo0) in (PLACES[0], PLACES[4]):
        for agl in (4000, 12000):
            v = View(la0, lo0, agl)
            views.append(('%s %d m lod %d' % (pl, agl, v.lod), [i for i in range(U) if v.in_box(*upts[i]) and v.on_screen(*upts[i], m=0)], v))
    for name, cand, v in views:
        occ = {km_cell(upts[i][0], upts[i][1], 5) for i in cand}
        rk = [rank(i) for i in cand]
        caps = [20000, 15000, 10000, 1500] if v is None else [round(TIER[v.lod]['secMax'] * k) for k in (1, 0.75, 0.5)]
        for cap in caps:
            T = cut(rk, cap)
            even = [i for i in cand if rank(i) < T]
            scan = sorted(cand, key=lambda i: (math.floor((upts[i][0] - 50.70) / 0.02), math.floor((upts[i][1] + 1.15) / 0.0325), i))[:cap]
            ke = {km_cell(upts[i][0], upts[i][1], 5) for i in even}; ks = {km_cell(upts[i][0], upts[i][1], 5) for i in scan}
            print('  %-28s cap %5d: on screen %5d | even draws %5d (%+d), 5 km cells kept %4d/%4d = %5.1f%% | counter keeps %4d/%4d = %5.1f%%'
                  % (name, cap, len(cand), len(even), len(even) - min(cap, len(cand)), len(ke), len(occ), 100 * len(ke) / max(1, len(occ)),
                     len(ks), len(occ), 100 * len(ks) / max(1, len(occ))))

    print('\n== M6 lines below 25 km: where the pool goes today')
    print('  today = budget v2 as scoped (cosmic@f55b395 pilot-grid.js:193-200): every segment in the data box is charged to the pool')
    print('          before any is projected; 400 kV first, then 275, 132, 66 (66 kV has a reserve from lod 2); each list is cut where')
    print('          the pool ends, in cell order (south to north, west to east)')
    L = {k: load_lines(rel, k) for k in KINDS}
    for k in KINDS:
        d = L[k]
        d['fine'], d['ffirst'] = seg_index(d['lat'], d['lon'], d['lines'])
        d['coarse'], d['cfirst'] = seg_index(d['clat'], d['clon'], d['clines'])
        print('  %3s kV: lines %5d, vertices %6d, segments %6d, 450 m segments %6d' % (k, len(d['lines']), len(d['lat']), len(d['lat']) - len(d['lines']), len(d['clat']) - len(d['clines'])))
    stat = {1: dict(spent=0, lost=0, drop=0, fit=0), 3: dict(spent=0, lost=0, drop=0, fit=0)}; nv = 0; share = []
    for (pl, la0, lo0) in PLACES:
        for agl in HEIGHTS:
            v = View(la0, lo0, agl); tr = TIER[v.lod]; coarse = v.lod >= 2
            want, seen = {}, {}
            for k in KINDS:
                d = L[k]; la, lo = (d['clat'], d['clon']) if coarse else (d['lat'], d['lon'])
                want[k] = segs_in(d['coarse'] if coarse else d['fine'], v.box)
                seen[k] = {s for s in want[k] if v.on_screen(la[s], lo[s], 50) or v.on_screen(la[s + 1], lo[s + 1], 50)}
            W = sum(len(x) for x in want.values()); S = sum(len(x) for x in seen.values())
            if not W:
                continue
            nv += 1; share.append(S / W)
            row = '  %-10s %5d m lod %d: in the box %-21s = %5d, on screen %-19s = %4d (%2.0f%%)' % (
                pl, agl, v.lod, '/'.join(str(len(want[k])) for k in KINDS), W, '/'.join(str(len(seen[k])) for k in KINDS), S, 100 * S / W)
            for q in (1, 3):
                pool = round(tr['seg'] * SEGK[q]); thin = round(tr['thin'] * SEGK[q]); left, tl, shown = pool, thin, {}
                for k in KINDS:
                    w = len(want[k])
                    if k == '66' and v.lod >= 2:
                        a = min(w, tl); g = a + min(w - a, left); left -= g - a
                    else:
                        g = min(w, left); left -= g
                    shown[k] = sum(1 for s in want[k][:g] if s in seen[k])
                lost = [k for k in KINDS if seen[k] and not shown[k]]
                st = stat[q]; st['spent'] += W > pool + thin; st['lost'] += sum(shown.values()) < S; st['drop'] += bool(lost); st['fit'] += S <= pool + thin
                row += ' | q%d pool %4d+%4d: shown %-19s = %4d, voltage on screen with nothing drawn: %s' % (
                    q, pool, thin, '/'.join(str(shown[k]) for k in KINDS), sum(shown.values()), lost or 'none')
            print(row)
    for q in (1, 3):
        st = stat[q]
        print('  q%d, %d views: pool spent in %d; something on screen not drawn in %d; a voltage on screen dropped whole in %d; what is on screen fits the pool in %d'
              % (q, nv, st['spent'], st['lost'], st['drop'], st['fit']))
    print('  share of charged segments that are on screen: median %.0f%%, range %.0f%% to %.0f%%' % (100 * pct(share, 0.5), 100 * min(share), 100 * max(share)))

    print('\n== M6c a pool forced short of what is on screen: one ratio, thinned along the line (London and Birmingham, 12,000 m)')
    print('  grant = wanted x pool / all wanted, at least 1; a vertex on screen is kept when rank(vertex) is under the cut read at')
    print('  grant less the lines on screen, or when it is the first of its line on screen; a chord runs to the next kept vertex')
    for (pl, la0, lo0) in (PLACES[0], PLACES[1]):
        v = View(la0, lo0, 12000)
        seen = {}
        for k in KINDS:
            d = L[k]
            if 'cown' not in d:
                d['cown'] = owners(d['clines'], len(d['clat']))
            seen[k] = sorted(s for s in segs_in(d['coarse'], v.box) if v.on_screen(d['clat'][s], d['clon'][s], 50) or v.on_screen(d['clat'][s + 1], d['clon'][s + 1], 50))
        S = sum(len(x) for x in seen.values())
        for pool in (S, 800, 400):
            out = []
            total = 0
            for k in KINDS:
                d = L[k]; w = len(seen[k])
                if not w:
                    out.append('%s kV none on screen' % k); continue
                grant = w if pool >= S else max(1, (w * pool) // S)
                lines_on = {}
                for s in seen[k]:
                    lines_on.setdefault(d['cown'][s], s)                 # first segment of each line on screen
                starts = set(lines_on.values())
                rest = [s for s in seen[k] if s not in starts]
                if grant >= w:
                    kept = set(seen[k])
                elif grant > len(starts):
                    T = cut([rank(s) for s in rest], grant - len(starts)); kept = starts | {s for s in rest if rank(s) < T}
                else:                                                    # fewer places than lines: lines by rank of their first vertex
                    T = cut([rank(s) for s in starts], grant); kept = {s for s in starts if rank(s) < T} or {min(starts, key=rank)}
                whole = sum(1 for li in lines_on if any(d['cown'][s] == li for s in kept))
                total += len(kept)
                out.append('%s kV %d of %d chords, %d of %d lines' % (k, len(kept), w, whole, len(lines_on)))
            print('  %-10s pool %4d of %4d on screen: %s; drawn %d' % (pl, pool, S, '; '.join(out), total))

    print('\n== M6b thinning along the line: how far the drawn chord strays from the vertices it skips (all GB, mapped vertices)')
    print('  keep a vertex when rank(vertex) < keep x 2^32 or it starts or ends its line')
    for r in (0.5, 0.25, 0.1):
        T = int(TWO32 * r)
        for k in KINDS:
            d = L[k]; devs = []; chords = 0; longest = 1
            for (s, n) in d['lines']:
                a = s
                for i in range(s + 1, s + n):
                    if rank(i) < T or i == s + n - 1:
                        chords += 1
                        if i - a > 1:
                            la1, lo1, la2, lo2 = d['lat'][a], d['lon'][a], d['lat'][i], d['lon'][i]
                            kx = math.cos((la1 + la2) * 0.5 * RAD) * 111320
                            bx, by = (lo2 - lo1) * kx, (la2 - la1) * 111320
                            bl = math.hypot(bx, by) or 1e-9
                            mx = 0.0
                            for j in range(a + 1, i):
                                px, py = (d['lon'][j] - lo1) * kx, (d['lat'][j] - la1) * 111320
                                tt = max(0.0, min(1.0, (px * bx + py * by) / (bl * bl)))
                                mx = max(mx, math.hypot(px - tt * bx, py - tt * by))
                            devs.append(mx); longest = max(longest, i - a)
                        a = i
            segs = len(d['lat']) - len(d['lines'])
            print('  keep %2.0f%% %3s kV: %6d chords for %6d segments (%4.1f%%; the line ends hold it above %2.0f%%), longest skip %2d vertices, stray p50 %5.1f m, p95 %6.1f m, max %7.1f m'
                  % (100 * r, k, chords, segs, 100 * chords / segs, 100 * r, longest - 1, pct(devs, 0.5), pct(devs, 0.95), max(devs) if devs else 0))

    print('\n== M7 lines from 25 km: the grid ladder, and what a short pool does')
    ll = {k: [[(L[k]['lat'][i], L[k]['lon'][i]) for i in range(s, s + n)] for (s, n) in L[k]['lines']] for k in KINDS}
    GRIDS = (1000, 1400, 2500, 3500, 5000, 7000, 10000, 14000, 20000)
    SN = {k: {m: snap(ll[k], m) for m in GRIDS} for k in KINDS}
    for k in KINDS:
        print('  %3s kV snapped segments, all GB: %s' % (k, ', '.join('%g km %d' % (m / 1000, len(SN[k][m])) for m in GRIDS)))
    occ = {k: {km_cell(s[0], s[1], 100) for s in SN[k][1000]} for k in KINDS}

    def cells(segs):
        return {km_cell(s[0], s[1], 100) for s in segs}

    def scoped(m_full, m_thin, seg, thin):
        w4, w2, w1, w6 = SN['400'][m_full], SN['275'][m_full], SN['132'][m_thin], SN['66'][m_thin]
        g4 = min(len(w4), seg); g2 = min(len(w2), seg - g4); left = seg - g4 - g2
        a1 = min(len(w1), thin); b1 = min(len(w1) - a1, left); left -= b1
        a6 = min(len(w6), thin - a1); b6 = min(len(w6) - a6, left)
        return ('400 kV %d of %d (100 km cells %d/%d), 275 kV %d of %d (cells %d/%d), 132 kV %d of %d, 66 kV %d of %d'
                % (g4, len(w4), len(cells(w4[:g4]) & occ['400']), len(occ['400']), g2, len(w2), len(cells(w2[:g2]) & occ['275']), len(occ['275']),
                   a1 + b1, len(w1), a6 + b6, len(w6)))

    def even(seg, thin):
        mf = next((m for m in GRIDS if m >= 2500 and len(SN['400'][m]) + len(SN['275'][m]) <= seg), None)
        mt = next((m for m in GRIDS if m >= 5000 and len(SN['132'][m]) + len(SN['66'][m]) <= thin), None)
        out = 'no grid of the ladder fits the full strokes' if mf is None else (
            '%g km grid: 400 kV %d (cells %d/%d), 275 kV %d (cells %d/%d)' % (mf / 1000, len(SN['400'][mf]), len(cells(SN['400'][mf]) & occ['400']), len(occ['400']),
                                                                             len(SN['275'][mf]), len(cells(SN['275'][mf]) & occ['275']), len(occ['275'])))
        if mt is None:
            both = [rank(i) for i in range(len(SN['132'][20000]) + len(SN['66'][20000]))]; T = cut(both, thin); n1 = len(SN['132'][20000])
            out += '; thin, 20 km grid by rank: 132 kV %d of %d, 66 kV %d of %d' % (sum(1 for i in range(n1) if rank(i) < T), n1,
                                                                                  sum(1 for i in range(n1, len(both)) if rank(i) < T), len(both) - n1)
        else:
            out += '; thin on %g km: 132 kV %d, 66 kV %d' % (mt / 1000, len(SN['132'][mt]), len(SN['66'][mt]))
        return out

    print('  whole network on screen. Scoped today (cosmic@5a8ffe15 pilot-budget.js:74,79; execution scope WP19: "fill the cap 400 kV first"):')
    print('  the 5 km grid above 400 km and the 2.5 km grid under it for 400 and 275 kV, the 10 km grid for 132 and 66 kV; cut in file order')
    for name, seg, thin in (('q1', 2500, 1500), ('q2', 1875, 1125), ('q3', 1250, 750), ('jump q1', 1500, 600), ('jump q3', 750, 300)):
        print('  %-7s pool %4d + %4d | scoped, above 400 km: %s' % (name, seg, thin, scoped(5000, 10000, seg, thin)))
        print('  %-7s                  | scoped, under 400 km: %s' % ('', scoped(2500, 10000, seg, thin)))
        print('  %-7s                  | even, the finest grid that fits: %s' % ('', even(seg, thin)))
    print('  one grid kept and the pool short (2.5 km grid, 400 and 275 kV together): first rows against rank')
    both = SN['400'][2500] + SN['275'][2500]; occb = cells(both); n4 = len(SN['400'][2500]); rk = [rank(i) for i in range(len(both))]
    for cap in (2500, 1250, 750):
        T = cut(rk, cap); ev = [i for i in range(len(both)) if rk[i] < T]
        print('    cap %4d of %d: first rows keep %2d/%2d 100 km cells and %4d of the %d 275 kV segments | by rank %4d drawn (400 kV %d, 275 kV %d), cells %2d/%2d'
              % (cap, len(both), len(cells(both[:cap])), len(occb), max(0, cap - n4), len(both) - n4, len(ev), sum(1 for i in ev if i < n4), sum(1 for i in ev if i >= n4),
                 len(cells([both[i] for i in ev])), len(occb)))

    print('\n== M8 the study\'s acceptance numbers, re-read with the cut this lane specifies (T read from the candidates)')
    import importlib.util, os                             # reports/KUIPER-STUDY-work/measure.py: evenness(points, chosen, fine_km, coarse_km)
    spec = importlib.util.spec_from_file_location('study_measure', os.path.join(study, 'measure.py'))
    study_measure = importlib.util.module_from_spec(spec); spec.loader.exec_module(study_measure)
    pts = [(s[0], s[1]) for s in subs]
    rk = [rank(i) for i in range(N)]
    for cap in (100, 500, 2000):
        T = cut(rk, cap); ch = [i for i in range(N) if rk[i] < T]
        cov, rms, empty, ncell = study_measure.evenness(pts, ch, 25, 100, 20)
        print('  substations cap %4d: drawn %4d, 25 km cells covered %5.1f%%, rms z (100 km cells) %4.2f, empty coarse cells %d of %d, classes %s'
              % (cap, len(ch), 100 * cov, rms, empty, ncell, '/'.join(str(sum(1 for i in ch if cls[i] == c)) for c in CLASSES)))
    urk = [rank(i) for i in range(U)]; prev = None; nest = True
    for cap in (1500, 3000, 4096, 6000, 12000, 20000):
        T = cut(urk, cap); ch = [i for i in range(U) if urk[i] < T]
        cov, rms, empty, ncell = study_measure.evenness(upts, ch, 5, 20, 20)
        if prev is not None:
            nest = nest and prev <= set(ch)
        prev = set(ch)
        print('  UKPN cap %5d: drawn %5d, 5 km cells covered %5.1f%%, rms z (20 km cells) %4.2f, empty coarse cells %d of %d'
              % (cap, len(ch), 100 * cov, rms, empty, ncell))
    print('  each smaller cap is inside the next:', nest)


if __name__ == '__main__':
    main()
