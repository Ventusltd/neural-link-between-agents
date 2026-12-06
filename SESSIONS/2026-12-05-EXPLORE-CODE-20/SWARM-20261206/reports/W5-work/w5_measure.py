#!/usr/bin/env python3
"""w5_measure.py: the numbers PLAY-W5 states about the swarm ledger and the pattern catalogue.

Read only. Everything is read from one pinned commit of the Neural Link clone with `git show`, so the
numbers can be reproduced after the ledger has grown.

    python3 w5_measure.py [COMMIT [LATER]]   (default: the clone's HEAD when run; LATER is a second commit at
                                             which the filed chapters are read for their pattern keys)
"""
import collections
import hashlib
import json
import random
import re
import subprocess
import sys

REPO = '/home/claude/neural-link-between-agents'
SW = 'SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206'
SEED = 20261206
STEP = 0x9E3779B97F4A7C15


def git(*a):
    return subprocess.run(['git', '-C', REPO, *a], capture_output=True, text=True, check=True).stdout


def shots(count, size, seed):
    """Same arithmetic as ops/bin/neural.py vogel_shots (lines 238-253)."""
    rotation = random.Random(seed).getrandbits(64)
    mask = (1 << 64) - 1
    out = {}
    for k in range(size * 4):
        if len(out) == count:
            break
        out[(((rotation + k * STEP) & mask) * size) >> 64] = None
    return list(out)


# The families are W5's reading (an editorial grouping). The keys and their order of filing are the record.
FAMILY = {
    'tests that set the bar': ['same-test', 'timed-journey', 'question-as-mission', 'measure-the-mission'],
    'one address': ['one-address-two-lenses', 'pin-is-a-record', 'status-ladder', 'edition-diff', 'issued-key',
                    'cluster-cell', 'retire-by-append'],
    'the hand': ['one-hand-one-grammar', 'land-stopped', 'every-way-in', 'release-means-hover',
                 'still-costs-nothing'],
    'fair showing': ['on-means-drawn', 'vogel-shots', 'even-thinning', 'one-ruler'],
    'never lost': ['never-lost-line', 'always-a-way-back', 'home-first', 'real-ground-first', 'one-descent',
                   'window-that-slides'],
    'time respected': ['one-thing', 'can-do', 'good-ending', 'no-debt', 'record-on-device'],
    'unknown, never zero': ['unknown-taught', 'range-with-count-and-edition', 'unknown-pin', 'stated-law',
                            'ask-seen', 'unknown-ground', 'card-not-claim'],
    'the swarm\'s discipline': ['order-first', 'one-writer', 'abstract-first', 'second-checker'],
}


