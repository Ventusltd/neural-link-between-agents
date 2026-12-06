"""W2 sample: six substations drawn by Vogel shots (neural.py shots 6 5800 --seed 20261206), read in numeric order.
For each: name, voltage, WP15B's answer to "can it be seen from above?" (its rule, its code), and N4's tower count
in the 10 km window (its rule, copied from reports/N4-work/window.py). Read only; writes nothing but stdout."""
import json, math, subprocess, sys, collections, bisect, base64, re
sys.path.insert(0, '/tmp/vk/build/wt/WP15/tools/explore/theme')
import pilot_lines3d_place as L
SHOTS = sorted([4842, 2626, 411, 3996, 1780, 5365])
GG = '/home/claude/globalgrid2050'; REF = 'bec6cdd6af5aa0fa7a8c7abaf3a1f57dfbe851bc'
GA = '/home/claude/gridatlas'; GREF = '98b5004c5eda9f2ed915fb6fca4b9bbcaa426ca5'
blk, rep = L.build_seen(GG, GA, REF, GREF)
m = re.search(r"var SEEN_SUB = \{ n: (\d+), seen: (\d+), hidden: (\d+), b: '([^']+)' \}", blk)
raw = base64.b64decode(m.group(4)); n = int(m.group(1))
vals = [(raw[i >> 2] >> ((i & 3) * 2)) & 3 for i in range(n)]
print('subs', rep['subs'], 'decoded', collections.Counter(vals))
def show(repo, ref, path):
    return json.loads(subprocess.run(['git', '-C', repo, 'show', ref + ':' + path], check=True, capture_output=True, text=True).stdout)['features']
def parts(g): return [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []
def approx(la1, lo1, la2, lo2):
    x = (lo2 - lo1) * math.cos((la1 + la2) * 0.5 * math.pi / 180) * 111320; y = (la2 - la1) * 111320; return math.hypot(x, y)
UNDER = ('underground', 'underwater', 'subsea', 'submarine', 'tunnel'); MERGE = 60.0
subs = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson')
SP = [(f['geometry']['coordinates'][1], f['geometry']['coordinates'][0], f['properties'].get('name') or '') for f in subs]
SUBSET = set((round(lo, 7), round(la, 7)) for la, lo, _ in SP)
towers = []; DED = set(); LASTKEY = [None]
cables_in = collections.defaultdict(int)
segs = {}
for k in ('400', '275', '132', '66'):
    v7 = show(GG, REF, 'repd_grid_atlasv7/data/grid_%skv.geojson' % k)
    v9 = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_%skv.geojson' % k)
    segs[k] = (v7, v9)
    for a, b in zip(v7, v9):
        pr = a['properties'] or {}
        loc = str(pr.get('location') or '').lower(); tun = str(pr.get('tunnel') or '').lower()
        if not (pr.get('power') == 'line' and loc not in UNDER and tun in ('', 'no')): continue
        if str(pr.get('line') or '').strip(): continue
        for c in parts(b['geometry']):
            last = None; anchor = None
            for i, p in enumerate(c):
                if (i == 0 or i == len(c) - 1) and (round(p[0], 7), round(p[1], 7)) in SUBSET: last = None; anchor = p; continue
                if anchor is not None and approx(anchor[1], anchor[0], p[1], p[0]) < MERGE: continue
                key = (round(p[1], 5), round(p[0], 5))
                last = p; anchor = p; LASTKEY[0] = key
                if key in DED: continue
                DED.add(key); towers.append((p[1], p[0], k))
print('towers nationwide', len(towers), collections.Counter(t[2] for t in towers))
towers.sort(); lats = [t[0] for t in towers]
def window(la, lo, half_m):
    dla = half_m / 111320.0; dlo = half_m / (111320.0 * math.cos(la * math.pi / 180))
    i0 = bisect.bisect_left(lats, la - dla); i1 = bisect.bisect_right(lats, la + dla)
    c = collections.Counter()
    for t in towers[i0:i1]:
        if abs(t[1] - lo) <= dlo: c[t[2]] += 1
    return c
# sections crossing the window, by kind and by seen/hidden (a section counts if any vertex is inside)
def secs(la, lo, half_m):
    dla = half_m / 111320.0; dlo = half_m / (111320.0 * math.cos(la * math.pi / 180))
    out = collections.Counter()
    for k, (v7, v9) in segs.items():
        for a, b in zip(v7, v9):
            inside = any(abs(p[1] - la) <= dla and abs(p[0] - lo) <= dlo for c in parts(b['geometry']) for p in c)
            if not inside: continue
            pr = a['properties'] or {}; pw = pr.get('power'); loc = str(pr.get('location') or '').lower()
            tun = bool(pr.get('tunnel')) and str(pr.get('tunnel')).lower() != 'no'
            sv = (pw == 'line' and loc not in L.UNDER and not tun) or (pw == 'cable' and loc in L.ABOVE and not tun)
            out[(k, 'seen' if sv else 'hidden')] += 1
    return out
def subs_in(la, lo, half_m):
    dla = half_m / 111320.0; dlo = half_m / (111320.0 * math.cos(la * math.pi / 180))
    c = collections.Counter()
    for i, (a, o, _) in enumerate(SP):
        if abs(a - la) <= dla and abs(o - lo) <= dlo: c[['not recorded', 'seen', 'hidden'][vals[i]]] += 1
    return c
for i in SHOTS:
    f = subs[i]; pr = f['properties']; la, lo = SP[i][0], SP[i][1]
    w = window(la, lo, 5000)
    print(json.dumps({'row': i, 'name': pr.get('name'), 'voltage': pr.get('voltage'), 'operator': pr.get('operator'),
                      'lat': round(la, 4), 'lon': round(lo, 4), 'seen': ['not recorded', 'seen', 'hidden'][vals[i]],
                      'towers_10km': sum(w.values()), 'towers_by_kind': dict(w),
                      'sections_10km': {k[0] + ' ' + k[1]: v for k, v in sorted(secs(la, lo, 5000).items())},
                      'subs_10km': dict(subs_in(la, lo, 5000))}, ensure_ascii=False))
