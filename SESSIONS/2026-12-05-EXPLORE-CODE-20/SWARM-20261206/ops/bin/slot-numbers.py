#!/usr/bin/env python3
"""slot-numbers.py [--before-from HH:MM] : the browser slot before and after the ticket switch. Read-only.

Before the switch (K02's method, reports/K02-work/waits.py): a run's ask time is in its log's file name
(/tmp/vk/build/<ID>/runs/<UTC>-<pid>.log), its grant time in the log's first line, its end in the last line.
After the switch: /tmp/vk/build/locks/ticket-runs.tsv has asked, granted, ended, the wait told and the wait that
happened for every run, and locks/tickets.tsv has every ask, the refused ones too.
The switch time is the first line of locks/ticket.epoch. Gates that take the lock themselves (the push holder's
gate2.sh) are in neither; their waits are in /tmp/vk/build/gate/<n>/SUMMARY.tsv (suite seconds beside pytest seconds).
"""
import datetime
import glob
import os
import re
import statistics
import sys

B = '/tmp/vk/build'
L = B + '/locks'
UTC = datetime.timezone.utc
F1, F2 = '%Y%m%dT%H%M%SZ', '%Y-%m-%dT%H:%M:%SZ'


def ts(s, fmt=F2):
    return datetime.datetime.strptime(s, fmt).replace(tzinfo=UTC)


