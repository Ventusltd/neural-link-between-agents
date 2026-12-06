#!/usr/bin/env python3
"""S1: what a survey window of 5, 10 and 20 km holds and weighs. Read only; no browser; no network.
Counts are measured on the estate's own public files. Megabytes of imagery are tile counts times an ASSUMED tile size
(no imagery tile was fetched: the build machine's proxy refuses the tile host); every assumed figure is labelled.
Usage: python3 -I window_weights.py REL_DIR UKPN_PARQUET EV_PARQUET REPD_PROJECTS_DIR"""
import glob, json, math, os, sys
import numpy as np
import pyarrow.parquet as pq
rel, ukpn_pq, ev_pq, repd_dir = sys.argv[1:5]
RAD = math.pi / 180
KX = math.cos(52.5 * RAD) * 111.32; KY = 110.57   # km per degree (one figure for the sliding count only, as K05 window.py)

def sliding(points, size):
    xs = np.array([lo * KX for la, lo in points]); ys = np.array([la * KY for la, lo in points])
    x0, y0 = math.floor(xs.min()) - size, math.floor(ys.min()) - size
    w, h = int(math.ceil(xs.max())) - x0 + size + 1, int(math.ceil(ys.max())) - y0 + size + 1
    g = np.zeros((h, w), dtype=np.int64); np.add.at(g, ((ys - y0).astype(int), (xs - x0).astype(int)), 1)
    c = np.zeros((h + 1, w + 1), dtype=np.int64); c[1:, 1:] = g.cumsum(0).cumsum(1)
    win = c[size:, size:] - c[:-size, size:] - c[size:, :-size] + c[:-size, :-size]
    nz = np.sort(win[win > 0]); return nz

def gb(la, lo): return 49.8 <= la <= 61.0 and -8.7 <= lo <= 1.9

subs = [(f['geometry']['coordinates'][1], f['geometry']['coordinates'][0]) for f in json.load(open(os.path.join(rel, 'grid_substations.geojson')))['features'] if f.get('geometry')]
segs = []; verts = []
for kv in ('400', '275', '220', '132', '66'):
    for f in json.load(open(os.path.join(rel, f'grid_{kv}kv.geojson')))['features']:
        g = f.get('geometry') or {}
        parts = [g['coordinates']] if g.get('type') == 'LineString' else g.get('coordinates', []) if g.get('type') == 'MultiLineString' else []
        for c in parts:
            for i in range(1, len(c)):
                segs.append(((c[i - 1][1] + c[i][1]) / 2, (c[i - 1][0] + c[i][0]) / 2))
            verts += [(p[1], p[0]) for p in c]
uk = pq.read_table(ukpn_pq, columns=['geometry_json']).to_pylist()
ukpn = [(json.loads(r['geometry_json'])['coordinates'][1], json.loads(r['geometry_json'])['coordinates'][0]) for r in uk]
t = pq.read_table(ev_pq); print('EV parquet columns:', t.column_names, 'rows', t.num_rows)
ev = []
for r in t.to_pylist():
    try:
        g = json.loads(r.get('geometry_json') or 'null')
        if g and g.get('type') == 'Point': ev.append((g['coordinates'][1], g['coordinates'][0]))
    except Exception: pass
repd = []
for p in sorted(glob.glob(os.path.join(repd_dir, 'part-*.json'))):
    d = json.load(open(p)); rows = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list))
    for r in rows:
        if isinstance(r.get('latitude'), (int, float)) and isinstance(r.get('longitude'), (int, float)): repd.append((r['latitude'], r['longitude']))
print(f"points read: substations {len(subs)}, line segments {len(segs)} (vertices {len(verts)}), UKPN secondaries {len(ukpn)}, EV chargers {len(ev)}, REPD projects with a position {len(repd)}")
print('== W1 what one window holds (every square on a 1 km lattice; "holding any" only)')
for size in (5, 10, 20):
    for name, pts in [('substations 33 kV+', subs), ('mapped line segments 66-400 kV', segs), ('UKPN secondaries', ukpn), ('EV chargers 100 kW+ (Open Charge Map)', ev), ('REPD projects', repd)]:
        pts = [p for p in pts if gb(*p)]
        nz = sliding(pts, size)
        print(f"  {size:2d} km  {name:38s} windows holding any {len(nz):7d}; median {nz[len(nz)//2]:5d}, 90th {nz[int(len(nz)*.9)]:5d}, 99th {nz[int(len(nz)*.99)]:5d}, most {nz[-1]:5d}")

print('== W2 tiles needed to cover a square window (Web Mercator, 256 px tiles), at 53 N and 51.3 N')
C = 40075016.686
ASSUME_SAT = 20e3     # ASSUMED bytes per imagery tile (not measured here; K08 lists tile bytes as unmeasured)
DEM_EST = 90e3        # cosmic theme/pilot-offline.js:35 DEM_EST (the estate's own estimate for a z12 Terrarium tile)
LIDAR_Z16 = 23309     # neural CARRY/LIDAR-TR06-TILE-BYTES.md: mean z16 Terrarium PNG, vstep 0.0625 m, SYNTHETIC source
def tiles(side_m, lat, z):
    t = C * math.cos(lat * RAD) / 2 ** z
    return t, (side_m / t + 1) ** 2, math.ceil(side_m / t) ** 2, (math.floor(side_m / t) + 2) ** 2   # tile side, expected, least, most
