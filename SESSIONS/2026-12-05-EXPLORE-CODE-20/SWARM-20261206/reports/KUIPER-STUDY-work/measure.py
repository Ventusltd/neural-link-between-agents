#!/usr/bin/env python3
"""KUIPER-STUDY measurements (read only). Usage:
  python3 -I measure.py SUBS_PARQUET UKPN_PARQUET GRAPH_JSON
Prints: M1 shots spread, M2 golden-prefix evenness, M3 edges inside clusters. Deterministic (fixed seeds)."""
import hashlib, json, math, random, sys
import pyarrow.parquet as pq

G32 = 2654435769
STEP64 = 0x9E3779B97F4A7C15
R_KM = 6378.137


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R_KM * math.asin(min(1.0, math.sqrt(h)))


def xy2d(order, x, y):
    """Hilbert curve index of cell (x, y) on a 2^order grid (standard)."""
    d = 0
    s = 1 << (order - 1)
    while s > 0:
        rx = 1 if (x & s) else 0
        ry = 1 if (y & s) else 0
        d += s * s * ((3 * rx) ^ ry)
        if ry == 0:
            if rx == 1:
                x, y = s - 1 - x, s - 1 - y
            x, y = y, x
        s >>= 1
    return d


BB = (-8.8, 49.7, 2.0, 61.0)  # lon0, lat0, lon1, lat1


def hilbert_key(lat, lon, order=16):
    n = (1 << order) - 1
    x = int(max(0, min(n, (lon - BB[0]) / (BB[2] - BB[0]) * n)))
    y = int(max(0, min(n, (lat - BB[1]) / (BB[3] - BB[1]) * n)))
    return xy2d(order, x, y)


def shots(size, seed, count):
    rotation = random.Random(seed).getrandbits(64)
    mask = (1 << 64) - 1
    out = {}
    for k in range(size * 4):
        if len(out) == count:
            break
        out[(((rotation + k * STEP64) & mask) * size) >> 64] = None
    return list(out), rotation


def mean_nnd(pts):
    tot = 0.0
    mn = 1e18
    for i, p in enumerate(pts):
        best = 1e18
        for j, q in enumerate(pts):
            if i != j:
                d = hav(p, q)
                if d < best:
                    best = d
        tot += best
        mn = min(mn, best)
    return tot / len(pts), mn


def cell(lat, lon, km):
    return (int(math.floor(lon * math.cos(math.radians(52.5)) * 111.32 / km)), int(math.floor(lat * 110.57 / km)))


def evenness(points, chosen, fine_km, coarse_km, min_full=20):
    N, n = len(points), len(chosen)
    p = n / N
    full_f, sel_f, full_c, sel_c = {}, set(), {}, {}
    for i, (la, lo) in enumerate(points):
        full_f[cell(la, lo, fine_km)] = 1
        c = cell(la, lo, coarse_km)
        full_c[c] = full_c.get(c, 0) + 1
    for i in chosen:
        la, lo = points[i]
        sel_f.add(cell(la, lo, fine_km))
        c = cell(la, lo, coarse_km)
        sel_c[c] = sel_c.get(c, 0) + 1
    zs = []
    for c, f in full_c.items():
        if f >= min_full:
            zs.append((sel_c.get(c, 0) - p * f) / math.sqrt(p * (1 - p) * f))
    rms = math.sqrt(sum(z * z for z in zs) / len(zs)) if zs else float('nan')
    empty = sum(1 for c, f in full_c.items() if f >= min_full and sel_c.get(c, 0) == 0)
    return len(sel_f) / len(full_f), rms, empty, len(zs)


def load_points(path):
    t = pq.read_table(path, columns=['feature_index', 'feature_id', 'geometry_json', 'properties_json']).to_pylist()
    t.sort(key=lambda r: r['feature_index'])
    out = []
    for r in t:
        g = json.loads(r['geometry_json'])
        pr = json.loads(r['properties_json']) if r['properties_json'] else {}
        out.append((g['coordinates'][1], g['coordinates'][0], r['feature_id'], pr))
    return out


def cls_of(v):
    mx = 0.0
    for tkn in str(v or '').replace(',', ';').replace(':', ';').split(';'):
        try:
            x = float(tkn)
        except ValueError:
            continue
        mx = max(mx, x)
    return 400 if mx >= 350000 else 275 if mx >= 200000 else 132 if mx >= 100000 else 66 if mx >= 50000 else 33 if mx > 0 else None


