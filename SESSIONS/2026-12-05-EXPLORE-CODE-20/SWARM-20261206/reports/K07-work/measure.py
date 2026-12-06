#!/usr/bin/env python3
"""K07 measurements for the SCADA screen design. Read-only, standard library, no network, no browser.

Usage: python3 -I measure.py <atlas-v9 data dir> <pilot-graph.json>
Inputs (public data, pinned):
  GridAtlas release 202608300453-atlas-v9, data/ (OpenStreetMap contributors, ODbL 1.0), gridatlas@98b5004c
  Drone View pilot-graph.json, sha256 c87b8b41... (inferred links; illustrative), cosmic@1b975ca3 tools/explore/theme/
What it prints: A layer counts; B the whole network on one phone frame, by place and by voltage-class sunflower
(law L12: countable at one thing per 20 to 50 pixels, about 4.5 px apart; a thumb needs about 16 px, the hit radius
of repokuiper.js; law L13: resolved + held + outside = the whole); C how the map resolves with height; D links.
Class rule = pilot-graph.js clsOf (five classes; 220 kV folds into 275), so a class is the suffix of a node id.
"""
import json, math, sys, collections
D, GRAPH = sys.argv[1].rstrip('/'), sys.argv[2]
W, H = 390.0, 678.0            # 390 x 844 phone less a 56 px strip above and 110 px of row, ticker and credit below
GOLD = math.pi * (3 - math.sqrt(5)); R_KM = 6378.137
def load(n):
    with open(D + '/' + n, encoding='utf-8') as f: return json.load(f)['features']
def cls_of(v):
    mx = 0.0
    for t in str(v or '').replace(',', ';').replace(':', ';').split(';'):
        try: mx = max(mx, float(t))
        except ValueError: pass
    return 400 if mx >= 350000 else 275 if mx >= 200000 else 132 if mx >= 100000 else 66 if mx >= 50000 else 33 if mx > 0 else None
def hav(la1, lo1, la2, lo2):
    a, b, c, d = map(math.radians, (la1, lo1, la2, lo2))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 2 * R_KM * math.asin(min(1, math.sqrt(h)))

print('A. LAYERS')
tot_f = tot_s = 0; tot_km = 0.0
for kv in ('400', '275', '220', '132', '66'):
    fs = load('grid_%skv.geojson' % kv); segs = 0; km = 0.0
    for f in fs:
        g = f['geometry']; parts = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
        for L in parts:
            segs += max(0, len(L) - 1)
            for p, q in zip(L, L[1:]): km += hav(p[1], p[0], q[1], q[0])
    tot_f += len(fs); tot_s += segs; tot_km += km
    print('  %s kV lines: %d features, %d segments, %.0f km of mapped route' % (kv, len(fs), segs, km))
print('  all lines: %d features, %d segments, %.0f km' % (tot_f, tot_s, tot_km))
subs = load('grid_substations.geojson')
P = [(f['geometry']['coordinates'][1], f['geometry']['coordinates'][0], cls_of(f['properties'].get('voltage')), (f['properties'].get('name') or '').strip()) for f in subs]
N = len(P); by = collections.Counter(p[2] for p in P)
print('  substations: %d; by class %s; named %d; with an operator tag %d' % (N, dict(sorted(by.items(), key=lambda kv: -(kv[0] or 0))),
      sum(1 for p in P if p[3]), sum(1 for f in subs if (f['properties'].get('operator') or '').strip())))
print('  drawn today at national height (top voltage 200 kV and above, pilot-zoomout.js:69): %d' % sum(1 for p in P if p[2] in (400, 275)))
keys = collections.Counter(k for f in subs for k in f['properties'])
print('  substation property keys in the release: %s (nothing says outdoor, indoor or underground)' % dict(keys))
out = [p for p in P if not (49.9 <= p[0] <= 59.0 and -7.6 <= p[1] <= 1.8)]
print('  outside the national frame box of pilot-zoomout.js (49.9..59.0 N, -7.6..1.8 E): %d (north of 59.0: %d; west of -7.6: %d)' % (
      len(out), sum(1 for p in out if p[0] > 59.0), sum(1 for p in out if p[1] < -7.6)))

