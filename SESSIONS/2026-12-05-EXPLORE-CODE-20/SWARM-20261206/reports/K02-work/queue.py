#!/usr/bin/env python3
"""K02 (c, d): the waiting packages, their order, and when adding agents stops helping. Read-only model.

Inputs, all measured or published:
  cache/browser-snapshot.tsv      run seconds, gaps between an id's runs, runs per id (waits.py snapshot)
  PACKAGES.json                   dependencies and files of the 40 packages
  cache/ledger-snapshot.json      id, seq, status and role of every run in runs/index.json at one moment (which runs wait)
What is modelled, not measured: the future. Part 1 is a closed queue (N agents take turns at one slot, first come first
served) fed with the measured gaps and run lengths. Part 2 plays the 42 waiting runs through 20 agent slots and one
browser slot under two orders. Both are stated as models; the check is that part 1 reproduces today's measured wait.

Usage: python3 -I queue.py
"""
import datetime
import heapq
import json
import os
import random
import re
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
SW = '/home/claude/neural-link-between-agents/SESSIONS/2026-12-05-EXPLORE-CODE-20'
UTC = datetime.timezone.utc


def ts(s):
    return datetime.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=UTC)


def mm(sec):
    return '%d:%02d' % (int(sec) // 60, int(sec) % 60)


# ---------------------------------------------------------------- measured inputs
runs = []
with open(HERE + '/cache/browser-snapshot.tsv', encoding='utf-8') as f:
    f.readline(); f.readline()
    for line in f:
        q = line.rstrip('\n').split('\t')
        if q[4] == 'WP08' and q[6].startswith('bash -c echo'):
            continue
        runs.append({'asked': ts(q[0]), 'granted': ts(q[1]), 'dur': int(q[2]) if q[2] else None, 'id': q[4]})
runs = [r for r in runs if r['dur'] is not None]
for r in runs:
    r['end'] = r['granted'] + datetime.timedelta(seconds=r['dur'])
isgate = lambda i: re.match(r'^gate-\d+$', i) is not None
build = [r for r in runs if re.match(r'^(WP|B|gate-B|T)\d', r['id']) and r['id'] not in ('WP01', 'WP09', 'WP08')]
fly = [r for r in runs if re.match(r'^F\d', r['id'])]
S_b = [r['dur'] for r in build]
S_f = [r['dur'] for r in fly]


def gaps(rs):
    by = {}
    for r in sorted(rs, key=lambda r: r['asked']):
        by.setdefault(r['id'], []).append(r)
    z, n = [], []
    for k, v in by.items():
        n.append(len(v))
        for a, b in zip(v, v[1:]):
            g = (b['asked'] - a['end']).total_seconds()
            if g >= 0:
                z.append(g)
    return z, n


Z_b, N_b = gaps(build)
Z_f, N_f = gaps(fly)
print('# K02 queue model')
print('measured: builders and testers %d runs, mean %.1f s; gaps %d, mean %.0f s; runs per id %s (mean %.1f)' % (
    len(S_b), statistics.mean(S_b), len(Z_b), statistics.mean(Z_b), sorted(N_b), statistics.mean(N_b)))
print('measured: flight testers %d runs, mean %.1f s; gaps %d, mean %.0f s; runs per tester %s' % (
    len(S_f), statistics.mean(S_f), len(Z_f), statistics.mean(Z_f), sorted(N_f)))
GATE_S = 522 + 549          # one train: tier C by the fold integrator (gate-3: 8:42) + the push holder's own gate (9:09)
GATE_EVERY = 37 * 60        # three gates in the two hours measured: about one every 37 minutes (waits.py)
print('gates: about %s of browser per train (tier C 8:42 + the push holder\'s gate 9:09), about one every 37 min' % mm(GATE_S))

# ---------------------------------------------------------------- part 1: N agents, one slot
print()
print('## Part 1. N agents taking turns at one slot (first come first served), gates as above')
print('%3s %9s %10s %11s %14s' % ('N', 'runs/h', 'slot busy', 'mean wait', 'waiting at once'))


def closed(n, hours=400, seed=7, gates=True):
    rng = random.Random(seed)
    T = hours * 3600.0
    ev = []      # (time, order, kind, who)
    c = 0
    for a in range(n):
        heapq.heappush(ev, (rng.choice(Z_b) * rng.random(), c, 'ask', a)); c += 1
    if gates:
        heapq.heappush(ev, (GATE_EVERY * rng.random(), c, 'gate', -1)); c += 1
    q, busy_until, waits, done, busy = [], 0.0, [], 0, 0.0
    free = True
    while ev:
        t, _, kind, who = heapq.heappop(ev)
        if t > T:
            break
        if kind in ('ask', 'gate'):
            q.append((t, kind, who))
        elif kind == 'end':
            free = True
            if who >= 0:
                heapq.heappush(ev, (t + rng.choice(Z_b), c, 'ask', who)); c += 1
            else:
                heapq.heappush(ev, (t + rng.expovariate(1.0 / (GATE_EVERY - GATE_S / 2.0)), c, 'gate', -1)); c += 1
        if free and q:
            t0, k, w = q.pop(0)
            d = rng.choice(S_b) if k == 'ask' else GATE_S / 2.0     # the two gates of a train ask separately
            if k == 'ask':
                waits.append(t - t0); done += 1
            busy += d
            free = False
            heapq.heappush(ev, (t + d, c, 'end', w)); c += 1
    return done / hours, busy / T, statistics.mean(waits) if waits else 0.0, sum(waits) / T


table = {}
for n in (2, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 20):
    x, u, w, l = closed(n)
    table[n] = (x, u, w, l)
    print('%3d %9.1f %9.0f%% %11s %14.1f' % (n, x, 100 * u, mm(w), l))
print('measured today (waits.py): 39.4 runs an hour by about 14 agents cycling, wait 13:02, 8.6 waiting at once')
x7, x14, x20 = table[7][0], table[14][0], table[20][0]
print('from 7 to 14 agents: runs an hour rise %.0f%%, the wait rises from %s to %s; from 14 to 20: runs %+.0f%%, wait to %s' % (
    100 * (x14 / x7 - 1), mm(table[7][2]), mm(table[14][2]), 100 * (x20 / x14 - 1), mm(table[20][2])))

# ---------------------------------------------------------------- part 2: the waiting runs
idx = json.load(open(HERE + '/cache/ledger-snapshot.json', encoding='utf-8'))      # id, seq, status of runs/index.json, fixed at one moment
pk = {p['id']: p for p in json.load(open(SW + '/EXECUTION-SCOPE-20261206/PACKAGES.json', encoding='utf-8'))}
status = {r['id']: r.get('status') for r in idx['runs']}
seq = {r['id']: r.get('seq') for r in idx['runs']}
wait_ids = [r['id'] for r in idx['runs'] if r.get('status') == 'queued']
print()
print('## Part 2. The waiting runs (ledger status queued at %s): %d' % (idx['generated'], len(wait_ids)))
deps = {}
for i in wait_ids:
    d = []
    for t in (pk.get(i, {}).get('deps') or []):
        m = re.match(r'(WP\d\d)', t)
        if m:
            d.append(m.group(1))
    deps[i] = d
down = {i: set() for i in list(status)}
changed = True
while changed:                                   # everything waiting that sits behind i, directly or not
    changed = False
    for i in wait_ids:
        for d in deps[i]:
            new = {i} | down.get(i, set())
            if not new <= down.setdefault(d, set()):
                down[d] |= new; changed = True
NOBROWSER = {'WP30': 'documents', 'WP31': 'documents', 'WP40': 'workflow and a report script', 'WP39': 'GridAtlas data export, node tests'}
for r in idx['runs']:                       # designers, studies and reviewers read and write; they never ask for the browser
    if r.get('status') == 'queued' and r.get('role') in ('designer', 'study', 'reviewer', 'scope'):
        NOBROWSER[r['id']] = r.get('role')
print('%-5s %-4s %-9s %-34s %s' % ('id', 'seq', 'browser', 'waits for (status)', 'waiting runs behind it'))
for i in wait_ids:
    if i.startswith('F'):
        continue
    print('%-5s %-4s %-9s %-34s %s' % (i, seq[i], 'no' if i in NOBROWSER else 'yes',
                                     ', '.join('%s %s' % (d, status.get(d)) for d in deps[i]) or '-',
                                     ' '.join(sorted(down.get(i, ()))) or '-'))
print('F05 to F20: seq 57 to 72, browser yes, wait for the published build (stage 2, pushed 17:12Z), nothing behind them')
print('not finished yet and holding others: ' + '; '.join(
    '%s (%s) holds %d: %s' % (d, status[d], len(down[d]), ' '.join(sorted(down[d])))
    for d in sorted(down, key=lambda d: -len(down[d])) if status.get(d) in ('active', 'blocked') and down[d]))


def level(i, memo={}):
    if i not in memo:
        memo[i] = 1 + max([level(d) for d in deps.get(i, []) if d in deps] or [0])
    return memo[i]


order_key = lambda i: (level(i), -len(down.get(i, ())), seq[i])
builders = sorted([i for i in wait_ids if not i.startswith('F') and i not in NOBROWSER], key=order_key)
print()
print('order for the browser seats (dependency level, then most waiting behind it, then ledger seq):')
for lv in sorted(set(level(i) for i in builders)):
    print('  level %d: %s' % (lv, ', '.join('%s(%d)' % (i, len(down.get(i, ()))) for i in builders if level(i) == lv)))
print('no browser, any free slot at once: ' + ', '.join(sorted(NOBROWSER, key=lambda i: (level(i), seq.get(i, 999)))))


WITH_BEHIND = [i for i in builders if level(i) == 1 and down.get(i)]
LEAVES = [i for i in builders if level(i) == 1 and not down.get(i)]
FLIGHTS = sorted([i for i in wait_ids if i.startswith('F')], key=lambda i: seq[i])
print('start order proposed: no browser first; then %s; then the flights F05 to F20; then %s; then level 2 as it is released' % (
    ', '.join(WITH_BEHIND), ', '.join(LEAVES)))


def play(seed, order='ledger', release='train', ticket=True, cap=None, slots=20, train=40 * 60, budget=None):
    """One pass of the waiting runs through `slots` agent slots and one browser slot.
    order   'ledger': a free slot goes to the lowest ledger seq that is ready. 'critical': the order printed above.
    release 'train': a run may start when what it waits for is on a pushed base (train every `train` seconds, then its
            gate). 'ready': it may start as soon as what it waits for is READY, building on that branch.
    ticket  True: first come first served. False: any waiter may be next (as the lock behaves under a gate today).
    cap     at most this many browser users active at once (None: no limit).
    budget  at most this many browser runs per run id (RULES.md says 3; None: as measured, up to 6)."""
    rng = random.Random(seed)
    state = {i: 'wait' for i in wait_ids}
    fin, active, ev, q = {}, {}, [], []
    onbase = set(i for i in status if status[i] != 'queued')      # model: today's wave is on a base at t = 0
    c = [0]
    free = [True]
    bw = [0.0]
    lv2 = []

    def push(t, kind, who):
        heapq.heappush(ev, (t, c[0], kind, who)); c[0] += 1

    def ok(i):
        return all((d in onbase) or (release == 'ready' and d in fin) for d in deps[i])

    def rank(i):
        if order == 'ledger':
            return (seq[i],)
        if i in NOBROWSER:
            return (0, seq[i])
        if i.startswith('F'):
            return (2, seq[i])
        return (1 if (level(i) == 1 and down.get(i)) else 3 if level(i) == 1 else 1, -len(down.get(i, ())), seq[i])

    def start_some(t):
        users = sum(1 for a in active.values() if a['browser'])
        for i in sorted([i for i in wait_ids if state[i] == 'wait' and ok(i)], key=rank):
            if len(active) >= slots:
                break
            br = i not in NOBROWSER
            if br and cap is not None and users >= cap:
                continue
            state[i] = 'run'
            isf = i.startswith('F')
            n = rng.choice(N_f if isf else N_b) if br else 0
            if budget:
                n = min(n, budget)
            active[i] = {'browser': br, 'left': n, 'fly': isf}
            users += br
            if level(i) == 2:
                lv2.append(t)
            if br:
                push(t + (rng.uniform(40, 520) if isf else rng.uniform(480, 780)), 'ask', i)   # first ask: flights 1 to 9 min, builders 8 to 13 min (measured)
            else:
                push(t + rng.uniform(1500, 2700), 'done', i)                                    # no browser: 25 to 45 min (designers took 42 and 45)

    for k in range(1, 60):
        push(k * train, 'train', None)
    start_some(0.0)
    tagged = set()
    while ev and len(fin) < len(wait_ids):
        t, _, kind, who = heapq.heappop(ev)
        if kind == 'ask':
            q.append((t, who))
        elif kind == 'end':
            free[0] = True
            if isinstance(who, tuple):                      # a train's gate has passed: its packages are on a base
                onbase.update(who)
                start_some(t)
            else:
                a = active[who]
                a['left'] -= 1
                if a['left'] > 0:
                    push(t + rng.choice(Z_f if a['fly'] else Z_b), 'ask', who)
                else:
                    push(t + rng.uniform(90, 300), 'done', who)          # write up: 1.5 to 5 min (measured)
        elif kind == 'done':
            del active[who]
            state[who] = 'done'
            fin[who] = t
            start_some(t)
        elif kind == 'train':
            new = tuple(i for i in fin if i not in onbase and i not in tagged)
            if new:
                tagged.update(new)
                q.append((t, new))                          # one ticket for the whole gate
        if free[0] and q:
            if not ticket:
                rng.shuffle(q)
            t0, w = q.pop(0)
            if isinstance(w, tuple):
                d = GATE_S
            else:
                d = rng.choice(S_f if active[w]['fly'] else S_b)
                bw[0] += t - t0
            free[0] = False
            push(t + d, 'end', w)
    fl = [fin[i] for i in FLIGHTS]
    crit = [fin[i] for i in wait_ids if level(i) == 2] or [0]
    return (max(fin.values()), statistics.mean(fin.values()), max(fl), bw[0], max(lv2) if lv2 else 0.0, max(crit))


print()
print('## Part 2 played 400 times each (medians, minutes). A model, not a forecast: it starts with 20 free slots when')
print('## today\'s wave is on a base; inputs are the measured run lengths, gaps and runs per id; a train every 40 min.')
print('%-66s %8s %9s %12s %13s %12s' % ('order of starting; when a dependent may start; lock; browser users', 'all done', 'mean done', 'flights done', 'last L2 start', 'agent-h waited'))
CASES = (
    ('A ledger order; after a train; lock as today; no limit', dict(order='ledger', release='train', ticket=False)),
    ('B ledger order; after a train; ticket; no limit', dict(order='ledger', release='train', ticket=True)),
    ('C proposed order; after a train; ticket; no limit', dict(order='critical', release='train', ticket=True)),
    ('D proposed order; on READY; ticket; no limit', dict(order='critical', release='ready', ticket=True)),
    ('E ledger order; on READY; ticket; no limit', dict(order='ledger', release='ready', ticket=True)),
    ('F proposed order; on READY; ticket; at most 12', dict(order='critical', release='ready', ticket=True, cap=12)),
    ('G proposed order; on READY; ticket; at most 10', dict(order='critical', release='ready', ticket=True, cap=10)),
    ('H proposed order; on READY; ticket; at most 7', dict(order='critical', release='ready', ticket=True, cap=7)),
    ('I as D, and no id takes more than 3 browser runs', dict(order='critical', release='ready', ticket=True, budget=3)),
    ('J as A, and no id takes more than 3 browser runs', dict(order='ledger', release='train', ticket=False, budget=3)),
)
res = {}
for label, kw in CASES:
    out = [play(sd, **kw) for sd in range(400)]
    med = lambda k: statistics.median(o[k] for o in out)
    res[label[0]] = [med(k) for k in range(6)]
    print('%-66s %8.0f %9.0f %12.0f %13.0f %12.1f' % (label, med(0) / 60, med(1) / 60, med(2) / 60, med(4) / 60, med(3) / 3600))
a, d = res['A'], res['D']
print('A to D: all done %.0f%% sooner; the mean run done %.0f%% sooner; waiting for the browser %+.0f%%' % (
    100 * (1 - d[0] / a[0]), 100 * (1 - d[1] / a[1]), 100 * (d[3] / a[3] - 1)))
i_ = res['I']
print('A to I: all done %.0f%% sooner (%.0f to %.0f min); waiting for the browser %+.0f%%' % (100 * (1 - i_[0] / a[0]), a[0] / 60, i_[0] / 60, 100 * (i_[3] / a[3] - 1)))
spread = sorted(play(sd, order='ledger', release='train', ticket=False)[0] / 60 for sd in range(400))
print('spread of A over the 400 passes: all done between %.0f and %.0f min for the middle half' % (spread[100], spread[300]))
