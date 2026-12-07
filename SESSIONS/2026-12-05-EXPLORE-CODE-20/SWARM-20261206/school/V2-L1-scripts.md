# V2-L1 scripts (LiDAR measured ground at Cleve Hill, TR06)

The scripts behind school/V2-L1-LIDAR-GROUND.md, one fenced block each. Save each block under its name and run it with `python3 -I` (Pillow, numpy, scipy; cs2cs for xcorr_onsite.py). Order: decode.py first; it writes out/z14.npz, z15.npz and z16.npz, which the others read. Apache-2.0.

## decode.py

```python
"""V2-L1: decode the TR06 Terrarium tiles (drone-view lidar/terrain/TR06/<gen>/tr06) into per-zoom mosaics.

Usage: python3 -I decode.py <tiles dir tr06> <out dir>
Writes <out>/z{14,15,16}.npz (heights float32, NaN = alpha 0; x0, y0 tile origin) and prints the checks:
encoding (B channel multiple of 16 for vstep 0.0625, alpha only 0/255), value range, exact zeros, no-data counts,
and the seam statistics between neighbouring tiles at every zoom.
"""
import sys, os, json
import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
report = {}
for z in (14, 15, 16):
    zdir = os.path.join(src, str(z))
    keys = []
    for xs in os.listdir(zdir):
        for f in os.listdir(os.path.join(zdir, xs)):
            if f.endswith('.png'):
                keys.append((int(xs), int(f[:-4])))
    xs = [k[0] for k in keys]; ys = [k[1] for k in keys]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    W, H = (x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256
    mos = np.full((H, W), np.nan, dtype=np.float32)
    present = np.zeros((y1 - y0 + 1, x1 - x0 + 1), bool)
    enc = dict(tiles=len(keys), modes={}, alpha_values=set(), b_not_mult16=0, b_total=0, partial_alpha=0)
    for (x, y) in keys:
        im = Image.open(os.path.join(zdir, str(x), '%d.png' % y))
        enc['modes'][im.mode] = enc['modes'].get(im.mode, 0) + 1
        a = np.asarray(im.convert('RGBA')).astype(np.int64)
        assert a.shape == (256, 256, 4), a.shape
        R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
        for v in np.unique(A):
            enc['alpha_values'].add(int(v))
        ok = A > 0
        enc['partial_alpha'] += int(((A > 0) & (A < 255)).sum())
        enc['b_total'] += int(ok.sum())
        enc['b_not_mult16'] += int((ok & (B % 16 != 0)).sum())
        h = (R * 256 + G + B / 256.0 - 32768).astype(np.float32)
        h[~ok] = np.nan
        mos[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = h
        present[y - y0, x - x0] = True
    enc['alpha_values'] = sorted(enc['alpha_values'])
    v = mos[np.isfinite(mos)]
    st = dict(origin=[x0, y0], size_tiles=[x1 - x0 + 1, y1 - y0 + 1], px=[W, H],
              valid=int(v.size), nodata_in_present_tiles=int(np.isnan(mos).sum() - (~present).sum() * 65536),
              min=float(v.min()), max=float(v.max()), p01=float(np.percentile(v, 1)), p50=float(np.percentile(v, 50)),
              p99=float(np.percentile(v, 99)), exact_zero=int((v == 0).sum()), below_minus5=int((v < -5).sum()),
              below_minus10=int((v < -10).sum()), above_100=int((v > 100).sum()))
    # seams: |difference across a tile edge| against |difference between the last two columns inside a tile|
    def seam_stats(axis):
        acr, ins, n = [], [], 0
        for ty in range(present.shape[0]):
            for tx in range(present.shape[1]):
                if axis == 'x':
                    if tx + 1 >= present.shape[1] or not (present[ty, tx] and present[ty, tx + 1]):
                        continue
                    L = mos[ty * 256:(ty + 1) * 256, (tx + 1) * 256 - 1]
                    R_ = mos[ty * 256:(ty + 1) * 256, (tx + 1) * 256]
                    I1 = mos[ty * 256:(ty + 1) * 256, (tx + 1) * 256 - 2]
                else:
                    if ty + 1 >= present.shape[0] or not (present[ty, tx] and present[ty + 1, tx]):
                        continue
                    L = mos[(ty + 1) * 256 - 1, tx * 256:(tx + 1) * 256]
                    R_ = mos[(ty + 1) * 256, tx * 256:(tx + 1) * 256]
                    I1 = mos[(ty + 1) * 256 - 2, tx * 256:(tx + 1) * 256]
                m = np.isfinite(L) & np.isfinite(R_) & np.isfinite(I1)
                if m.sum() < 16:
                    continue
                acr.append(np.abs(L[m] - R_[m])); ins.append(np.abs(I1[m] - L[m])); n += 1
        if not acr:
            return None
        acr = np.concatenate(acr); ins = np.concatenate(ins)
        return dict(edges=n, across_mean=float(acr.mean()), inside_mean=float(ins.mean()),
                    across_p99=float(np.percentile(acr, 99)), inside_p99=float(np.percentile(ins, 99)),
                    across_gt1m=int((acr > 1).sum()), inside_gt1m=int((ins > 1).sum()), samples=int(acr.size))
    st['seam_x'] = seam_stats('x'); st['seam_y'] = seam_stats('y')
    report[z] = dict(encoding=enc, stats=st)
    np.savez_compressed(os.path.join(out, 'z%d.npz' % z), h=mos, x0=x0, y0=y0, present=present)
    print('z%d' % z, json.dumps(report[z], default=str))
# pyramid consistency: z15 against the 2x2 mean of z16, z14 against the 2x2 mean of z15 (same pixels of the world)
def load(z):
    d = np.load(os.path.join(out, 'z%d.npz' % z)); return d['h'], int(d['x0']), int(d['y0'])
for zf, zc in ((16, 15), (15, 14)):
    hf, fx0, fy0 = load(zf); hc, cx0, cy0 = load(zc)
    # fine pixel (X, Y) global -> coarse pixel (X//2, Y//2)
    gx0, gy0 = fx0 * 256, fy0 * 256
    if gx0 % 2 or gy0 % 2:
        hf = hf[gy0 % 2:, gx0 % 2:]; gx0 += gx0 % 2; gy0 += gy0 % 2
    Hh, Ww = hf.shape[0] // 2 * 2, hf.shape[1] // 2 * 2
    hf = hf[:Hh, :Ww]
    blk = hf.reshape(Hh // 2, 2, Ww // 2, 2)
    with np.errstate(all='ignore'):
        mean = np.nanmean(np.nanmean(blk, axis=3), axis=1)
    cgx0, cgy0 = gx0 // 2, gy0 // 2
    ox, oy = cgx0 - cx0 * 256, cgy0 - cy0 * 256
    sub = hc[oy:oy + mean.shape[0], ox:ox + mean.shape[1]]
    m = np.isfinite(sub) & np.isfinite(mean[:sub.shape[0], :sub.shape[1]])
    d = (sub - mean[:sub.shape[0], :sub.shape[1]])[m]
    print('pyramid z%d vs mean z%d: n=%d mean=%.3f median=%.3f mad=%.3f p99abs=%.3f' % (
        zc, zf, d.size, d.mean(), np.median(d), np.median(np.abs(d)), np.percentile(np.abs(d), 99)))
```

