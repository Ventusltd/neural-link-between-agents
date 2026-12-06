"""N4: how many tower markers can be placed truthfully, nationwide, on the pinned release?
(a) WP15B as READY (d805f31): seen power=line sections whose EVERY vertex sits on its source node (plant included).
(b) the N4 rule (hunk): seen power=line sections with no line=* tag; an END the release moved onto a substation lands.
Both through the same plan rules as pilot-pylons.js (60 m merge, landings, one tower per shared point)."""
import json, math, subprocess, collections
GG = '/home/claude/globalgrid2050'; REF = 'bec6cdd6af5aa0fa7a8c7abaf3a1f57dfbe851bc'
GA = '/home/claude/gridatlas'; GREF = '98b5004c5eda9f2ed915fb6fca4b9bbcaa426ca5'
UNDER = ('underground', 'underwater', 'subsea', 'submarine', 'tunnel')
def show(repo, ref, path):
    return json.loads(subprocess.run(['git', '-C', repo, 'show', ref + ':' + path], check=True, capture_output=True, text=True).stdout)['features']
def flat(a, b):
    x = (b[1] - a[1]) * math.cos((a[0] + b[0]) * 0.5 * math.pi / 180) * 111320
    return math.hypot(x, (b[0] - a[0]) * 111320)
subs = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson')
ON = {(round(f['geometry']['coordinates'][1], 5), round(f['geometry']['coordinates'][0], 5)) for f in subs}
def plan(sections):
    tw, pairs, plant_tw = {}, set(), set()
    for s in sections:
        p = s['pts']; n = len(p); prev = anchor = None
        for i, (la, lo) in enumerate(p):
            key = (round(la, 5), round(lo, 5))
            if i in (0, n - 1) and key in ON: prev, anchor = None, (la, lo); continue
            if anchor and flat(anchor, (la, lo)) < 60: continue
            tw[key] = max(tw.get(key, 0), int(s['kind']))
            if s['plant']: plant_tw.add(key)
            if prev and prev != key: pairs.add(tuple(sorted((prev, key))))
            prev, anchor = key, (la, lo)
    by = collections.Counter(str(v) for v in tw.values())
    return dict(by), len(tw), len(pairs), len(plant_tw)
A, B, seen_lines = [], [], collections.Counter()
for k in ('400', '275', '132', '66'):
    v7 = show(GG, REF, 'repd_grid_atlasv7/data/grid_%skv.geojson' % k)
    v9 = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_%skv.geojson' % k)
    for a, b in zip(v7, v9):
        pr = a['properties'] or {}
        loc, tun = str(pr.get('location') or '').lower(), str(pr.get('tunnel') or '').lower()
        if not (pr.get('power') == 'line' and loc not in UNDER and tun in ('', 'no')): continue
        seen_lines[k] += 1
        ca, cb = a['geometry']['coordinates'], b['geometry']['coordinates']
        plant = bool(str(pr.get('line') or '').strip())
        sec = {'kind': k, 'plant': plant, 'pts': [(q[1], q[0]) for q in cb]}
        allon = len(ca) == len(cb) and all(max(abs(x[0] - y[0]), abs(x[1] - y[1])) <= 1.01e-5 for x, y in zip(cb, ca))
        if allon: A.append(sec)
        if not plant: B.append(sec)
out = {'seen_lines': dict(seen_lines)}
for name, S in (('ready_d805f31', A), ('n4_rule', B)):
    by, n, sp, pl = plan(S)
    out[name] = {'sections': len(S), 'plant_sections': sum(1 for s in S if s['plant']), 'towers': n, 'by': by, 'spans': sp, 'towers_on_plant_sections': pl}
    print(name, out[name])
json.dump(out, open('/tmp/vk/build/N4/work/truth.json', 'w'), indent=1)
