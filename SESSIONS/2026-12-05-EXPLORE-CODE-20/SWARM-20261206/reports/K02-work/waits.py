#!/usr/bin/env python3
"""K02 (c, d): measured waits for the one browser slot, and what a first-come ticket would change. Read-only.

Sources (all local, written by /tmp/vk/build/bin/brun.sh):
  /tmp/vk/build/locks/browser-runs.tsv        end time, id, exit code, seconds, command: one row per finished run.
                                              It has no ask time, so on its own it cannot give a wait.
  /tmp/vk/build/<ID>/runs/<UTC>-<pid>.log     the file NAME carries the time brun.sh was called (brun.sh:13, before any
                                              wait); the first LINE carries the time the lock was granted (brun.sh:29);
                                              the last line carries exit code and seconds.
So wait = granted - asked, per run, measured, not estimated.
  /tmp/vk/build/gate/2, 2/base1, 2/final, 3w  the push holder's own gate runs, taken with the lock directly; they are in
                                              no log of brun.sh. Their suite seconds are read from SUMMARY.tsv.

Usage:
  python3 -I waits.py snapshot    read the logs once and write cache/browser-snapshot.tsv (asks before CUT)
  python3 -I waits.py             analyse the snapshot; prints; writes nothing else
"""
import datetime
import glob
import os
import re
import statistics
import sys

B = '/tmp/vk/build'
HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, 'cache', 'browser-snapshot.tsv')
CUT = '2026-12-06T17:40:00Z'          # K02 started at 17:39:57Z; asks before this are in the measure
UTC = datetime.timezone.utc
F1, F2 = '%Y%m%dT%H%M%SZ', '%Y-%m-%dT%H:%M:%SZ'


def ts(s, fmt=F2):
    return datetime.datetime.strptime(s, fmt).replace(tzinfo=UTC)


