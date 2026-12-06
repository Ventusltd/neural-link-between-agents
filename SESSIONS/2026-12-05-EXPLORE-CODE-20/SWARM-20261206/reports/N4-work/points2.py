"""N4: the points release with the landing taken from the release's own line file (an end vertex the release moved
onto a substation point is where the line lands: no marker at the row's own end point). Read only."""
import json, math, subprocess, collections, sys
sys.path.insert(0, '/tmp/vk/build/N4/work')
LP = '/tmp/vk/build/WP39/ga/data/line-points/202612061900/'
GG = '/home/claude/globalgrid2050'; REF = 'bec6cdd6af5aa0fa7a8c7abaf3a1f57dfbe851bc'
GA = '/home/claude/gridatlas'; GREF = '98b5004c5eda9f2ed915fb6fca4b9bbcaa426ca5'
SIM = '/home/claude/src/globalgrid2050'; SREF = '9a12d0e24526a90dc1c75ac7d372c95e58d0c8ad'
UNDER = ('underground', 'underwater', 'subsea', 'submarine', 'tunnel')
def show(repo, ref, path): return json.loads(subprocess.run(['git', '-C', repo, 'show', ref + ':' + path], check=True, capture_output=True, text=True).stdout)
def flat(a, b):
    x = (b[1] - a[1]) * math.cos((a[0] + b[0]) * 0.5 * math.pi / 180) * 111320
    return math.hypot(x, (b[0] - a[0]) * 111320)
subs = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson')['features']
SP = [(f['geometry']['coordinates'][1], f['geometry']['coordinates'][0], f['properties'].get('name') or '') for f in subs]
ON = {(round(a, 5), round(b, 5)) for a, b, _ in SP}
fp = show(SIM, SREF, 'energy-transition-simulator/202609282123/mod/substations-footprints.odbl.json')['f']
rings = []
for i, how, ring in fp:
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]; rings.append((min(ys), max(ys), min(xs), max(xs), ring))
cell = collections.defaultdict(list)
for r in rings:
    for a in range(math.floor(r[0] * 50), math.floor(r[1] * 50) + 1):
        for b in range(math.floor(r[2] * 50), math.floor(r[3] * 50) + 1): cell[(a, b)].append(r)
def in_ring(la, lo, R):
    c = False; n = len(R); j = n - 1
    for i in range(n):
        xi, yi = R[i]; xj, yj = R[j]
        if (yi > la) != (yj > la) and lo < (xj - xi) * (la - yi) / (yj - yi) + xi: c = not c
        j = i
    return c
def fenced(la, lo):
    for r in cell.get((math.floor(la * 50), math.floor(lo * 50)), ()):
        if r[0] <= la <= r[1] and r[2] <= lo <= r[3] and in_ring(la, lo, r[4]): return True
    return False
def plan(sections, fence):
    tw, pairs, plant_tw = {}, set(), set()
    for s in sections:
        p = s['pts']; n = len(p); prev = anchor = None
        for i, (la, lo) in enumerate(p):
            key = (round(la, 5), round(lo, 5))
            if i in (0, n - 1) and ((s['ends'] & (1 if i == 0 else 2)) or key in ON): prev, anchor = None, (la, lo); continue
            if anchor and flat(anchor, (la, lo)) < 60: continue
            if fence and fenced(la, lo): prev, anchor = None, (la, lo); continue
            tw[key] = max(tw.get(key, 0), int(s['kind']))
            if s['plant']: plant_tw.add(key)
            if prev and prev != key: pairs.add(tuple(sorted((prev, key))))
            prev, anchor = key, (la, lo)
    return tw, pairs, plant_tw
secs = []; moved = collections.Counter()
for k in ('400', '275', '132', '66'):
    d = json.load(open(LP + 'grid_%skv.points.json' % k))
    v7 = show(GG, REF, 'repd_grid_atlasv7/data/grid_%skv.geojson' % k)['features']
    v9 = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_%skv.geojson' % k)['features']
    for r in d['rows']:
        if r[1] == 'unknown': continue
        pr = v7[r[0]]['properties'] or {}
        loc, tun = str(pr.get('location') or '').lower(), str(pr.get('tunnel') or '').lower()
        if not (pr.get('power') == 'line' and loc not in UNDER and tun in ('', 'no')): continue
        lo = la = 0; pts = []
        for i in range(1, len(r), 2):
            lo += r[i]; la += r[i + 1]; pts.append((la / 1e7, lo / 1e7))
        c = v9[r[0]]['geometry']['coordinates']; ends = 0
        # the release's own end vertex sits on a substation point (it was moved there, or mapped there): the line lands
        for bit, i in ((1, 0), (2, len(c) - 1)):
            if (round(c[i][1], 5), round(c[i][0], 5)) in ON: ends |= bit; moved[k] += 1
        secs.append({'kind': k, 'plant': bool(str(pr.get('line') or '').strip()), 'pts': pts, 'ends': ends})
out = {'ends_on_substation_points': dict(moved)}
def inwin(tw, name):
    la, lo = next((a, b) for a, b, n in SP if n == name); dla = 5000 / 111320; dlo = 5000 / (111320 * math.cos(la * math.pi / 180))
    return dict(collections.Counter(str(v) for kk, v in tw.items() if abs(kk[0] - la) <= dla and abs(kk[1] - lo) <= dlo))
for name, S, fence in (('e_landing_from_release', secs, False), ('f_landing_and_outline', secs, True), ('g_landing_no_plant', [s for s in secs if not s['plant']], False), ('h_landing_no_plant_outline', [s for s in secs if not s['plant']], True)):
    tw, pairs, pl = plan(S, fence)
    out[name] = {'towers': len(tw), 'by': dict(collections.Counter(str(v) for v in tw.values())), 'spans': len(pairs), 'on_plant_sections': len(pl), 'Abham': inwin(tw, 'Abham Substation'), 'Thorpe Marsh': inwin(tw, 'Thorpe Marsh Substation')}
    print(name, out[name])
print(out['ends_on_substation_points'])
json.dump(out, open('/tmp/vk/build/N4/work/points2.json', 'w'), indent=1)
