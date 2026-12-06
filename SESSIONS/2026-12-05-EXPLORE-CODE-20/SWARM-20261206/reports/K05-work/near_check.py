#!/usr/bin/env python3
"""K05 side check (read only): the detailed UKPN layer draws the 1,500 sites nearest the camera
(cosmic@1b975ca3 tools/explore/theme/pilot-ukpn.js:348). How much of what is on screen is that?
Usage: python3 -I near_check.py UKPN_PARQUET   (run beside measure.py: it uses the same camera model)"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import View, rank, cut, approx_m, TIER
import pyarrow.parquet as pq
uk = pq.read_table(sys.argv[1], columns=['geometry_json']).to_pylist()
pts = [(json.loads(r['geometry_json'])['coordinates'][1], json.loads(r['geometry_json'])['coordinates'][0]) for r in uk]
for name, la0, lo0 in (('London', 51.5074, -0.1278), ('Croydon', 51.3762, -0.0982), ('Norwich', 52.6309, 1.2974), ('Brighton', 50.8225, -0.1372)):
    for agl in (300, 1500):
        v = View(la0, lo0, agl)
        r = max(500, min(v.R, 25000))
        d = [approx_m(la0, lo0, p[0], p[1]) for p in pts]
        within = sorted((i for i in range(len(pts)) if d[i] <= r), key=lambda i: d[i])
        near = set(within[:1500])
        scr = [i for i in range(len(pts)) if v.in_box(*pts[i]) and v.on_screen(*pts[i], m=10)]
        shown = [i for i in scr if i in near]
        cap = TIER[v.lod]['secMax']
        T = cut([rank(i) for i in scr], cap)
        even = [i for i in scr if rank(i) < T]
        far = max((d[i] for i in shown), default=0)
        print('%-8s %4d m lod %d: within the %5.0f m radius %5d; on screen %5d; today (nearest 1,500) draws %4d of them, none beyond %5.0f m; even at cap %d draws %d'
              % (name, agl, v.lod, r, len(within), len(scr), len(shown), far, cap, len(even)))
