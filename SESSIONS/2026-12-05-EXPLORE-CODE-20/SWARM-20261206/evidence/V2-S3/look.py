"""V2-S3 by-eye sheets: radar water estimate and EA flood zones over the same box's Sentinel-2 true colour (500 x 500, BNG
10 m grid), with a 1 km grid. Zones go from WGS84 to BNG with pyproj's best available operation (as the build does)."""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw
from pyproj.transformer import TransformerGroup
D, OUT = sys.argv[1], sys.argv[2]
g = TransformerGroup('EPSG:4326', 'EPSG:27700', always_xy=True)
to_bng = next(t for t in g.transformers if all(math.isfinite(v) for v in t.transform(-0.1, 51.5)))
def polys_of(geom):
    t = geom.get('type')
    if t == 'Polygon': return [geom['coordinates']]
    if t == 'MultiPolygon': return list(geom['coordinates'])
    if t == 'GeometryCollection': return [p for gg in geom.get('geometries', []) for p in polys_of(gg)]
    return []
report = {}
for site, s2name in (('repd-6502', 's2-20261123.png'), ('repd-6557', 's2-20261203.png')):
    m = json.load(open(os.path.join(D, site, 'manifest.json')))
    b = m['box']['bounds_bng']
    s2 = Image.open(os.path.join(D, site, 's2', s2name)).convert('RGBA')
    wat = Image.open(os.path.join(D, site, 's1', 'water-estimate-20261206.png')).convert('RGBA')
    wa = np.array(wat); wet = wa[:, :, 3] > 0
    # brighten the dark December true colour for the eye only
    base = np.array(s2).astype(float); base[:, :, :3] = np.clip(base[:, :, :3] * 1.8, 0, 255); base = Image.fromarray(base.astype('uint8'))
    def grid(img):
        d = ImageDraw.Draw(img)
        for k in range(0, 501, 100):
            d.line([(k, 0), (k, 500)], fill=(255, 255, 255, 90)); d.line([(0, k), (500, k)], fill=(255, 255, 255, 90))
        return img
    # 1. water over true colour
    w = base.copy(); ov = Image.new('RGBA', (500, 500), (0, 0, 0, 0)); ov.paste(Image.new('RGBA', (500, 500), (40, 140, 255, 200)), mask=Image.fromarray((wet * 255).astype('uint8')))
    w = Image.alpha_composite(w, ov); grid(w)
    # 2. zones over true colour: fill only (the EA's grid chunks), zone 2 then zone 3
    fc = json.load(open(os.path.join(D, site, 'flood', 'flood-zones.geojson')))
    za = np.zeros((500, 500), 'uint8')
    counts = {}
    for z, val in (('FZ2', 120), ('FZ3', 250)):   # each polygon on its own mask (exterior minus its holes), laid over what is there: a hole never erases another feature
        for f in fc['features']:
            if (f.get('properties') or {}).get('flood_zone') != z: continue
            ps = polys_of(f['geometry']); counts[z] = counts.get(z, 0) + 1
            for poly in ps:
                mk = Image.new('L', (500, 500), 0); dm = ImageDraw.Draw(mk)
                for i, ring in enumerate(poly):
                    pts = []
                    for lon, lat in ring:
                        e, n = to_bng.transform(lon, lat); pts.append(((e - b[0]) / 10.0, (b[3] - n) / 10.0))
                    if len(pts) >= 3: dm.polygon(pts, fill=(255 if i == 0 else 0))
                za = np.where(np.array(mk) > 0, val, za).astype('uint8')
    zov = np.zeros((500, 500, 4), 'uint8'); zov[za == 250] = (47, 111, 214, 140); zov[za == 120] = (156, 200, 240, 120)
    zimg = Image.alpha_composite(base.copy(), Image.fromarray(zov)); grid(zimg)
    sheet = Image.new('RGBA', (1510, 500), (0, 0, 0, 255)); sheet.paste(grid(base.copy()), (0, 0)); sheet.paste(w, (505, 0)); sheet.paste(zimg, (1010, 0))
    sheet.convert('RGB').save(os.path.join(OUT, site + '-sheet.png'))
    report[site] = {'wet_cells': int(wet.sum()), 'wet_share': round(float(wet.mean()), 4), 'manifest_share': m['sentinel1']['water']['share_radar_dark'],
                    'fz3_ha': round(float((za == 250).sum()) * 0.01, 1), 'fz2_ha': round(float((za == 120).sum()) * 0.01, 1), 'features_by_zone': counts,
                    'geometry_types': sorted({f['geometry']['type'] for f in fc['features']})}
print(json.dumps(report, indent=1))