## hist.py

```python
import sys, numpy as np
d = np.load(sys.argv[1]); h = d['h']; v = h[np.isfinite(h)]
q = np.round(v / 0.0625).astype(np.int64)
u, c = np.unique(q, return_counts=True)
cm = dict(zip(u.tolist(), c.tolist()))
for lo, hi in ((-50, -40), (-6, 6)):
    print(' '.join('%.4f:%d' % (k * 0.0625, cm.get(k, 0)) for k in range(lo, hi + 1)))
print('total', v.size, 'at -3.0:', cm.get(-48, 0), 'share %.4f' % (cm.get(-48, 0) / v.size))
```

## render.py

```python
"""V2-L1 pictures: hillshade of the decoded TR06 mosaics, with no-data, the -3.0 m floor and features marked.

Usage: python3 -I render.py <out dir with z*.npz> <footprints.json> <png dir>
Writes overview and detail PNGs and prints their SHA-256. Hillshade: sun 315/45 (as pilot-lidar.js), z-factor given.
"""
import sys, os, json, math, hashlib
import numpy as np
from PIL import Image, ImageDraw

OUT, FP, PNG = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(PNG, exist_ok=True)


def load(z):
    d = np.load(os.path.join(OUT, 'z%d.npz' % z))
    return d['h'], int(d['x0']), int(d['y0'])


def gpx(lat, lon, z):
    n = 2 ** z * 256.0
    r = math.radians(lat)
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n


def tile_m(lat, z):
    return 40075016.686 * math.cos(math.radians(lat)) / 2 ** z


def hillshade(h, cell, zf=3.0, az=315, alt=45):
    hh = np.where(np.isfinite(h), h, np.nan)
    # central differences, edges by replication (the whole mosaic, so no tile seams by construction)
    p = np.pad(hh, 1, mode='edge')
    e, w = p[1:-1, 2:], p[1:-1, :-2]
    no, so = p[:-2, 1:-1], p[2:, 1:-1]
    e = np.where(np.isfinite(e), e, hh); w = np.where(np.isfinite(w), w, hh)
    no = np.where(np.isfinite(no), no, hh); so = np.where(np.isfinite(so), so, hh)
    gx = (e - w) / (2 * cell) * zf
    gy = (no - so) / (2 * cell) * zf
    a, l = math.radians(az), math.radians(alt)
    lx, ly, lz = math.sin(a) * math.cos(l), math.cos(a) * math.cos(l), math.sin(l)
    lum = (lz - gx * lx - gy * ly) / np.sqrt(gx * gx + gy * gy + 1)
    return np.clip(lum, 0, 1)


def tint(h, lo, hi):
    t = np.clip((h - lo) / (hi - lo), 0, 1)
    # dark blue-green (low) -> sand -> brown (high); simple 3-stop ramp
    stops = np.array([[40, 70, 110], [120, 160, 110], [210, 190, 140], [150, 100, 70]], float)
    x = t * (len(stops) - 1)
    i = np.clip(np.floor(x).astype(int), 0, len(stops) - 2)
    f = (x - i)[..., None]
    return stops[i] * (1 - f) + stops[i + 1] * f


def picture(h, cell, lo, hi, zf=3.0, floor_mark=True):
    hs = hillshade(h, cell, zf)
    rgb = tint(np.nan_to_num(h, nan=lo), lo, hi) * (0.35 + 0.65 * hs[..., None])
    nd = ~np.isfinite(h)
    rgb[nd] = [255, 0, 255]                          # no data: magenta
    if floor_mark:
        rgb[np.isfinite(h) & (h <= -3.0)] = [0, 255, 255]   # the -3.0 m floor: cyan
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB')


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


fp = json.load(open(FP))['f']
BBOX = (0.867846, 51.300378, 1.016993, 51.393781)
subs = [r for r in fp if any(BBOX[0] - 0.01 <= p[0] <= BBOX[2] + 0.01 and BBOX[1] - 0.01 <= p[1] <= BBOX[3] + 0.01 for p in r[2])]
print('footprints in TR06:', len(subs), [(r[0], r[1], len(r[2]), [round(sum(p[0] for p in r[2]) / len(r[2]), 5), round(sum(p[1] for p in r[2]) / len(r[2]), 5)]) for r in subs])

# BNG square outline (OSTN15-equivalent: Helmert (6) corners shifted +2.1 m E, +0.4 m N, see the report) as the index bbox corners
SQUARE = [(51.3039729, 0.8678157), (51.3937769, 0.8734311), (51.3901671, 1.0169631), (51.3003745, 1.0110682)]
DE, DN = 2.1, 0.4


def shift(lat, lon):
    return lat + DN / 111254.756, lon + DE / 69685.257


def draw_poly(dr, pts, z, ox, oy, scale, fill=None, outline=(255, 255, 0), width=2):
    xy = []
    for lat, lon in pts:
        X, Y = gpx(lat, lon, z)
        xy.append(((X - ox) * scale, (Y - oy) * scale))
    dr.line(xy + [xy[0]], fill=outline, width=width)


results = []
# ---------------------------------------------------------------- overview z14
h14, x14, y14 = load(14)
ox, oy = x14 * 256, y14 * 256
cell14 = tile_m(51.347, 14) / 256
im = picture(h14, cell14, -3, 30, zf=3.0)
dr = ImageDraw.Draw(im)
draw_poly(dr, [shift(*p) for p in SQUARE], 14, ox, oy, 1, outline=(255, 255, 255), width=1)
for r in subs:
    draw_poly(dr, [(p[1], p[0]) for p in r[2]], 14, ox, oy, 1, outline=(255, 255, 0), width=2)
p = os.path.join(PNG, 'v2l1-overview-z14.png'); im.save(p, optimize=True); results.append((p, im.size))

# ---------------------------------------------------------------- details at z16
h16, x16, y16 = load(16)
ox16, oy16 = x16 * 256, y16 * 256
DET = json.loads(os.environ.get('V2L1_DETAILS', '[]'))
for name, lat, lon, half_px, lo, hi, zf in DET:
    X, Y = gpx(lat, lon, 16)
    cx, cy = int(X - ox16), int(Y - oy16)
    a0, a1, b0, b1 = max(0, cy - half_px), min(h16.shape[0], cy + half_px), max(0, cx - half_px), min(h16.shape[1], cx + half_px)
    sub = h16[a0:a1, b0:b1]
    cell = tile_m(lat, 16) / 256
    im = picture(sub, cell, lo, hi, zf=zf)
    sc = 2 if half_px <= 300 else 1
    if sc > 1:
        im = im.resize((im.size[0] * sc, im.size[1] * sc), Image.NEAREST)
    dr = ImageDraw.Draw(im)
    for r in subs:
        draw_poly(dr, [(p[1], p[0]) for p in r[2]], 16, ox16 + b0, oy16 + a0, sc, outline=(255, 255, 0), width=2)
    p = os.path.join(PNG, 'v2l1-%s-z16.png' % name); im.save(p, optimize=True); results.append((p, im.size))
for p, s in results:
    print('%s %dx%d sha256=%s' % (os.path.basename(p), s[0], s[1], sha(p)))
```