def mmss(sec):
    sec = int(round(sec))
    return '%d:%02d' % (sec // 60, sec % 60)


def pct(xs, p):
    xs = sorted(xs)
    if not xs:
        return 0
    k = (len(xs) - 1) * p / 100.0
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def line(label, runs):
    if not runs:
        print('%-46s n=0' % label)
        return
    w = [r['wait'] for r in runs]
    d = [r['dur'] for r in runs if r['dur'] is not None]
    red = [r for r in runs if r['rc'] not in (0, None)]
    redsec = sum(r['dur'] or 0 for r in red)
    print('%-46s n=%3d  wait mean %6s median %6s p90 %6s max %6s | run mean %4.0fs | red %d of %d holding %d%% of the browser time'
          % (label, len(runs), mmss(statistics.mean(w)), mmss(statistics.median(w)), mmss(pct(w, 90)), mmss(max(w)),
             statistics.mean(d) if d else 0, len(red), len(runs), round(100.0 * redsec / max(1, sum(d)))))


def overtaken(runs):
    n = 0
    for r in runs:
        if any(o['asked'] > r['asked'] and o['granted'] < r['granted'] for o in runs):
            n += 1
    return n


def old_logs():
    """Every run that went through the old brun.sh, from its log."""
    rows = []
    for path in sorted(glob.glob(os.path.join(B, '*', 'runs', '*.log'))):
        m = re.search(r'/([^/]+)/runs/(\d{8}T\d{6}Z)-(\d+)\.log$', path)
        if not m:
            continue
        with open(path, 'rb') as f:
            data = f.read().decode('utf-8', 'replace')
        g = re.match(r'# brun (\S+) (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)', data)
        if not g or re.search(r'(?m)^# ticket: ', data[:600]):
            continue                      # not started yet, or a run of the ticket script (it is in ticket-runs.tsv)
        e = re.findall(r'(?m)^# exit=(\d+) seconds=(\d+)', data)
        asked, granted = ts(m.group(2), F1), ts(g.group(2))
        rows.append({'id': m.group(1), 'asked': asked, 'granted': granted, 'wait': (granted - asked).total_seconds(),
                     'dur': int(e[-1][1]) if e else None, 'rc': int(e[-1][0]) if e else None})
    return rows


def ticket_runs():
    rows = []
    p = os.path.join(L, 'ticket-runs.tsv')
    if not os.path.exists(p):
        return rows
    with open(p, encoding='utf-8', errors='replace') as f:
        for ln in f:
            q = ln.rstrip('\n').split('\t')
            if len(q) < 13:
                continue
            rows.append({'ticket': q[0], 'asked': ts(q[1]), 'granted': ts(q[2]), 'ended': ts(q[3]), 'id': q[4], 'rc': int(q[5]),
                         'dur': int(q[6]), 'cls': q[7], 'told': int(q[8]), 'wait': int(q[9]), 'mode': q[10], 'stray': q[11], 'cmd': q[12]})
    return rows


epoch = None
try:
    epoch = ts(open(os.path.join(L, 'ticket.epoch')).read().strip())
except Exception:
    pass
frm = None
if '--before-from' in sys.argv:
    hhmm = sys.argv[sys.argv.index('--before-from') + 1]
    frm = ts('2026-12-06T%s:00Z' % hhmm)

old = old_logs()
print('# browser slot numbers, taken %s; switch to tickets: %s' % (datetime.datetime.now(UTC).strftime(F2), epoch.strftime(F2) if epoch else 'not yet'))
print()
print('## Before (old brun.sh, from its logs)')
win = [r for r in old if (frm is None or r['asked'] >= frm) and (epoch is None or r['asked'] < epoch)]
k02 = [r for r in old if r['asked'] < ts('2026-12-06T17:40:00Z')]
line('K02 window, asks before 17:40Z', k02)
line('since 17:40Z until the switch' if frm is None else 'from %s until the switch' % frm.strftime('%H:%MZ'), [r for r in win if r['asked'] >= ts('2026-12-06T17:40:00Z')] if frm is None else win)
allb = [r for r in old if epoch is None or r['asked'] < epoch]
line('all day until the switch', allb)
print('runs a later asker overtook: %d of %d (K02 window: %d of %d)' % (overtaken(allb), len(allb), overtaken(k02), len(k02)))
ids = {}
for r in allb:
    k = re.sub(r'^gate-(?!\d+$)', '', r['id'])
    if re.match(r'^gate-\d+$', k):
        continue
    ids[k] = ids.get(k, 0) + 1
over = sorted((k for k in ids if ids[k] > 3), key=lambda k: -ids[k])
print('ids that used the slot: %d; over three runs: %d (%s)' % (len(ids), len(over), ', '.join('%s %d' % (k, ids[k]) for k in over)))
straddle = [r for r in old if epoch is not None and r['asked'] < epoch <= r['granted']]
if straddle:
    line('asked before the switch, served after it', straddle)

tr = ticket_runs()
print()
print('## After (ticket-runs.tsv)')
if not tr:
    print('no run with a ticket yet')
    sys.exit(0)
tops = [r for r in tr if r['cls'] in ('B', 'G')]
bld = [r for r in tops if r['cls'] == 'B' and r['mode'].startswith('run')]
line('builders, one run each', bld)
line('held tickets (gate.sh A) and gates', [r for r in tops if r not in bld])
print('runs a later asker overtook (builders): %d of %d' % (overtaken(bld), len(bld)))
err = [abs(r['told'] - r['wait']) for r in bld]
if err:
    print('told at asking against what happened (builders): off by median %s, p90 %s, worst %s' % (mmss(statistics.median(err)), mmss(pct(err, 90)), mmss(max(err))))
ff = [r for r in bld if ',ff' in r['mode']]
red_ff = [r['dur'] for r in ff if r['rc'] != 0]
red_all = [r['dur'] for r in bld if r['rc'] != 0 and ',ff' not in r['mode']]
print('stopping at the first failure: %d of %d builder runs; red runs took mean %s s with it (%d), %s s with --all (%d)'
      % (len(ff), len(bld), '%.0f' % statistics.mean(red_ff) if red_ff else '-', len(red_ff), '%.0f' % statistics.mean(red_all) if red_all else '-', len(red_all)))
print('rerun of only the failed: %d runs' % sum(1 for r in tr if 'failed-only' in r['mode']))
asks = refused = granted_runs = 0
tp = os.path.join(L, 'tickets.tsv')
if os.path.exists(tp):
    for ln in open(tp, encoding='utf-8', errors='replace'):
        q = ln.rstrip('\n').split('\t')
        if len(q) < 8:
            continue
        asks += 1
        refused += q[7].startswith('refused')
        granted_runs += 'granted' in q[7]
print('asks logged: %d; refused for the budget: %d; runs made on a grant: %d' % (asks, refused, granted_runs))
print('browsers found already running at a grant (outside the slot): %d runs' % sum(1 for r in tr if r['stray'] not in ('0', '')))
op = os.path.join(L, 'outside.tsv')
if os.path.exists(op):
    n = sum(1 for _ in open(op, encoding='utf-8', errors='replace'))
    print('lines in outside.tsv (a ticket gave way to the lock held or waited on outside the tickets, or a stray browser): %d' % n)
span = (max(r['ended'] for r in tr) - min(r['asked'] for r in tr)).total_seconds()
busy = sum(r['dur'] for r in tr if r['cls'] in ('S',) or r['mode'].startswith('run'))
print('window %s to %s (%s); browser time through tickets %s' % (min(r['asked'] for r in tr).strftime('%H:%M:%S'), max(r['ended'] for r in tr).strftime('%H:%M:%S'), mmss(span), mmss(busy)))
