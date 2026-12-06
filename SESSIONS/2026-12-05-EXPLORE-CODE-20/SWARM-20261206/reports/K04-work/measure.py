#!/usr/bin/env python3
"""K04 measurements: permanent Kuiper addresses for the grid. Read only on every source; scratch files are written
beside this script and deleted. No network, no browser.

Usage:
  python3 -I measure.py V9_DATA V7_DATA PARTITIONS UKPN_DIR SSEN_PARQUET REPD_PIPELINE DERIVED GRAPH_JSON

  V9_DATA        gridatlas atlas/releases/202608300453-atlas-v9/data            (OpenStreetMap, ODbL)
  V7_DATA        globalgrid2050 repd_grid_atlasv7/data                           (the same extract with its tags)
  PARTITIONS     data-gridatlas 202608291237-data-gridatlas/data/partitions
  UKPN_DIR       data-grid-gb ukpn-secondary/202612010912                        (UK Power Networks, CC BY 4.0)
  SSEN_PARQUET   data-grid-gb ssen-substations/<edition>/ssen_substations.parquet (SSEN Distribution, CC BY 4.0)
  REPD_PIPELINE  globalgrid2050 uk_renewables_pipeline                           (DESNZ REPD, OGL v3)
  DERIVED        data-grid-gb derived                                            (NESO ETYS 2025 appendices)
  GRAPH_JSON     cosmic tools/explore/theme/pilot-graph.json
  optional, for section H (the survey window):
  CORE_JS        cosmic tools/explore/theme/gridnav-core.js                      (wgs84ToBng, unchanged)
  TILE_JS        ventus-grid-engine engine/site-tile.js                          (tileOf, tilesForRoute, unchanged)
  REPD_REG       gridatlas data/repd_browser_registry_202611132345.json          (the register both apps load)

Does not repeat reports/KUIPER-STUDY-work (prefix evenness, shots, links inside clusters, first-group size).
"""
import collections, glob, hashlib, json, math, os, random, subprocess, sys

V9, V7, PARTS, UKPN, SSEN, REPD, DERIVED, GRAPH = sys.argv[1:9]
CORE_JS, TILE_JS, REPD_REG = (sys.argv[9:12] + [None, None, None])[:3]
HERE = os.path.dirname(os.path.abspath(__file__))
G32 = 2654435769
SEED = 20261206
LINE_FILES = ('grid_400kv.geojson', 'grid_275kv.geojson', 'grid_220kv.geojson', 'grid_132kv.geojson', 'grid_66kv.geojson')
R_M = 6378137.0
RAD = math.pi / 180


def rank(k):
    return (k * G32) & 0xFFFFFFFF


def dist_m(a, b):   # a, b = [lon, lat]
    p1, p2 = a[1] * RAD, b[1] * RAD
    x = math.sin((p2 - p1) / 2); y = math.sin((b[0] - a[0]) * RAD / 2)
    h = x * x + math.cos(p1) * math.cos(p2) * y * y
    return R_M * 2 * math.atan2(math.sqrt(h), math.sqrt(1 - h))


def feats(d, fn):
    with open(os.path.join(d, fn), encoding='utf-8') as f:
        return json.load(f)['features']


def h32(s):
    return int(hashlib.sha256(s.encode('utf-8')).hexdigest()[:8], 16)


def collisions(keys):
    c = collections.Counter(h32(k) for k in keys)
    return sum(v for v in c.values() if v > 1), len(keys) * (len(keys) - 1) / 2 / 2 ** 32


def out(*a):
    print(*a)
    sys.stdout.flush()


# ------------------------------------------------------------------ A. what identity each source carries
out('== A. Identity carried by each source')
import pyarrow.parquet as pq
rows = empty = 0
where = collections.defaultdict(list)
files = sorted(glob.glob(os.path.join(PARTS, 'grid_*.parquet')))
for p in files:
    t = pq.ParquetFile(p).read(columns=['feature_id', 'original_feature_sha256'])
    fid = t.column('feature_id').to_pylist()
    rows += len(fid); empty += sum(1 for v in fid if v in (None, ''))
    for h in t.column('original_feature_sha256').to_pylist():
        where[h].append(os.path.basename(p))
shared = [fs for fs in where.values() if len(fs) > 1]
out('A1 data plane grid partitions: %d files, %d rows, feature_id empty in %d; %d features stand in more than one row (%d rows)'
    % (len(files), rows, empty, len(shared), sum(len(f) for f in shared)))

s9 = feats(V9, 'grid_substations.geojson'); s7 = feats(V7, 'grid_substations.geojson')
named = sum(1 for f in s9 if (f['properties'].get('name') or '').strip())
noref = sum(1 for f in s7 if not (f['properties'].get('name') or '').strip()
            and not any(k == 'ref' or k.startswith('ref:') or k == 'wikidata' for k in f['properties']))
