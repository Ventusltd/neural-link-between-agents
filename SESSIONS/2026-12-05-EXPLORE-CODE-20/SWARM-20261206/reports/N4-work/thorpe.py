"""N4 diagnosis: the wavy conductor shapes at the Thorpe Marsh compound (recording C, 48.6 s). Which layer draws them?
Counts the release's short mapped segments at the compound, which pilot-lines3d.js v1 (live, 1b975ca) :99-112 droops by
the full class sag (span^2 / 8a: 400 kV 10.8 m, 275 kV 10.3 m) whatever the segment's length."""
import json, math, sys
GA = '/home/claude/gridatlas/atlas/releases/202608300453-atlas-v9/data/'
def hav(la1, lo1, la2, lo2):
    p = math.pi / 180
    x = math.sin((la2 - la1) * p / 2) ** 2 + math.cos(la1 * p) * math.cos(la2 * p) * math.sin((lo2 - lo1) * p / 2) ** 2
    return 2 * 6378137.0 * math.asin(math.sqrt(x))
subs = json.load(open(GA + 'grid_substations.geojson'))['features']
name = sys.argv[1] if len(sys.argv) > 1 else 'Thorpe Marsh Substation'
R = float(sys.argv[2]) if len(sys.argv) > 2 else 400
for i, f in enumerate(subs):
    if (f['properties'].get('name') or '') != name: continue
    lo, la = f['geometry']['coordinates'][:2]
    print('SUB', i, name, f['properties'].get('voltage'), la, lo)
    for k, sag, span in (('400', 10.8, 360), ('275', 10.32, 340), ('132', 8.9, 280)):
        fs = json.load(open(GA + 'grid_%skv.geojson' % k))['features']
        segs = []
        for fi, g in enumerate(fs):
            geo = g['geometry']
            for c in ([geo['coordinates']] if geo['type'] == 'LineString' else geo['coordinates']):
                for a, b in zip(c, c[1:]):
                    if hav(la, lo, a[1], a[0]) <= R or hav(la, lo, b[1], b[0]) <= R:
                        segs.append((hav(a[1], a[0], b[1], b[0]), fi))
        ls = sorted(s[0] for s in segs)
        if not ls: print(' ', k, 'none'); continue
        short = [x for x in ls if x < 120]
        print(' ', k, 'kV: segments touching', int(R), 'm of the point:', len(ls), '| shorter than 120 m:', len(short), '| shorter than 60 m:', len([x for x in ls if x < 60]),
              '| median %.0f m' % ls[len(ls) // 2], '| sections', len(set(s[1] for s in segs)),
              '| class sag drawn on each: %.1f m (a %d m span)' % (sag, span))
        print('     lengths m:', [round(x) for x in ls[:40]])
