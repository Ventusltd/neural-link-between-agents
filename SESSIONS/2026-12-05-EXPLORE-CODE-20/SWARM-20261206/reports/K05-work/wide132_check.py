#!/usr/bin/env python3
"""K05 check for owner addendum 21 and order WIDE-132 (read only): once all four voltages are wired to the budget's
kinds and thin lists (the stop-gap), does a switched-on voltage get any segments at each height?

Below 25 km the grid module charges the pool for every segment in its data box, 400 kV first (cosmic@f55b395
pilot-grid.js:193-200); budget v2 gives 132 kV a full stroke to 25 km and 66 kV a thin stroke with its own reserve from
2.5 km (cosmic@5a8ffe15 pilot-budget.js:64-75). From 25 km the wide layer takes 132 and 66 kV with takeThin: the thin
reserve, then what the pool has left (orders/WIDE-132.md, Build 1).
Usage: python3 -I wide132_check.py REL_DIR      (run beside measure.py: same camera model)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import View, load_lines, seg_index, segs_in, snap, cut, rank, TIER, JUMP, SEGK, KINDS

rel = sys.argv[1]
L = {k: load_lines(rel, k) for k in KINDS}
for k in KINDS:
    L[k]['fine'], _ = seg_index(L[k]['lat'], L[k]['lon'], L[k]['lines'])
    L[k]['coarse'], _ = seg_index(L[k]['clat'], L[k]['clon'], L[k]['clines'])

print('== below 25 km, all four voltages on: segments on screen, and segments of them drawn (400/275/132/66)')
print('   stop-gap = kinds and thin from the budget, pool charged for the data box, 400 kV first')
print('   even     = pool charged for what is on screen, one ratio')
PLACES = [('52.5, -1.5 (the stop-gap test point)', 52.5, -1.5), ('London', 51.5074, -0.1278), ('Manchester', 53.4808, -2.2426),
          ('Glasgow', 55.8642, -4.2518), ('Cardiff', 51.4816, -3.1791), ('Norwich', 52.6309, 1.2974), ('Inverness', 57.4778, -4.2247)]
miss = {1: 0, 3: 0}; n = 0
for name, la0, lo0 in PLACES:
    for agl in (4000, 13000, 24000):
        v = View(la0, lo0, agl); tr = TIER[v.lod]; coarse = v.lod >= 2
        want, seen = {}, {}
        for k in KINDS:
            d = L[k]; la, lo = (d['clat'], d['clon']) if coarse else (d['lat'], d['lon'])
            want[k] = segs_in(d['coarse'] if coarse else d['fine'], v.box)
            seen[k] = {s for s in want[k] if v.on_screen(la[s], lo[s], 50) or v.on_screen(la[s + 1], lo[s + 1], 50)}
        S = sum(len(x) for x in seen.values()); n += 1
        row = '  %-36s %5d m lod %d: charged %5d; on screen %-17s' % (name, agl, v.lod, sum(len(x) for x in want.values()), '/'.join(str(len(seen[k])) for k in KINDS))
        for q in (1, 3):
            left = round(tr['seg'] * SEGK[q]); tl = round(tr['thin'] * SEGK[q]); shown = {}
            for k in KINDS:
                w = len(want[k])
                if k == '66' and v.lod >= 2:
                    a = min(w, tl); g = a + min(w - a, left); left -= g - a
                else:
                    g = min(w, left); left -= g
                shown[k] = sum(1 for s in want[k][:g] if s in seen[k])
            lost = [k for k in KINDS if seen[k] and not shown[k]]
            miss[q] += bool(lost)
            G = round(tr['seg'] * SEGK[q]) + round(tr['thin'] * SEGK[q])
            ratio = min(1.0, G / S) if S else 1.0
            even = '/'.join(str(len(seen[k]) if ratio >= 1 else max(1, int(len(seen[k]) * ratio)) if seen[k] else 0) for k in KINDS)
            row += ' | q%d stop-gap %-17s nothing for %-22s even %s' % (q, '/'.join(str(shown[k]) for k in KINDS), lost or 'none', even)
        print(row)
print('  %d views: a switched-on voltage that is on screen gets nothing in %d at the starting quality and %d at the lowest (stop-gap); 0 and 0 (even)'
      % (n, miss[1], miss[3]))

print('\n== from 25 km, whole network on screen: segments each voltage gets (400/275/132/66)')
print('   alone    = the stop-gap as ordered: 132 and 66 kV by takeThin on the thin grid; 400 and 275 kV are not charged to the pool')
print('              by the wide layer today (cosmic@1b975ca3 pilot-zoomout.js:141-156), so the thin strokes may use all of it')
print('   scoped   = the same once the wide layer takes from the pool, 400 kV first (execution scope STARVIEW.md:100)')
print('   even     = the finest grid of 1, 1.4, 2.5, 3.5, 5, 7, 10, 14, 20 km on which all four fit the pool and the reserve together')
ll = {k: [[(L[k]['lat'][i], L[k]['lon'][i]) for i in range(s, s + c)] for (s, c) in L[k]['lines']] for k in KINDS}
GRIDS = (1000, 1400, 2500, 3500, 5000, 7000, 10000, 14000, 20000)
SN = {k: {m: len(snap(ll[k], m)) for m in GRIDS} for k in KINDS}
for name, seg, thin, full_m, thin_m in (('above 400 km, starting quality', 2500, 1500, 5000, 10000), ('above 400 km, second step', 1875, 1125, 5000, 10000),
                                        ('above 400 km, lowest quality', 1250, 750, 5000, 10000), ('in a jump, starting quality', 1500, 600, 5000, 10000),
                                        ('in a jump, lowest quality', 750, 300, 5000, 10000)):
    w = {'400': SN['400'][full_m], '275': SN['275'][full_m], '132': SN['132'][thin_m], '66': SN['66'][thin_m]}
    g4 = min(w['400'], seg); g2 = min(w['275'], seg - g4); left = seg - g4 - g2
    a1 = min(w['132'], thin); b1 = min(w['132'] - a1, left); left -= b1
    a6 = min(w['66'], thin - a1); b6 = min(w['66'] - a6, left)
    stop = '%d of %d / %d of %d / %d of %d / %d of %d' % (g4, w['400'], g2, w['275'], a1 + b1, w['132'], a6 + b6, w['66'])
    c1 = min(w['132'], thin); d1 = min(w['132'] - c1, seg); c6 = min(w['66'], thin - c1); d6 = min(w['66'] - c6, seg - d1)
    alone = 'uncharged / uncharged / %d of %d / %d of %d' % (c1 + d1, w['132'], c6 + d6, w['66'])
    G = seg + thin; ev = None
    for i, m in enumerate(GRIDS):
        if m < 2500:
            continue
        mt = GRIDS[min(len(GRIDS) - 1, i + 2)]            # thin strokes two steps coarser, as the budget's 5 and 10 km
        tot = SN['400'][m] + SN['275'][m] + SN['132'][mt] + SN['66'][mt]
        if tot <= G:
            ev = 'all of every voltage: %d/%d on the %g km grid, %d/%d on the %g km grid (%d of %d)' % (SN['400'][m], SN['275'][m], m / 1000, SN['132'][mt], SN['66'][mt], mt / 1000, tot, G)
            break
    if ev is None:
        m = mt = 20000; tot = sum(SN[k][m] for k in KINDS); r = G / tot
        ev = 'the 20 km grid by rank at one ratio %.2f: %s' % (r, '/'.join(str(max(1, int(SN[k][m] * r))) for k in KINDS))
    print('  %-32s pool %4d + %4d | alone %-48s | scoped %-46s | even %s' % (name, seg, thin, alone, stop, ev))

print('\n== the stop-gap\'s own ink test below 25 km: what the pool grants 132 kV at 13 km, whichever way the camera looks')
print('   (the data box is centred 0.4 R ahead of the camera; grants are made on the box, so no pose changes a grant of 0)')
import math
from measure import RAD
for name, la0, lo0 in (('52.5, -1.5', 52.5, -1.5), ('London', 51.5074, -0.1278)):
    for hd, dx, dy in (('north', 0, 1), ('east', 1, 0), ('south', 0, -1), ('west', -1, 0)):
        R = min(80000, 2500 + 13000 * 6)
        clat = la0 + dy * R * 0.4 / 111320; clon = lo0 + dx * R * 0.4 / (111320 * math.cos(la0 * RAD))
        dlat, dlon = R / 111320, R / (111320 * math.cos(clat * RAD))
        dla, dlo = 0.9, 0.9 / max(0.2, math.cos(la0 * RAD))
        box = (max(clat - dlat, la0 - dla), min(clat + dlat, la0 + dla), max(clon - dlon, lo0 - dlo), min(clon + dlon, lo0 + dlo))
        w = {k: len(segs_in(L[k]['coarse'], box)) for k in KINDS}
        out = []
        for q in (1, 3):
            left = round(3000 * SEGK[q]); g = {}
            for k in ('400', '275', '132'):
                g[k] = min(w[k], left); left -= g[k]
            out.append('q%d grants 400/275/132 = %d/%d/%d' % (q, g['400'], g['275'], g['132']))
        print('  %-11s looking %-5s: in the box %s; %s' % (name, hd, '/'.join(str(w[k]) for k in KINDS), '; '.join(out)))

print('\n== 300 km over 52.5, -1.5, the stop-gap\'s other test height: segments on screen and what each voltage gets (400/275/132/66)')
print('   camera as the core sets it there (cosmic@1b975ca3 pilot.js:921-923,928): pitched 1.25 rad down, focal length x 0.907; looking north')
print('   grids as the budget sets them under 400 km: 2.5 km for 400 and 275 kV, 10 km for 132 and 66 kV')
import measure as _m
SNS = {k: {m: snap(ll[k], m) for m in (2500, 5000, 7000, 10000, 14000, 20000)} for k in KINDS}
_m.PITCH = -1.25; _m.FOCAL = 0.62 * 844 * (1 - 0.28 * (300000 - 100000) / 600000)
v = View(52.5, -1.5, 300000)
v.sp, v.cp = math.sin(_m.PITCH), math.cos(_m.PITCH)


def seen_n(segs):
    return sum(1 for s in segs if v.on_screen(s[0], s[1], 50) or v.on_screen(s[2], s[3], 50))


on = {'400': seen_n(SNS['400'][2500]), '275': seen_n(SNS['275'][2500]), '132': seen_n(SNS['132'][10000]), '66': seen_n(SNS['66'][10000])}
print('   on screen: %s' % '/'.join(str(on[k]) for k in KINDS))
for name, seg, thin in (('starting quality', 2500, 1500), ('second step', 1875, 1125), ('lowest quality', 1250, 750)):
    g4 = min(on['400'], seg); g2 = min(on['275'], seg - g4); left = seg - g4 - g2
    a1 = min(on['132'], thin); b1 = min(on['132'] - a1, left); left -= b1
    a6 = min(on['66'], thin - a1); b6 = min(on['66'] - a6, left)
    c1 = min(on['132'], thin); d1 = min(on['132'] - c1, seg); c6 = min(on['66'], thin - c1); d6 = min(on['66'] - c6, seg - d1)
    G = seg + thin; ev = None
    for mf, mt in ((2500, 10000), (5000, 10000), (7000, 14000), (10000, 20000), (20000, 20000)):
        n = [seen_n(SNS['400'][mf]), seen_n(SNS['275'][mf]), seen_n(SNS['132'][mt]), seen_n(SNS['66'][mt])]
        if sum(n) <= G:
            ev = 'all, %s on the %g and %g km grids' % ('/'.join(map(str, n)), mf / 1000, mt / 1000); break
    print('   %-17s pool %4d + %4d | alone: 132 kV %d of %d, 66 kV %d of %d | with the pool charged 400 kV first: %d/%d/%d/%d | even: %s'
          % (name, seg, thin, c1 + d1, on['132'], c6 + d6, on['66'], g4, g2, a1 + b1, a6 + b6, ev))
