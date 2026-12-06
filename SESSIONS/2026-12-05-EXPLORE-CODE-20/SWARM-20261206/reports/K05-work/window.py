#!/usr/bin/env python3
"""K05, the survey window (owner addendum 20: Drone View is the immersive survey of a local window of about
10 by 10 km). What does the even rule give inside such a window? Read only.

Usage: python3 -I window.py REL_DIR UKPN_PARQUET STUDY_WORK_DIR     (run beside measure.py: same camera model, same cut)
  REL_DIR         gridatlas atlas/releases/202608300453-atlas-v9/data
  UKPN_PARQUET    data-grid-gb ukpn-secondary/202612010912/grid_ukpn_secondary.parquet
  STUDY_WORK_DIR  reports/KUIPER-STUDY-work (its measure.py supplies the Hilbert key for W7)
A window here is a square of 10 km on the ground. "On screen" is the model of measure.py (390 x 844 phone, the core's
focal length, 28 degrees down, flat ground), with only what lies inside the window counted. Not a browser run."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import (View, rank, cut, approx_m, load_subs, load_lines, seg_index, segs_in, even_points, pct, TIER, JUMP, SEGK, CLASSES, KINDS, RAD)
import numpy as np
import pyarrow.parquet as pq

KX = math.cos(52.5 * RAD) * 111.32      # km per degree of longitude (one figure for the sliding count only)
KY = 110.57


def km_xy(la, lo):
    return lo * KX, la * KY


def sliding(points, size=10):
    """Counts in every size x size km window on a 1 km lattice. Returns (counts array, x0, y0)."""
    xs = np.array([km_xy(la, lo)[0] for la, lo in points]); ys = np.array([km_xy(la, lo)[1] for la, lo in points])
    x0, y0 = math.floor(xs.min()) - size, math.floor(ys.min()) - size
    w, h = int(math.ceil(xs.max())) - x0 + size + 1, int(math.ceil(ys.max())) - y0 + size + 1
    g = np.zeros((h, w), dtype=np.int64)
    np.add.at(g, ((ys - y0).astype(int), (xs - x0).astype(int)), 1)
    c = np.zeros((h + 1, w + 1), dtype=np.int64); c[1:, 1:] = g.cumsum(0).cumsum(1)
    win = c[size:, size:] - c[:-size, size:] - c[size:, :-size] + c[:-size, :-size]
    return win, x0, y0


def describe(win, x0, y0, what):
    nz = np.sort(win[win > 0])
    iy, ix = np.unravel_index(int(win.argmax()), win.shape)
    la, lo = (y0 + iy + 5) / KY, (x0 + ix + 5) / KX
    print('  %-34s windows holding any: %6d; median %5d, 90th centile %5d, 99th %5d, most %5d (centre %.3f, %.3f)'
          % (what, len(nz), nz[len(nz) // 2], nz[int(len(nz) * 0.9)], nz[int(len(nz) * 0.99)], nz[-1], la, lo))
    return la, lo


class Win:
    def __init__(self, la, lo, half_km=5):
        self.la, self.lo = la, lo
        self.dla = half_km * 1000 / 111320; self.dlo = half_km * 1000 / (111320 * math.cos(la * RAD))

    def has(self, la, lo):
        return abs(la - self.la) <= self.dla and abs(lo - self.lo) <= self.dlo

    def cell(self, la, lo, k):
        """k x k cells of the window."""
        return (min(k - 1, int((la - self.la + self.dla) / (2 * self.dla) * k)), min(k - 1, int((lo - self.lo + self.dlo) / (2 * self.dlo) * k)))


def main():
    rel, ukpn_pq = sys.argv[1:3]            # sys.argv[3] is read in W7
    uk = pq.read_table(ukpn_pq, columns=['geometry_json']).to_pylist()
    upts = [(json.loads(r['geometry_json'])['coordinates'][1], json.loads(r['geometry_json'])['coordinates'][0]) for r in uk]
    subs = load_subs(rel); cls = [s[2] for s in subs]
    L = {k: load_lines(rel, k) for k in KINDS}

    print('== W1 how much one 10 km window holds (every 10 x 10 km square on a 1 km lattice)')
    dla, dlo = describe(*sliding(upts), 'UKPN secondaries (54,558)')
    describe(*sliding([(s[0], s[1]) for s in subs]), 'substations 33 kV and above (5,800)')
    mids = []
    for k in KINDS:
        d = L[k]
        for (s, n) in d['lines']:
            for i in range(s, s + n - 1):
                mids.append(((d['lat'][i] + d['lat'][i + 1]) / 2, (d['lon'][i] + d['lon'][i + 1]) / 2))
    describe(*sliding(mids), 'mapped line segments, 66 to 400 kV')
    print('  phone caps below 2.5 km (cosmic@5a8ffe15 pilot-budget.js:64-67,89-92): secondaries 6,000 under 800 m and 8,000 under 2.5 km, halved at')
    print('  the lowest quality step; substation markers 600 and 500; line segments 4,000, halved at the lowest quality step')

    print('\n== W2 named windows: what is inside, and what a phone may draw of it')
    wins = [('densest for secondaries', dla, dlo), ('central London', 51.5074, -0.1278), ('Croydon', 51.3762, -0.0982), ('Cambridge', 52.2053, 0.1218),
            ('Norwich', 52.6309, 1.2974), ('Brighton', 50.8225, -0.1372), ('Cleve Hill solar (REPD 6502)', 51.338767, 0.913885),
            ('mid Suffolk', 52.25, 1.0), ('Thorpe Marsh (outside UKPN)', 53.5886, -1.0906)]
    inside = {}
    for name, la, lo in wins:
        w = Win(la, lo)
        sec = [i for i, p in enumerate(upts) if w.has(*p)]
        sb = [i for i, s in enumerate(subs) if w.has(s[0], s[1])]
        segs = {k: sum(1 for (s, n) in L[k]['lines'] for i in range(s, s + n - 1) if w.has(L[k]['lat'][i], L[k]['lon'][i]) or w.has(L[k]['lat'][i + 1], L[k]['lon'][i + 1])) for k in KINDS}
        inside[name] = (w, sec, sb)
        print('  %-30s secondaries %5d%s; substations %3d (%s by class 400/275/132/66/33); line segments %s = %4d'
              % (name, len(sec), '' if sec or 'outside' not in name else ' (no source registered here: unknown, not zero)', len(sb),
                 '/'.join(str(sum(1 for i in sb if cls[i] == c)) for c in CLASSES), '/'.join(str(segs[k]) for k in KINDS), sum(segs.values())))

    print('\n== W3 the whole window on screen at once (the survey overview): secondaries under a cap')
    print('  even    = rank under the cut read from the window\'s points')
    print('  nearest = the 1,500 nearest the camera, here at the window centre (cosmic@1b975ca3 pilot-ukpn.js:348: today\'s detailed layer)')
    print('  counter = stop at the cap in index-cell order, south to north (how the grid module cuts its segment list)')
    for name in ('densest for secondaries', 'central London', 'Croydon', 'Cleve Hill solar (REPD 6502)'):
        w, sec, sb = inside[name]
        occ1 = {w.cell(*upts[i], 10) for i in sec}; occ4 = {w.cell(*upts[i], 40) for i in sec}
        d = {i: approx_m(w.la, w.lo, upts[i][0], upts[i][1]) for i in sec}
        near = sorted(sec, key=lambda i: d[i])[:1500]
        print('  %s: %d secondaries in %d of 100 one-km cells and %d of 1,600 quarter-km cells' % (name, len(sec), len(occ1), len(occ4)))
        print('    nearest 1,500: reaches %4.0f m from the centre; 1 km cells %3d/%3d; 250 m cells %4d/%4d'
              % (max((d[i] for i in near), default=0), len({w.cell(*upts[i], 10) for i in near}), len(occ1), len({w.cell(*upts[i], 40) for i in near}), len(occ4)))
        rk = [rank(i) for i in sec]; prev = None; nest = True
        for cap in (1500, 3000, 4000, 6000, 8000):
            T = cut(rk, cap); ev = [i for i in sec if rank(i) < T]
            scan = sorted(sec, key=lambda i: (math.floor(upts[i][0] / 0.02), math.floor(upts[i][1] / 0.0325), i))[:cap]
            full = {}
            for i in sec:
                full[w.cell(*upts[i], 10)] = full.get(w.cell(*upts[i], 10), 0) + 1
            got = {}
            for i in ev:
                got[w.cell(*upts[i], 10)] = got.get(w.cell(*upts[i], 10), 0) + 1
            p = len(ev) / len(sec)
            zs = [(got.get(c, 0) - p * f) / math.sqrt(p * (1 - p) * f) for c, f in full.items() if f >= 20] if 0 < p < 1 else []
            rms = math.sqrt(sum(z * z for z in zs) / len(zs)) if zs else float('nan')
            if prev is not None:
                nest = nest and prev <= set(ev)
            prev = set(ev)
            print('    cap %4d: even draws %4d; 1 km cells %3d/%3d; 250 m cells %4d/%4d; rms z over 1 km cells %s | counter: 1 km cells %3d/%3d'
                  % (cap, len(ev), len({w.cell(*upts[i], 10) for i in ev}), len(occ1), len({w.cell(*upts[i], 40) for i in ev}), len(occ4),
                     ('%.2f' % rms) if zs else 'n/a (all drawn)', len({w.cell(*upts[i], 10) for i in scan}), len(occ1)))
        print('    each smaller cap is inside the next:', nest)

    print('\n== W4 flying inside the window: what is on screen from the centre, looking north, and what is drawn')
    print('  today = nearest 1,500 within the layer\'s radius, points under 6 km and at lod 0 or 1 only (pilot-ukpn.js:346-348,359)')
    for name in ('densest for secondaries', 'central London', 'Croydon', 'Cleve Hill solar (REPD 6502)', 'Norwich'):
        w, sec, sb = inside[name]
        for agl in (120, 300, 1000, 2400):
            v = View(w.la, w.lo, agl)
            scr = [i for i in sec if v.on_screen(*upts[i], m=10)]
            r = max(500, min(v.R, 25000))
            d = {i: approx_m(w.la, w.lo, upts[i][0], upts[i][1]) for i in sec}
            near = set(sorted((i for i in sec if d[i] <= r), key=lambda i: d[i])[:1500])
            shown = [i for i in scr if i in near]
            out = []
            for q, kq in ((1, 1), (3, 0.5)):
                cap = round(TIER[v.lod]['secMax'] * kq)
                T = cut([rank(i) for i in scr], cap); ev = [i for i in scr if rank(i) < T]
                out.append('q%d cap %4d draws %4d' % (q, cap, len(ev)))
            sbs = [i for i in sb if v.on_screen(subs[i][0], subs[i][1])]
            mk = [i for i in sbs if cls[i] >= TIER[v.lod]['subsMin']]
            print('  %-30s %4d m lod %d: secondaries on screen %4d | today %4d, none beyond %4.0f m | even %s | substations on screen %2d, markers today %2d, even %2d'
                  % (name, agl, v.lod, len(scr), len(shown), max((d[i] for i in shown), default=0), ', '.join(out), len(sbs), len(mk), len(even_points(sbs, cls, TIER[v.lod]['nodes'])[0])))

    print('\n== W5 lines inside the window: charged to the pool today against what the window holds')
    for name in ('central London', 'Croydon', 'Cleve Hill solar (REPD 6502)', 'Norwich'):
        w, sec, sb = inside[name]
        for agl in (300, 1000, 2400):
            v = View(w.la, w.lo, agl)
            box = v.box; inwin = scr = charged = 0
            for k in KINDS:
                d = L[k]
                for (s, n) in d['lines']:
                    for i in range(s, s + n - 1):
                        a = (d['lat'][i], d['lon'][i]); b = (d['lat'][i + 1], d['lon'][i + 1])
                        if (box[0] - 0.1 <= a[0] <= box[1] + 0.1 and box[2] - 0.1 <= a[1] <= box[3] + 0.1):
                            ca = (math.floor(a[0] * 10), math.floor(a[1] * 10)); cb = (math.floor(b[0] * 10), math.floor(b[1] * 10))
                            lo_c = (math.floor(box[0] * 10), math.floor(box[2] * 10)); hi_c = (math.floor(box[1] * 10), math.floor(box[3] * 10))
                            if any(lo_c[0] <= c[0] <= hi_c[0] and lo_c[1] <= c[1] <= hi_c[1] for c in (ca, cb)):
                                charged += 1
                        if w.has(*a) or w.has(*b):
                            inwin += 1
                            if v.on_screen(a[0], a[1], 50) or v.on_screen(b[0], b[1], 50):
                                scr += 1
            tr = TIER[v.lod]
            print('  %-30s %4d m lod %d: charged to the pool today %5d (the data box, %3.0f km wide); in the window %4d; of those on screen %4d; pool %d, %d at the lowest quality step'
                  % (name, agl, v.lod, charged, 2 * v.R / 1000, inwin, scr, tr['seg'] + tr['thin'], round((tr['seg'] + tr['thin']) * 0.5)))

    print('\n== W6 lines at survey heights: what today\'s cut shows of what is on screen (budget v2 as scoped; as measure.py M6)')
    for k in KINDS:
        L[k]['fine'], L[k]['ffirst'] = seg_index(L[k]['lat'], L[k]['lon'], L[k]['lines'])
    for name, la0, lo0 in (('central London', 51.5074, -0.1278), ('Birmingham', 52.4862, -1.8904), ('Croydon', 51.3762, -0.0982), ('Thorpe Marsh', 53.5886, -1.0906)):
        w = Win(la0, lo0)
        for agl in (300, 1000, 2400):
            v = View(la0, lo0, agl); tr = TIER[v.lod]
            want = {k: segs_in(L[k]['fine'], v.box) for k in KINDS}
            seen = {k: {s for s in want[k] if v.on_screen(L[k]['lat'][s], L[k]['lon'][s], 50) or v.on_screen(L[k]['lat'][s + 1], L[k]['lon'][s + 1], 50)} for k in KINDS}
            inwin = {k: sum(1 for s in seen[k] if w.has(L[k]['lat'][s], L[k]['lon'][s]) or w.has(L[k]['lat'][s + 1], L[k]['lon'][s + 1])) for k in KINDS}
            row = '  %-14s %4d m lod %d: charged %5d; on screen %-17s = %4d (inside the window %4d)' % (
                name, agl, v.lod, sum(len(x) for x in want.values()), '/'.join(str(len(seen[k])) for k in KINDS), sum(len(x) for x in seen.values()), sum(inwin.values()))
            for q in (1, 3):
                left = round(tr['seg'] * SEGK[q]); shown = {}
                for k in KINDS:
                    g = min(len(want[k]), left); left -= g
                    shown[k] = sum(1 for s in want[k][:g] if s in seen[k])
                lost = [k for k in KINDS if seen[k] and not shown[k]]
                row += ' | q%d shown %-17s nothing drawn for %s' % (q, '/'.join(str(shown[k]) for k in KINDS), lost or 'none')
            print(row)

    print('\n== W7 if the registry issues its first ordinals along a space-filling curve (K04): the same law inside the densest window')
    import importlib.util                                 # reports/KUIPER-STUDY-work/measure.py: hilbert_key(lat, lon)
    spec = importlib.util.spec_from_file_location('study_measure', os.path.join(sys.argv[3], 'measure.py'))
    study_measure = importlib.util.module_from_spec(spec); spec.loader.exec_module(study_measure)
    order = sorted(range(len(upts)), key=lambda i: (study_measure.hilbert_key(upts[i][0], upts[i][1]), i))
    ordinal = [0] * len(upts)
    for pos, i in enumerate(order):
        ordinal[i] = pos
    w, sec, sb = inside['densest for secondaries']
    occ1 = {w.cell(*upts[i], 10) for i in sec}; occ4 = {w.cell(*upts[i], 40) for i in sec}
    for label, key in (('ordinal = row in site id order (today)', lambda i: rank(i)), ('ordinal issued along a Hilbert curve', lambda i: rank(ordinal[i]))):
        for cap in (1500, 3000):
            T = cut([key(i) for i in sec], cap); ev = [i for i in sec if key(i) < T]
            full, got = {}, {}
            for i in sec:
                full[w.cell(*upts[i], 10)] = full.get(w.cell(*upts[i], 10), 0) + 1
            for i in ev:
                got[w.cell(*upts[i], 10)] = got.get(w.cell(*upts[i], 10), 0) + 1
            pr = len(ev) / len(sec)
            zs = [(got.get(c, 0) - pr * f) / math.sqrt(pr * (1 - pr) * f) for c, f in full.items() if f >= 20]
            print('  %-40s cap %4d: drawn %4d; 1 km cells %3d/%3d; 250 m cells %4d/%4d; rms z over 1 km cells %.2f'
                  % (label, cap, len(ev), len({w.cell(*upts[i], 10) for i in ev}), len(occ1), len({w.cell(*upts[i], 40) for i in ev}), len(occ4),
                     math.sqrt(sum(z * z for z in zs) / len(zs))))

    print('\n== W8 the wire: where one window\'s secondaries sit when rows are stored by rank (K04: 16 shards by the rank\'s top bits)')
    for name in ('central London', 'Cleve Hill solar (REPD 6502)'):
        w, sec, sb = inside[name]
        per = [0] * 16
        for i in sec:
            per[rank(i) >> 28] += 1
        print('  %-30s %4d sites: in %2d of 16 rank shards (%d to %d a shard); a window needs every shard that holds one of its sites'
              % (name, len(sec), sum(1 for x in per if x), min(per), max(per)))
    print('  bytes a row in rank order: %.1f (KUIPER-STUDY-work/results.txt M4: 116,266 B for the first 4,096 rows)' % (116266 / 4096))


if __name__ == '__main__':
    main()