for lat in (53.0,):
    for side in (5000, 10000, 10240, 20000):
        print(f"  window {side/1000:g} km at {lat} N")
        for z in range(11, 20):
            t, e, lo, hi = tiles(side, lat, z)
            print(f"    z{z}: tile {t:7.0f} m ({t/256:6.2f} m/px)  tiles expected {e:8.0f} (least {lo}, most {hi})  imagery {e*ASSUME_SAT/1e6:8.2f} MB at an assumed 20 kB a tile")
print('== W3 terrain and LiDAR')
for side in (5000, 10000, 10240, 20000):
    km2 = (side / 1000) ** 2
    t12 = tiles(side, 53.0, 12)[1]; t16 = tiles(side, 53.0, 16)[1]
    st = math.ceil(side / 2048) ** 2
    print(f"  window {side/1000:g} km = {km2:.1f} km2 = {km2*1e6/4046.85642:,.0f} acres: 1 m cells {km2:.0f} M; 2 m {km2/4:.1f} M; 8 m wire grid {km2*1e6/64/1e6:.2f} M nodes")
    print(f"     AWS Terrarium z12: {t12:.1f} tiles expected, {t12*DEM_EST/1e6:.2f} MB at the estate's 90 kB estimate")
    print(f"     EA 1 m DTM live by the engine's rule R5: {st} site tiles of 2,048 m = {st} requests of 16.8 MB (measured, float32) = {st*16.777763:.0f} MB, {st*40/60:.1f} min at one request per 40 s; daily cap 16 requests -> {'inside' if st <= 16 else 'OVER'} the cap (DSM doubles it)")
    print(f"     EA 1 m DTM as prebuilt Terrarium z16 tiles: {t16:.0f} tiles, {t16*LIDAR_Z16/1e6:.1f} MB at 23.3 kB (measured on a SYNTHETIC source), {t16*50e3/1e6:.0f} to {t16*100e3/1e6:.0f} MB at the verdict's unverified 50 to 100 kB")
print('== W4 the ladder for the 10.24 km window on an ASSUMED 4G link (1.6 Mbit/s = 200 kB/s, 150 ms a round trip; the swarm profile of K04 and K08). Seconds are bytes divided by speed, not timings.')
BPS = 200e3; RT = 0.15
def secs(b, trips=1): return b / BPS + RT * trips
z11 = tiles(10240, 53.0, 11)[1]; z14 = tiles(10240, 53.0, 14)[1]; z15 = tiles(10240, 53.0, 15)[1]; z16 = tiles(10240, 53.0, 16)[1]; z12 = tiles(10240, 53.0, 12)[1]
steps = [
 ('window file (K04: median 2.2 kB gz, largest 103 kB)', 2.2e3, 1),
 ('coarse cover: the z11 tiles that touch the window (%.1f expected, at most 4)' % z11, min(4, z11) * ASSUME_SAT, 1),
 ('the 9 z15 tiles round the target (B06 arrival window)', 9 * ASSUME_SAT, 2),
]
b = 0; s = 0
for name, by, trips in steps:
    b += by; s += secs(by, trips); print(f"  {name:78s} {by/1e3:8.1f} kB  cumulative {b/1e6:6.2f} MB, {s:5.1f} s")
print(f"  FIRST USABLE VIEW (ground under the crosshair, every asset in the window known): {b/1e6:.2f} MB, about {s:.1f} s after the page is ready")
more = [
 ('terrain z12 over the window (%.1f tiles x 90 kB estimate)' % z12, z12 * DEM_EST, 2),
 ('whole window at z14 (%.0f tiles)' % z14, z14 * ASSUME_SAT, 4),
 ('whole window at z15, 2.9 m a pixel (%.0f tiles)' % z15, z15 * ASSUME_SAT, 8),
 ('z17 3 x 3 where he hovers at 100 m (B06), 0.7 m a pixel', 9 * ASSUME_SAT, 2),
 ('1 m LiDAR for the 2,048 m site tile as z16 height tiles (%.0f tiles x 23.3 kB)' % tiles(2048, 53.0, 16)[1], tiles(2048, 53.0, 16)[1] * LIDAR_Z16, 4),
]
for name, by, trips in more:
    b += by; s += secs(by, trips); print(f"  {name:78s} {by/1e3:8.1f} kB  cumulative {b/1e6:6.2f} MB, {s:5.1f} s")
print(f"  FULL DETAIL for one stop in the window: {b/1e6:.1f} MB, about {s:.0f} s of link time at 1.6 Mbit/s; kept after the visit: the same {b/1e6:.1f} MB")
print(f"  optional: the whole window at z16 (1.4 m a pixel) adds {z16:.0f} tiles = {z16*ASSUME_SAT/1e6:.1f} MB")
print(f"  for comparison, today (K04): national files 5.3 MB, 28 s, before the first asset in the window is known")
print('== W5 how high until the window fills a phone (390 x 844, 60 degree vertical field of view, looking straight down)')
f = 422 / math.tan(30 * RAD)
for h in (5000, 10000, 19200, 25000):
    print(f"  from {h/1000:5.1f} km: ground seen {2*h*195/f/1000:5.1f} km across by {2*h*422/f/1000:5.1f} km")
print(f"  a 10.24 km window fills the width from {10240*f/390/1000:.1f} km")