## profiles.py

```python
"""N-S height profiles across the Swale sea wall in the z16 mosaic: crest, inland marsh, foreshore."""
import sys, math, numpy as np
d = np.load(sys.argv[1]); h = d['h']; x0 = int(d['x0']); y0 = int(d['y0'])
def gpx(lat, lon, z=16):
    n = 2 ** z * 256.0; r = math.radians(lat)
    return (lon + 180) / 360 * n - x0 * 256, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n - y0 * 256
def lat_of(py, z=16):
    n = 2 ** z * 256.0; Y = py + y0 * 256
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y / n))))
cell = 40075016.686 * math.cos(math.radians(51.347)) / 2 ** 16 / 256
print('cell %.3f m' % cell)
for lon in [float(v) for v in sys.argv[2].split(',')]:
    X, Ytop = gpx(51.362, lon); _, Ybot = gpx(51.336, lon)
    xi = int(round(X)); col = h[int(Ytop):int(Ybot), xi - 1:xi + 2]
    prof = np.nanmedian(col, axis=1)
    if not np.isfinite(prof).any(): print(lon, 'no data'); continue
    # crest: the highest point of the seaward-most ridge above 4 m (the wall), scanning from the north
    idx = np.where(prof > 4.0)[0]
    if idx.size == 0: print('%.3f no ridge above 4 m; max %.2f' % (lon, np.nanmax(prof))); continue
    i0 = idx[0]; seg = prof[i0:i0 + int(40 / cell)]; ic = i0 + int(np.nanargmax(seg)); crest = prof[ic]
    k = lambda m: int(m / cell)
    fore = np.nanmedian(prof[max(0, ic - k(120)):ic - k(40)]); inland = np.nanmedian(prof[ic + k(60):ic + k(200)])
    # wall width at half height above inland
    half = (crest + inland) / 2; j0 = ic; j1 = ic
    while j0 > 0 and prof[j0] > half: j0 -= 1
    while j1 < prof.size - 1 and prof[j1] > half: j1 += 1
    print('lon %.3f crest %.2f m at lat %.5f | foreshore %.2f (40-120 m N) | inland %.2f (60-200 m S) | crest-inland %.2f | width@half %.0f m' % (
        lon, crest, lat_of(int(Ytop) + ic), fore, inland, crest - inland, (j1 - j0) * cell))
```

## xcorr_onsite.py

