"""N4 measurement: seen (power=line) sections whose source way also carries line=busbar / line=bay (plant inside a
compound, not a tower line), and what the tower rule would draw on them. Also the sections at one named substation."""
import json, math, subprocess, sys, collections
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
name = sys.argv[1] if len(sys.argv) > 1 else 'Thorpe Marsh Substation'
target = next((s for s in SP if s[2] == name), None)
for k in ('400', '275', '132', '66'):
    v7 = show(GG, REF, 'repd_grid_atlasv7/data/grid_%skv.geojson' % k)
    v9 = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_%skv.geojson' % k)
    c = collections.Counter(); tw = collections.Counter(); lt = collections.Counter()
    for fi, (a, b) in enumerate(zip(v7, v9)):
        pr = a['properties'] or {}
        loc = str(pr.get('location') or '').lower(); tun = str(pr.get('tunnel') or '').lower()
        if not (pr.get('power') == 'line' and loc not in UNDER and tun in ('', 'no')): continue
        ln = str(pr.get('line') or '').lower(); lt[ln] += 1
        kind = 'plant' if ln in ('busbar', 'bay') else 'line'
        c[kind] += 1
        n_t = 0; length = 0.0; both = 0
        for cc in parts(b['geometry']):
            last = None
            e0 = (round(cc[0][0], 7), round(cc[0][1], 7)) in SUBSET; e1 = (round(cc[-1][0], 7), round(cc[-1][1], 7)) in SUBSET
            both += 1 if (e0 and e1) else 0
            for i, p in enumerate(cc):
                if i: length += approx(cc[i - 1][1], cc[i - 1][0], p[1], p[0])
                if (i == 0 and e0) or (i == len(cc) - 1 and e1): last = None; continue
                if last is not None and approx(last[1], last[0], p[1], p[0]) < MERGE: continue
                n_t += 1; last = p
        tw[kind] += n_t
        if both: c[kind + '_both_ends_on_sub'] += 1
        if length < 200: c[kind + '_under_200m'] += 1; tw[kind + '_under_200m'] += n_t
        if target and any(approx(target[0], target[1], p[1], p[0]) < 400 for cc in parts(b['geometry']) for p in cc):
            print('   ', k, 'f', fi, 'line=%r' % ln, 'pts', sum(len(x) for x in parts(b['geometry'])), 'len %.0f m' % length, 'ends on sub', both, 'towers', n_t, 'name=%r' % (pr.get('name') or ''))
    print(k, 'sections', dict(c), '| towers', dict(tw), '| line= tag values', dict(lt.most_common(6)))