g = json.load(open(GRAPH, encoding='utf-8'))
out('A2 substations %d: named %d, unnamed %d (contract id sub:ga-<row>), name and class clashes %d (id carries ~<row>); '
    'no name and no reference tag in the tagged extract: %d'
    % (len(s9), named, len(s9) - named, len(g['id_clash']), noref))
same_pt = sum(1 for a, b in zip(s7, s9) if a['geometry']['coordinates'] == b['geometry']['coordinates'])
out('A3 tagged extract against the pinned release, row for row: substations at the identical point %d of %d' % (same_pt, len(s9)))
tot = ident = endonly = interior = attrs = 0
disp = []
L7, L9 = {}, {}
for fn in LINE_FILES:
    a, b = feats(V7, fn), feats(V9, fn)
    L7[fn], L9[fn] = a, b
    for fa, fb in zip(a, b):
        ca, cb = fa['geometry']['coordinates'], fb['geometry']['coordinates']
        tot += 1
        if all(fa['properties'].get(k) == fb['properties'].get(k) for k in ('voltage', 'name', 'operator')) and len(ca) == len(cb):
            attrs += 1
        diff = [i for i in range(len(ca)) if ca[i] != cb[i]]
        if not diff:
            ident += 1
        elif all(i in (0, len(ca) - 1) for i in diff):
            endonly += 1
            disp.append(max(dist_m(ca[i], cb[i]) for i in diff))
        else:
            interior += 1
seen = collections.defaultdict(set)
off = 0; offs = []
for fn in LINE_FILES:
    offs.append('%s %d' % (fn.replace('grid_', '').replace('.geojson', ''), off)); off += len(L9[fn])
    for f in L9[fn]:
        seen[json.dumps([f['geometry'], f['properties']], sort_keys=True)].add(fn)
