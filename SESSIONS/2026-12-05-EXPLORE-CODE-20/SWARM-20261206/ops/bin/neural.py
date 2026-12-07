#!/usr/bin/env python3
"""neural.py: put swarm work into the Neural Link repository FIRST, safely, from many agents on one machine.

Owner rule (2026-12-06): "All work must exist in neural first then actioned on the machine."
Protocol: ../../NEURAL-FIRST.md. Everything written through this tool is public: no secrets, no personal data.

One lock, pull before, push after, a screen for secrets, and a rebuilt run index (runs/index.json) on every write.

  neural.py start  ID [--title T] [--role R] [--model M] [--order PATH]
  neural.py note   ID "one line"
  neural.py finish ID --report FILE [--wt WORKTREE] [--status ready|done|blocked|failed]
                      [--summary "..."] [--lesson "..."]...
  neural.py put    SRC DEST [-m "message"]          DEST is relative to the swarm folder
  neural.py run    ID key=value ...                 set fields on a run record (value "null" clears)
  neural.py show   [ID]
  neural.py index                                   rebuild runs/index.json
  neural.py shots  COUNT SIZE --seed N              Vogel shots: COUNT distinct, evenly spread indices in 0..SIZE-1

Run records are keyed, never placed by hand. `seq` is issued once, in order of first writing, and never changes;
a drawing derives a run's place from it by the estate's Kuiper law (H. Vogel 1979: radius by the square root of
the ordinal, one golden-angle turn per item). Positions are computed, never stored.
"""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
import random
import re
import subprocess
import sys

REPO = os.environ.get('NEURAL_REPO', '/home/claude/neural-link-between-agents')
SW = os.environ.get('NEURAL_SWARM', 'SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206')
LOCK = os.environ.get('NEURAL_LOCK', '/tmp/vk/fly/locks/git.lock')
TRAILER = ('\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n'
           'Claude-Session: https://claude.ai/code/session_015ELZDE6TmnksKXryh91ALT\n')
ID_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,39}$')
SECRET_RE = re.compile(
    r'ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|gh[ousr]_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}'
    r'|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|Bearer [A-Za-z0-9._-]{30,}|://[^/\s:@]+:[^/\s:@]+@')
MAX_BYTES = 3_000_000
STATUSES = ('queued', 'active', 'ready', 'done', 'blocked', 'stopped', 'failed')
VOGEL_STEP = 0x9E3779B97F4A7C15   # 2^64 divided by the golden ratio (Knuth, Fibonacci hashing)


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def die(msg, code=2):
    print('neural.py: ' + msg, file=sys.stderr)
    sys.exit(code)


def git(*a, check=True, cwd=None, text=True):
    r = subprocess.run(['git', '-C', cwd or REPO, *a], capture_output=True, text=text)
    if check and r.returncode:
        err = r.stderr if text else r.stderr.decode('utf-8', 'replace')
        die('git %s failed: %s' % (' '.join(a[:2]), err.strip()[-400:]), 3)
    return r


class Lock:
    def __enter__(self):
        os.makedirs(os.path.dirname(LOCK), exist_ok=True)
        self.f = open(LOCK, 'a')
        fcntl.flock(self.f, fcntl.LOCK_EX)
        return self

    def __exit__(self, *e):
        fcntl.flock(self.f, fcntl.LOCK_UN)
        self.f.close()


def sync():
    """Bring the clone up to date. A failure is reported, not fatal: the write is still committed locally."""
    r = git('pull', '-q', '--rebase', '--autostash', check=False)
    if r.returncode:
        git('rebase', '--abort', check=False)
        r = git('pull', '-q', '--rebase', '--autostash', check=False)
    if r.returncode:
        print('neural.py: could not pull (%s); writing locally' % r.stderr.strip()[-200:], file=sys.stderr)
    return r.returncode == 0


def swpath(rel=''):
    return os.path.join(REPO, SW, rel)


def screen_bytes(b, name):
    if len(b) > MAX_BYTES:
        die('%s is %d bytes, over the %d byte limit' % (name, len(b), MAX_BYTES))
    if b'\0' in b[:8000]:
        die('%s looks binary; this repository takes text' % name)
    m = SECRET_RE.search(b.decode('utf-8', 'replace'))
    if m:
        die('%s looks like it holds a secret near "%s..."; nothing was written' % (name, m.group(0)[:10]))
    return b


