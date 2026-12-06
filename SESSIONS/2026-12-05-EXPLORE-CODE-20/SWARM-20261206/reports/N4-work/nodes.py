"""N4 diagnosis: why do the two 400 kV circuits into Abham fail WP15B's 'nodes' test (v9 vertex i on v7 node i)?"""
import json, math, subprocess, sys
GG = '/home/claude/globalgrid2050'; REF = 'bec6cdd6af5aa0fa7a8c7abaf3a1f57dfbe851bc'
GA = '/home/claude/gridatlas'; GREF = '98b5004c5eda9f2ed915fb6fca4b9bbcaa426ca5'
def show(repo, ref, path):
    return json.loads(subprocess.run(['git', '-C', repo, 'show', ref + ':' + path], check=True, capture_output=True, text=True).stdout)['features']
k = sys.argv[1]; ids = [int(x) for x in sys.argv[2:]]
v7 = show(GG, REF, 'repd_grid_atlasv7/data/grid_%skv.geojson' % k)
v9 = show(GA, GREF, 'atlas/releases/202608300453-atlas-v9/data/grid_%skv.geojson' % k)
print(k, 'v7', len(v7), 'v9', len(v9))
def parts(g): return [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
for fi in ids:
    a, b = v7[fi], v9[fi]
    pa, pb = parts(a['geometry']), parts(b['geometry'])
    print('feature', fi, 'v7 props', {x: a['properties'].get(x) for x in ('power', 'name', 'voltage', 'location', 'cables', 'circuits', 'id', '@id', 'osm_id')}, 'keys', sorted(a['properties'].keys())[:20])
    print('   v9 props', b['properties'])
    print('   parts', len(pa), len(pb), 'pts v7', [len(c) for c in pa], 'v9', [len(c) for c in pb])
    ca, cb = pa[0], pb[0]
    # per-index difference
    n = min(len(ca), len(cb)); diffs = [max(abs(ca[i][0] - cb[i][0]), abs(ca[i][1] - cb[i][1])) for i in range(n)]
    bad = [i for i, d in enumerate(diffs) if d > 1e-5]
    print('   same index: n', n, 'differ >1e-5 at', len(bad), 'first', bad[:8], 'max diff deg', max(diffs) if diffs else None)
    # set membership: is each v9 vertex within 1e-5 of SOME v7 node?
    def near(p, C, tol=1e-5): return any(abs(p[0] - q[0]) <= tol and abs(p[1] - q[1]) <= tol for q in C)
    in7 = sum(1 for p in cb if near(p, ca)); in9 = sum(1 for p in ca if near(p, cb))
    print('   v9 vertices that are a v7 node (any index):', in7, 'of', len(cb), '; v7 nodes still in v9:', in9, 'of', len(ca))
    # decimals
    print('   sample v7', ca[:3], 'v9', cb[:3])
    # reversed?
    rb = cb[::-1]; n2 = min(len(ca), len(rb)); bad2 = sum(1 for i in range(n2) if max(abs(ca[i][0] - rb[i][0]), abs(ca[i][1] - rb[i][1])) > 1e-5)
    print('   reversed differ', bad2)