def pct(xs, p):
    xs = sorted(xs)
    k = (len(xs) - 1) * p / 100.0
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def mmss(sec):
    sec = int(round(sec))
    return '%d:%02d' % (sec // 60, sec % 60)


def snapshot():
    rows = []
    for path in sorted(glob.glob(os.path.join(B, '*', 'runs', '*.log'))):
        m = re.search(r'/([^/]+)/runs/(\d{8}T\d{6}Z)-(\d+)\.log$', path)
        if not m:
            continue
        asked = ts(m.group(2), F1)
        if asked >= ts(CUT):
            continue
        with open(path, 'rb') as f:
            data = f.read().decode('utf-8', 'replace')
        g = re.match(r'# brun (\S+) (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)', data)
        if not g:
            continue
        e = re.findall(r'^# exit=(\d+) seconds=(\d+)', data, re.M)
        c = re.search(r'^# cmd: (.*)$', data, re.M)
        rows.append((asked.strftime(F2), g.group(2), e[-1][1] if e else '', e[-1][0] if e else '', m.group(1), m.group(3),
                     (c.group(1) if c else '').replace('\t', ' ')))
    rows.sort()
    os.makedirs(os.path.dirname(SNAP), exist_ok=True)
    with open(SNAP, 'w', encoding='utf-8') as f:
        f.write('# K02 snapshot of brun.sh run logs, asks before %s, taken %s\n' % (
            CUT, datetime.datetime.now(UTC).strftime(F2)))
        f.write('asked\tgranted\tseconds\texit\tid\tpid\tcommand\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    print('snapshot: %d runs -> %s' % (len(rows), SNAP))


if len(sys.argv) > 1 and sys.argv[1] == 'snapshot':
    snapshot()
    sys.exit(0)

runs = []
with open(SNAP, encoding='utf-8') as f:
    head = f.readline().strip()
    f.readline()
    for line in f:
        q = line.rstrip('\n').split('\t')
        runs.append({'asked': ts(q[0]), 'granted': ts(q[1]), 'dur': int(q[2]) if q[2] else None,
                     'rc': int(q[3]) if q[3] else None, 'id': q[4], 'pid': q[5], 'cmd': q[6]})
for r in runs:
    r['wait'] = (r['granted'] - r['asked']).total_seconds()
runs.sort(key=lambda r: (r['granted'], r['asked']))
# a run with no exit line was cut off (the session server restarted): it held the lock until the next grant at most
for i, r in enumerate(runs):
    r['killed'] = r['dur'] is None
    if r['killed']:
        nxt = [o['granted'] for o in runs if o['granted'] > r['granted']]
        r['dur'] = int((min(nxt) - r['granted']).total_seconds()) if nxt else 0
    r['end'] = r['granted'] + datetime.timedelta(seconds=r['dur'])
selftest = lambda r: r['id'] == 'WP08' and r['cmd'].startswith('bash -c echo')
real = [r for r in runs if not selftest(r)]
for r in real:
    r['cut'] = sum(1 for o in real if o['asked'] > r['asked'] and o['granted'] < r['granted'])
    # integrator train gate (gate.sh tier B or C sets BRUN_GATE=1): label gate-<number>. gate-B06 and gate-B09 are
    # builders' tier A runs, which queue like any builder (gate.sh:20, 31-33).
    r['cls'] = 0 if re.match(r'^gate-\d+$', r['id']) else 1

print('# K02 browser slot: measured waits')
print(head)
print('runs in the snapshot %d (lock self-tests by WP08 left out below: %d); cut off with no exit line: %d' % (
    len(runs), len(runs) - len(real), sum(1 for r in real if r['killed'])))
t0 = min(r['asked'] for r in real)
t1 = max(r['end'] for r in real)
span = (t1 - t0).total_seconds()
print('window %s to %s UTC = %s' % (t0.strftime('%H:%M:%S'), t1.strftime('%H:%M:%S'), mmss(span)))

print()
print('## Every run (asked, granted, wait, run seconds, exit, later askers that went first)')
for r in sorted(real, key=lambda r: r['asked']):
    print('%-9s %s %s %6s %4d%s %3s %3d  %s' % (
        r['id'], r['asked'].strftime('%H:%M:%S'), r['granted'].strftime('%H:%M:%S'), mmss(r['wait']), r['dur'],
        '*' if r['killed'] else ' ', '-' if r['rc'] is None else r['rc'], r['cut'], r['cmd'][:66]))
print('(* = cut off; seconds are the most it can have held the lock)')


def line(label, rs):
    w = [r['wait'] for r in rs]
    d = [r['dur'] for r in rs]
    print('%-34s n=%3d  wait mean %6s median %6s p90 %6s max %6s | run mean %5.1fs median %5.1fs max %4ds total %6s' % (
        label, len(w), mmss(statistics.mean(w)), mmss(statistics.median(w)), mmss(pct(w, 90)), mmss(max(w)),
        statistics.mean(d), statistics.median(d), max(d), mmss(sum(d))))


print()
print('## Waits')
line('all runs', real)
line('  train gate (gate-3, priority)', [r for r in real if r['cls'] == 0])
others = [r for r in real if r['cls'] == 1]
line('  everyone else', others)
line('    builders WP and B (+ tier A)', [r for r in others if re.match(r'^(WP|B|gate-B)\d', r['id'])])
line('    flight testers F', [r for r in others if re.match(r'^F\d', r['id'])])
line('    testers T', [r for r in others if re.match(r'^T\d', r['id'])])
w = sorted(r['wait'] for r in others)
print('everyone else: waited over 10 min: %d of %d; over 20 min: %d; over 30 min: %d' % (
    sum(1 for x in w if x > 600), len(w), sum(1 for x in w if x > 1200), sum(1 for x in w if x > 1800)))

print()
print('## Order')
cut = [r for r in real if r['cut']]
print('runs that a later asker overtook: %d of %d (%.0f%%); overtaking pairs %d, of which the overtaker was not the train gate: %d' % (
    len(cut), len(real), 100.0 * len(cut) / len(real), sum(r['cut'] for r in real),
    sum(1 for r in real for o in real if o['asked'] > r['asked'] and o['granted'] < r['granted'] and o['cls'] == 1)))
# integrator gates: gate.sh tier C (train 3) and the push holder's hand-run gates, with the times their logs give
GATES = [('push holder, base/1 check', '15:38:43', '15:41:21'), ('push holder, gate 2', '15:41:21', '15:50:41'),
         ('train 3 tier C + push holder, gate 2 final', '16:51:14', '17:11:16'), ('push holder, gate 3w', '17:37:55', '17:59:59')]
G = [(n, ts('2026-12-06T%sZ' % a), ts('2026-12-06T%sZ' % b)) for n, a, b in GATES]
ingate = lambda r: any(r['asked'] < b and r['granted'] > a for _, a, b in G)
print('integrator gates in the window (from /tmp/vk/build/gate/*): ' + '; '.join('%s %s-%s' % g for g in GATES))
print('overtaken runs that were waiting while one of them ran: %d of %d' % (sum(1 for r in cut if ingate(r)), len(cut)))
calm = [r for r in real if not ingate(r)]
print('runs whose whole wait fell between gates: %d, overtaken: %d (flock alone kept the order)' % (len(calm), sum(1 for r in calm if r['cut'])))
for r in sorted(real, key=lambda r: -r['cut'])[:6]:
    print('  %-6s asked %s, waited %6s, %2d later askers went first' % (r['id'], r['asked'].strftime('%H:%M:%S'), mmss(r['wait']), r['cut']))

print()
print('## The slot')
busy = sum(r['dur'] for r in real)
# time when someone was waiting and no logged run held the lock = lock held outside brun.sh (or hand-over)
ev = []
for r in real:
    ev.append((r['asked'], 0, 1)); ev.append((r['granted'], 0, -1))
    ev.append((r['granted'], 1, 1)); ev.append((r['end'], 1, -1))
ev.sort(key=lambda e: (e[0], e[2]))
pend = runn = 0
last = ev[0][0]
unl = []
wait_area = 0.0
idle = 0.0
start = None
for t, kind, d in ev:
    dt = (t - last).total_seconds()
    if dt > 0:
        wait_area += pend * dt
        if pend > 0 and runn == 0:
            if start is None:
                start = last
        if pend == 0 and runn == 0:
            idle += dt
    if kind == 0:
        pend += d
    else:
        runn += d
    if start is not None and not (pend > 0 and runn == 0):
        if (t - start).total_seconds() > 0:
            unl.append((start, t))
        start = None
    last = t
unl_total = sum((b - a).total_seconds() for a, b in unl)
big = [(a, b) for a, b in unl if (b - a).total_seconds() >= 3]
print('logged runs %d, %s of browser = %.0f%% of the window; %.1f runs an hour; mean run %.1f s' % (
    len(real), mmss(busy), 100.0 * busy / span, len(real) / (span / 3600.0), busy / len(real)))
print('someone waiting while no logged run held the lock: %s in %d stretches of 3 s or more (the lock was held outside brun.sh)' % (
    mmss(sum((b - a).total_seconds() for a, b in big)), len(big)))
hand = 0.0
for sub in ('2', '2/base1', '2/final', '3w'):
    p = os.path.join(B, 'gate', sub, 'SUMMARY.tsv')
    if os.path.exists(p):
        for ln in open(p, encoding='utf-8', errors='replace'):
            q = ln.split('\t')
            m = re.search(r' in ([0-9.]+)s', ln)
            if m and len(q) > 0 and q[0] < '17:40':
                hand += float(m.group(1))
print('the push holder\'s hand-run gate suites before 17:40 (pytest seconds in gate/2, 2/base1, 2/final, 3w SUMMARY.tsv): %s' % mmss(hand))
print('so the slot was in use about %.0f%% of the window (logged %s + outside %s); idle with nobody asking: %s' % (
    100.0 * (busy + unl_total) / span, mmss(busy), mmss(unl_total), mmss(idle)))
tw = sum(r['wait'] for r in real)
print('total waited %s = %.1f agent-hours for %.1f hours of browser: %.1f s waited per second run; mean number waiting %.1f' % (
    mmss(tw), tw / 3600.0, busy / 3600.0, tw / busy, tw / span))
fails = [r for r in real if r['rc'] not in (0, None)]
print('runs that exited non-zero: %d of %d (%.0f%%), holding %s = %.0f%% of logged browser time' % (
    len(fails), len(real), 100.0 * len(fails) / len(real), mmss(sum(r['dur'] for r in fails)), 100.0 * sum(r['dur'] for r in fails) / busy))
by = {}
for r in real:
    v = by.setdefault(r['id'], [0, 0, 0.0])
    v[0] += 1; v[1] += r['dur']; v[2] += r['wait']
print('ids that used the slot: %d; over the budget of 3 runs (RULES.md): %d (%s)' % (
    len(by), sum(1 for k, v in by.items() if v[0] > 3 and not k.startswith('gate-')),
    ', '.join('%s %d' % (k, v[0]) for k, v in sorted(by.items(), key=lambda kv: -kv[1][0]) if v[0] > 3 and not k.startswith('gate-'))))
top = sorted(by.items(), key=lambda kv: -kv[1][1])[:5]
print('most browser time: ' + '; '.join('%s %d runs %s (%.0f%%)' % (k, v[0], mmss(v[1]), 100.0 * v[1] / busy) for k, v in top))
worst = sorted(by.items(), key=lambda kv: -(kv[1][2] / max(kv[1][1], 1)))[:4]
print('most waiting per second run: ' + '; '.join('%s waited %s for %d s' % (k, mmss(v[2]), v[1]) for k, v in worst))

print()
print('## Coming back (the same id: one run ends, the next is asked)')
ids = {}
for r in sorted(real, key=lambda r: r['asked']):
    ids.setdefault(r['id'], []).append(r)
Z = []
for k, rs in ids.items():
    if k.startswith('gate-'):
        continue
    for a, b in zip(rs, rs[1:]):
        z = (b['asked'] - a['end']).total_seconds()
        if z >= 0:
            Z.append(z)
S = statistics.mean(r['dur'] for r in others)
Zm = statistics.mean(Z)
print('gaps n=%d: median %s, mean %s, quartiles %s to %s' % (len(Z), mmss(statistics.median(Z)), mmss(Zm), mmss(pct(Z, 25)), mmss(pct(Z, 75))))
print('mean run (everyone else) S = %.1f s; mean gap Z = %.0f s; the slot saturates at (Z + S) / S = %.1f agents cycling through it' % (S, Zm, (Zm + S) / S))
X = len(others) / span
R = statistics.mean(r['wait'] for r in others) + S
print('agents cycling in the window, from throughput x (gap + wait + run): %.1f' % (X * (Zm + R)))
print('past saturation each further agent adds one mean run (%.0f s) to every wait and nothing to output' % S)

print()
print('## Same asks, same run lengths, served in a different order')
blocks = [{'asked': a, 'dur': (b - a).total_seconds(), 'cls': 0, 'id': 'outside', 'blk': True} for a, b in big]
jobs = [dict(r, blk=False) for r in real] + blocks


def replay(key):
    pending = sorted(jobs, key=lambda r: r['asked'])
    t = pending[0]['asked']
    waiting, out, i = [], {}, 0
    while i < len(pending) or waiting:
        while i < len(pending) and pending[i]['asked'] <= t:
            waiting.append(pending[i]); i += 1
        if not waiting:
            t = pending[i]['asked']
            continue
        waiting.sort(key=key)
        r = waiting.pop(0)
        out[id(r)] = ((t - r['asked']).total_seconds(), len(waiting))
        r['_start'] = t
        t = t + datetime.timedelta(seconds=r['dur'])
    return out


def show(label, ws, extra=''):
    print('%-44s wait mean %6s median %6s p90 %6s max %6s; over 20 min %2d of %d %s' % (
        label, mmss(statistics.mean(ws)), mmss(statistics.median(ws)), mmss(pct(ws, 90)), mmss(max(ws)),
        sum(1 for x in ws if x > 1200), len(ws), extra))


mine = [j for j in jobs if not j['blk'] and j['cls'] == 1]
show('as it happened (everyone else)', [j['wait'] for j in mine])
for label, key in (
        ('ticket: gates first, then order of asking', lambda r: (r['cls'], r['asked'])),
        ('ticket: order of asking, no priority at all', lambda r: (r['asked'],)),
        ('shortest run first (gates first)', lambda r: (r['cls'], r['dur'], r['asked']))):
    o = replay(key)
    ws = [o[id(j)][0] for j in mine]
    over = sum(1 for a in mine for b in mine if b['asked'] > a['asked'] and b['_start'] < a['_start'])
    show(label, ws, '; overtaken pairs among them %d' % over)
    if label.startswith('ticket: gates first'):
        tick = dict((id(j), o[id(j)][0]) for j in mine)
# one ticket per gate: a gate asks once, waits its turn, then keeps the slot for all its suites
print()
print('## One ticket per gate (a gate is one job: it waits its turn, then runs all its suites without a break)')
groups = {}
for b in blocks:
    k = next((n for n, a, e in G if a <= b['asked'] < e), 'single %s' % b['asked'].strftime('%H:%M'))
    groups.setdefault(k, []).append(b)
gate_jobs = [{'asked': min(x['asked'] for x in v), 'dur': sum(x['dur'] for x in v), 'cls': 0, 'id': k, 'blk': True, 'gate': True}
             for k, v in groups.items()]
g3 = [r for r in real if r['cls'] == 0]
gate_jobs.append({'asked': min(r['asked'] for r in g3), 'dur': sum(r['dur'] for r in g3), 'cls': 0, 'id': 'train 3 tier C (gate-3)', 'blk': True, 'gate': True})
jobs = [dict(r, blk=False) for r in real if r['cls'] == 1] + gate_jobs
mine = [j for j in jobs if not j['blk']]
for label, key in (('one ticket per gate, strict order of asking', lambda r: (r['asked'],)),
                   ('one ticket per gate, gates go to the front', lambda r: (r['cls'], r['asked']))):
    o = replay(key)
    ws = [o[id(j)][0] for j in mine]
    over = sum(1 for a in mine for b in mine if b['asked'] > a['asked'] and b['_start'] < a['_start'])
    show(label, ws, '; overtaken pairs %d' % over)
    for gj in sorted(gate_jobs, key=lambda x: x['asked']):
        if gj['dur'] >= 120:
            print('      %-44s asked %s, %s of suites, starts after %s' % (gj['id'], gj['asked'].strftime('%H:%M:%S'), mmss(gj['dur']), mmss(o[id(gj)][0])))
    # what the ticket can print when asked: the work in front of it, by the usual run length or by each id's last run
    last_dur = {}
    seq = sorted(jobs, key=lambda r: r['asked'])
    est_mean, est_last, act = [], [], []
    for j in seq:
        if not j['blk']:
            ahead = [x for x in jobs if x is not j and x['asked'] <= j['asked'] and x['_start'] + datetime.timedelta(seconds=x['dur']) > j['asked']]
            a_mean = a_last = 0.0
            for x in ahead:
                left = x['dur'] if x['_start'] >= j['asked'] else (x['_start'] + datetime.timedelta(seconds=x['dur']) - j['asked']).total_seconds()
                if x['blk']:
                    a_mean += left; a_last += left                 # a gate states its suites and their usual seconds
                elif x['_start'] < j['asked']:
                    a_mean += S / 2.0; a_last += last_dur.get(x['id'], S) / 2.0   # a run in progress: half, not knowing
                else:
                    a_mean += S; a_last += last_dur.get(x['id'], S)
            est_mean.append(a_mean); est_last.append(a_last); act.append(o[id(j)][0])
        if not j['blk']:
            last_dur[j['id']] = j['dur']
    e1 = [abs(a - b) for a, b in zip(est_mean, act)]
    e2 = [abs(a - b) for a, b in zip(est_last, act)]
    print('      told at asking "work in front x usual run (%.0f s)": misses by median %s, p90 %s, worst %s' % (S, mmss(statistics.median(e1)), mmss(pct(e1, 90)), mmss(max(e1))))
    print('      told at asking "work in front, each id at its last run length": misses by median %s, p90 %s, worst %s' % (mmss(statistics.median(e2)), mmss(pct(e2, 90)), mmss(max(e2))))

# today: what could a waiter have been told?
print()
print('## Today: the same statement ("runs in front x usual run") against what happened')
mine0 = [r for r in real if r['cls'] == 1]
err = []
for r in mine0:
    n = sum(1 for o in mine0 if o is not r and o['asked'] <= r['asked'] and o['granted'] > r['asked'])
    err.append(abs(n * S - r['wait']))
print('misses by median %s, p90 %s, worst %s' % (mmss(statistics.median(err)), mmss(pct(err, 90)), mmss(max(err))))
