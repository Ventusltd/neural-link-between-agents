#!/usr/bin/env python3
"""K06 measurements for the schematic (the whole network as a Kuiper wafer). Read only: no network, no browser.

Usage:
  python3 -I measure.py SUBS_PARQUET GRAPH_JSON NET_JSON POINTS_JSON UKPN_SITES_PARQUET SSEN_PARQUET GALAXY_PY UKPN_MAP_PARQUET

Inputs (public data, pinned; nothing is written to any of them):
  SUBS_PARQUET        data-gridatlas@8bf88da9 202608291237-data-gridatlas/data/partitions/grid_substations.parquet
                      (OpenStreetMap contributors, ODbL 1.0; the 5,800 substations of GridAtlas release atlas-v9)
  GRAPH_JSON          cosmic@1b975ca3 tools/explore/theme/pilot-graph.json, sha256 c87b8b41 (inferred links; illustrative)
  NET_JSON, POINTS_JSON  data-grid-gb@4a9cef6c derived/gb-transmission-network.v1.json and connection-points.v3.json
                      (NESO Electricity Ten Year Statement 2025, Appendix B; NESO's information, licence not confirmed:
                      data-grid-gb NOTICE)
  UKPN_SITES_PARQUET  data-grid-gb@4a9cef6c ukpn-secondary/202612010912/ukpn_sites.parquet (UK Power Networks, CC BY 4.0)
  SSEN_PARQUET        data-grid-gb@4a9cef6c ssen-substations/202612020918-46849525115/ssen_substations.parquet (SSEN, CC BY 4.0)
  UKPN_MAP_PARQUET    data-grid-gb@4a9cef6c ukpn-secondary/202612010912/grid_ukpn_secondary.parquet (the placed sites; CC BY 4.0)
  GALAXY_PY           cosmic@1b975ca3 tools/explore/repokuiper/kuiper_galaxy.py: the estate's own community code
                      (communities(), lines 55-94), run unchanged on the grid graph. No new algorithm is written here.

Laws used, with their keys:
  placement   key k at radius sqrt(k + 0.5), turned ((k * 2654435769) mod 2^32) / 2^32 of a circle
              (kuiper-belt@2bc002f1 index.html:251-252; the same line in see-through/202611020012/kuiper-law.js keyPlace)
  die         hex cell by issued number; radius 0.49 * sqrt(capacity / largest capacity), floor 0.14; capacity doubles
              (cosmic@1b975ca3 tools/explore/visual/app.js:171-187). Ported here only to measure.
  hashed die  u = sha256(key)[:32 bits]; r = R sqrt(u / 2^32); angle from imul(u, 2654435769) (same file, 190-193)
  limits      law@53c6c321 laws.json: L12 one thing per 20 to 50 resolution elements; L13 resolved + held + outside = whole
Also read for the design, not computed here (keys for the record):
  ring area by count  globalgrid2050@9a12d0e2 kuiper-grid/i0089/releases/003100000000-kuiper-shell/conductor.html:158-162
  a grid schematic that re-lays stations for each query ("keep the sequence, drop the miles"), so no station has an
                      address: globalgrid2050@9a12d0e2 kuiper-grid/i0089/cartridges/008900000000-kuiper-programs.js:451-455
  a star is a line of code, re-keyed as the code grows: kuiper-belt@2bc002f1 see-through/202611020012/descent.js:11,971-981
Frame: 390 x 678 px, the frame K07 measured (a 390 x 844 phone less the strip above and the row, ticker and credit below).
Deterministic: fixed seeds; the same inputs give the same text.
"""
import collections
import hashlib
import importlib.util
import json
import math
import random
import sys

import numpy as np
import pyarrow.parquet as pq

SUBS, GRAPH, NET, POINTS, UKPN_SITES, SSEN, GALAXY_PY, UKPN_MAP = sys.argv[1:9]
W, H = 390.0, 678.0
R_FRAME = 187.0                 # wafer radius in px: half the width less 8 px
RIM = 9.0                       # px kept at the edge for the aggregated secondaries band
G32 = 2654435769
TWO32 = 4294967296
R_KM = 6378.137
CLASS_ORDER = (400, 275, 132, 66, 33)


def sha16(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]


def key_place(k):
    m = ((k % TWO32) * G32) % TWO32
    th = 2 * math.pi * m / TWO32
    r = math.sqrt(k + 0.5)
    return r * math.cos(th), r * math.sin(th)


def hex_cell(i):
    """cosmic tools/explore/visual/app.js:171-179 hexCell, ported line for line."""
    if i == 0:
        return (0.0, 0.0)
    ring = 1
    while 1 + 3 * ring * (ring + 1) <= i:
        ring += 1
    j = i - (1 + 3 * ring * (ring - 1))
    side, off = j // ring, j % ring
    dirs = [(1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1)]
    qq, rr = dirs[4][0] * ring, dirs[4][1] * ring
    for s in range(side):
        qq += dirs[s][0] * ring
        rr += dirs[s][1] * ring
    qq += dirs[side][0] * off
    rr += dirs[side][1] * off
    return (qq + rr / 2.0, rr * math.sqrt(3) / 2.0)


