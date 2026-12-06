"""N4: the WP39 line-points release (gridatlas.line-points.v1, draft PR #173) through the pylon plan's rules.
How many markers nationwide and round Abham when sections come from that release and PILOT.seen filters them,
(a) as the release lists them (busbars and bays included: neither side release carries the line=* tag),
(b) with points inside a mapped substation outline dropped (the outline file pilot-pylons.js streams),
(c) with plant excluded by tag (the N4 hunk's index).  Read only."""
import json, math, subprocess, collections, sys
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
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
    rings.append((min(ys), max(ys), min(xs), max(xs), ring))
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
            if i in (0, n - 1) and key in ON: prev, anchor = None, (la, lo); continue
            if anchor and flat(anchor, (la, lo)) < 60: continue
            if fence and fenced(la, lo): prev, anchor = None, (la, lo); continue
            tw[key] = max(tw.get(key, 0), int(s['kind']))
            if s['plant']: plant_tw.add(key)
            if prev and prev != key: pairs.add(tuple(sorted((prev, key))))
            prev, anchor = key, (la, lo)
    return tw, pairs, plant_tw
secs, raw = [], collections.Counter()
for k in ('400', '275', '132', '66'):
    d = json.load(open(LP + 'grid_%skv.points.json' % k)); assert d['schema'] == 'gridatlas.line-points.v1' and d['scale'] == 10000000
    v7 = show(GG, REF, 'repd_grid_atlasv7/data/grid_%skv.geojson' % k)['features']
    for r in d['rows']:
        if r[1] == 'unknown': continue
        pr = v7[r[0]]['properties'] or {}
        loc, tun = str(pr.get('location') or '').lower(), str(pr.get('tunnel') or '').lower()
        seen = pr.get('power') == 'line' and loc not in UNDER and tun in ('', 'no')     # what PILOT.seen answers for the row
        lo = la = 0; pts = []
        for i in range(1, len(r), 2):
            lo += r[i]; la += r[i + 1]; pts.append((la / 1e7, lo / 1e7))
        src = [(q[1], q[0]) for q in v7[r[0]]['geometry']['coordinates']]
        assert len(src) == len(pts) and all(abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9 for a, b in zip(src, pts)), (k, r[0])   # decoded = the source, exactly
        raw[k] += len(pts)
        if seen: secs.append({'kind': k, 'plant': bool(str(pr.get('line') or '').strip()), 'pts': pts})
out = {'points_decoded': dict(raw), 'seen_sections': len(secs), 'plant_sections': sum(1 for s in secs if s['plant'])}
def inwin(tw, name):
    la, lo = next((a, b) for a, b, n in SP if n == name); dla = 5000 / 111320; dlo = 5000 / (111320 * math.cos(la * math.pi / 180))
    c = collections.Counter(str(v) for kk, v in tw.items() if abs(kk[0] - la) <= dla and abs(kk[1] - lo) <= dlo); return dict(c)
for name, S, fence in (('a_seen_only', secs, False), ('b_seen_and_outline', secs, True), ('c_no_plant', [s for s in secs if not s['plant']], False), ('d_no_plant_and_outline', [s for s in secs if not s['plant']], True)):
    tw, pairs, pl = plan(S, fence)
    out[name] = {'towers': len(tw), 'by': dict(collections.Counter(str(v) for v in tw.values())), 'spans': len(pairs), 'on_plant_sections': len(pl),
                 'Abham': inwin(tw, 'Abham Substation'), 'Thorpe Marsh': inwin(tw, 'Thorpe Marsh Substation')}
    print(name, out[name])
print({k: out[k] for k in ('points_decoded', 'seen_sections', 'plant_sections')})
json.dump(out, open('/tmp/vk/build/N4/work/points.json', 'w'), indent=1)
