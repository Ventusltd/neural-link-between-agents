"""N4 measurement: WP15B's 'nodes' test is per section (v9 vertex i on v7 node i for EVERY i). How many seen sections
fail it only because the release snapped an END vertex (to a substation point), with every interior vertex still on
the source way's own node? Reads the same pinned sources as pilot_lines3d_place.py (read only)."""
import json, math, subprocess, sys, collections
GG = '/home/claude/globalgrid2050'; REF = 'bec6cdd6af5aa0fa7a8c7abaf3a1f57dfbe851bc'
GA = '/home/claude/gridatlas'; GREF = '98b5004c5eda9f2ed915fb6fca4b9bbcaa426ca5'
TOL = 1e-5
UNDER = ('underground', 'underwater', 'subsea', 'submarine', 'tunnel')
def show(repo, ref, path):
    return json.loads(subprocess.run(['git', '-C', repo, 'show', ref + ':' + path], check=True, capture_output=True, text=True).stdout)['features']
def parts(g): return [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []
subs = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson')
SUBSET = set((round(f['geometry']['coordinates'][0], 7), round(f['geometry']['coordinates'][1], 7)) for f in subs if f.get('geometry') and f['geometry']['type'] == 'Point')
out = {}
for k in ('66', '132', '275', '400'):
    v7 = show(GG, REF, 'repd_grid_atlasv7/data/grid_%skv.geojson' % k)
    v9 = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_%skv.geojson' % k)
    assert len(v7) == len(v9)
    c = collections.Counter(); pts = collections.Counter()
    for a, b in zip(v7, v9):
        pr = a['properties'] or {}
        loc = str(pr.get('location') or '').lower(); tun = str(pr.get('tunnel') or '').lower()
        seen = pr.get('power') == 'line' and loc not in UNDER and tun in ('', 'no')
        if not seen: continue
        c['seen'] += 1
        pa, pb = parts(a['geometry']), parts(b['geometry'])
        if len(pa) != len(pb) or any(len(x) != len(y) for x, y in zip(pa, pb)):
            c['count_differs'] += 1; pts['count_differs'] += sum(len(y) for y in pb); continue
        ok_all = True; ok_inner = True; ends_off = 0; ends_on_sub = 0; n = 0; n_ok = 0
        for x, y in zip(pa, pb):
            for i in range(len(y)):
                n += 1
                m = abs(x[i][0] - y[i][0]) <= TOL and abs(x[i][1] - y[i][1]) <= TOL
                if m: n_ok += 1; continue
                ok_all = False
                if i == 0 or i == len(y) - 1:
                    ends_off += 1
                    if (round(y[i][0], 7), round(y[i][1], 7)) in SUBSET: ends_on_sub += 1
                else: ok_inner = False
        if ok_all: c['all_on_nodes'] += 1; pts['all_on_nodes'] += n
        elif ok_inner:
            c['only_ends_off'] += 1; pts['only_ends_off_pts_on_nodes'] += n_ok; pts['only_ends_off_ends'] += ends_off; pts['ends_exactly_on_a_substation_point'] += ends_on_sub
        else: c['interior_off'] += 1; pts['interior_off'] += n
    out[k] = {'sections': dict(c), 'points': dict(pts)}
    print(k, json.dumps(out[k]))
json.dump(out, open('/tmp/vk/build/N4/work/ends.json', 'w'), indent=1)
