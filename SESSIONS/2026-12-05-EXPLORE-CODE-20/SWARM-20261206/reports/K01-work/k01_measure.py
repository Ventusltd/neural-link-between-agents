#!/usr/bin/env python3
"""K01 k01_measure.py: numbers behind the K01 design (the swarm ledger as a Kuiper wafer). Read only.

    python3 -I k01_measure.py [--repo DIR] [--swarm FOLDER] [--rev COMMIT] [--out DIR]

Everything is read from git at ONE commit (--rev, default the clone's HEAD when the script starts), with read-only
git commands (rev-parse, log, ls-tree, diff-tree, show, cat-file). Nothing is written in the clone. The same commit
gives the same numbers on any machine. With --out it also writes worked examples of the proposed fields.

Sections
  A  the ledger at that commit                 F  what the designed checker would print on this history
  B  the history of writes                     G  cluster ordinals c and ordinals inside a cluster cj
  C  the turn wafer harvested from history     H  bytes on the wire
  D  pins: did orders change under a run?      I  placement: the estate's forms on the real runs
  E  changes to order and brief text, by kind  J  worked examples (with --out)

Sources of the laws used in I (nothing new is invented here):
  hashed  cosmic tools/explore/repokuiper/build.py:84-86,118-122 (k = first 32 bits of sha256(key); ring law)
  issued  kuiper-belt index.html:251-252 (radius sqrt(k + 0.5), turned ((k x 2654435769) mod 2^32) / 2^32)
  cells   cosmic tools/explore/visual/app.js:171-187 (hex cell by permanent number; capacity doubles)
"""
import argparse
import collections
import datetime
import gzip
import hashlib
import json
import math
import os
import re
import subprocess
import sys

G32 = 2654435769
PHI_FRAC = 0.6180339887498949
TWO_PI = 2 * math.pi
RING_PX, TAP_PX = 180.0, 44.0          # a ring fitted to a 390 px wide phone; the tap target
BAND = (0.08, 0.86)                    # the galaxy band (repokuiper/build.py index_data); files use (0.04, 0.34)

ap = argparse.ArgumentParser()
ap.add_argument('--repo', default='/home/claude/neural-link-between-agents')
ap.add_argument('--swarm', default='SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206')
ap.add_argument('--rev', default='HEAD')
ap.add_argument('--out', default='')
A = ap.parse_args()
REPO, SW = A.repo, A.swarm


def gitb(*a, ok=False):
    r = subprocess.run(['git', '-C', REPO, *a], capture_output=True)
    if r.returncode:
        if ok:
            return None
        raise SystemExit('git %s failed: %s' % (' '.join(a[:3]), r.stderr.decode('utf-8', 'replace')[-300:]))
    return r.stdout


def git(*a, ok=False):
    b = gitb(*a, ok=ok)
    return None if b is None else b.decode('utf-8', 'replace')


REV = git('rev-parse', A.rev + '^{commit}').strip()
TREE = set(git('ls-tree', '-r', '--name-only', REV).split('\n'))
_cache = {}


def show(path, rev=None):
    k = (rev or REV, path)
    if k not in _cache:
        _cache[k] = gitb('show', '%s:%s' % (rev or REV, path), ok=True)
    return _cache[k]


def unix(iso):
    return int(datetime.datetime.strptime(iso, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).timestamp())


def blob_id(b):
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()


def ordinal(s):
    return int(hashlib.sha256(s.encode('utf-8')).hexdigest()[:8], 16)


def resolve(p):
    """A pointer as written -> (repository-relative path, base) or (None, None)."""
    p = (p or '').split('#')[0]
    if p in TREE:
        return p, 'repository'
    if SW + '/' + p in TREE:
        return SW + '/' + p, 'swarm folder'
    return None, None


def section(t):
    print('\n== ' + t)


# ---------------------------------------------------------------- load
runs = {}
for p in sorted(TREE):
    if p.startswith(SW + '/runs/') and p.endswith('.json') and not p.endswith('/index.json'):
        r = json.loads(show(p))
        runs[r['id']] = r