def write(rel, data):
    rel = os.path.normpath(rel)
    if rel.startswith('..') or os.path.isabs(rel):
        die('destination must stay inside the swarm folder: %s' % rel)
    p = swpath(rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f:
        f.write(data if isinstance(data, bytes) else data.encode('utf-8'))
    return os.path.join(SW, rel)


def run_ids():
    d = swpath('runs')
    if not os.path.isdir(d):
        return []
    return sorted(n[:-5] for n in os.listdir(d) if n.endswith('.json') and n != 'index.json')


def load(i):
    if not ID_RE.match(i):
        die('bad run id: %r' % i)
    p = swpath('runs/%s.json' % i)
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return {'schema': 'swarm-run.v1', 'id': i, 'status': 'queued', 'started': None, 'ended': None}


def next_seq():
    top = -1
    for i in run_ids():
        try:
            top = max(top, int(load(i).get('seq', -1)))
        except (ValueError, TypeError):
            pass
    return top + 1


def save(rec):
    if 'seq' not in rec:
        rec['seq'] = next_seq()          # issued once; identity is position
    rec['key'] = 'neural-link-between-agents/%s/runs/%s.json' % (SW, rec['id'])
    rec['updated'] = now()
    return write('runs/%s.json' % rec['id'], json.dumps(rec, indent=1, sort_keys=True, ensure_ascii=False) + '\n')


def build_index():
    runs = [load(i) for i in run_ids()]
    runs.sort(key=lambda r: (r.get('seq', 1 << 30), r['id']))
    counts, clusters, used_by = {}, {}, {}
    for r in runs:
        counts[r.get('status', 'queued')] = counts.get(r.get('status', 'queued'), 0) + 1
        clusters[r.get('cluster') or 'unclustered'] = clusters.get(r.get('cluster') or 'unclustered', 0) + 1
        for u in r.get('uses') or []:
            used_by.setdefault(u, []).append(r['id'])
        for n, note in enumerate(r.get('notes') or []):   # number first: a turn's ordinal never shifts
            note.setdefault('n', n)
        r['turns'] = len(r.get('notes') or [])
        if r['turns'] > 40:                      # a note is a turn: a moon of the run; the index carries the last 40
            r['notes'] = r['notes'][-40:]
        r['k'] = int(hashlib.sha256(r.get('key', r['id']).encode('utf-8')).hexdigest()[:8], 16)
    order, seen_in = {}, {}
    for r in runs:                               # runs are in seq order, so these ordinals only ever append
        cl = r.get('cluster') or 'unclustered'
        order.setdefault(cl, len(order))
        r['c'] = order[cl]                       # the cluster's ordinal, by first appearance
        r['cj'] = seen_in.get(cl, 0)             # the run's ordinal inside its cluster
        seen_in[cl] = r['cj'] + 1
    for r in runs:
        r['used_by'] = sorted(used_by.get(r['id'], []))
    doc = {
        'schema': 'swarm-runs.v1',
        'generated': now(),
        'repo': 'Ventusltd/neural-link-between-agents',
        'swarm': SW,
        'law': {'name': 'Kuiper placement after H. Vogel (1979), golden-ratio multiplier after D. E. Knuth',
                'issued_key': 'seq, issued once: radius sqrt(seq + 0.5), turned ((seq * 2654435769) mod 2^32) / 2^32 '
                              'of a circle (kuiper-belt index.html:251-252)',
                'universe_key': 'k = first 32 bits of sha256(key), as the Kuiper universes key their bodies '
                                '(cosmic tools/explore/repokuiper/build.py:84-86); clusters are rings keyed by their label',
                'never': 'a form that places by rank among n: it moves unchanged items on every arrival',
                'stored': False},
        'note': ('Recorded by the agents and the coordinator. "approx" marks times estimated by the coordinator. '
                 'A run with no end time is not assumed finished. Unknown is null, never zero.'),
        'grammar': ('A swarm is a galaxy; a cluster is a lane of work; a run is a body; a note is a turn, a seed on '
                    'the run\'s own sunflower; uses and used_by are its edges; order and report are where you travel in.'),
        'counts': counts,
        'clusters': clusters,
        'runs': runs,
    }
    return write('runs/index.json', json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + '\n')


def commit(paths, msg):
    paths = sorted(set(paths))
    git('add', '--', *paths)
    if git('diff', '--cached', '--quiet', '--', *paths, check=False).returncode == 0:
        return None
    git('commit', '-q', '-m', msg + TRAILER, '--', *paths)
    for _ in range(3):
        if git('push', '-q', check=False).returncode == 0:
            return git('rev-parse', '--short', 'HEAD').stdout.strip()
        sync()
    print('neural.py: committed locally but NOT pushed; it goes with the next successful write', file=sys.stderr)
    return 'local:' + git('rev-parse', '--short', 'HEAD').stdout.strip()


def product(wt):
    """Pointers to a product branch, and a checkpoint patch of it against its base. No code is rewritten here."""
    wt = os.path.abspath(wt)
    if not os.path.isdir(wt):
        die('no such worktree: %s' % wt)
    url = git('config', '--get', 'remote.origin.url', cwd=wt, check=False).stdout.strip()
    m = re.search(r'([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$', url)
    head = git('rev-parse', 'HEAD', cwd=wt).stdout.strip()
    tags = git('tag', '--list', 'base/*', '--merged', 'HEAD', '--sort=-creatordate', cwd=wt, check=False).stdout.split()
    base = git('rev-parse', tags[0] + '^{commit}', cwd=wt, check=False).stdout.strip() if tags else ''
    if not base:
        base = git('merge-base', 'HEAD', 'origin/main', cwd=wt, check=False).stdout.strip()
    info = {
        'repo': (m.group(1) + '/' + m.group(2)) if m else None,
        'branch': git('rev-parse', '--abbrev-ref', 'HEAD', cwd=wt).stdout.strip(),
        'head': head,
        'base': base or None,
        'base_tag': tags[0] if tags else None,
        'commits': None,
        'uncommitted_files': len([x for x in git('status', '--porcelain', cwd=wt).stdout.splitlines() if x.strip()]),
    }
    patch = b''
    if base and base != head:
        info['commits'] = int(git('rev-list', '--count', base + '..HEAD', cwd=wt).stdout.strip() or 0)
        patch = git('format-patch', '--stdout', base + '..HEAD', cwd=wt, text=False).stdout
    return info, patch


def vogel_shots(count, size, seed):
    """COUNT distinct indices in 0..SIZE-1: a seeded rotation plus golden-ratio increments, modulo 2^64, scaled to
    SIZE. The same arithmetic as vedic- tools/estate_crib_search.py vogel_shots, so a given seed gives the same
    sample there and here. Apply it to ids in numeric order (sorting ids as text changes the sample). One seed per
    campaign and one shot per agent: "never collide" holds inside one draw, not across seeds."""
    count = min(count, size)
    rotation = random.Random(seed).getrandbits(64)
    mask = (1 << 64) - 1
    out = {}
    for k in range(size * 4):
        if len(out) == count:
            break
        out[(((rotation + k * VOGEL_STEP) & mask) * size) >> 64] = None
    if len(out) != count:
        die('Vogel sample did not reach its distinct shot count')
    return list(out)


def parse_value(v):
    if v in ('null', 'true', 'false') or re.match(r'^-?\d+(\.\d+)?$', v) or v[:1] in '[{"':
        try:
            return json.loads(v)
        except ValueError:
            return v
    return now() if v == 'now' else v


def main(argv=None):
    ap = argparse.ArgumentParser(prog='neural.py', description='Write swarm work to the Neural Link repository first.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('start'); s.add_argument('id')
    for k in ('title', 'role', 'model', 'order', 'lane'):
        s.add_argument('--' + k)
    s = sub.add_parser('note'); s.add_argument('id'); s.add_argument('text', nargs='+')
    s = sub.add_parser('finish'); s.add_argument('id'); s.add_argument('--report', required=True)
    s.add_argument('--wt'); s.add_argument('--status', default='ready', choices=STATUSES)
    s.add_argument('--summary'); s.add_argument('--lesson', action='append', default=[])
    s = sub.add_parser('put'); s.add_argument('src'); s.add_argument('dest'); s.add_argument('-m', '--message'); s.add_argument('--replace', action='store_true')
    s = sub.add_parser('append'); s.add_argument('dest'); s.add_argument('text', nargs='*'); s.add_argument('--file'); s.add_argument('-m', '--message')
    s = sub.add_parser('run'); s.add_argument('id'); s.add_argument('fields', nargs='+')
    s = sub.add_parser('show'); s.add_argument('id', nargs='?')
    sub.add_parser('index')
    s = sub.add_parser('shots'); s.add_argument('count', type=int); s.add_argument('size', type=int)
    s.add_argument('--seed', type=int, required=True)
    a = ap.parse_args(argv)

    if a.cmd == 'shots':
        print(json.dumps(vogel_shots(a.count, a.size, a.seed)))
        return 0
    if a.cmd == 'show':
        if a.id:
            print(json.dumps(load(a.id), indent=1, sort_keys=True, ensure_ascii=False))
        else:
            for i in sorted(run_ids(), key=lambda x: load(x).get('seq', 0)):
                r = load(i)
                print('%-14s %-8s %-20s %-20s %s' % (i, r.get('status'), r.get('started') or '-', r.get('ended') or '-',
                                                    (r.get('title') or '')[:60]))
        return 0

    with Lock():
        sync()
        paths, msg = [], ''
        if a.cmd == 'index':
            msg = 'Swarm ledger: index rebuilt'
        elif a.cmd == 'put':
            if not os.path.isfile(a.src):
                die('no such file: %s' % a.src)
            if a.dest.startswith('SESSIONS/') or a.dest.startswith('/'):
                die('refusing dest %s: dest is relative to the swarm folder, e.g. trains/4c.md or school/GA-S1.md (vaccine dest-relative-to-swarm; a SESSIONS/... dest nests the file under SWARM-20261206/SESSIONS/...)' % a.dest)
            dest_abs = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), a.dest)
            if a.dest.startswith('orders/') and os.path.exists(dest_abs) and not getattr(a, 'replace', False):
                die('refusing to overwrite an existing order: %s (vaccine order-never-overwritten; write a new file, or pass --replace for a deliberate revision and keep the old text under a new name)' % a.dest)
            with open(a.src, 'rb') as f:
                paths.append(write(a.dest, screen_bytes(f.read(), a.src)))
            msg = a.message or ('Swarm: ' + a.dest)
        elif a.cmd == 'append':
            # append-only files (HANDOVER-STATUS, RELAY-TO-OLD-CHAT, LIVE-LOG, PUSH-LOG): read and extend under the lock,
            # after the pull, so two writers never overwrite each other (put --replace of a stale copy can).
            if a.dest.startswith('SESSIONS/') or a.dest.startswith('/'):
                die('refusing dest %s: dest is relative to the swarm folder (vaccine dest-relative-to-swarm)' % a.dest)
            if a.file:
                with open(a.file, 'rb') as f:
                    add = f.read()
            else:
                add = ' '.join(a.text).encode('utf-8')
            if not add.strip():
                die('nothing to append')
            pa = swpath(os.path.normpath(a.dest))
            old = open(pa, 'rb').read() if os.path.exists(pa) else b''
            if old and not old.endswith(b'\n'):
                old += b'\n'
            if not add.endswith(b'\n'):
                add += b'\n'
            paths.append(write(a.dest, screen_bytes(old + add, a.dest)))
            msg = a.message or ('Swarm: append to ' + a.dest)
        else:
            rec = load(a.id)
            if a.cmd == 'start':
                for k in ('title', 'role', 'model', 'order', 'lane'):
                    if getattr(a, k):
                        rec[k] = getattr(a, k)
                if rec.get('started'):
                    rec.setdefault('resumed', []).append(now())
                else:
                    rec['started'] = now()
                    rec.pop('approx', None)
                rec['status'], rec['ended'] = 'active', None
                msg = 'Swarm run %s: started' % a.id
            elif a.cmd == 'note':
                text = ' '.join(a.text).strip()[:500]
                screen_bytes(text.encode(), 'note')
                notes = rec.setdefault('notes', [])
                for n, old in enumerate(notes):
                    old.setdefault('n', n)
                notes.append({'n': (notes[-1]['n'] + 1) if notes else 0, 't': now(), 'text': text})
                msg = 'Swarm run %s: note' % a.id
            elif a.cmd == 'run':
                for kv in a.fields:
                    if '=' not in kv:
                        die('expected key=value, got %r' % kv)
                    k, v = kv.split('=', 1)
                    if k in ('seq', 'key', 'id', 'schema'):
                        die('%s is issued once and cannot be set' % k)
                    rec[k] = parse_value(v)
                if rec.get('status') not in STATUSES:
                    die('status must be one of %s' % ', '.join(STATUSES))
                msg = 'Swarm run %s: %s' % (a.id, ', '.join(kv.split('=', 1)[0] for kv in a.fields))
            elif a.cmd == 'finish':
                if not os.path.isfile(a.report):
                    die('no such report file: %s' % a.report)
                with open(a.report, 'rb') as f:
                    body = screen_bytes(f.read(), a.report)
                name, n = 'reports/%s.md' % a.id, 1
                while os.path.exists(swpath(name)) and open(swpath(name), 'rb').read() != body:
                    n += 1                       # a second finish never overwrites the first report
                    name = 'reports/%s-r%d.md' % (a.id, n)
                rep = write(name, body)
                paths.append(rep)
                if rec.get('report') and rec['report'] != rep:
                    rec.setdefault('earlier_reports', []).append(rec['report'])
                rec['report'] = rep
                if a.wt:
                    info, patch = product(a.wt)
                    rec['product'] = info
                    if patch:
                        if len(patch) > MAX_BYTES:
                            rec['patch'] = None
                            rec['patch_note'] = 'checkpoint patch skipped: %d bytes' % len(patch)
                        else:
                            pp = write('patches/%s.patch' % a.id, screen_bytes(patch, 'patch'))
                            paths.append(pp)
                            rec['patch'] = pp
                if a.summary:
                    rec['summary'] = a.summary.strip()[:600]
                if a.lesson:
                    rec['lessons'] = ((rec.get('lessons') or []) + [x.strip()[:300] for x in a.lesson if x.strip()])[-12:]
                rec['status'], rec['ended'] = a.status, now()
                msg = 'Swarm run %s: %s, report filed' % (a.id, a.status)
            paths.append(save(rec))
        paths.append(build_index())
        sha = commit(paths, msg)
    print('neural.py: %s%s' % (msg, (' [' + sha + ']') if sha else ' [no change]'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
