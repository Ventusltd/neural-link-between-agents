"""Measure and compose the site-imagery pictures for a by-eye check (V2-S1). Reads only; writes to OUT.
Usage: python3 -I look.py GEN_DIR OUT_DIR
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

GEN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.load_default()


def load(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(np.int32)


def affine_from_corners(poly, size):
    # corners SW, SE, NE, NW (siteimg/geo.py site_box) -> pixel (0,size),(size,size),(size,0),(0,0)
    src = np.array([[x, y, 1.0] for x, y in poly[:4]])
    dst = np.array([[0, size], [size, size], [size, 0], [0, 0]], dtype=float)
    coef, *_ = np.linalg.lstsq(src, dst, rcond=None)
    resid = np.abs(src @ coef - dst).max()
    return coef, resid


def to_px(coef, lon, lat):
    v = np.array([lon, lat, 1.0]) @ coef
    return float(v[0]), float(v[1])


def grid(draw, size, step=100, colour=(255, 255, 255, 90)):
    for k in range(step, size, step):
        draw.line([(k, 0), (k, size)], fill=colour, width=1)
        draw.line([(0, k), (size, k)], fill=colour, width=1)


def label(img, text):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, 14], fill=(0, 0, 0, 200))
    d.text((3, 2), text, fill=(255, 255, 255, 255), font=FONT)
    return img


def over(base, top):
    b = Image.fromarray(base.astype(np.uint8), 'RGBA')
    t = Image.fromarray(top.astype(np.uint8), 'RGBA')
    return Image.alpha_composite(b, t)


def merc(lon, lat, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


report = {}
for sid in sorted(d for d in os.listdir(GEN) if os.path.isfile(os.path.join(GEN, d, 'manifest.json'))):
    sd = os.path.join(GEN, sid)
    m = json.load(open(os.path.join(sd, 'manifest.json')))
    box = m['box']
    size = round((box['bounds_bng'][2] - box['bounds_bng'][0]) / 10)
    coef, resid = affine_from_corners(box['polygon_wgs84'], size)
    r = report.setdefault(sid, {'affine_resid_px': round(float(resid), 4), 'pngs': {}})
    views = {v['id']: v for v in m['views']}
    # 1. statistics of every box picture
    for rel in sorted(m['files']):
        if not rel.endswith('.png') or rel.startswith('tiles/'):
            continue
        a = load(os.path.join(sd, rel))
        alpha = a[..., 3]
        valid = alpha > 0
        rgb = a[..., :3][valid]
        st = {'shape': list(a.shape[:2]), 'alpha0_share': round(float((~valid).mean()), 4)}
        if rel.startswith('s2/s2-') or rel.startswith('s1/radar'):
            st['mean_rgb'] = [round(float(x), 1) for x in rgb.mean(axis=0)] if rgb.size else None
            st['p2_p98'] = [int(np.percentile(rgb, 2)), int(np.percentile(rgb, 98))] if rgb.size else None
            st['sat255_share'] = round(float((rgb >= 255).any(axis=1).mean()), 4) if rgb.size else None
            st['black_share'] = round(float((rgb <= 5).all(axis=1).mean()), 4) if rgb.size else None
            # bright and neutral (a cloud or haze test by eye's proxy): all channels > 170 and spread < 30
            br = (rgb.min(axis=1) > 170) & (rgb.max(axis=1) - rgb.min(axis=1) < 30)
            st['bright_neutral_share'] = round(float(br.mean()), 4) if rgb.size else None
        if rel.startswith('s2/change-'):
            orange = valid & (a[..., 0] == 230) & (a[..., 1] == 97) & (a[..., 2] == 1)
            green = valid & (a[..., 0] == 26) & (a[..., 1] == 152) & (a[..., 2] == 80)
            stats = m['sentinel2'].get('change') or {}
            n = stats.get('valid_cells') or 0
            st.update({'orange_px': int(orange.sum()), 'orange_strong_px': int((orange & (alpha >= 146)).sum()),
                       'green_px': int(green.sum()), 'green_strong_px': int((green & (alpha >= 146)).sum()),
                       'other_px': int((valid & ~orange & ~green).sum()), 'valid_cells_recorded': n,
                       'fell_strongly_measured': round(int((orange & (alpha >= 146)).sum()) / n, 4) if n else None,
                       'fell_strongly_recorded': stats.get('share_fell_strongly'),
                       'rose_strongly_measured': round(int((green & (alpha >= 146)).sum()) / n, 4) if n else None,
                       'rose_strongly_recorded': stats.get('share_rose_strongly')})
        if rel.startswith('s1/water'):
            blue = valid & (a[..., 0] == 40) & (a[..., 1] == 140) & (a[..., 2] == 255)
            w = (m.get('sentinel1') or {}).get('water') or {}
            st.update({'blue_px': int(blue.sum()), 'valid_cells_recorded': w.get('valid_cells'),
                       'dark_measured': round(int(blue.sum()) / w['valid_cells'], 4) if w.get('valid_cells') else None,
                       'dark_recorded': w.get('share_radar_dark')})
        r['pngs'][rel] = st
    # 2. compositions
    s2s = sorted(rel for rel in m['files'] if rel.startswith('s2/s2-'))
    anchors = [(a['easting'], a['northing'], a['role']) for a in box.get('anchors', [])]

    def mark(img):
        d = ImageDraw.Draw(img)
        grid(d, size)
        for e, n, role in anchors:
            x, y = (e - box['bounds_bng'][0]) / 10, (box['bounds_bng'][3] - n) / 10
            d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(255, 0, 255, 255), width=2)
        return img
    tiles = []
    for rel in s2s:
        im = mark(Image.open(os.path.join(sd, rel)).convert('RGBA'))
        date = rel[6:14]
        tiles.append(label(im, '%s %s  1 km grid; magenta = anchors' % (sid, date)))
    W = len(tiles) * (size + 4)
    sheet = Image.new('RGBA', (W, size), (40, 40, 40, 255))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * (size + 4), 0))
    sheet.save(os.path.join(OUT, '%s-truecolour.png' % sid))
    ch = [rel for rel in m['files'] if rel.startswith('s2/change-')]
    if ch:
        rel = ch[0]
        new = 's2/s2-%s.png' % rel.split('-')[2][:8]
        old = 's2/s2-%s.png' % rel.split('-')[1]
        cimg = load(os.path.join(sd, rel))
        base = load(os.path.join(sd, new))
        a = label(mark(over(base, cimg)), '%s change %s over newest' % (sid, rel[10:27]))
        b = label(mark(Image.fromarray(np.where(cimg[..., 3:4] > 0, cimg, np.array([255, 255, 255, 255])).astype(np.uint8), 'RGBA')),
                  'change alone on white (orange fell, green rose)')
        c = label(mark(Image.open(os.path.join(sd, old)).convert('RGBA')), 'earlier %s' % old[6:14])
        sh = Image.new('RGBA', (3 * size + 8, size), (40, 40, 40, 255))
        for i, t in enumerate((c, a, b)):
            sh.paste(t, (i * (size + 4), 0))
        sh.save(os.path.join(OUT, '%s-change.png' % sid))
    rad = [rel for rel in m['files'] if rel.startswith('s1/radar-')]
    wat = [rel for rel in m['files'] if rel.startswith('s1/water-')]
    if rad and wat:
        rimg = load(os.path.join(sd, rad[0]))
        wimg = load(os.path.join(sd, wat[0]))
        a = label(mark(Image.fromarray(rimg.astype(np.uint8), 'RGBA')), '%s radar VV %s' % (sid, rad[0][9:17]))
        b = label(mark(over(rimg, wimg)), 'water estimate (blue) over radar')
        nb = load(os.path.join(sd, s2s[-1] if False else 's2/s2-%s.png' % sorted(x[6:14] for x in s2s)[-1]))
        c = label(mark(over(nb, wimg)), 'water estimate over newest true colour')
        sh = Image.new('RGBA', (3 * size + 8, size), (40, 40, 40, 255))
        for i, t in enumerate((a, b, c)):
            sh.paste(t, (i * (size + 4), 0))
        sh.save(os.path.join(OUT, '%s-radar.png' % sid))
    fz = os.path.join(sd, 'flood', 'flood-zones.geojson')
    if os.path.exists(fz):
        g = json.load(open(fz))
        newest = 's2/s2-%s.png' % sorted(x[6:14] for x in s2s)[-1]
        base = Image.open(os.path.join(sd, newest)).convert('RGBA')
        layer = Image.new('RGBA', base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        zones, out_of_box = {}, 0
        allx, ally = [], []
        for f in g['features']:
            props = f.get('properties') or {}
            z = str(props.get('flood_zone') or props.get('flood_zone_type') or props.get('type') or props.get('layer') or '?')
            zones[z] = zones.get(z, 0) + 1
            geom = f.get('geometry') or {}
            parts = geom.get('geometries') if geom.get('type') == 'GeometryCollection' else [geom]
            polys = [p['coordinates'] for p in parts if p.get('type') == 'Polygon'] + [q for p in parts if p.get('type') == 'MultiPolygon' for q in p['coordinates']]
            colour = (0, 120, 255, 90) if '3' in z else (0, 220, 255, 70)
            for poly in polys:
                for k, ring in enumerate(poly):
                    pts = [to_px(coef, x, y) for x, y in ring]
                    allx += [p[0] for p in pts]; ally += [p[1] for p in pts]
                    if k == 0:
                        d.polygon(pts, fill=colour, outline=(255, 255, 255, 200))
                    else:
                        d.polygon(pts, fill=(0, 0, 0, 0), outline=(255, 255, 0, 200))
        r['flood'] = {'features': len(g['features']), 'zones': zones,
                      'px_extent': [round(min(allx), 1), round(min(ally), 1), round(max(allx), 1), round(max(ally), 1)] if allx else None,
                      'property_keys': sorted({k for f in g['features'] for k in (f.get('properties') or {})})[:20]}
        img = label(mark(Image.alpha_composite(base, layer)), '%s EA flood zones over %s' % (sid, newest[6:14]))
        img.save(os.path.join(OUT, '%s-flood.png' % sid))
    # 3. tile mosaic of the newest scene at z13 and z14 with the box outline
    for zz in ('13', '14'):
        tdirs = sorted({rel.split('/')[1] for rel in m['files'] if rel.startswith('tiles/')})
        for td in tdirs:
            ts = [rel for rel in m['files'] if rel.startswith('tiles/%s/%s/' % (td, zz))]
            if not ts:
                continue
            xy = [tuple(int(k) for k in rel[:-4].split('/')[-2:]) for rel in ts]
            x0, x1 = min(p[0] for p in xy), max(p[0] for p in xy)
            y0, y1 = min(p[1] for p in xy), max(p[1] for p in xy)
            mos = Image.new('RGBA', ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256), (60, 0, 60, 255))
            for rel, (x, y) in zip(ts, xy):
                mos.alpha_composite(Image.open(os.path.join(sd, rel)).convert('RGBA'), ((x - x0) * 256, (y - y0) * 256))
            d = ImageDraw.Draw(mos)
            pts = [((merc(lon, lat, int(zz))[0] - x0) * 256, (merc(lon, lat, int(zz))[1] - y0) * 256) for lon, lat in box['polygon_wgs84']]
            d.line(pts, fill=(255, 0, 255, 255), width=2)
            for x in range(x1 - x0 + 2):
                d.line([(x * 256, 0), (x * 256, mos.height)], fill=(255, 255, 0, 120))
            for y in range(y1 - y0 + 2):
                d.line([(0, y * 256), (mos.width, y * 256)], fill=(255, 255, 0, 120))
            if mos.width > 1100:
                mos = mos.resize((mos.width // 2, mos.height // 2))
            label(mos, '%s %s z%s tiles (%d), magenta = box, yellow = tile edges, purple = no tile' % (sid, td, zz, len(ts))).save(
                os.path.join(OUT, '%s-tiles-%s-z%s.png' % (sid, td, zz)))
            r.setdefault('tiles', {})['%s z%s' % (td, zz)] = len(ts)
    r['tile_counts'] = {}
    for rel in m['files']:
        if rel.startswith('tiles/'):
            k = '/'.join(rel.split('/')[1:3])
            r['tile_counts'][k] = r['tile_counts'].get(k, 0) + 1
print(json.dumps(report, indent=1))