order = sorted(runs.values(), key=lambda r: r['seq'])
IDX_RAW = show(SW + '/runs/index.json')
IDX = json.loads(IDX_RAW)
COMMITS = [l.split('\t', 2) for l in git('log', '--reverse', '--format=%H\t%ct\t%s', REV, '--', SW).strip().split('\n') if l]
CHANGES = {}                                     # sha -> [(status, old blob, new blob, path)]
for sha, ct, subj in COMMITS:
    rows = []
    for l in git('diff-tree', '--no-commit-id', '-r', sha, '--', SW).split('\n'):
        if l.strip():
            meta, _, path = l.partition('\t')
            f = meta.split()
            rows.append((f[4], f[2], f[3], path))
    CHANGES[sha] = rows
HIST = collections.defaultdict(list)             # path -> [(unix, sha, new blob)] oldest first
for sha, ct, subj in COMMITS:
    for st, old, new, path in CHANGES[sha]:
        HIST[path].append((int(ct), sha, new))


def history(path):
    if path not in HIST:
        for l in (git('log', '--reverse', '--format=%H\t%ct', REV, '--', path) or '').strip().split('\n'):
            if l:
                sha, ct = l.split('\t')
                HIST[path].append((int(ct), sha, (git('rev-parse', '%s:%s' % (sha, path), ok=True) or '').strip()))
    return HIST[path]


print('k01_measure.py at neural-link-between-agents@%s' % REV)
print('swarm folder %s' % SW)

# ---------------------------------------------------------------- A
section('A. the ledger at that commit')
seqs = sorted(r['seq'] for r in runs.values())
print('run records %d; seq %d..%d; distinct %d; dense %s' % (len(runs), seqs[0], seqs[-1], len(set(seqs)), seqs == list(range(len(seqs)))))
print('status: %s' % dict(collections.Counter(r.get('status') for r in runs.values()).most_common()))
c_of, members = collections.OrderedDict(), collections.defaultdict(list)
for r in order:
    lab = r.get('cluster') or 'unclustered'
    c_of.setdefault(lab, len(c_of))
    members[lab].append(r['id'])
print('clusters %d; sizes %s' % (len(c_of), [len(members[l]) for l in c_of]))
notes = [(r['id'], n) for r in order for n in (r.get('notes') or [])]
per = collections.Counter(i for i, _ in notes)
print('turns (notes) %d over %d runs; most on one run %d; runs with none %d; longest note %d bytes (cap 500)'
      % (len(notes), len(per), max(per.values()), len(runs) - len(per), max(len(n['text'].encode()) for _, n in notes)))
edges = [(r['id'], u) for r in order for u in (r.get('uses') or [])]
used, users = set(u for _, u in edges), set(i for i, _ in edges)
print('edges (uses) %d from %d runs to %d runs; to no run %d; runs with no edge either way %d of %d'
      % (len(edges), len(users), len(used), sum(1 for _, u in edges if u not in runs),
         sum(1 for i in runs if i not in used and i not in users), len(runs)))
print('edges to a run with a higher seq (the target was registered later): %d'
      % sum(1 for i, u in edges if u in runs and runs[u]['seq'] > runs[i]['seq']))
lessons = [(r['id'], l) for r in order for l in (r.get('lessons') or [])]
norm = lambda s: re.sub(r'\s+', ' ', s.strip().lower())
print('lessons %d over %d runs; distinct texts %d; runs at the cap of five %d; longest %d bytes (cap 300)'
      % (len(lessons), len(set(i for i, _ in lessons)), len(set(norm(l) for _, l in lessons)),
         sum(1 for r in runs.values() if len(r.get('lessons') or []) >= 5), max(len(l) for _, l in lessons)))
print('records with estimated times ("approx"): %d; with a report pointer %d; with a patch %d; with a product branch %d'
      % (sum(1 for r in runs.values() if r.get('approx')), sum(1 for r in runs.values() if r.get('report')),
         sum(1 for r in runs.values() if r.get('patch')), sum(1 for r in runs.values() if r.get('product'))))
print('hashed k distinct %d of %d; index k equals sha256(key)[:32 bits] for every run: %s'
      % (len(set(ordinal(r['key']) for r in runs.values())), len(runs), all(x['k'] == ordinal(x['key']) for x in IDX['runs'])))