def cls_of(v):
    mx = 0.0
    for t in str(v or '').replace(',', ';').replace(':', ';').split(';'):
        try:
            mx = max(mx, float(t))
        except ValueError:
            pass
    return 400 if mx >= 350000 else 275 if mx >= 200000 else 132 if mx >= 100000 else 66 if mx >= 50000 else 33 if mx > 0 else None


def hav(la1, lo1, la2, lo2):
    a, b, c, d = map(math.radians, (la1, lo1, la2, lo2))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 2 * R_KM * math.asin(min(1.0, math.sqrt(h)))


def nn_px(xy):
    """Nearest-neighbour distance in px for every point (grid search)."""
    c = 16.0
    g = collections.defaultdict(list)
    for i, (x, y) in enumerate(xy):
        g[(int(x // c), int(y // c))].append(i)
    res = []
    for i, (x, y) in enumerate(xy):
        cx, cy = int(x // c), int(y // c)
        best = 1e9
        for r in range(0, 40):
            for gx in range(cx - r, cx + r + 1):
                for gy in range(cy - r, cy + r + 1):
                    if max(abs(gx - cx), abs(gy - cy)) != r:
                        continue
                    for j in g.get((gx, gy), ()):
                        if j != i:
                            best = min(best, math.hypot(xy[j][0] - x, xy[j][1] - y))
            if best <= r * c:
                break
        res.append(best)
    return res


def resolve_line(name, xy, total=None):
    d = nn_px(xy)
    n = len(xy)
    cells = len(set((int(x // 2), int(y // 2)) for x, y in xy))
    s = sorted(d)
    return ('  %-44s bodies %5d | 4.5 px clear %5d | 16 px clear %5d | gap min %5.2f median %5.2f px | distinct 2 px cells %5d, held %5d'
            % (name, n, sum(1 for v in d if v >= 4.5), sum(1 for v in d if v >= 16), s[0], s[n // 2], cells, n - cells))


def crossings(seg):
    """Count pairs of chords that cross properly (shared end points do not count). seg: array (n, 4)."""
    seg = np.asarray(seg, dtype=np.float64)
    n = len(seg)
    x1, y1, x2, y2 = seg[:, 0], seg[:, 1], seg[:, 2], seg[:, 3]
    total = 0
    for i in range(n - 1):
        ax, ay, bx, by = x1[i], y1[i], x2[i], y2[i]
        cx, cy, dx, dy = x1[i + 1:], y1[i + 1:], x2[i + 1:], y2[i + 1:]
        o1 = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        o2 = (bx - ax) * (dy - ay) - (by - ay) * (dx - ax)
        o3 = (dx - cx) * (ay - cy) - (dy - cy) * (ax - cx)
        o4 = (dx - cx) * (by - cy) - (dy - cy) * (bx - cx)
        total += int(np.count_nonzero((o1 * o2 < 0) & (o3 * o4 < 0)))
    return total


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(np.float64)
    rb = np.argsort(np.argsort(b)).astype(np.float64)
    ra -= ra.mean()
    rb -= rb.mean()
    return float((ra * rb).sum() / math.sqrt((ra * ra).sum() * (rb * rb).sum()))


def main():
    # ------------------------------------------------------------------ A. inputs
    rows = pq.read_table(SUBS, columns=['feature_index', 'feature_id', 'geometry_json', 'properties_json',
                                        'original_feature_sha256']).to_pylist()
    rows.sort(key=lambda r: r['feature_index'])
    N = len(rows)
    lat, lon, cls, named, oper = [], [], [], 0, 0
    for r in rows:
        g = json.loads(r['geometry_json'])
        pr = json.loads(r['properties_json']) if r['properties_json'] else {}
        lon.append(g['coordinates'][0])
        lat.append(g['coordinates'][1])
        cls.append(cls_of(pr.get('voltage')))
        named += 1 if (pr.get('name') or '').strip() else 0
        oper += 1 if (pr.get('operator') or '').strip() else 0
    by_cls = collections.Counter(cls)
    print('A. INPUTS')
    print('  substations %d (sha256 %s); by class %s; named %d; with an operator tag %d; with a content hash per feature %d'
          % (N, sha16(SUBS), {c: by_cls[c] for c in CLASS_ORDER}, named, oper,
             sum(1 for r in rows if r['original_feature_sha256'])))
    print('  permanent number in the release: feature_id empty in %d of %d rows; the row number is used below as the ordinal'
          % (sum(1 for r in rows if not r['feature_id']), N))

    gj = json.load(open(GRAPH))
    nodes, edges = gj['nodes'], gj['edges']
    NN = len(nodes)
    is_sub = [str(n[0]).startswith('s') for n in nodes]
    row_of = [int(str(n[0])[1:]) if is_sub[i] else None for i, n in enumerate(nodes)]
    node_of_row = {row_of[i]: i for i in range(NN) if is_sub[i]}
    linked_rows = sorted(node_of_row)
    belt_rows = [i for i in range(N) if i not in node_of_row]
    kinds = collections.Counter(''.join(sorted(('s' if is_sub[e[0]] else 'j', 's' if is_sub[e[1]] else 'j'))) for e in edges)
    print('  graph (sha256 %s): %d nodes = %d substations + %d inferred tees; %d links (substation to substation %d, to a tee %d, tee to tee %d)'
          % (sha16(GRAPH), NN, len(linked_rows), NN - len(linked_rows), len(edges), kinds['ss'], kinds['js'], kinds['jj']))
    lk = collections.Counter(cls[r] for r in linked_rows)
    bk = collections.Counter(cls[r] for r in belt_rows)
    print('  with a recorded link: %d (%s); link not recorded: %d (%s)'
          % (len(linked_rows), {c: lk[c] for c in CLASS_ORDER}, len(belt_rows), {c: bk[c] for c in CLASS_ORDER}))
    deg = collections.Counter()
    for e in edges:
        deg[e[0]] += 1
        deg[e[1]] += 1
    sd = sorted(deg[node_of_row[r]] for r in linked_rows)
    print('  links per linked substation: median %d, 90th percentile %d, most %d' % (sd[len(sd) // 2], sd[int(0.9 * len(sd))], sd[-1]))

    # ------------------------------------------------------------------ B. clusters by the estate's own community code
    spec = importlib.util.spec_from_file_location('kuiper_galaxy', GALAXY_PY)
    kg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kg)

    def run_communities(edge_list):
        und = collections.Counter()
        names = set()
        for e in edge_list:
            a, b = str(nodes[e[0]][0]), str(nodes[e[1]][0])
            if a == b:
                continue
            und[(a, b) if a < b else (b, a)] += 1
            names.add(a)
            names.add(b)
        groups, _deg = kg.communities(und, names)
        lab = {}
        for ci, (_label, _hub, members) in enumerate(groups):
            for m in members:
                lab[m] = ci
        return groups, lab

    groups, lab = run_communities(edges)
    idx_of = {str(n[0]): i for i, n in enumerate(nodes)}
    node_lab = [lab[str(n[0])] for n in nodes]
    inside = sum(1 for e in edges if node_lab[e[0]] == node_lab[e[1]])
    between_pairs = collections.Counter()
    for e in edges:
        a, b = node_lab[e[0]], node_lab[e[1]]
        if a != b:
            between_pairs[(min(a, b), max(a, b))] += 1
    sizes_nodes = sorted((len(g[2]) for g in groups), reverse=True)
    subs_in = [sorted(row_of[idx_of[m]] for m in g[2] if is_sub[idx_of[m]]) for g in groups]
    sizes_subs = sorted((len(s) for s in subs_in), reverse=True)
    print('B. CLUSTERS, by the estate\'s own community code run unchanged on the grid graph (%s)' % kg.RULES.split(':')[0])
    print('  clusters %d; nodes per cluster: most %d, median %d, least %d; substations per cluster: most %d, median %d, least %d'
          % (len(groups), sizes_nodes[0], sizes_nodes[len(sizes_nodes) // 2], sizes_nodes[-1],
             sizes_subs[0], sizes_subs[len(sizes_subs) // 2], sizes_subs[-1]))
    print('  links inside a cluster: %d of %d (%.1f%%); links between clusters: %d, joining %d pairs of clusters (most between one pair %d)'
          % (inside, len(edges), 100.0 * inside / len(edges), len(edges) - inside, len(between_pairs),
             max(between_pairs.values()) if between_pairs else 0))
    lab_kv = [n[3] for n in nodes]
    print('  for comparison, links inside when the cluster is the voltage class of the node: %.1f%%'
          % (100.0 * sum(1 for e in edges if lab_kv[e[0]] == lab_kv[e[1]]) / len(edges)))
    mixes = [collections.Counter(cls[r] for r in s) for s in subs_in]
    print('  clusters holding more than one voltage class: %d of %d; holding a 400 or 275 kV substation: %d'
          % (sum(1 for m in mixes if len(m) > 1), len(groups), sum(1 for m in mixes if m.get(400) or m.get(275))))

    # stability: does an unchanged substation keep its cluster when the graph changes a little?
    print('  stability of a recomputed clustering (the same code, after a small change to the links):')
    old = {str(n[0]): node_lab[i] for i, n in enumerate(nodes)}
    for label, frac, seed in (('1% of links removed', 0.01, 1), ('1% of links removed', 0.01, 2), ('5% of links removed', 0.05, 3)):
        rng = random.Random(seed)
        keep = [e for e in edges if rng.random() >= frac]
        g2, lab2 = run_communities(keep)
        over = collections.Counter()
        for name, c2 in lab2.items():
            over[(old[name], c2)] += 1
        used_old, used_new, match = set(), set(), {}
        for (co, cn), _n in sorted(over.items(), key=lambda kv: (-kv[1], kv[0])):
            if co in used_old or cn in used_new:
                continue
            match[co] = cn
            used_old.add(co)
            used_new.add(cn)
        subs_names = [str(nodes[node_of_row[r]][0]) for r in linked_rows]
        moved = sum(1 for nm in subs_names if nm not in lab2 or match.get(old[nm]) != lab2[nm])
        print('    %-20s (seed %d, %d links left): clusters %d; substations whose cluster changed %d of %d (%.1f%%)'
              % (label, seed, len(keep), len(g2), moved, len(subs_names), 100.0 * moved / len(subs_names)))

    # ------------------------------------------------------------------ C. layouts on one phone frame
    print('C. ONE PHONE FRAME, %d x %d px: can every substation be told apart?' % (W, H))
    cxw, cyw = W / 2.0, R_FRAME + 8.0
    # C0 the map, by place (K07's arithmetic)
    s_, n_, w_, e_ = min(lat) - 0.05, max(lat) + 0.05, min(lon) - 0.05, max(lon) + 0.05
    kx = math.cos(math.radians((s_ + n_) / 2))
    sc = min(W / ((e_ - w_) * kx), H / (n_ - s_))
    xy_map = [((lon[i] - w_) * kx * sc, (n_ - lat[i]) * sc) for i in range(N)]
    print(resolve_line('map, by place (%.2f km per px)' % (111.32 / sc), xy_map))
    # C1 one wafer, ordinal = row, the law verbatim
    u1 = R_FRAME / math.sqrt(N)
    xy_w1 = []
    for i in range(N):
        x, y = key_place(i)
        xy_w1.append((cxw + u1 * x, cyw - u1 * y))
    print(resolve_line('one wafer, issued ordinal (unit %.3f px)' % u1, xy_w1))
    # C2 one die, hashed keys
    xy_h = []
    for i in range(N):
        u = int(hashlib.sha256(('grid_substations:%d' % i).encode()).hexdigest()[:8], 16)
        r = R_FRAME * math.sqrt(u / TWO32)
        th = 2 * math.pi * ((u * G32) % TWO32) / TWO32
        xy_h.append((cxw + r * math.cos(th), cyw - r * math.sin(th)))
    print(resolve_line('one die, hashed key (no ordinal issued)', xy_h))
    # C3 voltage classes as annuli of one wafer (the lane text read literally): key = class base + seat in class
    base, acc = {}, 0
    for c in CLASS_ORDER:
        base[c] = acc
        acc += by_cls[c]
    seat_c = collections.Counter()
    key_v = [0] * N
    for i in range(N):
        key_v[i] = base[cls[i]] + seat_c[cls[i]]
        seat_c[cls[i]] += 1
    xy_v = []
    for i in range(N):
        x, y = key_place(key_v[i])
        xy_v.append((cxw + u1 * x, cyw - u1 * y))
    print(resolve_line('voltage classes as annuli of one wafer', xy_v))
    print('    annulus outer radii in px: %s' % ', '.join('%s kV %.0f' % (c, u1 * math.sqrt(base[c] + by_cls[c])) for c in CLASS_ORDER))

    # C4 the design: a core of cluster dies inside a belt of the substations whose link is not recorded
    dies = [ci for ci in range(len(groups)) if subs_in[ci]]            # a cluster of tees alone is not a Kuiper
    order = sorted(dies, key=lambda ci: (subs_in[ci][0], ci))          # numbered by first appearance in the release
    number = {ci: n for n, ci in enumerate(order)}
    caps = {}
    for ci in dies:
        c = 1
        while c < len(subs_in[ci]):
            c *= 2
        caps[ci] = c
    maxcap = max(caps.values())
    dmax = max(math.hypot(*hex_cell(number[ci])) for ci in dies)
    print('  clusters that hold a substation (the Kuipers): %d of %d; the other %d hold inferred tees only'
          % (len(dies), len(groups), len(groups) - len(dies)))
    r_belt = R_FRAME - RIM - 2.0
    best = None
    for K0 in (1024, 2048, 4096):
        unit = r_belt / math.sqrt(K0 + len(belt_rows))
        r_core = unit * math.sqrt(K0) - 3.0
        pitch = r_core / (dmax + 0.49)
        die = {ci: pitch * max(0.14, 0.49 * math.sqrt(caps[ci] / maxcap)) for ci in dies}
        centre = {ci: (cxw + pitch * hex_cell(number[ci])[0], cyw - pitch * hex_cell(number[ci])[1]) for ci in dies}
        pos = {}
        for ci in dies:
            for s, r in enumerate(subs_in[ci]):
                x, y = key_place(s)
                k = die[ci] / math.sqrt(caps[ci])
                pos[r] = (centre[ci][0] + k * x, centre[ci][1] - k * y)
        for j, r in enumerate(belt_rows):
            x, y = key_place(K0 + j)
            pos[r] = (cxw + unit * x, cyw - unit * y)
        xy_d = [pos[i] for i in range(N)]
        print('  the design with the belt starting at key %d: belt unit %.3f px, core radius %.0f px, die pitch %.1f px, die radius %.1f to %.1f px'
              % (K0, unit, r_core, pitch, min(die.values()), max(die.values())))
        print(resolve_line('    belt only (link not recorded)', [pos[r] for r in belt_rows]))
        print(resolve_line('    core only (inside %d dies)' % len(dies), [pos[r] for r in linked_rows]))
        print(resolve_line('    whole wafer', xy_d))
        dc = nn_px([centre[ci] for ci in dies])
        print('    die centres: nearest other centre min %.1f px, median %.1f px (the engine\'s hit radius is 16 px)'
              % (min(dc), sorted(dc)[len(dc) // 2]))
        if K0 == 2048:
            best = (K0, unit, r_core, pitch, die, centre, dict(pos))
    K0, unit, r_core, pitch, die, centre, pos = best
    print('  the design is measured below with the belt starting at key %d' % K0)
    # an opened die: the cluster fills the wafer circle
    print('  an opened Kuiper (one cluster filling the %d px circle), by capacity:' % int(R_FRAME))
    for cap in sorted(set(caps.values())):
        n_c = sum(1 for ci in caps if caps[ci] == cap)
        pts = [(R_FRAME / math.sqrt(cap) * key_place(s)[0], R_FRAME / math.sqrt(cap) * key_place(s)[1]) for s in range(cap)]
        d = sorted(nn_px(pts))
        print('    capacity %4d: %2d clusters; seats %.1f px apart at least (median %.1f)' % (cap, n_c, d[0], d[len(d) // 2]))
    print('  belt keys %d to %d; a key is never reused' % (K0, K0 + len(belt_rows) - 1))
    import gzip
    reg = {'schema': 'pilot-clusters.v1 (sketch)', 'belt_from': K0,
           'clusters': [[number[ci], caps[ci], subs_in[ci]] for ci in order],
           'belt': belt_rows}
    raw = json.dumps(reg, separators=(',', ':')).encode()
    print('  the registry of issued numbers and seats (cluster number, capacity, member rows in seat order; belt rows in seat order): %d bytes, %d gzip'
          % (len(raw), len(gzip.compress(raw, 6))))
    db = sorted(nn_px([pos[r] for r in belt_rows]))
    print('  the belt needs a zoom of %.1fx for its bodies to stand 16 px apart (median gap %.2f px)' % (16.0 / db[len(db) // 2], db[len(db) // 2]))
    px = W * H
    print('  law L12 on this frame: %d px; 5,800 bodies is one per %.0f px (CSS), one per %.0f device px at ratio 2, one per %.0f at ratio 3'
          % (px, px / N, 4 * px / N, 9 * px / N))
    wafer_area = math.pi * R_FRAME * R_FRAME
    print('  inside the wafer circle alone: one body per %.1f px (CSS), %.0f device px at ratio 2, %.0f at ratio 3'
          % (wafer_area / N, 4 * wafer_area / N, 9 * wafer_area / N))

    # ------------------------------------------------------------------ D. chords
    print('D. LINES AS CHORDS: the %d links drawn straight between their ends' % len(edges))
    adj = collections.defaultdict(list)
    for e in edges:
        adj[e[0]].append(e[1])
        adj[e[1]].append(e[0])

    def with_tees(sub_xy):
        """Tees take the mean place of what they join (iterated); substations are fixed."""
        P = np.zeros((NN, 2))
        fixed = np.zeros(NN, dtype=bool)
        for i in range(NN):
            if is_sub[i]:
                P[i] = sub_xy[row_of[i]]
                fixed[i] = True
        mean = P[fixed].mean(axis=0)
        P[~fixed] = mean
        free = [i for i in range(NN) if not fixed[i]]
        for _ in range(400):
            for i in free:
                P[i] = np.mean([P[j] for j in adj[i]], axis=0)
        return P

    def chord_stats(name, P, labels=None):
        seg = np.array([[P[e[0]][0], P[e[0]][1], P[e[1]][0], P[e[1]][1]] for e in edges])
        ln = np.hypot(seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1])
        cr = crossings(seg)
        ins = ''
        if labels is not None:
            ins = ' | both ends in one ring %.1f%%' % (100.0 * sum(1 for e in edges if labels[e[0]] == labels[e[1]]) / len(edges))
        print('  %-44s chords crossing: %7d pairs | chord length median %5.1f px, total %7.0f px%s' % (name, cr, float(np.median(ln)), float(ln.sum()), ins))
        return cr

    P_map = np.zeros((NN, 2))
    for i, n in enumerate(nodes):
        P_map[i] = ((n[2] - w_) * kx * sc, (n_ - n[1]) * sc)
    c_map = chord_stats('map, by place', P_map)
    c_w1 = chord_stats('one wafer, issued ordinal', with_tees(xy_w1))
    c_v = chord_stats('voltage classes as annuli', with_tees(xy_v), labels=lab_kv)
    P_d = with_tees([pos[i] for i in range(N)])
    c_d = chord_stats('the design: cluster dies and belt', P_d, labels=node_lab)
    # inside the dies only, and the same links on the map
    in_edges = [e for e in edges if node_lab[e[0]] == node_lab[e[1]]]
    seg_in_d = np.array([[P_d[e[0]][0], P_d[e[0]][1], P_d[e[1]][0], P_d[e[1]][1]] for e in in_edges])
    seg_in_m = np.array([[P_map[e[0]][0], P_map[e[0]][1], P_map[e[1]][0], P_map[e[1]][1]] for e in in_edges])
    per_d = per_m = 0
    worst = (0, 0, 0)
    per = []
    for ci in dies:
        sel = [k for k, e in enumerate(in_edges) if node_lab[e[0]] == ci]
        a, b = (crossings(seg_in_d[sel]), crossings(seg_in_m[sel])) if len(sel) >= 2 else (0, 0)
        per.append((len(sel), a, b))
        per_d += a
        per_m += b
        if a > worst[0]:
            worst = (a, b, len(sel))
    print('  crossings counted inside each cluster and summed: the design %d, the same links on the map %d; the worst cluster has %d chords crossing %d times (%d on the map)'
          % (per_d, per_m, worst[2], worst[0], worst[1]))
    per.sort()
    mid = per[len(per) // 2]
    print('  the median cluster has %d chords crossing %d times (%d on the map); clusters whose chords do not cross at all: %d of %d (on the map %d)'
          % (mid[0], mid[1], mid[2], sum(1 for p in per if p[1] == 0), len(per), sum(1 for p in per if p[2] == 0)))
    print('  the chosen body alone: a linked substation has %d chords at the median and %d at most, so its own chords are always legible' % (sd[len(sd) // 2], sd[-1]))

    # ------------------------------------------------------------------ E. what each view can and cannot show
    print('E. WHAT THE MAP NEEDS TO SHOW ONE SUBSTATION\'S NEIGHBOURS')
    def reach(i):
        """Substations joined to node i directly or through tees only."""
        seen, out, stack = {i}, set(), [i]
        while stack:
            v = stack.pop()
            for w in adj[v]:
                if w in seen:
                    continue
                seen.add(w)
                if is_sub[w]:
                    out.add(w)
                else:
                    stack.append(w)
        return out
    cell = 0.5
    grid = collections.defaultdict(list)
    for i in range(N):
        grid[(int(lat[i] // cell), int(lon[i] // cell))].append(i)
    spans, clutter, ratio = [], [], []
    for r in linked_rows:
        i = node_of_row[r]
        rs = reach(i)
        if not rs:
            continue
        far = max(hav(lat[r], lon[r], nodes[j][1], nodes[j][2]) for j in rs)
        n_in = 0
        dlat = far / 110.57
        dlon = far / (111.32 * math.cos(math.radians(lat[r])))
        for gx in range(int((lat[r] - dlat) // cell), int((lat[r] + dlat) // cell) + 1):
            for gy in range(int((lon[r] - dlon) // cell), int((lon[r] + dlon) // cell) + 1):
                for k in grid.get((gx, gy), ()):
                    if k != r and hav(lat[r], lon[r], lat[k], lon[k]) <= far:
                        n_in += 1
        spans.append(far)
        clutter.append(n_in)
        ratio.append(n_in / len(rs))
    spans.sort()
    clutter.sort()
    ratio.sort()
    spans_km_median = spans[len(spans) // 2]
    print('  for %d linked substations with a joined substation: the farthest joined substation is %.1f km away at the median (90th percentile %.1f km);'
          % (len(spans), spans[len(spans) // 2], spans[int(0.9 * len(spans))]))
    print('  a circle that wide holds %d other substations at the median (90th percentile %d): %.0f for each one it is joined to'
          % (clutter[len(clutter) // 2], clutter[int(0.9 * len(clutter))], ratio[len(ratio) // 2]))
    print('  in its opened Kuiper the same substation shares the screen with %d other substations at the median (%d at most)'
          % (sizes_subs[len(sizes_subs) // 2] - 1, sizes_subs[0] - 1))

    rng = random.Random(20261206)
    pairs = [(rng.randrange(N), rng.randrange(N)) for _ in range(20000)]
    pairs = [(a, b) for a, b in pairs if a != b]
    ground = np.array([hav(lat[a], lon[a], lat[b], lon[b]) for a, b in pairs])
    def screen(xy):
        return np.array([math.hypot(xy[a][0] - xy[b][0], xy[a][1] - xy[b][1]) for a, b in pairs])
    xy_d = [pos[i] for i in range(N)]
    print('  nearness: rank correlation between distance on screen and distance on the ground, %d random pairs: map %.3f, one wafer %.3f, the design %.3f'
          % (len(pairs), spearman(screen(xy_map), ground), spearman(screen(xy_w1), ground), spearman(screen(xy_d), ground)))

    print('F. STRAIGHT-LINE ESTIMATES (addendum 18): the nearest substation in each voltage class, as vicinity lists them')
    la = np.radians(np.array(lat))
    lo = np.radians(np.array(lon))
    cl = np.array([c if c is not None else 0 for c in cls])
    masks = {c: (cl == c) for c in CLASS_ORDER}
    linked_set = set(linked_rows)
    def per_class_nearest(i):
        h = np.sin((la - la[i]) / 2) ** 2 + np.cos(la[i]) * np.cos(la) * np.sin((lo - lo[i]) / 2) ** 2
        d = 2 * R_KM * np.arcsin(np.minimum(1.0, np.sqrt(h)))
        d[i] = np.inf
        out = {}
        for c in CLASS_ORDER:
            dm = np.where(masks[c], d, np.inf)
            j = int(np.argmin(dm))
            out[c] = (float(dm[j]), j)
        return out
    n10, n50, higher_km, to_core = [], [], [], 0
    pairs_est = 0
    for r in belt_rows:
        pc = per_class_nearest(r)
        k10 = [c for c in CLASS_ORDER if pc[c][0] <= 10.0]
        k50 = [c for c in CLASS_ORDER if pc[c][0] <= 50.0]
        n10.append(len(k10))
        n50.append(len(k50))
        pairs_est += len(k10)
        to_core += sum(1 for c in k10 if pc[c][1] in linked_set)
        hi = [pc[c][0] for c in CLASS_ORDER if cls[r] is not None and c > cls[r]]
        if hi:
            higher_km.append(min(hi))
    n10.sort()
    n50.sort()
    higher_km.sort()
    print('  for the %d substations with no recorded link, at the default 10 km: classes with a substation in range: median %d, most %d; none in range for %d (%.1f%%)'
          % (len(belt_rows), n10[len(n10) // 2], n10[-1], sum(1 for v in n10 if v == 0), 100.0 * sum(1 for v in n10 if v == 0) / len(n10)))
    print('  at the widest radius, 50 km: median %d classes, none in range for %d' % (n50[len(n50) // 2], sum(1 for v in n50 if v == 0)))
    print('  estimates at 10 km summed over all of them: %d, of which %d (%.0f%%) end at a substation that has a recorded link'
          % (pairs_est, to_core, 100.0 * to_core / max(1, pairs_est)))
    print('  straight-line distance from one of them to the nearest substation of a higher class: median %.1f km, 90th percentile %.1f km (%d have a higher class above them)'
          % (higher_km[len(higher_km) // 2], higher_km[int(0.9 * len(higher_km))], len(higher_km)))

    print('G. WHAT HAS NO PLACE ON A MAP BUT HAS AN ADDRESS ON THE WAFER')
    net = json.load(open(NET))
    pts = json.load(open(POINTS))
    cps = pts['connection_points']
    located = {c['site_code'] for c in cps if c.get('location')}
    allcp = {c['site_code'] for c in cps}
    print('  NESO-named transmission sites at 132 kV and above: %d; with a joined position %d; with no published position %d'
          % (len(cps), len(located), len(cps) - len(located)))
    site_of = {n['node']: n['site_code'] for n in net['nodes']}
    circ = net['circuits']
    pairs_c = collections.Counter()
    unloc_end = both_loc = same_site = unknown_site = 0
    for c in circ:
        a, b = site_of.get(c['node_1']), site_of.get(c['node_2'])
        if a is None or b is None:
            unknown_site += 1
            continue
        if a == b:
            same_site += 1
            continue
        pairs_c[(min(a, b), max(a, b))] += 1
        if a in located and b in located:
            both_loc += 1
        else:
            unloc_end += 1
    print('  published circuits (Appendix B): %d; between two different named sites %d (%d pairs of sites); within one site %d; an end not matched to a site %d'
          % (len(circ), sum(pairs_c.values()), len(pairs_c), same_site, unknown_site))
    print('  of the circuits between two sites: both ends have a position %d; at least one end has no published position %d (%.0f%%)'
          % (both_loc, unloc_end, 100.0 * unloc_end / max(1, both_loc + unloc_end)))
    print('  sites in the network product %d, by owner %s' % (len(net['sites']), dict(collections.Counter(s['transmission_owner'] for s in net['sites']))))

    us = pq.read_table(UKPN_SITES).to_pylist()
    ud = collections.Counter(r['dno'] for r in us)
    un = collections.Counter(r['dno'] for r in us if r['latitude'] is None or r['longitude'] is None)
    print('  UK Power Networks secondary sites: %d (%s); with no published position %d (%s)'
          % (len(us), dict(sorted(ud.items())), sum(un.values()), dict(sorted(un.items()))))
    ss = pq.read_table(SSEN, columns=['owner_name', 'class', 'operating_area', 'location_x_m']).to_pylist()
    so = collections.Counter(r['owner_name'] for r in ss)
    scl = collections.Counter(r['class'] for r in ss)
    print('  SSEN register rows: %d (%s); operating areas named %d; rows with no coordinate %d; the register\'s coordinate system is not confirmed, so none is on a map'
          % (len(ss), dict(sorted(so.items())), len(set(r['operating_area'] for r in ss if r['operating_area'])),
             sum(1 for r in ss if r['location_x_m'] is None)))
    print('  SSEN rows by class (the six largest): %s' % ', '.join('%s %d' % (k, v) for k, v in scl.most_common(6)))
    print('  distribution licence areas with a secondary register in the estate: 5 of 14 (EPN, LPN, SPN, SEPD, SHEPD); the other 9 are not in the estate')

    # ------------------------------------------------------------------ H. the local window (owner addendum 20)
    print('H. THE LOCAL WINDOW (addendum 20): a 10 km square centred on a substation; the country is navigated in GridAtlas')
    kx_of = [111.32 * math.cos(math.radians(v)) for v in lat]
    cellw = 0.1
    g2 = collections.defaultdict(list)
    for i in range(N):
        g2[(int(lat[i] // cellw), int(lon[i] // cellw))].append(i)

    def in_window(i, half_km=5.0):
        dlat = half_km / 110.57
        dlon = half_km / kx_of[i]
        out = []
        for gx in range(int((lat[i] - dlat) // cellw), int((lat[i] + dlat) // cellw) + 1):
            for gy in range(int((lon[i] - dlon) // cellw), int((lon[i] + dlon) // cellw) + 1):
                for k in g2.get((gx, gy), ()):
                    if abs(lat[k] - lat[i]) <= dlat and abs(lon[k] - lon[i]) <= dlon:
                        out.append(k)
        return out

    counts = sorted(len(in_window(i)) for i in range(N))
    print('  substations inside the window (the centre included), over all %d windows: median %d, 90th percentile %d, most %d'
          % (N, counts[N // 2], counts[int(0.9 * N)], counts[-1]))
    all_in = some_out = 0
    share = []
    inside_links, leaving_links = [], []
    for r in linked_rows:
        i = node_of_row[r]
        rs = reach(i)
        win = set(in_window(r))
        inn = sum(1 for j in rs if row_of[j] in win)
        share.append(inn / len(rs))
        if inn == len(rs):
            all_in += 1
        else:
            some_out += 1
    share.sort()
    print('  linked substations whose joined substations all lie inside their own window: %d of %d (%.0f%%); with at least one outside: %d (%.0f%%)'
          % (all_in, len(linked_rows), 100.0 * all_in / len(linked_rows), some_out, 100.0 * some_out / len(linked_rows)))
    spans = []
    for ci in dies:
        la_ = [lat[r] for r in subs_in[ci]]
        lo_ = [lon[r] for r in subs_in[ci]]
        ns = (max(la_) - min(la_)) * 110.57
        ew = (max(lo_) - min(lo_)) * 111.32 * math.cos(math.radians(sum(la_) / len(la_)))
        spans.append(max(ns, ew))
    spans.sort()
    print('  a Kuiper on the ground: the longer side of the box round its substations is %.0f km at the median, %.0f km at most; %d of %d fit inside a 10 km window'
          % (spans[len(spans) // 2], spans[-1], sum(1 for v in spans if v <= 10.0), len(spans)))
    um = pq.read_table(UKPN_MAP, columns=['geometry_json']).to_pylist()
    ulat, ulon = [], []
    for r in um:
        g = json.loads(r['geometry_json'])
        ulon.append(g['coordinates'][0])
        ulat.append(g['coordinates'][1])
    g3 = collections.defaultdict(int)
    cs = 0.01
    for a, b in zip(ulat, ulon):
        g3[(int(a // cs), int(b // cs))] += 1
    sec = []
    for i in range(N):
        dlat = 5.0 / 110.57
        dlon = 5.0 / kx_of[i]
        n_sec = 0
        for gx in range(int((lat[i] - dlat) // cs), int((lat[i] + dlat) // cs) + 1):
            for gy in range(int((lon[i] - dlon) // cs), int((lon[i] + dlon) // cs) + 1):
                n_sec += g3.get((gx, gy), 0)
        if n_sec:
            sec.append(n_sec)
    sec.sort()
    print('  placed secondary sites inside the window (counted on a 0.01 degree grid, so approximate), for the %d windows that hold any: median %d, 90th percentile %d, most %d'
          % (len(sec), sec[len(sec) // 2], sec[int(0.9 * len(sec))], sec[-1]))

    # ------------------------------------------------------------------ I. clocks read from code (nothing here was timed)
    print('I. CLOCKS READ FROM CODE (not timed; no browser was used)')
    print('  GridAtlas search flight to any place: 1.2 s (gridatlas@98b5004c atlas/cartridges/202611132345-place-global-search-v9-5.js:411,570)')
    print('  the Kuiper engine\'s camera move into a ring: 0.65 s (cosmic@1b975ca3 tools/explore/repokuiper/repokuiper.js:148)')
    hop = min(1200 * 3, 1200 * (1 + math.log(1 + spans_km_median) / math.log(10) / 2))
    print('  Drone View, Next to a joined substation %.1f km away at the contract\'s hyper speed: %.2f s (cosmic@1b975ca3 tools/explore/theme/gridnav-core.js:67-73, pilot-hyperjump.js:273)'
          % (spans_km_median, hop / 1000.0))
    print('  Drone View, a sheet flight on the median 260 km leg: 20.6 s (K08, reports/K08-work/results.txt section 3)')

    import pyarrow
    print('Inputs: data-gridatlas@8bf88da9 202608291237-data-gridatlas/data/partitions/grid_substations.parquet; cosmic@1b975ca3 tools/explore/theme/pilot-graph.json and tools/explore/repokuiper/kuiper_galaxy.py; data-grid-gb@4a9cef6c derived/gb-transmission-network.v1.json, derived/connection-points.v3.json, ukpn-secondary/202612010912/ukpn_sites.parquet and grid_ukpn_secondary.parquet, ssen-substations/202612020918-46849525115/ssen_substations.parquet')
    print('Run: python3 -I measure.py SUBS_PARQUET GRAPH_JSON NET_JSON POINTS_JSON UKPN_SITES_PARQUET SSEN_PARQUET GALAXY_PY UKPN_MAP_PARQUET (pyarrow %s, numpy %s). Two runs give identical text.'
          % (pyarrow.__version__, np.__version__))
    print('Licences of the data: OpenStreetMap contributors, ODbL 1.0 (substations, links); UK Power Networks and SSEN, CC BY 4.0; NESO Electricity Ten Year Statement 2025 Appendix B, NESO\'s information, open licence not confirmed (data-grid-gb NOTICE:39-41).')


if __name__ == '__main__':
    main()