```python
"""V2-L1: register the TR06 tiles against an independent EA 1 m DTM sample held in BNG (GridAtlas lidar-onsite repd6502).

Usage: python3 -I xcorr_onsite.py <z16.npz> <repd6502.json> <DE> <DN>
BNG cell centres -> WGS84 with cs2cs (PROJ here has no OSTN15 grid, so the 7-parameter Helmert (6)), then the constant
shift DE, DN metres that the tile build's own transform shows against Helmert at the TR06 corners (index bbox).
Reports, for shifts of -6..+6 m, where the RMS height difference is smallest (median difference removed).
"""
import sys, json, math, base64, subprocess
import numpy as np

d = np.load(sys.argv[1]); H = d['h']; x0 = int(d['x0']); y0 = int(d['y0'])
src = json.load(open(sys.argv[2])); DE = float(sys.argv[3]); DN = float(sys.argv[4])
E, N, V, P = [], [], [], []
for k, p in enumerate(src['patches']):
    q = np.frombuffer(base64.b64decode(p['cm']), dtype='<i2').reshape(p['h'], p['w']).astype(float)
    for i in range(p['h']):            # rows south -> north
        for j in range(p['w']):
            if q[i, j] == -32768:
                continue
            E.append(p['e0'] + j * p['step'] + 0.5); N.append(p['n0'] + i * p['step'] + 0.5); V.append(q[i, j] / 100.0); P.append(k)
E, N, V, P = map(np.array, (E, N, V, P))
inp = '\n'.join('%.2f %.2f' % (e, n) for e, n in zip(E, N)) + '\n'
out = subprocess.run(['cs2cs', '-f', '%.9f', 'EPSG:27700', 'EPSG:4326'], input=inp, capture_output=True, text=True, check=True).stdout
ll = np.array([[float(t) for t in line.split()[:2]] for line in out.strip().splitlines()])
lat, lon = ll[:, 0], ll[:, 1]
KX = 111320.0 * np.cos(np.radians(lat)); KY = 111254.756
lat = lat + DN / KY; lon = lon + DE / KX


def sample(lat, lon):
    n = 2 ** 16 * 256.0
    r = np.radians(lat)
    X = (lon + 180) / 360 * n - x0 * 256 - 0.5
    Y = (1 - np.log(np.tan(r) + 1 / np.cos(r)) / math.pi) / 2 * n - y0 * 256 - 0.5
    xi = np.floor(X).astype(int); yi = np.floor(Y).astype(int); ax = X - xi; ay = Y - yi
    ok = (xi >= 0) & (yi >= 0) & (xi + 1 < H.shape[1]) & (yi + 1 < H.shape[0])
    xi = np.where(ok, xi, 0); yi = np.where(ok, yi, 0)
    v = (H[yi, xi] * (1 - ax) * (1 - ay) + H[yi, xi + 1] * ax * (1 - ay) + H[yi + 1, xi] * (1 - ax) * ay + H[yi + 1, xi + 1] * ax * ay)
    return np.where(ok, v, np.nan)


def score(dx, dy, sel):
    s = sample(lat[sel] + dy / KY, lon[sel] + dx / KX[sel])
    m = np.isfinite(s)
    diff = s[m] - V[sel][m]
    med = np.median(diff)
    return math.sqrt(np.mean((diff - med) ** 2)), med, int(m.sum())


grid = np.arange(-6, 6.01, 0.25)
for name, sel in [('all', np.ones(V.size, bool))] + [(src['patches'][k]['tile'], P == k) for k in range(len(src['patches']))]:
    best = None
    for dx in grid:
        for dy in grid:
            r, med, n = score(dx, dy, sel)
            if best is None or r < best[0]:
                best = (r, dx, dy, med, n)
    r0, med0, n0 = score(0, 0, sel)
    print('%-7s n=%6d  at (0,0): rms %.3f m, median diff %+.3f m | best shift E %+.2f m N %+.2f m: rms %.3f m, median %+.3f m' % (
        name, n0, r0, med0, best[1], best[2], best[0], best[3]))
```

## fp_register.py

```python
"""V2-L1: how far the OSM substation outlines (GridAtlas footprints, ODbL, traced from aerial imagery) sit from the
edges of the same structures in the TR06 LiDAR tiles. For each outline: mean slope of the z16 heights along the outline,
for shifts of -8..+8 m (0.5 m steps); the best shift is where the outline lies on the strongest edges.
Also writes a 4x close-up of the platform with the outlines.
Usage: python3 -I fp_register.py <z16.npz> <footprints.json> <png out> <id,id,...>
"""
import sys, json, math, hashlib
import numpy as np
from PIL import Image, ImageDraw

d = np.load(sys.argv[1]); H = d['h']; x0 = int(d['x0']); y0 = int(d['y0'])
fp = {r[0]: r for r in json.load(open(sys.argv[2]))['f']}
PNG = sys.argv[3]; ids = [int(v) for v in sys.argv[4].split(',')]
cell = 40075016.686 * math.cos(math.radians(51.338)) / 2 ** 16 / 256


def gpx(lat, lon):
    n = 2 ** 16 * 256.0; r = math.radians(lat)
    return (lon + 180) / 360 * n - x0 * 256, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n - y0 * 256


gy, gx = np.gradient(np.nan_to_num(H, nan=0.0), cell)
G = np.hypot(gx, gy)


def bil(A, X, Y):
    X = X - 0.5; Y = Y - 0.5
    xi = np.floor(X).astype(int); yi = np.floor(Y).astype(int); ax = X - xi; ay = Y - yi
    return A[yi, xi] * (1 - ax) * (1 - ay) + A[yi, xi + 1] * ax * (1 - ay) + A[yi + 1, xi] * (1 - ax) * ay + A[yi + 1, xi + 1] * ax * ay


def outline_pts(ring, step_m=0.5):
    pts = [gpx(p[1], p[0]) for p in ring]
    out = []
    for (ax_, ay_), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(bx - ax_, by - ay_) * cell; n = max(1, int(L / step_m))
        for t in range(n):
            out.append((ax_ + (bx - ax_) * t / n, ay_ + (by - ay_) * t / n))
    return np.array(out)


grid = np.arange(-8, 8.01, 0.5)
allpts = []
for i in ids:
    r = fp[i]; pts = outline_pts(r[2]); allpts.append(pts)
    S = np.zeros((grid.size, grid.size))
    for a, dy in enumerate(grid):
        for b, dx in enumerate(grid):
            S[a, b] = bil(G, pts[:, 0] + dx / cell, pts[:, 1] - dy / cell).mean()   # dy north = up = -Y
    a, b = np.unravel_index(np.argmax(S), S.shape)
    z = S[grid.size // 2, grid.size // 2]
    print('outline %d (%d vertices, %.0f m round): mean slope on the outline %.3f at (0,0); best %.3f at E %+.1f m, N %+.1f m' % (
        i, len(r[2]) - 1, len(pts) * 0.5, z, S[a, b], grid[b], grid[a]))
pts = np.concatenate(allpts)
S = np.zeros((grid.size, grid.size))
for a, dy in enumerate(grid):
    for b, dx in enumerate(grid):
        S[a, b] = bil(G, pts[:, 0] + dx / cell, pts[:, 1] - dy / cell).mean()
a, b = np.unravel_index(np.argmax(S), S.shape)
print('all outlines together: best E %+.1f m, N %+.1f m (slope %.3f; at (0,0) %.3f)' % (grid[b], grid[a], S[a, b], S[grid.size // 2, grid.size // 2]))

# close-up, 4x, hillshade grey with outlines
cx, cy = pts[:, 0].mean(), pts[:, 1].mean(); half = 110
a0, a1, b0, b1 = int(cy - half), int(cy + half), int(cx - half), int(cx + half)
sub = H[a0:a1, b0:b1]
p = np.pad(sub, 1, mode='edge'); zf = 3.0
ex = (p[1:-1, 2:] - p[1:-1, :-2]) / (2 * cell) * zf; ny = (p[:-2, 1:-1] - p[2:, 1:-1]) / (2 * cell) * zf
lx, ly, lz = math.sin(math.radians(315)) * math.cos(math.radians(45)), math.cos(math.radians(315)) * math.cos(math.radians(45)), math.sin(math.radians(45))
lum = np.clip((lz - ex * lx - ny * ly) / np.sqrt(ex * ex + ny * ny + 1), 0, 1)
im = Image.fromarray((lum * 255).astype(np.uint8), 'L').convert('RGB').resize((4 * (b1 - b0), 4 * (a1 - a0)), Image.NEAREST)
dr = ImageDraw.Draw(im)
for i in ids:
    xy = [((gpx(q[1], q[0])[0] - b0) * 4, (gpx(q[1], q[0])[1] - a0) * 4) for q in fp[i][2]]
    dr.line(xy, fill=(255, 220, 0), width=2)
im.save(PNG, optimize=True)
print('%s %dx%d sha256=%s' % (PNG.rsplit('/', 1)[-1], im.size[0], im.size[1], hashlib.sha256(open(PNG, 'rb').read()).hexdigest()))
```