dupe = sum(1 for v in seen.values() if len(v) > 1)
disp.sort()
out('   lines %d rows: same voltage, name, operator and vertex count %d; identical geometry %d; only an end vertex moved %d '
    '(median %.0f m, max %.0f m); interior changed %d' % (tot, attrs, ident, endonly, disp[len(disp) // 2], disp[-1], interior))
out('   so a hash of the geometry would have re-keyed %.1f%% of line rows between two editions of one extract' % (100.0 * endonly / tot))
out('   genesis offsets for way ordinals (file order, then row): %s; %d ways stand in two class files of the release' % (', '.join(offs), dupe))

eds = sorted(e for e in os.listdir(REPD) if e.isdigit() and os.path.isdir(os.path.join(REPD, e, 'data', 'v9.1', 'projects')))


def repd(ed):
    r = []
    for p in sorted(glob.glob(os.path.join(REPD, ed, 'data', 'v9.1', 'projects', 'part-*.json'))):
        with open(p, encoding='utf-8') as f:
            j = json.load(f)
        if isinstance(j, dict):
            j = next(j[k] for k in ('projects', 'rows', 'records', 'data') if k in j)
        r.extend(j)
    return [str(x['repd_ref']) for x in r]


ra, rb = repd(eds[0]), repd(eds[-1])
A, B = set(ra), set(rb)
pa = {k: i for i, k in enumerate(ra)}; pb = {k: i for i, k in enumerate(rb)}
union = set()
for e in eds:
    union |= set(repd(e))
out('A4 REPD, %d editions %s to %s: %d then %d projects; refs in both %d, gone %d, new %d; union %d; '
    'row position unchanged for %d of %d; refs all digits %s, largest %d'
    % (len(eds), eds[0], eds[-1], len(ra), len(rb), len(A & B), len(A - B), len(B - A), len(union),
       sum(1 for k in A & B if pa[k] == pb[k]), len(A & B), all(k.isdigit() for k in union), max(int(k) for k in union)))

sites = pq.ParquetFile(os.path.join(UKPN, 'ukpn_sites.parquet')).read().to_pylist()
ukpn_ids = [r['site_id'] for r in sites]
placed = sum(1 for r in sites if r['latitude'] is not None)
out('A5 UKPN sites %d: distinct site ids %d, with a published position %d, without %d; one edition in the estate'
    % (len(sites), len(set(ukpn_ids)), placed, len(sites) - placed))
ss = pq.ParquetFile(SSEN).read(columns=['_id', 'owner_name', 'type', 'class', 'number', 'location_x_m', 'location_y_m']).to_pylist()
num = [r['number'] for r in ss if r['number'] not in (None, '')]
c1 = collections.Counter((r['owner_name'], r['number']) for r in ss if r['number'] not in (None, ''))
c2 = collections.Counter((r['owner_name'], r['type'], r['class'], r['number']) for r in ss if r['number'] not in (None, ''))
c3 = collections.Counter((r['owner_name'], r['number'], r['location_x_m'], r['location_y_m']) for r in ss if r['number'] not in (None, ''))
out('   SSEN register %d rows: operator number present on %d, distinct %d; rows unique by owner+number %d, '
    'by owner+type+class+number %d, by owner+number+position %d; the only unique column is the portal row counter _id (%d distinct)'
    % (len(ss), len(num), len(set(num)), sum(1 for v in c1.values() if v == 1), sum(v for v in c2.values() if v == 1),
       sum(v for v in c3.values() if v == 1), len(set(r['_id'] for r in ss))))
cp = json.load(open(os.path.join(DERIVED, 'connection-points.v3.json'), encoding='utf-8'))['connection_points']
tn = json.load(open(os.path.join(DERIVED, 'gb-transmission-network.v1.json'), encoding='utf-8'))
pairs = collections.Counter(tuple(sorted((c['node_1'], c['node_2']))) for c in tn['circuits'])
out('A6 NESO ETYS: %d connection points with %d distinct four-character site codes, %d located; %d circuits on %d distinct node pairs '
    '(%d pairs carry more than one circuit)'
    % (len(cp), len(set(p['site_code'] for p in cp)), sum(1 for p in cp if p.get('location')), len(tn['circuits']), len(pairs),
       sum(1 for v in pairs.values() if v > 1)))

# ------------------------------------------------------------------ B. hashed keys: collisions in 32 bits
out('\n== B. First 32 bits of sha256(source key), the Kuiper universes rule: keys that collide')
for name, keys in (('UKPN site ids', ['ukpn:' + k for k in ukpn_ids]),
                   ('SSEN portal rows', ['ssen:%d' % r['_id'] for r in ss]),
                   ('REPD refs (union)', ['repd:' + k for k in sorted(union)]),
                   ('all three in one die', ['ukpn:' + k for k in ukpn_ids] + ['ssen:%d' % r['_id'] for r in ss] + ['repd:' + k for k in sorted(union)])):
    n, exp = collisions(keys)
    out('   %-22s %7d keys: %d keys share a hash (expected colliding pairs %.2f)' % (name, len(keys), n, exp))
out('   at 1,000,000 keys in one die the expected colliding pairs are %.0f; 64 bits gives %.1e' % (1e12 / 2 / 2 ** 32, 1e12 / 2 / 2 ** 64))

# ------------------------------------------------------------------ C. a new edition: row numbers against issued ordinals
out('\n== C. One new edition of the substation file (seed %d): hold out 5%%, then drop 5%% and add the held-out 5%%' % SEED)
rnd = random.Random(SEED)
N = len(s9)
held = set(rnd.sample(range(N), N // 20))
edA = [i for i in range(N) if i not in held]                         # release order
dropped = set(rnd.sample(edA, len(edA) // 20))
edB = [i for i in range(N) if (i in held) or (i not in dropped and i not in held)]   # a fresh extract lists them in release order
rowA = {a: r for r, a in enumerate(edA)}; rowB = {a: r for r, a in enumerate(edB)}
ordn = dict(rowA)                                                    # registry: genesis = edition A's rows
nxt = len(edA)
for a in edB:
    if a not in ordn:
        ordn[a] = nxt; nxt += 1                                      # appended in order of first appearance; dropped keys retire
surv = [a for a in edA if a in rowB]
moved_row = sum(1 for a in surv if rowA[a] != rowB[a])
out('   edition A %d rows, edition B %d rows, in both %d' % (len(edA), len(edB), len(surv)))
out('   address by row number: %d of %d unchanged substations get a new number (%.1f%%); by issued ordinal: 0'
    % (moved_row, len(surv), 100.0 * moved_row / len(surv)))
for cap in (100, 500, 2000):
    def drawn(ids, key, n):
        thr = (cap << 32) // n
        return set(a for a in ids if rank(key[a]) < thr)
    dA_row, dB_row = drawn(edA, rowA, len(edA)), drawn(edB, rowB, len(edB))
    dA_ord, dB_ord = drawn(edA, ordn, len(edA)), drawn(edB, ordn, len(edB))   # candidates = live rows of the edition
    sa_row = [a for a in dA_row if a in rowB]; sa_ord = [a for a in dA_ord if a in rowB]
    out('   cap %4d: drawn in A and still present: by row number %d, of which still drawn in B %d (%.1f%%); '
        'by issued ordinal %d, still drawn %d (%.1f%%)'
        % (cap, len(sa_row), sum(1 for a in sa_row if a in dB_row), 100.0 * sum(1 for a in sa_row if a in dB_row) / max(1, len(sa_row)),
           len(sa_ord), sum(1 for a in sa_ord if a in dB_ord), 100.0 * sum(1 for a in sa_ord if a in dB_ord) / max(1, len(sa_ord))))

# ------------------------------------------------------------------ D. the registry's match rule, tried on the real pair
out('\n== D. Re-identifying assets across two editions without row numbers (tagged extract -> pinned release); truth = same row')


def attrs_of(f):
    p = f['properties']
    return (p.get('voltage'), p.get('name'), p.get('operator'))


res = collections.Counter()
for fn in LINE_FILES:
    a, b = L7[fn], L9[fn]
    exact = collections.defaultdict(list); inner = collections.defaultdict(list); two = collections.defaultdict(list)
    for j, f in enumerate(b):
        c = f['geometry']['coordinates']
        exact[(attrs_of(f), json.dumps(c))].append(j)
        if len(c) > 2:
            inner[(attrs_of(f), json.dumps(c[1:-1]))].append(j)
        else:
            two[attrs_of(f)].append(j)
    for i, f in enumerate(a):
        c = f['geometry']['coordinates']
        cand = exact.get((attrs_of(f), json.dumps(c)))
        step = 'identical feature'
        if not cand and len(c) > 2:
            cand = inner.get((attrs_of(f), json.dumps(c[1:-1]))); step = 'same interior vertices'
        if not cand and len(c) == 2:
            cand = []
            for j in two.get(attrs_of(f), ()):
                d = b[j]['geometry']['coordinates']
                if (dist_m(c[0], d[0]) <= 150 and dist_m(c[1], d[1]) <= 150) or (dist_m(c[0], d[1]) <= 150 and dist_m(c[1], d[0]) <= 150):
                    cand.append(j)
            step = 'two-vertex way, both ends within 150 m'
        if not cand:
            res['no candidate'] += 1
        elif len(cand) > 1:
            res['ambiguous (held for review, never guessed): ' + step] += 1
        elif cand[0] == i:
            res['unique and right: ' + step] += 1
        else:
            res['unique and WRONG: ' + step] += 1
for k in sorted(res):
    out('   lines %-74s %6d' % (k, res[k]))
right = sum(v for k, v in res.items() if k.startswith('unique and right'))
out('   lines re-identified %d of %d (%.1f%%); wrong %d' % (right, tot, 100.0 * right / tot, sum(v for k, v in res.items() if 'WRONG' in k)))


def cls_of(v):
    mx = 0
    for t in str(v or '').replace(',', ';').replace(':', ';').split(';'):
        try:
            mx = max(mx, float(t))
        except ValueError:
            pass
    return 400 if mx >= 350000 else 275 if mx >= 200000 else 132 if mx >= 100000 else 66 if mx >= 50000 else 33 if mx > 0 else None


byp = collections.defaultdict(list)
for j, f in enumerate(s9):
    c = f['geometry']['coordinates']
    byp[(round(c[0], 5), round(c[1], 5), cls_of(f['properties'].get('voltage')))].append(j)
sres = collections.Counter()
for i, f in enumerate(s7):
    c = f['geometry']['coordinates']
    cand = byp.get((round(c[0], 5), round(c[1], 5), cls_of(f['properties'].get('voltage'))), [])
    if len(cand) == 1:
        sres['unique and right: same point and class' if cand[0] == i else 'unique and WRONG'] += 1
    elif len(cand) > 1:
        nm = [j for j in cand if (s9[j]['properties'].get('name') or '') == (f['properties'].get('name') or '')]
        sres['unique and right: point, class and name' if nm == [i] else 'twins at one point (held; source order breaks the tie)'] += 1
    else:
        sres['no candidate'] += 1
for k in sorted(sres):
    out('   substations %-68s %6d' % (k, sres[k]))

# ------------------------------------------------------------------ E. storage by address (scratch copies, source untouched)
out('\n== E. Storage by address: UKPN secondaries, k = published row (genesis), rank = (k x 2654435769) mod 2^32')
import duckdb
src = os.path.join(UKPN, 'grid_ukpn_secondary.parquet')
con = duckdb.connect()
n = con.execute("select count(*) from read_parquet(?)", [src]).fetchone()[0]
sql_ranks = [r[0] for r in con.execute("select ((feature_index::UBIGINT * 2654435769) % 4294967296)::UBIGINT from read_parquet(?) order by feature_index", [src]).fetchall()]
py_ranks = [rank(k) for k in range(n)]
js = subprocess.run(['node', '-e', "let s=0n,x=0;const n=%d;const h=require('crypto').createHash('sha256');"
                     "for(let k=0;k<n;k++){h.update(String(Math.imul(k,2654435769)>>>0)+'\\n')}console.log(h.digest('hex'))" % n],
                    capture_output=True, text=True)
hp = hashlib.sha256(''.join('%d\n' % r for r in py_ranks).encode()).hexdigest()
out('E1 the rank in three languages over %d ordinals: DuckDB SQL equals Python %s; JavaScript Math.imul equals Python %s'
    % (n, sql_ranks == py_ranks, (js.stdout.strip() == hp) if js.returncode == 0 else 'not run (%s)' % js.stderr.strip()[:80]))
big = [2 ** 31 - 1, 2 ** 32 - 1, 3474711160]
out('   DuckDB UBIGINT product is exact up to k = 2^32 - 1: %s'
    % all(con.execute("select ((?::UBIGINT * 2654435769) % 4294967296)::UBIGINT", [k]).fetchone()[0] == rank(k) for k in big))
scratch = os.path.join(HERE, 'scratch-rank.parquet')
con.execute("copy (select 2::USMALLINT as die, feature_index::UINTEGER as k, ((feature_index::UBIGINT * 2654435769) % 4294967296)::UINTEGER as rank, "
            "feature_id, geometry_json, properties_json from read_parquet(?) order by rank) to '" + scratch +
            "' (format parquet, compression zstd, row_group_size 4096)", [src])
md = con.execute("select row_group_id, path_in_schema, stats_min_value, stats_max_value, total_compressed_size, row_group_num_rows from parquet_metadata('" + scratch + "')").fetchall()
groups = {}
for gid, col, mn, mx, sz, nr in md:
    gr = groups.setdefault(gid, {'bytes': 0, 'rows': nr})
    gr['bytes'] += sz
    if col in ('k', 'rank'):
        gr[col] = (int(mn), int(mx))
ng = len(groups)
rs = random.Random(SEED)
sample = rs.sample(range(n), 1000)
touch_rank = [sum(1 for gr in groups.values() if gr['rank'][0] <= rank(k) <= gr['rank'][1]) for k in sample]
touch_k = [sum(1 for gr in groups.values() if gr['k'][0] <= k <= gr['k'][1]) for k in sample]
by = sorted(gr['bytes'] for gr in groups.values())
out('E2 one file in rank order, %d row groups of 4,096, %d bytes (source %d): finding one address among 1,000 sampled'
    % (ng, os.path.getsize(scratch), os.path.getsize(src)))
out('   by "rank = imul(k)" the group statistics leave %.2f groups to read on average (max %d), about %d kB; '
    'by "k = ?" they leave %.2f of %d' % (sum(touch_rank) / 1000.0, max(touch_rank), by[len(by) // 2] // 1000, sum(touch_k) / 1000.0, ng))
got = con.execute("select k, feature_id from read_parquet('" + scratch + "') where rank = ?", [rank(sample[0])]).fetchall()
out('   check: address 2.%d resolves to %s (the source row says %s)'
    % (sample[0], got, con.execute("select feature_id from read_parquet(?) where feature_index = ?", [src, sample[0]]).fetchone()[0]))
os.remove(scratch)
for bits in (4, 8):
    S = 1 << bits
    cnt = collections.Counter(rank(k) >> (32 - bits) for k in range(n))
    out('E3 %3d shards by the top %d bits of the rank: rows per shard min %d, max %d (even split %.1f); the shard of an address is arithmetic, no index'
        % (S, bits, min(cnt.values()), max(cnt.values()), n / S))
order = sorted(range(n), key=rank)
grp = {k: i // 4096 for i, k in enumerate(order)}
for add in (1, 10, 100, 1000):
    new = list(range(n, n + add))
    order2 = sorted(range(n + add), key=rank)
    grp2 = {k: i // 4096 for i, k in enumerate(order2)}
    changed_groups = set()
    for k in range(n):
        if grp[k] != grp2[k]:
            changed_groups.add(grp[k]); changed_groups.add(grp2[k])
    for k in new:
        changed_groups.add(grp2[k])
    out('E4 append %4d new ordinals: shards rewritten of 16: %d, of 256: %d; row groups of 4,096 whose rows change: %d of %d (%d existing rows change group)'
        % (add, len(set(rank(k) >> 28 for k in new)), len(set(rank(k) >> 24 for k in new)), len(changed_groups), (n + add + 4095) // 4096,
           sum(1 for k in range(n) if grp[k] != grp2[k])))

# ------------------------------------------------------------------ G. bytes and seconds to resolve one address
out('\n== G. Bytes to resolve one address, and seconds at the K08 test profile (assumed 4G: 150 ms a request, 1.6 Mbit/s)')
import gzip


def secs(nbytes, requests=1):
    return 0.15 * requests + nbytes * 8 / 1.6e6


raw_s = open(os.path.join(V9, 'grid_substations.geojson'), 'rb').read()
raw_g = open(GRAPH, 'rb').read()
gz_s, gz_g = len(gzip.compress(raw_s, 6)), len(gzip.compress(raw_g, 6))
out('   today, a substation id: graph %d B (gzip %d) then the whole list %d B (gzip %d): %.1f s of transfer'
    % (len(raw_g), gz_g, len(raw_s), gz_s, secs(gz_g + gz_s, 2)))
sh = collections.defaultdict(list)
for k, f in enumerate(s9):
    c = f['geometry']['coordinates']
    sh[rank(k) >> 28].append([k, c[0], c[1], f['properties']])
sz = sorted(len(gzip.compress(json.dumps(v, separators=(',', ':')).encode(), 6)) for v in sh.values())
out('   after, one of 16 shards of the substation die (all properties kept): gzip median %d B, max %d B: %.2f s; all 16: %d B'
    % (sz[len(sz) // 2], sz[-1], secs(sz[-1]), sum(sz)))
zipb = os.path.getsize(os.path.join(os.path.dirname(UKPN.rstrip('/')), 'ukpn-secondary-site-transformers.zip'))
out('   today, a UKPN secondary id in Drone View: the whole archive %d B: %.1f s of transfer' % (zipb, secs(zipb)))
t = pq.ParquetFile(src).read(columns=['feature_index', 'feature_id', 'geometry_json', 'properties_json']).to_pylist()
for bits in (4, 8):
    sh = collections.defaultdict(list)
    for r in t:
        sh[rank(r['feature_index']) >> (32 - bits)].append([r['feature_index'], r['feature_id'], r['geometry_json'], r['properties_json']])
    blobs = [gzip.compress(json.dumps(sh[i], separators=(',', ':')).encode(), 6) for i in sorted(sh)]
    sz = sorted(len(b) for b in blobs)
    man = len(gzip.compress(json.dumps([hashlib.sha256(b).hexdigest() for b in blobs]).encode(), 6))
    out('   after, one of %d shards of the UKPN die (every column kept): gzip median %d B, max %d B, all %d B; a list of the shard hashes %d B: '
        '%.2f s with the list, %.2f s once the list is held'
        % (1 << bits, sz[len(sz) // 2], sz[-1], sum(sz), man, secs(sz[-1] + man, 2), secs(sz[-1])))
out('   the estate checks a whole file against its sha256 before use (cosmic pilot-ukpn.js:92-96), so a row group cannot be fetched alone: '
    'shards pinned one by one keep that check; the Parquet file stays whole for search')

# ------------------------------------------------------------------ F. cluster membership as dated data with a key
out('\n== F. Cluster membership: what the sources publish, how steady a computed community is, and which key survives a rebuild')
dn = collections.Counter(r['dno'] for r in sites)
so = pq.ParquetFile(SSEN).read(columns=['owner_name', 'operating_area']).to_pylist()
areas = set(r['operating_area'] for r in so if r['operating_area'] not in (None, ''))
last = []
for pth in sorted(glob.glob(os.path.join(REPD, eds[-1], 'data', 'v9.1', 'projects', 'part-*.json'))):
    with open(pth, encoding='utf-8') as f:
        j = json.load(f)
    last.extend(next(j[k] for k in ('projects', 'rows', 'records', 'data') if k in j) if isinstance(j, dict) else j)
out('   published with the rows: UKPN licence areas %s; SSEN owners %d and operating areas %d (named on %d of %d rows); '
    'REPD developments %d over %d projects (edition %s)'
    % (', '.join('%s %d' % kv for kv in sorted(dn.items())), len(set(r['owner_name'] for r in so)), len(areas),
       sum(1 for r in so if r['operating_area'] not in (None, '')), len(so),
       len(set(r.get('gg_development_id') for r in last)), len(last), eds[-1]))
try:
    import networkx as nx
    from networkx.algorithms.community import greedy_modularity_communities
    nodes = g['nodes']; edges = g['edges']

    def communities(es):
        G = nx.Graph()
        G.add_nodes_from(range(len(nodes)))
        for e in es:
            G.add_edge(e[0], e[1], weight=1)
        return [set(c) for c in greedy_modularity_communities(G)]

    deg = collections.Counter()
    for e in edges:
        deg[e[0]] += 1; deg[e[1]] += 1

    def is_sub(i): return nodes[i][0][0] == 's'
    def ordinal(i): return int(nodes[i][0][1:])

    def anchors(comms, rule):
        key = {}
        for c in comms:
            subs = [i for i in c if is_sub(i)]
            if not subs:
                continue
            if rule == 'lowest ordinal':
                a = min(subs, key=ordinal)
            else:
                a = max(subs, key=lambda i: (nodes[i][3] or 0, deg[i], -ordinal(i)))
            for i in subs:
                key[i] = ordinal(a)
        return key

    base = communities(edges)
    rf = random.Random(SEED)
    keep = [e for e in edges if rf.random() >= 0.05]
    pert = communities(keep)
    subs_n = sum(1 for i in range(len(nodes)) if is_sub(i))
    out('   graph %d nodes (%d substations), %d links: %d communities; after removing %d links (5%%, seeded): %d communities'
        % (len(nodes), subs_n, len(edges), len(base), len(edges) - len(keep), len(pert)))
    # label-free: share of substations whose community keeps most of its members
    cb = {}
    for ci, c in enumerate(base):
        for i in c:
            cb[i] = ci
    cpn = {}
    for ci, c in enumerate(pert):
        for i in c:
            cpn[i] = ci
    samepair = tot_pair = 0
    rr = random.Random(SEED)
    idx = [i for i in range(len(nodes)) if is_sub(i)]
    for _ in range(200000):
        a, b = rr.sample(idx, 2)
        if cb[a] == cb[b]:
            tot_pair += 1
            samepair += cpn[a] == cpn[b]
    out('   of sampled substation pairs that shared a community, %.1f%% still share one after the rebuild' % (100.0 * samepair / tot_pair))
    for rule in ('lowest ordinal', 'highest voltage, then most links'):
        k0, k1 = anchors(base, rule), anchors(pert, rule)
        same = sum(1 for i in k0 if k1.get(i) == k0[i])
        out('   cluster key = address of the anchor (%s): %d of %d substations keep the same key (%.1f%%); %d of %d cluster keys survive'
            % (rule, same, len(k0), 100.0 * same / len(k0), len(set(k0.values()) & set(k1.values())), len(set(k0.values()))))
except ImportError as e:
    out('   not run: %s' % e)

# ------------------------------------------------------------------ H. the survey window (owner addendum 20)
if CORE_JS and TILE_JS and REPD_REG:
    out('\n== H. The survey window: everything inside about 10 by 10 km in one read (windows of 5 x 5 site tiles, stepped two tiles)')
    TILE, B, STEP = 2048, 5, 2
    reg = json.load(open(REPD_REG, encoding='utf-8'))['records']
    reg = [r for r in reg if r.get('latitude') is not None and r.get('longitude') is not None]
    uk = pq.ParquetFile(src).read(columns=['feature_index', 'feature_id', 'geometry_json', 'properties_json']).to_pylist()
    ukpt = [json.loads(r['geometry_json'])['coordinates'] for r in uk]
    pipe = [r for r in last if isinstance(r.get('latitude'), (int, float)) and isinstance(r.get('easting'), (int, float))
            and isinstance(r.get('northing'), (int, float))]
    points = ([[f['geometry']['coordinates'][1], f['geometry']['coordinates'][0]] for f in s9] + [[c[1], c[0]] for c in ukpt]
              + [[r['latitude'], r['longitude']] for r in reg] + [[r['latitude'], r['longitude']] for r in pipe])
    ways, wmeta = [], []
    off = 0
    for fn in LINE_FILES:
        for i, f in enumerate(L9[fn]):
            ways.append([[c[1], c[0]] for c in f['geometry']['coordinates']])
            wmeta.append((off + i, fn.replace('grid_', '').replace('.geojson', ''), f))
        off += len(L9[fn])
    tin, tout = os.path.join(HERE, 'scratch-in.json'), os.path.join(HERE, 'scratch-out.json')
    with open(tin, 'w') as f:
        json.dump({'points': points, 'ways': ways}, f)
    r = subprocess.run(['node', os.path.join(HERE, 'tiles.mjs'), CORE_JS, TILE_JS, tin, tout], capture_output=True, text=True)
    if r.returncode:
        out('   not run: ' + r.stderr.strip()[-300:])
    else:
        res_t = json.load(open(tout))
        os.remove(tin); os.remove(tout)
        en = res_t['points']
        n0, n2 = len(s9), len(uk)
        # cross-check of the shared conversion against grid coordinates the REPD pipeline edition carries beside its latitudes
        n3 = len(reg)
        chk = sorted(math.hypot(e - r_['easting'], n_ - r_['northing']) for r_, (e, n_) in zip(pipe, en[n0 + n2 + n3:]))
        en = en[:n0 + n2 + n3]
        if chk:
            out('   shared core (GRIDNAV.wgs84ToBng) against the easting and northing beside %d REPD positions: median %.1f m, 99th centile %.1f m, largest %.1f m'
                % (len(chk), chk[len(chk) // 2], chk[int(len(chk) * 0.99)], chk[-1]))

        def tile_ix(e, n_):
            return (int(e // TILE), int(n_ // TILE))

        def windows_of(ti, tj):       # windows (south-west tile indices, multiples of STEP) that hold tile (ti, tj)
            a0 = ((ti - B + 1) + STEP - 1) // STEP * STEP
            b0 = ((tj - B + 1) + STEP - 1) // STEP * STEP
            return [(a, b) for a in range(a0, ti + 1, STEP) for b in range(b0, tj + 1, STEP)]

        win = collections.defaultdict(lambda: {0: [], 1: [], 2: [], 3: []})
        for k, f in enumerate(s9):
            c = f['geometry']['coordinates']
            for w in windows_of(*tile_ix(*en[k])):
                win[w][0].append([k, c[0], c[1], f['properties']])
        for i, r_ in enumerate(uk):
            row = [r_['feature_index'], r_['feature_id'], ukpt[i][0], ukpt[i][1], json.loads(r_['properties_json'])]
            for w in windows_of(*tile_ix(*en[n0 + i])):
                win[w][2].append(row)
        for i, r_ in enumerate(reg):
            for w in windows_of(*tile_ix(*en[n0 + n2 + i])):
                win[w][3].append([str(r_.get('repd_ref')), r_])
        for (k, cls, f), tl in zip(wmeta, res_t['ways']):
            ws = set()
            for q in range(0, len(tl), 2):
                ws.update(windows_of(tl[q] // TILE, tl[q + 1] // TILE))
            row = [k, cls, f['geometry']['coordinates'], f['properties']]
            for w in ws:
                win[w][1].append(row)
        sizes = []
        heavy = None
        for w, d in win.items():
            doc = {'w': '%d/%d/%d' % (w[0] * TILE, w[1] * TILE, B * TILE), 'dies': {str(k): (v if v else None) for k, v in d.items()}}
            z = len(gzip.compress(json.dumps(doc, separators=(',', ':')).encode(), 6))
            rows_n = sum(len(v) for v in d.values())
            sizes.append((z, rows_n, w))
            if heavy is None or z > heavy[0]:
                heavy = (z, rows_n, w, {k: len(v) for k, v in d.items()})
        sizes.sort()
        zs = [x[0] for x in sizes]
        nat = gz_s + sum(len(gzip.compress(open(os.path.join(V9, fn), 'rb').read(), 6)) for fn in LINE_FILES) + zipb + len(gzip.compress(open(REPD_REG, 'rb').read(), 6))
        out('   windows holding anything: %d; one file each (every column kept): gzip median %d B, 90th centile %d B, 99th %d B, largest %d B; all files %.1f MB'
            % (len(zs), zs[len(zs) // 2], zs[int(len(zs) * 0.9)], zs[int(len(zs) * 0.99)], zs[-1], sum(zs) / 1e6))
        out('   the largest is %s with %d rows (substations %d, ways %d, UKPN sites %d, REPD projects %d)'
            % ('%d/%d/%d' % (heavy[2][0] * TILE, heavy[2][1] * TILE, B * TILE), heavy[1], heavy[3][0], heavy[3][1], heavy[3][2], heavy[3][3]))
        out('   one read at the K08 profile: median %.2f s, 99th centile %.2f s, largest %.2f s; today the same four layers are national files of %.1f MB: %.0f s'
            % (secs(zs[len(zs) // 2]), secs(zs[int(len(zs) * 0.99)]), secs(zs[-1]), nat / 1e6, secs(nat, 8)))

        # the window chosen for a target: the one whose centre is nearest; how far is the target from its edge?
        def chosen(e, n_):
            best = None
            for w in windows_of(*tile_ix(e, n_)):
                cx, cy = (w[0] + B / 2.0) * TILE, (w[1] + B / 2.0) * TILE
                d = max(abs(e - cx), abs(n_ - cy))
                if best is None or d < best[0]:
                    best = (d, w)
            return best[1], B * TILE / 2.0 - best[0]
        margins = sorted(chosen(e, n_)[1] for e, n_ in en)
        out('   the window chosen for each of %d targets (nearest centre): least distance from the target to the window edge %.0f m, median %.0f m'
            % (len(margins), margins[0], margins[len(margins) // 2]))
        # SSEN, already on the National Grid as published (its CRS is not stated by the source)
        sx = pq.ParquetFile(SSEN).read(columns=['location_x_m', 'location_y_m']).to_pylist()
        cw = collections.Counter()
        for r_ in sx:
            if r_['location_x_m'] is not None and r_['location_y_m'] is not None and math.isfinite(r_['location_x_m']) and math.isfinite(r_['location_y_m']):
                for w in windows_of(*tile_ix(r_['location_x_m'], r_['location_y_m'])):
                    cw[w] += 1
        cv = sorted(cw.values())
        out('   SSEN register rows, taken as National Grid metres (the source does not state its CRS): windows holding any %d, median %d rows, largest %d rows'
            % (len(cv), cv[len(cv) // 2], cv[-1]))
        out('   a body\'s tile is arithmetic from its position (GRIDNAV.wgs84ToBng, then floor to %d m): no registry, no index; tile pitch from %s'
            % (res_t['tile_m'], 'ventus-grid-engine engine/site-tile.js:23'))

out('\nInputs: gridatlas@8a065b9f atlas/releases/202608300453-atlas-v9/data; globalgrid2050@9a12d0e2 repd_grid_atlasv7/data and '
    'uk_renewables_pipeline; data-gridatlas@8bf88da9 202608291237-data-gridatlas/data/partitions; data-grid-gb@4a9cef6c '
    'ukpn-secondary/202612010912, ssen-substations/202612020918-46849525115, derived; cosmic@dd154210 tools/explore/theme/pilot-graph.json')
out('Section H also reads cosmic@dd154210 tools/explore/theme/gridnav-core.js, ventus-grid-engine@ad566356 engine/site-tile.js and '
    'gridatlas@8a065b9f data/repd_browser_registry_202611132345.json')
out('Run: python3 -I measure.py V9_DATA V7_DATA PARTITIONS UKPN_DIR SSEN_PARQUET REPD_PIPELINE DERIVED GRAPH_JSON [CORE_JS TILE_JS REPD_REG] '
    '(pyarrow 26.0.1, duckdb 2.0.1, networkx 3.7, node 22)')