# ---------------------------------------------------------------- B
section('B. the history of writes to the swarm folder')
span = int(COMMITS[-1][1]) - int(COMMITS[0][1])
gaps = [int(b[1]) - int(a[1]) for a, b in zip(COMMITS, COMMITS[1:])]
print('commits %d over %d s (%.2f h): %.0f an hour; gap between writes: median %d s, longest %d s'
      % (len(COMMITS), span, span / 3600.0, len(COMMITS) * 3600.0 / span, sorted(gaps)[len(gaps) // 2], max(gaps)))
print('commit times out of order %d; two writes in one second %d; merge commits %d'
      % (sum(1 for g in gaps if g < 0), sum(1 for g in gaps if g == 0),
         len(git('log', '--merges', '--format=%H', REV, '--', SW).split())))
first_commit = {}
for n, (sha, ct, subj) in enumerate(COMMITS):
    for st, old, new, path in CHANGES[sha]:
        if st == 'A' and path.startswith(SW + '/runs/') and not path.endswith('index.json'):
            first_commit.setdefault(path, n)
grp = collections.Counter(first_commit.values())
print('run records first written: %d in %d commits; the largest commit registered %d at once'
      % (len(first_commit), len(grp), max(grp.values())))

# ---------------------------------------------------------------- C
section('C. the turn wafer harvested from that history: one row per write; kind from what the commit changed')
ROWS, prevrec, in_many, VIO, deleted = [], {}, 0, collections.Counter(), 0
for tk, (sha, ct, subj) in enumerate(COMMITS):
    touched = []
    for st, old, new, path in CHANGES[sha]:
        if path.startswith(SW + '/runs/') and path.endswith('.json') and not path.endswith('index.json'):
            if st == 'D':
                deleted += 1
            else:
                touched.append(path)
    kind, seq, n = 'put', '-', '-'
    recs = [json.loads(show(p, sha)) for p in touched]
    for rec in recs:                             # the permanence test of section F rides on the same pass
        old = prevrec.get(rec['id'])
        if old:
            for fld in ('id', 'seq', 'started', 'cluster'):
                if old.get(fld) not in (None, '') and rec.get(fld) != old.get(fld):
                    VIO['%s changed' % fld] += 1
            on = [(x['t'], x['text']) for x in old.get('notes') or []]
            nn = [(x['t'], x['text']) for x in rec.get('notes') or []]
            if nn[:len(on)] != on:
                VIO['an earlier turn changed or went'] += 1
            if any(x not in (rec.get('lessons') or []) for x in old.get('lessons') or []):
                VIO['a lesson went'] += 1
            if any(x not in (rec.get('uses') or []) for x in old.get('uses') or []):
                VIO['an edge went'] += 1
            if old.get('order') and rec.get('order') != old.get('order'):
                VIO['an order pointer was replaced (%s at %s)' % (rec['id'], sha[:7])] += 1
            if old.get('report') and rec.get('report') != old.get('report'):
                VIO['a report pointer was replaced'] += 1
    if len(recs) == 1:
        rec = recs[0]
        old = prevrec.get(rec['id'], {})
        seq = rec.get('seq', '-')
        on, nn = old.get('notes') or [], rec.get('notes') or []
        if len(nn) == len(on) + 1:
            kind, n = 'note', nn[-1].get('n', len(nn) - 1)
        elif rec.get('ended') and rec.get('ended') != old.get('ended'):
            kind = 'finish'
        elif rec.get('started') and (rec.get('started') != old.get('started')
                                     or len(rec.get('resumed') or []) > len(old.get('resumed') or [])):
            kind = 'start'
        else:
            kind = 'set'
    elif len(recs) > 1:
        kind = 'many'
        in_many += sum(len(rec.get('notes') or []) - len((prevrec.get(rec['id']) or {}).get('notes') or []) for rec in recs)
    for rec in recs:
        prevrec[rec['id']] = rec
    ROWS.append((tk, int(ct), seq, kind, n, sha[:12]))
WAFER = '# tk\tunix\tseq\tkind\tn\tcommit12\n' + ''.join('%d\t%d\t%s\t%s\t%s\t%s\n' % r for r in ROWS)
kinds = collections.Counter(r[3] for r in ROWS)
print('rows %d; %d bytes (%.1f a row); gzip %d; kinds %s'
      % (len(ROWS), len(WAFER), len(WAFER) / len(ROWS), len(gzip.compress(WAFER.encode(), 9)), dict(kinds.most_common())))
print('L2 sum: note rows %d + notes that arrived in a commit changing many records %d = %d; notes in the records %d: %s'
      % (kinds['note'], in_many, kinds['note'] + in_many, len(notes), 'agree' if kinds['note'] + in_many == len(notes) else 'DISAGREE'))
print('commits that changed more than one run record at once: %d' % kinds['many'])

# ---------------------------------------------------------------- D
section('D. pins: did the text of an order change while a run that points at it was running?')
started = [r for r in order if r.get('started')]
changed, before, after_end, bases = [], 0, 0, collections.Counter()
for r in started:
    p, base = resolve(r.get('order'))
    bases[base or 'does not resolve'] += 1
    if not p:
        continue
    h, t0 = history(p), unix(r['started'])
    t1 = unix(r['ended']) if r.get('ended') else None
    if not [x for x in h if x[0] <= t0]:
        before += 1
    during = [x for x in h if x[0] > t0 and (t1 is None or x[0] <= t1)]
    if during:
        changed.append((r['id'], len(during)))
    if t1 is not None and [x for x in h if x[0] > t1]:
        after_end += 1
print('started runs %d; order resolves to a file %d' % (len(started), sum(v for k, v in bases.items() if k != 'does not resolve')))
print('order text changed between start and end (or now, if still running): %d of %d runs; most: %s'
      % (len(changed), len(started), sorted(changed, key=lambda x: -x[1])[:5]))
print('order text changed after the run ended: %d runs; order file first committed after the recorded start: %d runs '
      '(the run predates the ledger; such a pin is not recorded, never guessed)' % (after_end, before))
ordfiles = collections.Counter(resolve(r['order'])[0] for r in runs.values() if resolve(r.get('order'))[0])
print('order files pointed at: %d; with more than one version in history: %s'
      % (len(ordfiles), [(os.path.basename(p), len(history(p))) for p in ordfiles if len(history(p)) > 1]))
for fld in ('order', 'report', 'patch'):
    c = collections.Counter(resolve(r[fld])[1] or 'does not resolve' for r in runs.values() if r.get(fld))
    print('path base of %-6s pointers: %s' % (fld, dict(c)))

# ---------------------------------------------------------------- E
section('E. changes to text in orders/, briefs/, LESSONS.md and NEURAL-FIRST.md, by kind')
kindc, examples = collections.Counter(), []
for sha, ct, subj in COMMITS:
    for st, old, new, path in CHANGES[sha]:
        rel = path[len(SW) + 1:]
        if st != 'M' or not (rel.startswith('orders/') or rel.startswith('briefs/') or rel in ('LESSONS.md', 'NEURAL-FIRST.md')):
            continue
        a, b = gitb('cat-file', 'blob', old), gitb('cat-file', 'blob', new)
        ns = git('diff', '--numstat', old, new).split()
        dele = int(ns[1]) if len(ns) > 1 and ns[1].isdigit() else -1
        if b.startswith(a):
            kindc['appended at the end'] += 1
        elif dele == 0:
            kindc['lines inserted, none removed'] += 1
        else:
            kindc['edited in place'] += 1
            examples.append('%s at %s (%d lines replaced)' % (rel, sha[:7], dele))
print('%d changes: %s' % (sum(kindc.values()), dict(kindc.most_common())))
print('edited in place: ' + '; '.join(examples))

# ---------------------------------------------------------------- F
section('F. what the designed checker would print on this history')
print('L2 sums: wafer note rows against notes in the records: %s (section C)' % ('agree' if kinds['note'] + in_many == len(notes) else 'DISAGREE'))
print('L4 order: seq distinct and dense %s; n dense inside every run %s; commit times in order %s'
      % (seqs == list(range(len(seqs))),
         all([x.get('n', i) for i, x in enumerate(r.get('notes') or [])] == list(range(len(r.get('notes') or []))) for r in runs.values()),
         all(g >= 0 for g in gaps)))
print('L5 permanence over %d commits and %d record versions: run records deleted %d; %s'
      % (len(COMMITS), sum(len([c for c in CHANGES[s] if c[3].startswith(SW + '/runs/') and not c[3].endswith('index.json')]) for s, _, _ in COMMITS),
         deleted, dict(VIO) or 'nothing issued changed'))
rep_over = [(p[len(SW) + 1:], len(h)) for p, h in HIST.items() if re.match(r'^reports/[A-Za-z0-9_-]+\.md$', p[len(SW) + 1:]) and len(h) > 1]
print('L5 reports written more than once at one path: %d %s' % (len(rep_over), rep_over[:6]))
unres = [(i, f) for i, r in runs.items() for f in ('order', 'report', 'patch') if r.get(f) and resolve(r[f])[1] != 'repository']
print('L6 keys: edges to no run %d; pointers not repository-relative or not resolving %d %s'
      % (sum(1 for _, u in edges if u not in runs), len(unres), unres))

# ---------------------------------------------------------------- G
section('G. cluster ordinals c (first appearance in seq order) and ordinals inside a cluster cj')
big = max(len(v) for v in members.values())
print('clusters %d; largest %d; capacity (next power of two) %d' % (len(c_of), big, 1 << (big - 1).bit_length()))
print('cells: ' + ', '.join('%d %s (%d)' % (c, l, len(members[l])) for l, c in c_of.items()))

# ---------------------------------------------------------------- H
section('H. bytes on the wire')
gz = lambda b: len(gzip.compress(b, 9))
print('runs/index.json: %d bytes; gzip %d; a run %d plain, %d gzip' % (len(IDX_RAW), gz(IDX_RAW), len(IDX_RAW) // len(runs), gz(IDX_RAW) // len(runs)))
tk_of = {(r[2], r[4]): r[0] for r in ROWS if r[3] == 'note'}
add = json.loads(IDX_RAW)
for r in add['runs']:
    lab = r.get('cluster') or 'unclustered'
    r['c'], r['cj'] = c_of[lab], members[lab].index(r['id'])
    pins = {}
    p, _ = resolve(r.get('order'))
    if p:
        b = show(p)
        pins['orders'] = [{'at': history(p)[-1][1][:12], 'blob': blob_id(b), 'lines': b.count(b'\n'), 't': r.get('started')}]
    p, _ = resolve(r.get('report'))
    if p:
        b = show(p)
        pins['reports'] = [{'blob': blob_id(b), 'lines': b.count(b'\n'), 't': r.get('ended')}]
    p, _ = resolve(r.get('patch'))
    if p:
        b = show(p)
        pins['patch'] = {'blob': blob_id(b), 'bytes': len(b), 't': r.get('ended')}
    r['pins'] = pins
    if r.get('lessons'):
        r['lesson_keys'] = [blob_id(l.encode())[:12] for l in r['lessons']]
    for n in r.get('notes') or []:
        n['tk'] = tk_of.get((r['seq'], n.get('n')))
add['cluster_list'] = [{'c': c, 'label': l, 'runs': len(members[l]), 'k': ordinal('group:' + l)} for l, c in c_of.items()]
add['base'], add['rim'], add['series'] = REV, {'tk': ROWS[-1][0], 'commit': ROWS[-1][5]}, {'s': 0, 'index': 'SWARMS.json'}
out = (json.dumps(add, indent=1, sort_keys=True, ensure_ascii=False) + '\n').encode()
print('with the proposed fields (c, cj, tk, pins, lesson_keys, cluster_list, base, rim, series): %d bytes (+%d%%); gzip %d (+%d%%)'
      % (len(out), round(100 * (len(out) - len(IDX_RAW)) / len(IDX_RAW)), gz(out), round(100 * (gz(out) - gz(IDX_RAW)) / gz(IDX_RAW))))
print('at this size a run, the index passes 250,000 bytes (the estate\'s shard limit, kuiper_api.py:35) at about %d runs'
      % (250000 // (len(out) // len(runs))))
one = max(runs.values(), key=lambda r: len(json.dumps(r)))
ob = (json.dumps(one, indent=1, sort_keys=True, ensure_ascii=False) + '\n').encode()
print('one run record, the largest (%s): %d bytes; gzip %d; the turn wafer: %d bytes; gzip %d' % (one['id'], len(ob), gz(ob), len(WAFER), gz(WAFER.encode())))

# ---------------------------------------------------------------- I
section('I. placement: the estate\'s forms on the real runs, ring fitted to a 390 px phone (radius 180 px), tap 44 px')


def ring_law(k, inner, span, radius):
    u, th = k / 4294967296.0, ((k * PHI_FRAC) % 1.0) * TWO_PI
    d = radius * (inner + span * math.sqrt(u))
    return d * math.cos(th), d * math.sin(th)


def wafer_die(j, cap, radius):
    r, th = radius * math.sqrt((j + 0.5) / cap), TWO_PI * ((j * G32) % 4294967296) / 4294967296.0
    return r * math.cos(th), r * math.sin(th)


def hex_cell(i):
    if i == 0:
        return 0.0, 0.0
    ring = 1
    while 1 + 3 * ring * (ring + 1) <= i:
        ring += 1
    j = i - (1 + 3 * ring * (ring - 1))
    side, off = divmod(j, ring)
    dirs = [(1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1)]
    q, r = dirs[4][0] * ring, dirs[4][1] * ring
    for s in range(side):
        q, r = q + dirs[s][0] * ring, r + dirs[s][1] * ring
    q, r = q + dirs[side][0] * off, r + dirs[side][1] * off
    return q + r / 2.0, r * math.sqrt(3) / 2


def stats(pts, area):
    n = len(pts)
    if n < 2:
        return None
    nn, close = [], 0
    for i in range(n):
        best = 1e18
        for j in range(n):
            if i != j:
                d = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                best = min(best, d)
                close += 1 if (j > i and d < TAP_PX) else 0
        nn.append(best)
    even = math.sqrt(2 * area / (math.sqrt(3) * n))
    return {'min': min(nn), 'close': close, 'ratio': min(nn) / even}


def cap_of(n):
    c = 1
    while c < n:
        c *= 2
    return c


OUTER = RING_PX * (BAND[0] + BAND[1])


def forms(ms):
    n, cap = len(ms), cap_of(len(ms))
    ann = math.pi * (OUTER ** 2 - (RING_PX * BAND[0]) ** 2)
    return collections.OrderedDict([
        ('hashed', ([ring_law(ordinal(r['key']), BAND[0], BAND[1], RING_PX) for r in ms], ann)),
        ('modded', ([ring_law((j * G32) % 4294967296, BAND[0], BAND[1], RING_PX) for j in range(n)], ann)),
        ('issued', ([wafer_die(j, cap, OUTER) for j in range(n)], math.pi * OUTER ** 2 * n / cap))])


f = forms(order)
print('the whole swarm in one disc (%d bodies): smallest distance as a share of even spacing: %s'
      % (len(order), ', '.join('%s %.2f (%.1f px)' % (k, stats(*v)['ratio'], stats(*v)['min']) for k, v in f.items())))
tot, worst = collections.Counter(), {}
by = collections.OrderedDict((l, [runs[i] for i in members[l]]) for l in c_of)
for l, ms in by.items():
    for name, v in forms(ms).items():
        s = stats(*v)
        if s:
            tot[name] += s['close']
            worst[name] = min(worst.get(name, 9e9), s['min'])
pairs = sum(len(m) * (len(m) - 1) // 2 for m in by.values())
print('each cluster as its own ring: pairs of bodies in one ring %d; closer than 44 px: %s; nearest pair px: %s'
      % (pairs, ', '.join('%s %d' % (k, tot[k]) for k in ('hashed', 'modded', 'issued')),
         ', '.join('%s %.1f' % (k, worst[k]) for k in ('hashed', 'modded', 'issued'))))
t2, w2 = 0, 9e9
for l, ms in by.items():
    s = stats([ring_law(ordinal(r['key']), 0.04, 0.34, RING_PX) for r in ms], math.pi * ((RING_PX * 0.38) ** 2 - (RING_PX * 0.04) ** 2))
    if s:
        t2, w2 = t2 + s['close'], min(w2, s['min'])
print('hashed with the file band (0.04, 0.34): closer than 44 px %d of %d; nearest pair %.1f px' % (t2, pairs, w2))
print('issued form as a cluster grows: ' + '; '.join('n=%d nearest %.1f px' % (n, stats([wafer_die(j, cap_of(n), OUTER) for j in range(n)], 1.0)['min'])
                                                     for n in (16, 20, 32, 33, 64, 128)))
labels = list(c_of)
cen = [ring_law(ordinal('group:' + l), 0.44, 0.40, 1000.0) for l in labels]
ds = [math.hypot(cen[i][0] - cen[j][0], cen[i][1] - cen[j][1]) for i in range(len(cen)) for j in range(i + 1, len(cen))]
print('cluster rings keyed by sha256("group:" + label) (radius 0.24 R0): overlapping pairs %d of %d; centre inside the other ring %d'
      % (sum(d < 480 for d in ds), len(ds), sum(d < 240 for d in ds)))
hc = [hex_cell(i) for i in range(len(labels))]
print('hex cells by c: nearest centres %.3f pitches apart, die radius at most 0.49: overlapping pairs 0'
      % min(math.hypot(hc[i][0] - hc[j][0], hc[i][1] - hc[j][1]) for i in range(len(hc)) for j in range(i + 1, len(hc))))
l, ms = max(by.items(), key=lambda kv: len(kv[1]))
extra = [{'key': 'neural-link-between-agents/%s/runs/NEW%02d.json' % (SW, i)} for i in range(5)]
b4, af = forms(ms), forms(ms + extra)
print('five arrivals in the largest cluster (%s, %d): bodies moved more than half a pixel: %s'
      % (l, len(ms), ', '.join('%s %d' % (k, sum(1 for a, b in zip(b4[k][0], af[k][0][:len(ms)]) if math.hypot(a[0] - b[0], a[1] - b[1]) > 0.5)) for k in b4)))
ids = sorted(r['id'] for r in ms)
ra = {i: wafer_die(j, 32, OUTER) for j, i in enumerate(ids)}
rb = {i: wafer_die(j, 32, OUTER) for j, i in enumerate(sorted(ids + ['B00']))}
print('for contrast, a rank form (place by position in the sorted list), one arrival: moved %d of %d'
      % (sum(1 for i in ids if math.hypot(ra[i][0] - rb[i][0], ra[i][1] - rb[i][1]) > 0.5), len(ids)))
print('issued form when a die passes a power of two: every radius scales by %.6f, angles unchanged (a zoom)'
      % (math.hypot(*wafer_die(3, 64, 1.0)) / math.hypot(*wafer_die(3, 32, 1.0))))
print('chance of a 32-bit tie among hashed keys: %.5f at 1,000 runs, %.3f at 10,000' % (1 - math.exp(-1e6 / 2 / 2 ** 32), 1 - math.exp(-1e8 / 2 / 2 ** 32)))

# ---------------------------------------------------------------- J
if A.out:
    section('J. worked examples written to ' + A.out)
    os.makedirs(A.out, exist_ok=True)
    r = runs['K01']
    lab = r.get('cluster') or 'unclustered'
    p = r['order'].split('#')[0]
    h, t0 = history(p), unix(r['started'])
    at = [x for x in h if x[0] <= t0][-1]

    def pin(x, when, t):
        b = show(p, x[1])
        return {'at': x[1][:12], 'blob': blob_id(b), 'lines': b.count(b'\n'), 't': t}
    addf = collections.OrderedDict([('c', c_of[lab]), ('cj', members[lab].index('K01')),
                                    ('pins', {'orders': [pin(at, 'start', r['started'])]})])
    later = [x for x in h if x[0] > t0]
    ex = collections.OrderedDict()
    ex['_note'] = ('K01 as recorded at neural-link-between-agents@%s. "_added" holds the proposed fields with their real values; '
                   'each note also gains tk, its row in the turn wafer. Existing fields are unchanged.' % REV[:12])
    ex['_order_since_start'] = [{'at': x[1][:12], 'unix': x[0], 'lines': show(p, x[1]).count(b'\n')} for x in later]
    ex['_added'] = addf
    ex['record'] = dict(r, notes=[dict(n, tk=tk_of.get((r['seq'], n.get('n')))) for n in r.get('notes') or []])
    with open(os.path.join(A.out, 'example-run-K01.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(ex, indent=1, ensure_ascii=False) + '\n')
    wl = WAFER.split('\n')
    with open(os.path.join(A.out, 'example-turns.tsv'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join([wl[0], '# harvested from the history of %s at neural-link-between-agents@%s' % (SW, REV[:12])]
                           + wl[1:7] + ['# ... %d rows not shown ...' % (len(ROWS) - 12)] + wl[-7:-1]) + '\n')
    series = {'schema': 'swarm-series.v1', 'repo': 'Ventusltd/neural-link-between-agents',
              'law': 'swarm s sits in hex cell s (cosmic tools/explore/visual/app.js:171-179); s is issued once and never changes',
              'swarms': [{'s': 0, 'folder': SW, 'label': SW.split('/')[-1], 'k': ordinal(SW),
                          'started': min(x['started'] for x in order if x.get('started')), 'ended': None,
                          'runs': len(runs), 'clusters': len(c_of), 'turns': len(notes), 'writes': len(ROWS), 'lessons': len(lessons),
                          'counts': IDX['counts'], 'index': SW + '/runs/index.json', 'index_blob': blob_id(IDX_RAW),
                          'rim': {'tk': ROWS[-1][0], 'commit': ROWS[-1][5]}, 'check': {'verdict': None, 'commit': None, 'at': None}}]}
    with open(os.path.join(A.out, 'example-series.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(series, indent=1, ensure_ascii=False) + '\n')
    F = [
        ('run record', 'c', 'issued once', 'ordinal of the run\'s cluster, by first appearance in the swarm; never changes; a label may be renamed for the whole cluster'),
        ('run record', 'cj', 'issued once', 'the run\'s ordinal inside its cluster; never changes'),
        ('run record', 'notes[].tk', 'issued once', 'the turn\'s ordinal in the swarm: the row of its write in runs/turns.tsv; counts as issued once pushed'),
        ('run record', 'pins.orders[]', 'append only', '{at, blob, lines, t}: commit and git blob id of the order text at start (first), at each change of pointer, and at finish (last); path only when it differs from order'),
        ('run record', 'pins.reports[]', 'append only', '{blob, lines, t}: every report filed; the first is reports/<ID>.md, a later one reports/<ID>.<v>.md with its path; none is overwritten'),
        ('run record', 'pins.patch', 'written at finish', '{blob, bytes, t}: git blob id of the checkpoint patch'),
        ('run record', 'lesson_keys[]', 'append only', 'first 12 hex of the git blob id of each lesson text, beside lessons[]; lessons[] is no longer cut at five'),
        ('run record', 'uses[]', 'append only', 'a bare id in the same swarm; "<s>:<id>" across swarms (the form of kuiper_api.py:14-16)'),
        ('run record', 'order, report, patch', 'unchanged', 'stay the newest pointer; always repository-relative'),
        ('run record', 'seq, n, k, key, cluster, id', 'unchanged', 'as now; id, seq, n, c, cj, tk and started are refused by `run` once set; no record is deleted, so highest plus one never reissues'),
        ('runs/index.json', 'used_by, turns, k', 'unchanged', 'derived in the index as now; used_by is never stored in a record'),
        ('runs/turns.tsv', 'tk unix seq kind n commit12', 'append only', 'the swarm\'s wafer: one row per commit that touched the folder, harvested since the rim at every write'),
        ('runs/index.json', 'cluster_list[]', 'derived', '{c, label, k, runs}; k = first 32 bits of sha256("group:" + label), as kuiper_galaxy.py:205'),
        ('runs/index.json', 'base', 'derived', 'the commit the index was written on'),
        ('runs/index.json', 'rim', 'derived', '{tk, commit}: the last row of the turn wafer'),
        ('runs/index.json', 'series', 'derived', '{s, index}: this swarm\'s ordinal in the series and the path of the series index'),
        ('runs/index.json', 'runs[].pins.*.at', 'derived', 'the commit that carried each pinned blob, joined from the wafer; null for the newest write'),
        ('runs/index.json', 'law.cell, law.in_cell, law.turn', 'derived', 'the laws drawn for clusters, runs in a cluster and turns, in words with their keys'),
        ('runs/index.json', 'shard, shards[]', 'derived', 'only past 250,000 bytes: rows of 250 by seq, run i in shards[i // 250] (kuiper_api.py:34-35,250-256)'),
        ('SWARMS.json', 'swarms[].s, folder', 'issued once', 'the swarm\'s ordinal in the series and its folder; never change'),
        ('SWARMS.json', 'swarms[] counts, index_blob, rim, check', 'derived', 'refreshed on start, finish and index; index_blob is the git blob id of that swarm\'s index; check is the last checker verdict'),
    ]
    with open(os.path.join(A.out, 'fields.tsv'), 'w', encoding='utf-8') as fh:
        fh.write('# where\tfield\tkind\trule\n' + ''.join('%s\t%s\t%s\t%s\n' % x for x in F))
    print('example-run-K01.json: seq %d, c %d, cj %d, turns at wafer rows %s; order pinned at %s (%d lines); versions since: %s'
          % (r['seq'], addf['c'], addf['cj'], [n['tk'] for n in ex['record']['notes']], addf['pins']['orders'][0]['at'],
             addf['pins']['orders'][0]['lines'], [(x['at'], x['lines']) for x in ex['_order_since_start']]))
    print('example-turns.tsv, example-series.json (one row, %d bytes compact), fields.tsv (%d fields)'
          % (len(json.dumps(series['swarms'][0], separators=(',', ':'))), len(F)))