## tracks.py

```python
"""V2-L1: the solar park's tracks and inverter bunds as estimated from Esri imagery dated 2025-03-29 (GridAtlas
ac-trenches-6502.json, ESTIMATED) over the TR06 LiDAR hillshade: are the works in the survey?
Usage: python3 -I tracks.py <z16.npz> <ac-trenches-6502.json> <png out>"""
import sys, json, math, hashlib
import numpy as np
from PIL import Image, ImageDraw
d = np.load(sys.argv[1]); H = d['h']; x0 = int(d['x0']); y0 = int(d['y0'])
A = json.load(open(sys.argv[2])); fr = A['frame']
n = 2 ** 16 * 256.0
def gpx(lat, lon):
    r = math.radians(lat); return (lon + 180) / 360 * n - x0 * 256, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n - y0 * 256
def en2ll(e, nn): return fr['lat0'] + nn / fr['KY'], fr['lon0'] + e / fr['KX']
lines = [[en2ll(t['line'][i], t['line'][i + 1]) for i in range(0, len(t['line']), 2)] for t in A['roads']['tracks']]
pts = [gpx(la, lo) for L in lines for la, lo in L]
xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
b0, b1, a0, a1 = int(min(xs)) - 40, int(max(xs)) + 40, int(min(ys)) - 40, int(max(ys)) + 40
sub = H[a0:a1, b0:b1]; cell = 40075016.686 * math.cos(math.radians(51.339)) / 2 ** 16 / 256
p = np.pad(sub, 1, mode='edge'); zf = 3.0
ex = (p[1:-1, 2:] - p[1:-1, :-2]) / (2 * cell) * zf; ny = (p[:-2, 1:-1] - p[2:, 1:-1]) / (2 * cell) * zf
lx, ly, lz = -0.5, 0.5, math.sqrt(0.5)
lum = np.clip((lz - ex * lx - ny * ly) / np.sqrt(ex * ex + ny * ny + 1), 0, 1)
im = Image.fromarray((lum * 255).astype(np.uint8), 'L').convert('RGB')
dr = ImageDraw.Draw(im)
for L in lines:
    dr.line([(gpx(la, lo)[0] - b0, gpx(la, lo)[1] - a0) for la, lo in L], fill=(255, 200, 0), width=1)
for bd in A['bunds']:
    la, lo = bd['centre'][1], bd['centre'][0]; X, Y = gpx(la, lo)
    dr.rectangle([X - b0 - 6, Y - a0 - 5, X - b0 + 6, Y - a0 + 5], outline=(0, 220, 255))
# height along tracks against 12 m either side (a built track usually stands proud of the field or cuts it)
along, side = [], []
for L in lines:
    for (la1, lo1), (la2, lo2) in zip(L, L[1:]):
        P1 = np.array(gpx(la1, lo1)); P2 = np.array(gpx(la2, lo2)); m = max(2, int(np.hypot(*(P2 - P1))))
        dvec = (P2 - P1) / np.hypot(*(P2 - P1)); nrm = np.array([-dvec[1], dvec[0]]) * (12 / cell)
        for t in range(m):
            q = P1 + (P2 - P1) * t / m
            v = H[int(q[1]), int(q[0])]; s1 = H[int(q[1] + nrm[1]), int(q[0] + nrm[0])]; s2 = H[int(q[1] - nrm[1]), int(q[0] - nrm[0])]
            if np.isfinite(v) and np.isfinite(s1) and np.isfinite(s2): along.append(v - (s1 + s2) / 2)
along = np.array(along)
print('tracks %d, samples %d: track minus fields 12 m either side: median %+.3f m, mean %+.3f m, share > +0.15 m %.2f, share < -0.15 m %.2f' % (
    len(lines), along.size, np.median(along), along.mean(), (along > 0.15).mean(), (along < -0.15).mean()))
im = im.resize((im.size[0] * 2, im.size[1] * 2), Image.NEAREST); im.save(sys.argv[3], optimize=True)
print('%s %dx%d sha256=%s' % (sys.argv[3].rsplit('/', 1)[-1], im.size[0], im.size[1], hashlib.sha256(open(sys.argv[3], 'rb').read()).hexdigest()))
```

## relief_tiles.py

