#!/usr/bin/env python3
"""K05 side check (read only): how many rows of the SSEN substation register fall in one 10 km square.
The register is held by the estate but drawn by no layer (data-grid-gb ssen-substations/README.md). Its X/Y are metres
in the provider's own grid (the README says the CRS is unconfirmed), so squares are cut in that grid; no position is
transformed and none is printed. Only counts by the published `type`, `class` and `status` fields are reported.
Usage: python3 -I ssen_window.py SSEN_PARQUET"""
import collections, sys
import numpy as np
import pyarrow.parquet as pq

t = pq.read_table(sys.argv[1], columns=['type', 'class', 'status', 'location_x_m', 'location_y_m']).to_pylist()
rows = []
nopos = 0
for r in t:
    try:
        x, y = float(r['location_x_m']), float(r['location_y_m'])
    except (TypeError, ValueError):
        nopos += 1
        continue
    if not (x == x and y == y):
        nopos += 1
        continue
    rows.append((x, y, r['type'], r['class'], r['status']))
print('SSEN register rows', len(t), '; with a position', len(rows), '; without', nopos)
print('  by status:', dict(collections.Counter(r[4] for r in rows).most_common(6)))
print('  by type:', dict(collections.Counter(r[2] for r in rows).most_common(8)))


def sliding(sel, size=10):
    xs = np.array([r[0] for r in sel]) / 1000.0; ys = np.array([r[1] for r in sel]) / 1000.0
    x0, y0 = int(np.floor(xs.min())) - size, int(np.floor(ys.min())) - size
    w, h = int(np.ceil(xs.max())) - x0 + size + 1, int(np.ceil(ys.max())) - y0 + size + 1
    g = np.zeros((h, w), dtype=np.int64)
    np.add.at(g, ((ys - y0).astype(int), (xs - x0).astype(int)), 1)
    c = np.zeros((h + 1, w + 1), dtype=np.int64); c[1:, 1:] = g.cumsum(0).cumsum(1)
    win = c[size:, size:] - c[:-size, size:] - c[size:, :-size] + c[:-size, :-size]
    nz = np.sort(win[win > 0])
    return nz


for label, sel in (('all rows with a position', rows),
                   ('status Existing', [r for r in rows if r[4] == 'Existing']),
                   ('status Existing, type contains Distribution', [r for r in rows if r[4] == 'Existing' and 'Distribution' in str(r[2])])):
    nz = sliding(sel)
    print('  %-46s %6d rows; 10 km squares holding any %6d; median %4d, 90th centile %5d, 99th %5d, most %5d'
          % (label, len(sel), len(nz), nz[len(nz) // 2], nz[int(len(nz) * 0.9)], nz[int(len(nz) * 0.99)], nz[-1]))
