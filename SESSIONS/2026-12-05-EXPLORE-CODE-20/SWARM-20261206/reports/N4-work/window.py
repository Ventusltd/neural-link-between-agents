"""N4 measurement (owner addendum 20, relay 1806): how many towers stand in a 10 x 10 km survey window?
Rule counted (the one pilot-pylons.js plans by): a tower at every release vertex of a section whose source way is tagged
power=line, is not placed below ground (WP15B's 'seen') and carries no line=* tag (busbars, bays), except (a) an END
vertex on a substation point (the line lands there) and (b) a vertex closer than 60 m to the last kept tower, or to the
landing, on the same section (pylons-real.js MERGE_M). A point shared by two sections carries one tower.
Windows: a 10 km square centred on each of the 5,800 release substations. Reads the pinned sources, read only."""
import json, math, subprocess, sys, collections, bisect
GG = '/home/claude/globalgrid2050'; REF = 'bec6cdd6af5aa0fa7a8c7abaf3a1f57dfbe851bc'
GA = '/home/claude/gridatlas'; GREF = '98b5004c5eda9f2ed915fb6fca4b9bbcaa426ca5'
UNDER = ('underground', 'underwater', 'subsea', 'submarine', 'tunnel'); MERGE = 60.0
def show(repo, ref, path):
    return json.loads(subprocess.run(['git', '-C', repo, 'show', ref + ':' + path], check=True, capture_output=True, text=True).stdout)['features']
def parts(g): return [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []
def approx(la1, lo1, la2, lo2):
    x = (lo2 - lo1) * math.cos((la1 + la2) * 0.5 * math.pi / 180) * 111320; y = (la2 - la1) * 111320; return math.hypot(x, y)
subs = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson')
SP = [(f['geometry']['coordinates'][1], f['geometry']['coordinates'][0], f['properties'].get('name') or '') for f in subs]
SUBSET = set((round(lo, 7), round(la, 7)) for la, lo, _ in SP)
towers = []   # (lat, lon, kind)
plant = collections.Counter(); DED = set(); dup = collections.Counter(); LASTKEY = [None]
class Pairs(set):
    def add_new(self, k):
        if k in self or k[0] == k[1]: return False
        self.add(k); return True
PAIR = Pairs()
per_kind = collections.Counter(); spans = collections.Counter(); merged = collections.Counter(); landed = collections.Counter()
for k in ('400', '275', '132', '66'):
    v7 = show(GG, REF, 'repd_grid_atlasv7/data/grid_%skv.geojson' % k)
    v9 = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_%skv.geojson' % k)
    for a, b in zip(v7, v9):
        pr = a['properties'] or {}
        loc = str(pr.get('location') or '').lower(); tun = str(pr.get('tunnel') or '').lower()
        if not (pr.get('power') == 'line' and loc not in UNDER and tun in ('', 'no')): continue
        if str(pr.get('line') or '').strip(): plant[k] += 1; continue   # line=busbar / bay / ...: plant inside a compound
        for c in parts(b['geometry']):
            last = None; anchor = None   # last: the last kept tower (a span starts there); anchor: it, or the landing point
            for i, p in enumerate(c):
                if (i == 0 or i == len(c) - 1) and (round(p[0], 7), round(p[1], 7)) in SUBSET: landed[k] += 1; last = None; anchor = p; continue
                if anchor is not None and approx(anchor[1], anchor[0], p[1], p[0]) < MERGE: merged[k] += 1; continue
                key = (round(p[1], 5), round(p[0], 5))
                if last is not None and PAIR.add_new(tuple(sorted((LASTKEY[0], key)))): spans[k] += 1
                last = p; anchor = p; LASTKEY[0] = key
                if key in DED: dup[k] += 1; continue
                DED.add(key); towers.append((p[1], p[0], k)); per_kind[k] += 1
print('towers nationwide by kind', dict(per_kind), 'total', len(towers))
print('plant sections skipped', dict(plant), '| shared positions drawn once', dict(dup))
print('spans (conductor runs between consecutive kept towers)', dict(spans), '| merged <60 m', dict(merged), '| ends landed on a substation point', dict(landed))
# windows
towers.sort()
lats = [t[0] for t in towers]
def window(la, lo, half_m):
    dla = half_m / 111320.0; dlo = half_m / (111320.0 * math.cos(la * math.pi / 180))
    i0 = bisect.bisect_left(lats, la - dla); i1 = bisect.bisect_right(lats, la + dla)
    c = collections.Counter()
    for t in towers[i0:i1]:
        if abs(t[1] - lo) <= dlo: c[t[2]] += 1
    return c
res = {}
for half, label in ((5000, '10km'), (2500, '5km'), (10000, '20km')):
    tot = []
    for la, lo, nm in SP:
        c = window(la, lo, half); tot.append((sum(c.values()), nm, dict(c)))
    tot.sort(key=lambda t: (t[0], t[1]))
    n = len(tot); q = lambda f: tot[min(n - 1, int(n * f))][0]
    res[label] = {'median': q(0.5), 'p90': q(0.9), 'p99': q(0.99), 'max': tot[-1][0], 'max_at': tot[-1][1], 'max_by_kind': tot[-1][2], 'zero_windows': sum(1 for t in tot if t[0] == 0)}
    print(label, 'window round each of', n, 'substations:', res[label])
for nm in ('Abham Substation', 'Thorpe Marsh Substation'):
    for la, lo, n2 in SP:
        if n2 == nm:
            print(nm, '10 km window:', dict(window(la, lo, 5000)), '| within a 3.3 km square half-side:', dict(window(la, lo, 3300)), '| 1 km:', dict(window(la, lo, 1000))); break
res['default_400_275'] = None
json.dump({'plant': dict(plant), 'dup': dict(dup), 'nationwide': dict(per_kind), 'spans': dict(spans), 'merged': dict(merged), 'landed': dict(landed), 'windows': res}, open('/tmp/vk/build/N4/work/window.json', 'w'), indent=1)
