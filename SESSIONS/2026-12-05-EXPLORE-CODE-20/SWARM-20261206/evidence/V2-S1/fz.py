"""Per-feature pixel extent and area of the flood-zone GeoJSON on the box grid. Usage: python3 -I fz.py SITE_DIR"""
import json, sys
import numpy as np
sd = sys.argv[1]
m = json.load(open(sd + '/manifest.json'))
g = json.load(open(sd + '/flood/flood-zones.geojson'))
poly = m['box']['polygon_wgs84']
src = np.array([[x, y, 1.0] for x, y in poly[:4]]); dst = np.array([[0, 500], [500, 500], [500, 0], [0, 0]], float)
coef, *_ = np.linalg.lstsq(src, dst, rcond=None)
def area(ring):
    p = np.array([np.array([x, y, 1.0]) @ coef for x, y in ring])
    return 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) - np.dot(p[:, 1], np.roll(p[:, 0], 1))), p
tot = {}
for i, f in enumerate(g['features']):
    geom = f['geometry']; pr = f.get('properties') or {}
    parts = geom.get('geometries') if geom['type'] == 'GeometryCollection' else [geom]
    polys = [p['coordinates'] for p in parts if p['type'] == 'Polygon'] + [q for p in parts if p['type'] == 'MultiPolygon' for q in p['coordinates']]
    a_out = a_hole = 0; xs = []; ys = []; nr = 0
    for pg in polys:
        for k, ring in enumerate(pg):
            a, p = area(ring); nr += 1
            xs += list(p[:, 0]); ys += list(p[:, 1])
            if k == 0: a_out += a
            else: a_hole += a
    net_ha = (a_out - a_hole) * 100 / 10000   # 1 px = 100 m2
    tot[pr.get('flood_zone')] = tot.get(pr.get('flood_zone'), 0) + net_ha
    if i < 12 or net_ha > 20:
        print(i, geom['type'], pr.get('flood_zone'), pr.get('flood_source'), pr.get('origin'), 'rings', nr, 'bbox px', [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))], 'net ha', round(net_ha, 1))
print('total ha by zone (net, inside box)', {k: round(v, 1) for k, v in tot.items()}, 'box = 2500 ha')
print('collections', set((f.get('properties') or {}).get('collection') for f in g['features']))