def main():
    pin = sys.argv[1] if len(sys.argv) > 1 else git('rev-parse', 'HEAD').strip()
    pin = git('rev-parse', pin).strip()
    print('pin neural-link-between-agents@%s (%s)' % (pin[:8], git('show', '-s', '--format=%cI', pin).strip()))
    d = json.loads(git('show', '%s:%s/runs/index.json' % (pin, SW)))
    runs = d['runs']
    by = {r['id']: r for r in runs}
    print('ledger written %s; runs %d; clusters %d' % (d['generated'], len(runs), len(d['clusters'])))
    print('status', dict(collections.Counter(r['status'] for r in runs)))
    started = [r for r in runs if r.get('started')]
    with_uses = [r for r in started if r.get('uses')]
    print('started %d; of them naming at least one run they build on (uses) %d; naming none %d'
          % (len(started), len(with_uses), len(started) - len(with_uses)))
    print('  started, naming none:', ' '.join(r['id'] for r in started if not r.get('uses')))
    edges = [(r['id'], u) for r in runs for u in (r.get('uses') or [])]
    inside = sum(1 for a, b in edges if b in by and by[a]['cluster'] == by[b]['cluster'])
    print('edges %d from %d runs to %d runs; to no run %d; inside one cluster %d, across clusters %d'
          % (len(edges), len({a for a, _ in edges}), len({b for _, b in edges}),
             sum(1 for _, b in edges if b not in by), inside, len(edges) - inside))
    top = sorted(((len(r['used_by']), r['id']) for r in runs), reverse=True)[:6]
    print('most used:', ', '.join('%s %d' % (i, n) for n, i in top))
    for i in ('K01', 'K02', 'K04', 'K05', 'K06', 'K09'):
        print('  %s used_by %s' % (i, by[i]['used_by']))
    fin = [r for r in runs if r['status'] in ('done', 'ready')]
    print('finished (done or ready) %d; with a report %d; with lessons %d; without lessons: %s'
          % (len(fin), sum(1 for r in fin if r.get('report')), sum(1 for r in fin if r.get('lessons')),
             ' '.join(r['id'] for r in fin if not r.get('lessons'))))
    print('lessons in run records %d, in %d records; turns (notes) %d in %d records; estimated times (approx) %d'
          % (sum(len(r.get('lessons') or []) for r in runs), sum(1 for r in runs if r.get('lessons')),
             sum(r.get('turns', 0) for r in runs), sum(1 for r in runs if r.get('turns')),
             sum(1 for r in runs if r.get('approx'))))
    print('runs claiming files (owns) %d' % sum(1 for r in runs if r.get('owns')))
    biggest = max(d['clusters'].items(), key=lambda kv: kv[1])
    print('largest cluster: %s, %d runs' % biggest)

    lessons_md = git('show', '%s:%s/LESSONS.md' % (pin, SW))
    print('LESSONS.md: %d numbered lessons; last changed %s'
          % (len(re.findall(r'^\d+\. ', lessons_md, re.M)),
             git('log', '-1', '--format=%h %cI', pin, '--', SW + '/LESSONS.md').strip()))
    print('ledger checker in automation/: %s' % ('yes' if 'ledger_check' in git('ls-tree', '-r', '--name-only', pin, 'automation') else 'no'))
    print('SWARMS.json at the root: %s' % ('yes' if 'SWARMS.json' in git('ls-tree', '--name-only', pin).split() else 'no'))

    print('\n== eight runs drawn by Vogel shots over the ledger in seq order (seed %d, size %d)' % (SEED, len(runs)))
    byseq = {r['seq']: r for r in runs}
    assert sorted(byseq) == list(range(len(runs))), 'seq is not dense'
    sample = shots(8, len(runs), SEED)
    print('shots', sample)
    for s in sample:
        r = byseq[s]
        print('  seq %3d %-9s %-7s cluster "%s" c %d cj %d; uses %d, used_by %d, turns %d, lessons %d, report %s'
              % (s, r['id'], r['status'], r['cluster'], r['c'], r['cj'], len(r.get('uses') or []), len(r['used_by']),
                 r.get('turns', 0), len(r.get('lessons') or []), 'yes' if r.get('report') else 'no'))
    print('  the size is part of the draw: over %d runs the same seed gives %s' % (len(runs) - 1, shots(8, len(runs) - 1, SEED)))
    n = len(sample)
    print('  of the %d: started %d; with a report %d; with lessons %d; naming what they use %d; used by another %d'
          % (n, sum(1 for s in sample if byseq[s].get('started')), sum(1 for s in sample if byseq[s].get('report')),
             sum(1 for s in sample if byseq[s].get('lessons')), sum(1 for s in sample if byseq[s].get('uses')),
             sum(1 for s in sample if byseq[s]['used_by'])))

    print('\n== the pattern catalogue: ordinal p by first filing of each abstract, then order inside it')
    firsts = []
    for w in ('W1', 'W2', 'W3', 'W4', 'W5'):
        path = '%s/reports/PLAY-%s-abstract.md' % (SW, w)
        log = git('log', '--reverse', '--format=%H %cI', pin, '--', path).split('\n')[0].split()
        firsts.append((log[1], log[0], w, path))
    firsts.sort()
    p, order, seen = 0, [], set()
    for when, sha, w, path in firsts:
        keys = [k for k in re.findall(r'PLAY/pattern/([a-z0-9-]+)', git('show', '%s:%s' % (sha, path)))]
        keys = [k for k in dict.fromkeys(keys) if k not in seen]
        seen.update(keys)
        print('  %s first filed %s at %s: %d keys, p %d to %d' % (w, sha[:7], when, len(keys), p, p + len(keys) - 1))
        for k in keys:
            order.append((p, k, w))
            p += 1
    fam_of = {k: f for f, ks in FAMILY.items() for k in ks}
    missing = [k for _, k, _ in order if k not in fam_of]
    extra = [k for k in fam_of if k not in {k for _, k, _ in order}]
    print('  keys %d; not placed in a family: %s; in a family but not filed: %s' % (len(order), missing, extra))
    c_of, members = {}, collections.defaultdict(list)
    for pp, k, w in order:
        f = fam_of.get(k, 'unplaced')
        c_of.setdefault(f, len(c_of))
        members[f].append((pp, k, w))
    for f, c in sorted(c_of.items(), key=lambda kv: kv[1]):
        print('  c %d %s (%d): %s' % (c, f, len(members[f]),
                                      ', '.join('%s p%d %s cj%d' % (k, pp, w, j) for j, (pp, k, w) in enumerate(members[f]))))
    # the same keys as the universes engine would key them (cosmic tools/explore/repokuiper/build.py:84-86)
    ks = {k: int(hashlib.sha256(('PLAY/pattern/' + k).encode()).hexdigest()[:8], 16) for _, k, _ in order}
    print('  hashed 32-bit keys distinct: %s' % (len(set(ks.values())) == len(ks)))

    # later versions and the chapters, if they have landed
    late = git('rev-parse', sys.argv[2]).strip() if len(sys.argv) > 2 else pin
    print('\n== keys in each abstract and chapter as filed at neural-link-between-agents@%s (%s)'
          % (late[:8], git('show', '-s', '--format=%cI', late).strip()))
    defined_filed = collections.Counter()
    for w in ('W1', 'W2', 'W3', 'W4', 'W5'):
        for path in ('%s/reports/PLAY-%s-abstract.md' % (SW, w), '%s/reports/%s.md' % (SW, w)):
            try:
                text = git('show', '%s:%s' % (late, path))
            except subprocess.CalledProcessError:
                print('  %s: not filed at that commit' % path.split('/')[-1])
                continue
            keys = list(dict.fromkeys(re.findall(r'PLAY/pattern/([a-z0-9-]+)', text)))
            new = [k for k in keys if k not in seen]
            line = '  %s: %d pattern keys cited; not in the first filings: %s' % (path.split('/')[-1], len(keys), new)
            if not path.endswith('-abstract.md'):
                own = [k for _, k, ww in order if ww == w]
                has = [k for k in own if re.search(r'PLAY/pattern/' + re.escape(k) + r'\b[^\n]{0,12}\s*[^\n]{0,400}?Problem', text)]
                for k in has:
                    defined_filed[k] += 1
                line += '; defines %d of its %d' % (len(has), len(own))
            print(line)
    print('  keys defined in a filed chapter: %d of %d' % (len(defined_filed), len(seen)))

    # drafts on the build machine: hands, not memory (NEURAL-FIRST.md rule 7); read only if present
    import os
    import time
    print('\n== chapter drafts on the machine (not the record), if present')
    defined = collections.Counter()
    for w in ('W1', 'W2', 'W3', 'W4', 'W5'):
        path = '/tmp/vk/kuiper/PLAY-%s.md' % w
        if not os.path.isfile(path):
            print('  %s: no draft' % w)
            continue
        text = open(path, encoding='utf-8').read()
        keys = list(dict.fromkeys(re.findall(r'PLAY/pattern/([a-z0-9-]+)', text)))
        own = [k for _, k, ww in order if ww == w]
        has_def = [k for k in own if re.search(r'PLAY/pattern/' + re.escape(k) + r'\b[^\n]{0,12}\s*[^\n]{0,400}?Problem', text)]
        for k in has_def:
            defined[k] += 1
        print('  %s: draft of %s, %d words; cites %d pattern keys, %d not in the catalogue %s; defines %d of its %d'
              % (w, time.strftime('%H:%MZ', time.gmtime(os.path.getmtime(path))), len(text.split()), len(keys),
                 len([k for k in keys if k not in seen]), [k for k in keys if k not in seen], len(has_def), len(own)))
    print('  keys with exactly one definition across the drafts: %d of %d' % (sum(1 for k in seen if defined[k] == 1), len(seen)))


if __name__ == '__main__':
    main()