```python
"""V2-L1: the LiDAR relief exactly as pilot-lidar.js shadeRGBA draws it (per 256 px tile, no neighbour tiles), against the
same shading computed with the neighbouring tiles' pixels at the tile edges. Composited at alpha 0.85 over mid grey.
Usage: python3 -I relief_tiles.py <z16.npz> <png out> <lat> <lon> <tiles across>
Prints the alpha difference on tile-edge pixels (the seam) and inside tiles.
"""
import sys, math, hashlib
import numpy as np
from PIL import Image

d = np.load(sys.argv[1]); H = d['h']; x0 = int(d['x0']); y0 = int(d['y0'])
PNG = sys.argv[2]; lat, lon, nt = float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
RELIEF = dict(az=315, alt=45, zf=3, k=6, alpha=0.85)


def shade(h, cellM, pad=None):
    """pilot-lidar.js shadeRGBA. pad: the 258x258 block with neighbour pixels (None = as Drone View: edge -> centre)."""
    o = RELIEF; az = math.radians(o['az']); al = math.radians(o['alt'])
    flat = math.sin(al); lx = math.sin(az) * math.cos(al); ly = math.cos(az) * math.cos(al); k2 = 2 * cellM
    if pad is None:
        p = np.full((258, 258), np.nan, np.float64); p[1:-1, 1:-1] = h
    else:
        p = pad.astype(np.float64)
    c = p[1:-1, 1:-1]
    w, e, no, so = p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]
    w = np.where(np.isfinite(w), w, c); e = np.where(np.isfinite(e), e, c)
    no = np.where(np.isfinite(no), no, c); so = np.where(np.isfinite(so), so, c)
    gx = (e - w) / k2 * o['zf']; gy = (no - so) / k2 * o['zf']
    lum = (flat - gx * lx - gy * ly) / np.sqrt(gx * gx + gy * gy + 1); dv = (lum - flat) * o['k']
    rgba = np.zeros((256, 256, 4), np.float64)
    dark = dv < -0.02; light = dv > 0.02
    rgba[..., 3] = np.where(dark, np.minimum(255, np.round(-dv * 255)), 0)
    rgba[light, 0:3] = 255
    rgba[..., 3] = np.where(light, np.minimum(255, np.round(dv * 204)), rgba[..., 3])
    rgba[~np.isfinite(c)] = 0
    return rgba


n = 2 ** 16; r = math.radians(lat)
tx = int((lon + 180) / 360 * n) - x0; ty = int((1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n) - y0
t0x, t0y = tx - nt // 2, ty - nt // 2
cellM = 40075016.686 * math.cos(r) / n / 256
out_dv = np.zeros((nt * 256, nt * 256, 4)); out_ok = np.zeros_like(out_dv)
for j in range(nt):
    for i in range(nt):
        X, Y = (t0x + i) * 256, (t0y + j) * 256
        h = H[Y:Y + 256, X:X + 256]
        pad = H[Y - 1:Y + 257, X - 1:X + 257]
        out_dv[j * 256:(j + 1) * 256, i * 256:(i + 1) * 256] = shade(h, cellM)
        out_ok[j * 256:(j + 1) * 256, i * 256:(i + 1) * 256] = shade(h, cellM, pad)


def comp(rgba):
    a = rgba[..., 3:4] / 255 * RELIEF['alpha']
    return (128 * (1 - a) + rgba[..., :3] * a).astype(np.uint8)


edge = np.zeros(out_dv.shape[:2], bool)
for k in range(nt):
    edge[:, k * 256] = edge[:, k * 256 + 255] = True; edge[k * 256, :] = edge[k * 256 + 255, :] = True
# signed shading as Drone View draws it: + light, - dark
sdv = np.where(out_dv[..., 0] == 255, out_dv[..., 3], -out_dv[..., 3]); sok = np.where(out_ok[..., 0] == 255, out_ok[..., 3], -out_ok[..., 3])
diff = np.abs(sdv - sok)
print('tiles %dx%d at z16 from %d/%d; edge px: mean |shade diff| %.1f of 255, p99 %.0f, max %.0f, share > 25: %.3f; inside: max %.0f' % (
    nt, nt, x0 + t0x, y0 + t0y, diff[edge].mean(), np.percentile(diff[edge], 99), diff[edge].max(), (diff[edge] > 25).mean(), diff[~edge].max()))
img = np.concatenate([comp(out_dv), np.full((nt * 256, 8, 3), 255, np.uint8), comp(out_ok)], axis=1)
Image.fromarray(img, 'RGB').save(PNG, optimize=True)
print('%s %dx%d sha256=%s' % (PNG.rsplit('/', 1)[-1], img.shape[1], img.shape[0], hashlib.sha256(open(PNG, 'rb').read()).hexdigest()))
```

## seam_crop.py

```python
import sys, numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert('RGB'))
half = im.shape[1] // 2 - 4
x, y, r, s = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
a = im[y - r:y + r, x - r:x + r]; b = im[y - r:y + r, half + 8 + x - r:half + 8 + x + r]
out = np.concatenate([a, np.full((2 * r, 4, 3), 255, np.uint8), b], axis=1)
Image.fromarray(out).resize((out.shape[1] * s, out.shape[0] * s), Image.NEAREST).save(sys.argv[2])
import hashlib; print(sys.argv[2].rsplit('/',1)[-1], out.shape[1]*s, out.shape[0]*s, hashlib.sha256(open(sys.argv[2],'rb').read()).hexdigest())
```

## extra.py