def nn_px(xy):
    c = 16.0; g = collections.defaultdict(list)
    for i, (x, y) in enumerate(xy): g[(int(x // c), int(y // c))].append(i)
    res = []
    for i, (x, y) in enumerate(xy):
        cx, cy = int(x // c), int(y // c); best = 1e9
        for r in range(0, 8):
            for gx in range(cx - r, cx + r + 1):
                for gy in range(cy - r, cy + r + 1):
                    if max(abs(gx - cx), abs(gy - cy)) != r: continue
                    for j in g.get((gx, gy), ()):
                        if j != i: best = min(best, math.hypot(xy[j][0] - x, xy[j][1] - y))
            if best <= r * c: break
        res.append(best)
    return res

print('B. ONE PHONE FRAME, %d x %d px' % (W, H))
la = [p[0] for p in P]; lo = [p[1] for p in P]
s, n, w, e = min(la) - 0.05, max(la) + 0.05, min(lo) - 0.05, max(lo) + 0.05
kx = math.cos(math.radians((s + n) / 2)); sc = min(W / ((e - w) * kx), H / (n - s))
xy = [((p[1] - w) * kx * sc, (n - p[0]) * sc) for p in P]; d = nn_px(xy)
cells = len(set((int(x // 2), int(y // 2)) for x, y in xy))
print('  by place (every substation in frame, %.2f km per px): 4.5 px clear %d; 16 px clear %d; median gap %.2f px; distinct 2 px cells %d, so %d held' % (
      111.32 / sc, sum(1 for v in d if v >= 4.5), sum(1 for v in d if v >= 16), sorted(d)[N // 2], cells, N - cells))
order = sorted(by.items(), key=lambda kv: -kv[1])
def pack(radii):
    placed = [(0.0, 0.0, radii[0])]
    for r in radii[1:]:
        best = None
        for i in range(len(placed)):
            for j in range(i + 1, len(placed)):
                (x1, y1, r1), (x2, y2, r2) = placed[i], placed[j]
                dd = math.hypot(x2 - x1, y2 - y1); a = r1 + r; b = r2 + r
                if dd > a + b or dd == 0: continue
                t = (a * a - b * b + dd * dd) / (2 * dd); h2 = a * a - t * t
                if h2 < 0: continue
                h = math.sqrt(h2); ux, uy = (x2 - x1) / dd, (y2 - y1) / dd
                for sg in (1, -1):
                    x = x1 + ux * t - sg * uy * h; y = y1 + uy * t + sg * ux * h
                    if all(math.hypot(x - px, y - py) >= r + pr - 1e-6 for px, py, pr in placed):
                        score = math.hypot(x * 1.74, y)
                        if best is None or score < best[0]: best = (score, x, y)
        if best is None: x1, y1, r1 = placed[0]; best = (0, x1, y1 + r1 + r)
        placed.append((best[1], best[2], r))
    return placed
unit = [math.sqrt(c) for _, c in order]; placed = pack([u + 1.0 for u in unit])
minx = min(x - r for x, y, r in placed); maxx = max(x + r for x, y, r in placed); miny = min(y - r for x, y, r in placed); maxy = max(y + r for x, y, r in placed)
k = min(W / (maxx - minx), H / (maxy - miny)); allxy = []
for (c, cnt), (x, y, r), u in zip(order, placed, unit):
    Rr = u * k; cx = (x - minx) * k; cy = (y - miny) * k
    allxy += [(cx + Rr * math.sqrt((i + 0.5) / cnt) * math.cos(i * GOLD), cy + Rr * math.sqrt((i + 0.5) / cnt) * math.sin(i * GOLD)) for i in range(cnt)]
    one = sorted(nn_px([(190 * math.sqrt((i + 0.5) / cnt) * math.cos(i * GOLD), 190 * math.sqrt((i + 0.5) / cnt) * math.sin(i * GOLD)) for i in range(cnt)]))
    print('  class %s kV: %d bodies; circle radius %.0f px among the five; opened alone to 190 px radius the median gap is %.1f px (zoom for a 16 px thumb: %.1fx)' % (
          c, cnt, Rr, one[len(one) // 2], max(1.0, 16 / one[len(one) // 2])))
a = nn_px(allxy)
print('  by voltage class, five sunflowers packed in the frame: 4.5 px clear %d; 16 px clear %d; median gap %.2f px' % (
      sum(1 for v in a if v >= 4.5), sum(1 for v in a if v >= 16), sorted(a)[N // 2]))

print('C. THE MAP BY HEIGHT (60 degree view straight down on an 844 px screen: km per px = 1.155 h / 844)')
cell = 0.25; grid = collections.defaultdict(list)
for i, p in enumerate(P): grid[(int(p[0] // cell), int(p[1] // cell))].append(i)
nn = []
for i, p in enumerate(P):
    cx, cy = int(p[0] // cell), int(p[1] // cell); best = 1e9
    for r in range(0, 40):
        for gx in range(cx - r, cx + r + 1):
            for gy in range(cy - r, cy + r + 1):
                if max(abs(gx - cx), abs(gy - cy)) != r: continue
                for j in grid.get((gx, gy), ()):
                    if j != i: best = min(best, hav(p[0], p[1], P[j][0], P[j][1]))
        if best < r * cell * 60: break
    nn.append(best)
for hkm in (6, 25, 60, 150, 600):
    kpp = 1.155 * hkm / 844
    print('  height %3d km: a thumb apart (16 px) %4d of %d (%.0f%%); countable (4.5 px) %4d (%.0f%%)' % (
          hkm, sum(1 for v in nn if v >= 16 * kpp), N, 100.0 * sum(1 for v in nn if v >= 16 * kpp) / N,
          sum(1 for v in nn if v >= 4.5 * kpp), 100.0 * sum(1 for v in nn if v >= 4.5 * kpp) / N))

print('D. LINKS (pilot-graph.json: inferred from mapped 400, 275 and 132 kV line ends; illustrative)')
g = json.load(open(GRAPH, encoding='utf-8')); nodes, edges = g['nodes'], g['edges']; deg = collections.Counter()
for ed in edges: deg[ed[0]] += 1; deg[ed[1]] += 1
con = collections.Counter(nodes[i][3] for i in range(len(nodes)) if str(nodes[i][0]).startswith('s') and deg[i] > 0)
print('  edges %d, of which %d end at an inferred junction with no name; substations with a link %d of %d (%.0f%%)' % (
      len(edges), sum(1 for ed in edges if nodes[ed[0]][3] is None or nodes[ed[1]][3] is None), sum(con.values()), N, 100.0 * sum(con.values()) / N))
print('  linked, by class: %s' % {c: '%d of %d' % (con[c], by[c]) for c, _ in sorted(by.items(), key=lambda kv: -(kv[0] or 0))})
