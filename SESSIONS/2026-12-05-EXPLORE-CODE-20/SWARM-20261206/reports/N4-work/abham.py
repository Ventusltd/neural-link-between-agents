"""N4 diagnosis: what do the tagged sections round Abham Substation get under WP15B's SEEN-INDEX (read from pkg/WP15's
pilot-lines3d.js) with the real atlas-v9 release geometry (local gridatlas clone, read only)?"""
import base64, json, math, re, subprocess, sys
GA = '/home/claude/gridatlas'
REL = 'atlas/releases/202608300453-atlas-v9/data/'
JS = open('/tmp/vk/build/wt/WP15/tools/explore/theme/pilot-lines3d.js', encoding='utf-8').read()
blk = JS[JS.index('var SEEN_SEC = {'):JS.index('var SEEN_SUB')]
SEC = {}
for m in re.finditer(r"'(\d+)': \{ n: (\d+), seen: '([^']+)', nodes: '([^']+)' \}", blk):
    SEC[m.group(1)] = (int(m.group(2)), base64.b64decode(m.group(3)), base64.b64decode(m.group(4)))
pm = re.search(r"var SEEN_SUB = \{ n: (\d+), seen: (\d+), hidden: (\d+), b: '([^']+)' \}", JS)
SUBB = base64.b64decode(pm.group(4))
bit = lambda a, i: (a[i >> 3] >> (i & 7)) & 1
two = lambda a, i: (a[i >> 2] >> ((i & 3) * 2)) & 3
def load(name):
    return json.load(open(GA + '/' + REL + name, encoding='utf-8'))['features']
def hav(la1, lo1, la2, lo2):
    p = math.pi / 180
    x = math.sin((la2 - la1) * p / 2) ** 2 + math.cos(la1 * p) * math.cos(la2 * p) * math.sin((lo2 - lo1) * p / 2) ** 2
    return 2 * 6378137.0 * math.asin(math.sqrt(x))
subs = load('grid_substations.geojson')
want = sys.argv[1] if len(sys.argv) > 1 else 'Abham Substation'
R = float(sys.argv[2]) if len(sys.argv) > 2 else 6000
hits = [(i, f) for i, f in enumerate(subs) if (f['properties'].get('name') or '') == want]
for i, f in hits:
    lo, la = f['geometry']['coordinates'][:2]
    print('SUB', i, f['properties'].get('name'), f['properties'].get('voltage'), la, lo, 'seen-code', two(SUBB, i), ['not recorded', 'seen', 'hidden'][two(SUBB, i)])
    for k in ('400', '275', '132', '66'):
        fs = load('grid_%skv.geojson' % k); n, sb, nb = SEC[k]
        assert n == len(fs), (k, n, len(fs))
        tot = {'sections': 0, 'seen': 0, 'marker_sections': 0, 'pts_all': 0, 'pts_marker': 0}
        for fi, g in enumerate(fs):
            geo = g['geometry']
            parts = [geo['coordinates']] if geo['type'] == 'LineString' else geo['coordinates']
            near = 0
            for c in parts:
                near += sum(1 for p in c if hav(la, lo, p[1], p[0]) <= R)
            if not near: continue
            s, nd = bit(sb, fi), bit(nb, fi)
            tot['sections'] += 1; tot['seen'] += s; tot['marker_sections'] += (s and nd); tot['pts_all'] += near; tot['pts_marker'] += near if (s and nd) else 0
            print('  ', k, 'feature', fi, 'name=%r' % (g['properties'].get('name') or ''), 'pts', sum(len(c) for c in parts), 'within', near, 'seen', s, 'nodes', nd)
        print(' ', k, 'kV within %d m:' % R, tot)