```python
import sys, math, numpy as np
d = np.load(sys.argv[1]); H = d['h']; x0 = int(d['x0']); y0 = int(d['y0'])
n = 2 ** 16 * 256.0
def gpx(lat, lon):
    r = math.radians(lat); return (lon + 180) / 360 * n - x0 * 256, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n - y0 * 256
def ll(px, py):
    X = px + x0 * 256; Y = py + y0 * 256
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y / n)))), X / n * 360 - 180
cell = 40075016.686 * math.cos(math.radians(51.347)) / 2 ** 16 / 256
# 1. no data inside the BNG square (corners: Helmert + (2.1 E, 0.43 N), as the build's own transform)
sq = [(51.3039729, 0.8678157), (51.3937769, 0.8734311), (51.3901671, 1.0169631), (51.3003745, 1.0110682)]
sq = [(la + 0.43 / 111254.756, lo + 2.1 / (111320 * math.cos(math.radians(la)))) for la, lo in sq]
P = np.array([gpx(la, lo) for la, lo in sq])
yy, xx = np.mgrid[0:H.shape[0], 0:H.shape[1]]
inside = np.ones(H.shape, bool)
for i in range(4):
    (ax, ay), (bx, by) = P[i], P[(i + 1) % 4]
    inside &= ((bx - ax) * (yy + 0.5 - ay) - (by - ay) * (xx + 0.5 - ax)) <= 0
if inside.mean() > 0.9 or inside.sum() == 0:   # orientation: flip if the test selected the outside
    inside = np.ones(H.shape, bool)
    for i in range(4):
        (ax, ay), (bx, by) = P[i], P[(i + 1) % 4]
        inside &= ((bx - ax) * (yy + 0.5 - ay) - (by - ay) * (xx + 0.5 - ax)) >= 0
nd = inside & ~np.isfinite(H)
print('inside square: %d px (%.1f km2); no data inside: %d px (%.2f km2)' % (inside.sum(), inside.sum() * cell * cell / 1e6, nd.sum(), nd.sum() * cell * cell / 1e6))
from scipy import ndimage
lab, k = ndimage.label(nd)
sizes = ndimage.sum(np.ones_like(lab), lab, range(1, k + 1)) if k else []
order = np.argsort(sizes)[::-1][:6] if k else []
for i in order:
    ys, xs = np.where(lab == i + 1); la, lo = ll(xs.mean(), ys.mean())
    print('  no-data patch %d px (%.3f km2) centred %.5f, %.5f; bbox lat %.5f..%.5f lon %.5f..%.5f' % (
        sizes[i], sizes[i] * cell * cell / 1e6, la, lo, ll(0, ys.max())[0], ll(0, ys.min())[0], ll(xs.min(), 0)[1], ll(xs.max(), 0)[1]))
print('  no-data patches in all:', k, '; those under 100 px:', int((np.array(sizes) < 100).sum()) if k else 0)
# 2. estuary patchwork: profiles across the straight west edge and south edge of the raised block (seapatch picture)
for name, la0, lo0, la1, lo1 in [('west edge', 51.3700, 0.9780, 51.3700, 0.9900), ('south edge', 51.3600, 0.9990, 51.3680, 0.9990), ('south step', 51.3590, 1.0110, 51.3660, 1.0110)]:
    a = np.array(gpx(la0, lo0)); b = np.array(gpx(la1, lo1)); m = int(np.hypot(*(b - a)))
    prof = [H[int(round(a[1] + (b[1] - a[1]) * t / m)), int(round(a[0] + (b[0] - a[0]) * t / m))] for t in range(m)]
    prof = np.array(prof); dd = np.abs(np.diff(prof)); j = int(np.nanargmax(dd))
    la, lo = ll(a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m)
    print('%s: biggest jump %.2f m between neighbouring cells at %.5f, %.5f (%.2f -> %.2f m); either side 30 m: %.2f / %.2f m' % (
        name, dd[j], la, lo, prof[j], prof[j + 1], np.nanmedian(prof[max(0, j - 20):j]), np.nanmedian(prof[j + 1:j + 21])))
# 3. quantisation on the foreshore north of the Graveney wall
X, Y = gpx(51.3480, 0.9500); w = H[int(Y) - 60:int(Y) + 60, int(X) - 200:int(X) + 200]
dx = np.diff(w, axis=1).ravel(); dx = dx[np.isfinite(dx)]
print('foreshore 600x180 m at 51.348, 0.950: height %.2f..%.2f m; neighbour steps: 0 m %.1f %%, +-0.0625 m %.1f %%, larger %.1f %%' % (
    np.nanmin(w), np.nanmax(w), 100 * np.mean(dx == 0), 100 * np.mean(np.abs(dx) == 0.0625), 100 * np.mean(np.abs(dx) > 0.0625)))
```

## affine_model.py