def main():
    subs_p, ukpn_p, graph_p = sys.argv[1:4]
    subs = load_points(subs_p)
    N = len(subs)
    pts = [(s[0], s[1]) for s in subs]
    print('substations', N, 'sha256', hashlib.sha256(open(subs_p, 'rb').read()).hexdigest()[:16])
    order_file = list(range(N))
    order_hil = sorted(range(N), key=lambda i: (hilbert_key(*pts[i]), i))
    order_str = sorted(range(N), key=lambda i: 's%d' % i)
    classes = [cls_of(s[3].get('voltage')) for s in subs]
    cc = {}
    for c in classes:
        cc[c] = cc.get(c, 0) + 1
    print('classes', sorted(cc.items(), key=lambda kv: (kv[0] is None, kv[0])))
    print('identity: feature_id empty in', sum(1 for x in subs if x[2] is None), 'of', N, 'rows; the row number (feature_index) is the only number a substation has in this release')

    print('\n== M1 Vogel shots over the substations, seed 20261206')
    rng = random.Random(1)
    for count in (8, 16, 20):
        pos, rot = shots(N, 20261206, count)
        mc = sorted(mean_nnd([pts[i] for i in rng.sample(range(N), count)])[0] for _ in range(2000))
        for name, order in (('file order (numeric feature_index)', order_file), ('Hilbert order', order_hil), ("string sort of 's<N>'", order_str)):
            ids = [order[p] for p in pos]
            m, mn = mean_nnd([pts[i] for i in ids])
            pct = sum(1 for v in mc if v < m) / len(mc)
            print('  %2d shots, %-36s mean nearest-neighbour %6.1f km, min %6.1f km, beats %5.1f%% of 2000 random samples (random median %5.1f km)'
                  % (count, name, m, mn, 100 * pct, mc[len(mc) // 2]))
        if count == 8:
            print('     rotation', rot, 'positions', pos, 'feature_index sample (file order)', [order_file[p] for p in pos])

    def golden_order(order):
        ranks = sorted(range(len(order)), key=lambda j: ((j * G32) & 0xFFFFFFFF, j))
        return [order[j] for j in ranks]

    print('\n== M2a golden prefix over the substations (never hide a voltage)')
    gf, gh = golden_order(order_file), golden_order(order_hil)
    for n in (100, 500, 2000):
        for name, ch in (('first n rows of the file', order_file[:n]), ('golden prefix, file order', gf[:n]), ('golden prefix, Hilbert order', gh[:n])):
            cov, rms, empty, cells = evenness(pts, ch, 25, 100, 20)
            share = {}
            for i in ch:
                share[classes[i]] = share.get(classes[i], 0) + 1
            exp = {c: n * v / N for c, v in cc.items()}
            print('  n=%4d %-30s 25 km cells covered %5.1f%%, rms z (100 km cells) %5.2f, empty coarse cells %2d of %d, per class got/expected %s'
                  % (n, name, 100 * cov, rms, empty, cells,
                     ' '.join('%s:%d/%.0f' % (c, share.get(c, 0), exp[c]) for c in sorted(cc, key=lambda x: (x is None, x)))))

    uk = load_points(ukpn_p)
    U = len(uk)
    upts = [(s[0], s[1]) for s in uk]
    print('\n== M2b golden prefix over UKPN secondaries', U, 'sha256', hashlib.sha256(open(ukpn_p, 'rb').read()).hexdigest()[:16])
    uids = [x[2] for x in uk]
    print('  identity: site ids distinct', len(set(uids)) == U, '; rows sorted by site id', uids == sorted(uids), '; empty ids', sum(1 for x in uids if not x))
    uf = list(range(U))
    uh = sorted(range(U), key=lambda i: (hilbert_key(*upts[i]), i))
    uhash = sorted(range(U), key=lambda i: (int(hashlib.sha256(uk[i][2].encode()).hexdigest()[:8], 16), i))
    ugf, ugh = golden_order(uf), golden_order(uh)
    for n in (1500, 3000, 4096, 6000, 12000, 20000):
        for name, ch in (('first n rows of the file', uf[:n]), ('golden prefix, file (site id) order', ugf[:n]),
                         ('golden prefix, Hilbert order', ugh[:n]), ('hash of site id, smallest n', uhash[:n])):
            cov, rms, empty, cells = evenness(upts, ch, 5, 20, 20)
            print('  n=%5d %-36s 5 km cells covered %5.1f%%, rms z (20 km cells) %6.2f, empty coarse cells %3d of %d'
                  % (n, name, 100 * cov, rms, empty, cells))

    print('  nested prefixes (1500 inside 6000, golden over site id order):', set(ugf[:1500]) <= set(ugf[:6000]))
    print('\n== M3 inferred links inside clusters (graph nodes incl. junctions)')
    g = json.load(open(graph_p))
    nodes, edges = g['nodes'], g['edges']
    print('  nodes', len(nodes), 'edges', len(edges), 'substations connected', g['stats']['substations_connected'], 'of', g['stats']['substations'])
    def inside(lab):
        return sum(1 for e in edges if lab[e[0]] == lab[e[1]]) / len(edges)
    lab_kv = [n[3] for n in nodes]
    print('  by voltage class of the node: clusters %d, links inside %.1f%%' % (len(set(lab_kv)), 100 * inside(lab_kv)))
    for km in (50, 100, 200):
        lab = [cell(n[1], n[2], km) for n in nodes]
        print('  by %3d km cell: clusters %d, links inside %.1f%%' % (km, len(set(lab)), 100 * inside(lab)))
    try:
        import networkx as nx
        from networkx.algorithms.community import greedy_modularity_communities, modularity
        G = nx.Graph()
        G.add_nodes_from(range(len(nodes)))
        for e in edges:
            if e[0] != e[1]:
                G.add_edge(e[0], e[1])
        comms = greedy_modularity_communities(G)
        lab = [0] * len(nodes)
        for ci, c in enumerate(comms):
            for v in c:
                lab[v] = ci
        sizes = sorted((len(c) for c in comms), reverse=True)
        print('  by greedy modularity (Clauset-Newman-Moore, networkx %s): clusters %d (of size>1: %d), largest %d, links inside %.1f%%, modularity %.3f'
              % (nx.__version__, len(comms), sum(1 for s in sizes if s > 1), sizes[0], 100 * inside(lab), modularity(G, comms)))
    except Exception as ex:  # pragma: no cover
        print('  networkx not available:', ex)


if __name__ == '__main__':
    main()