```python
"""V2-L1: how far the relief layer's affine triangles (pilot-lidar.js drawRelief: every z16 tile as a 2x2 mesh) put a
ground point on the phone screen from where perspective (and the satellite picture, drawn by pilot.js drawLevel with up
to 4x4 quads per tile on a phone) puts it. Flat ground, Drone View's camera: F = 0.62 x max(W, H), NEAR = 2 m, 390x844.
Usage: python3 -I affine_model.py <agl> <tilt> <hdg> [N]
"""
import sys, math
import numpy as np

agl, tilt, hdg = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
NREL = int(sys.argv[4]) if len(sys.argv) > 4 else 2
W, Hh = 390, 844; F = 0.62 * max(W, Hh); NEAR = 2.0
lat0, lon0 = 51.3397411, 0.9387812                  # the sheet's Cleve Hill site
KX, KY = 111320 * math.cos(math.radians(lat0)), 111254.756
sd = agl / math.tan(math.radians(tilt))             # DV_CAM: the camera stands sd back from the target, looking at it
a = math.radians(hdg); p = math.radians(tilt)
cx, cy, cz = -math.sin(a) * sd, -math.cos(a) * sd, agl
fw = np.array([math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), -math.sin(p)])
r = np.array([math.cos(a), -math.sin(a), 0.0])
up = np.cross(r, fw)


def proj(X, Y, Z=0.0):
    v = np.stack([X - cx, Y - cy, np.broadcast_to(Z - cz, np.shape(X))], -1)
    d = v @ fw; x = v @ r; y = v @ up
    with np.errstate(all='ignore'):
        return W / 2 + x * F / d, Hh / 2 - y * F / d, d


def tile_of(lat, lon, z):
    n = 2 ** z; rr = math.radians(lat)
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(rr) + 1 / math.cos(rr)) / math.pi) / 2 * n


def tile_ll(x, y, z):
    n = 2 ** z
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n)))), x / n * 360 - 180


def local(lat, lon):
    return (lon - lon0) * KX, (lat - lat0) * KY


z = 16
clat, clon = lat0 + cy / KY, lon0 + cx / KX
tx, ty = tile_of(clat, clon, z)
tiles = [(int(tx) + i, int(ty) + j) for j in (-1, 0, 1) for i in (-1, 0, 1)]
ah = [(int(tx + math.sin(a) * s), int(ty - math.cos(a) * s)) for s in (1, 2)]
tiles += [t for t in ah if t not in tiles]
errs, dropped_px, drawn_px = [], 0, 0
for (x, y) in tiles:
    corners = {}
    for j in range(NREL + 1):
        for i in range(NREL + 1):
            la, lo = tile_ll(x + i / NREL, y + j / NREL, z); corners[(i, j)] = local(la, lo)
    for j in range(NREL):
        for i in range(NREL):
            q = [corners[(i, j)], corners[(i + 1, j)], corners[(i + 1, j + 1)], corners[(i, j + 1)]]
            P = [proj(np.array(c[0]), np.array(c[1])) for c in q]
            # dense sample of the quad on the ground
            s = np.linspace(0.02, 0.98, 25); U, V = np.meshgrid(s, s)
            gx = q[0][0] + (q[1][0] - q[0][0]) * U + (q[3][0] - q[0][0]) * V
            gy = q[0][1] + (q[1][1] - q[0][1]) * U + (q[3][1] - q[0][1]) * V
            sx, sy, sdp = proj(gx, gy)
            vis = (sdp > NEAR) & (sx > 0) & (sx < W) & (sy > 0) & (sy < Hh)
            if any(pp[2] < NEAR for pp in P):          # drawRelief: v.project gives null -> the whole quad is skipped
                dropped_px += int(vis.sum()); continue
            drawn_px += int(vis.sum())
            # two triangles a0 a1 a2 and a0 a2 a3, affine in (U, V)
            for tri, m in (((0, 1, 2), U >= V), ((0, 2, 3), U < V)):
                (x0_, y0_), (x1_, y1_), (x2_, y2_) = [(P[k][0], P[k][1]) for k in tri]
                uv = {0: (0, 0), 1: (1, 0), 2: (1, 1), 3: (0, 1)}
                (u0, v0), (u1, v1), (u2, v2) = [uv[k] for k in tri]
                A = np.array([[u0, v0, 1], [u1, v1, 1], [u2, v2, 1]], float)
                ax_ = np.linalg.solve(A, [x0_, x1_, x2_]); ay_ = np.linalg.solve(A, [y0_, y1_, y2_])
                axx = ax_[0] * U + ax_[1] * V + ax_[2]; ayy = ay_[0] * U + ay_[1] * V + ay_[2]
                e = np.hypot(axx - sx, ayy - sy)[m & vis]
                # ground metres: the screen error over the local screen scale (px per metre at that point)
                if e.size:
                    dsx, dsy, _ = proj(gx + 1.0, gy); dsx2, dsy2, _ = proj(gx, gy + 1.0)
                    ppm = np.sqrt(np.abs((dsx - sx) * (dsy2 - sy) - (dsy - sy) * (dsx2 - sx)))[m & vis]
                    errs.append(np.stack([e, e / np.maximum(ppm, 1e-6)], -1))
E = np.concatenate(errs) if errs else np.zeros((0, 2))
print('pose %g m tilt %g hdg %g, relief mesh %dx%d per z16 tile: drawn samples %d, samples in skipped quads %d (%.0f%% of the visible ring)' % (
    agl, tilt, hdg, NREL, NREL, drawn_px, dropped_px, 100 * dropped_px / max(1, drawn_px + dropped_px)))
if E.size:
    print('  screen error px: median %.1f p90 %.1f max %.1f | ground error m: median %.1f p90 %.1f max %.1f' % (
        np.median(E[:, 0]), np.percentile(E[:, 0], 90), E[:, 0].max(), np.median(E[:, 1]), np.percentile(E[:, 1], 90), E[:, 1].max()))
```

## Commands used (09:40Z to 10:00Z)

```sh
T=drone-view/lidar/terrain/TR06/202612070105-47726047913/tr06      # Ventusltd/drone-view at 1c6697e317c1
M=/home/claude/src/globalgrid2050/energy-transition-simulator/202609282123/mod   # GridAtlas files (ODbL footprints, lidar-onsite, ac-trenches)
python3 -I decode.py $T out
python3 -I hist.py out/z16.npz
python3 -I render.py out $M/substations-footprints.odbl.json png
V2L1_DETAILS='[["sub",51.3385,0.9405,300,-1,8,3],["seawall",51.3461,0.9388,300,-3,8,3],["band",51.315,0.9434,700,0,40,3],["rightstep",51.3367,1.0025,500,-1,40,3],["seapatch",51.368,0.995,900,-3,1,3],["cyan",51.3509,0.8979,600,-3.5,3,3]]' python3 -I render.py out $M/substations-footprints.odbl.json png
python3 -I profiles.py out/z16.npz 0.905,0.915,0.925,0.935,0.945,0.955,0.965,0.975,0.985,0.995
python3 -I xcorr_onsite.py out/z16.npz $M/lidar-onsite/repd6502.json 2.1 0.43     # and 0 0 / 3.1 0.43 / 2.1 1.43 as method checks
python3 -I fp_register.py out/z16.npz $M/substations-footprints.odbl.json png/v2l1-platform-4x-z16.png 1810,5558,5559,5560,5561,5562
python3 -I tracks.py out/z16.npz $M/ac-trenches-6502.json png/v2l1-solarpark-tracks-z16.png
python3 -I relief_tiles.py out/z16.npz png/v2l1-relief-as-drawn-seawall-z16.png 51.3455 0.95 3
python3 -I relief_tiles.py out/z16.npz png/v2l1-relief-as-drawn-clevehill-z16.png 51.3355 0.9435 3
python3 -I seam_crop.py png/v2l1-relief-as-drawn-clevehill-z16.png png/v2l1-relief-seam-closeup.png 256 256 64 4
python3 -I extra.py out/z16.npz
for p in "150 45" "233 12" "200 35" "500 35" "100 20"; do python3 -I affine_model.py $p 30 2; done    # and with 4 and 8
```
