#!/usr/bin/env python3
"""K02 (b): who touches which file. Read-only (git is called with --no-optional-locks; nothing is written).

1. Claims: EXECUTION-SCOPE-20261206/PACKAGES.json `files` per package (the scope's single-owner rule).
2. Fact: for every package worktree /tmp/vk/build/wt/<ID>, the files its branch changes against the newest base tag
   it contains (else the merge base with origin/main), plus uncommitted changes.
3. Hunks: /tmp/vk/build/<ID>/HUNKS/* (changes a package wrote for a file it does not own).
Prints: files claimed twice, files changed on two or more branches, changes by a branch that does not own the file,
and how many packages send hunks to each file.

Usage: python3 -I files.py
"""
import json
import os
import re
import subprocess

SCOPE = '/home/claude/neural-link-between-agents/SESSIONS/2026-12-05-EXPLORE-CODE-20/EXECUTION-SCOPE-20261206/PACKAGES.json'
WT = '/tmp/vk/build/wt'
BUILD = '/tmp/vk/build'


def git(cwd, *a, raw=False):
    r = subprocess.run(['git', '--no-optional-locks', '-C', cwd, *a], capture_output=True, text=True)
    if r.returncode:
        return ''
    return r.stdout if raw else r.stdout.strip()


def norm(s):
    """A claim such as 'tools/explore/theme/pilot-arrival.js (from tag base/2)' -> the path alone."""
    s = s.strip().strip('`')
    s = re.sub(r'^(gridatlas|homepage repo):\s*', '', s)
    s = re.split(r'\s+\(|\s+lines\s|\s+and\s|,\s', s)[0].strip()
    return s


pk = json.load(open(SCOPE, encoding='utf-8'))
claims = {}
for p in pk:
    for f in p.get('files') or []:
        n = norm(f)
        if n.startswith('/tmp/') or ' ' in n or n.endswith('/') or '*' in n or not re.search(r'\.[A-Za-z0-9]+$', n):
            continue                                   # machine paths, folders, globs, prose: not a single file
        claims.setdefault(n, []).append(p['id'])
print('# K02 (b): files, claims and facts')
print('packages %d; single-file claims %d; files claimed by more than one package: %d' % (
    len(pk), len(claims), sum(1 for v in claims.values() if len(v) > 1)))
for f, v in sorted(claims.items()):
    if len(v) > 1:
        print('  claimed twice: %s by %s' % (f, ', '.join(v)))

changed = {}
uncommitted = {}
blob = {}
tip = {}
meta = {}
for d in sorted(os.listdir(WT)):
    wt = os.path.join(WT, d)
    if not os.path.isdir(wt):
        continue
    head = git(wt, 'rev-parse', '--short', 'HEAD')
    if not head:
        continue
    url = git(wt, 'config', '--get', 'remote.origin.url')
    repo = (re.search(r'([A-Za-z0-9_.-]+?)(?:\.git)?/?$', url) or [None, '?'])[1]
    tags = git(wt, 'tag', '--list', 'base/*', '--merged', 'HEAD', '--sort=-creatordate').split()
    base = git(wt, 'rev-parse', '--short', tags[0] + '^{commit}') if tags else git(wt, 'merge-base', 'HEAD', 'origin/main')[:7]
    files = set(x for x in git(wt, 'diff', '--name-only', base + '..HEAD').splitlines() if x) if base else set()
    dirty = set()
    for line in git(wt, 'status', '--porcelain', raw=True).splitlines():
        if line[:2].strip() and len(line) > 3:
            dirty.add(line[3:].split(' -> ')[-1].strip('"'))
    dirty = set(x for x in dirty if not x.endswith('/') and '__pycache__' not in x)
    pid = d.split('-')[0]
    meta[d] = {'repo': repo, 'head': head, 'base': (tags[0] if tags else 'merge-base') + ' ' + (base or '?'),
               'commits': git(wt, 'rev-list', '--count', base + '..HEAD') if base else '?', 'files': len(files), 'dirty': len(dirty)}
    for f in files:
        changed.setdefault((repo, f), set()).add(pid)
        blob[(pid, f)] = git(wt, 'rev-parse', 'HEAD:' + f)
    for f in dirty - files:
        uncommitted.setdefault((repo, f), set()).add(pid)
    tip[pid] = wt

print()
print('## Branches (id, repo, head, base, commits ahead, files changed, uncommitted files)')
active = 0
for d, m in meta.items():
    if m['files'] or m['dirty']:
        active += 1
        print('  %-14s %-10s %s on %-16s commits %-3s files %-3d uncommitted %d' % (d, m['repo'], m['head'], m['base'], m['commits'], m['files'], m['dirty']))
print('worktrees %d; with changes %d' % (len(meta), active))

multi = {k: v for k, v in changed.items() if len(v) > 1}
print()
print('## Files changed on two or more branches: %d of %d changed files' % (len(multi), len(changed)))
for (repo, f), v in sorted(multi.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    own = claims.get(f)
    print('  %d branches  %-58s %s   owner: %s' % (len(v), f, ' '.join(sorted(v)), ', '.join(own) if own else 'none named'))

print()
print('## Committed changes by a branch that is not the named owner')
print('(carried = the file on that branch is byte-identical to the owner\'s branch tip: the owner\'s commits were taken as a base;')
print(' edited = it differs from the owner\'s tip, or the owner has no branch change: a second writer)')
n_viol = 0
viol_by = {}
carried = edited = 0
edited_files = set()
for (repo, f), v in sorted(changed.items()):
    own = claims.get(f)
    if not own:
        continue
    for pid in sorted(v):
        if pid not in own:
            n_viol += 1
            ob = [git(tip[o], 'rev-parse', 'HEAD:' + f) for o in own if o in tip]
            same = blob.get((pid, f)) and blob.get((pid, f)) in ob and any((repo, f) in changed and o in changed[(repo, f)] for o in own)
            if same:
                carried += 1
            else:
                edited += 1
                edited_files.add(f)
            viol_by.setdefault(pid, []).append(('' if same else '*') + f)
for pid, fs in sorted(viol_by.items(), key=lambda kv: -len(kv[1])):
    print('  %-6s %2d files: %s' % (pid, len(fs), ', '.join(('*' if x.startswith('*') else '') + os.path.basename(x) for x in fs)))
ser = {}
for pid, fs in viol_by.items():
    k = 'B builds' if pid.startswith('B') else 'scoped WP packages' if pid.startswith('WP') else 'other'
    ser.setdefault(k, [0, 0])
    ser[k][0] += sum(1 for x in fs if x.startswith('*'))
    ser[k][1] += sum(1 for x in fs if not x.startswith('*'))
for k, v in sorted(ser.items()):
    print('  by series: %-20s edited %2d, carried %2d' % (k, v[0], v[1]))
nb = {'B builds': 0, 'scoped WP packages': 0, 'other': 0}
for d, m in meta.items():
    if m['files']:
        nb['B builds' if d.startswith('B') else 'scoped WP packages' if d.startswith('WP') else 'other'] += 1
print('  branches with committed changes: %s' % ', '.join('%s %d' % kv for kv in sorted(nb.items())))
owned_changed = sum(1 for (r, f) in changed if f in claims)
print('(* marks edited)')
print('committed changes to files that have a named owner: %d files; by a branch that is not the owner: %d (branch, file) pairs = %d carried + %d edited; files with a second writer: %d' % (
    owned_changed, n_viol, carried, edited, len(edited_files)))
hot = ['pilot.js', 'pilot.html', 'inject.py', 'test_pilot_static.py', 'test_ide.py', 'LICENSE-MANIFEST.md', 'NAVIGATE-CONTRACT.md', 'pilot-sheet.js']
for h in hot:
    w = sorted(set(p for (r, f), v in changed.items() if os.path.basename(f) == h for p in v))
    u = sorted(set(p for (r, f), v in uncommitted.items() if os.path.basename(f) == h for p in v))
    print('  hot file %-22s committed on: %-40s uncommitted in: %s' % (h, ' '.join(w) or '-', ' '.join(u) or '-'))
print('uncommitted changes (hunks applied in a tree to test them): %d (branch, file) pairs in %d trees' % (
    sum(len(v) for v in uncommitted.values()), len(set(p for v in uncommitted.values() for p in v))))
unowned = sorted(f for (r, f), v in changed.items() if f not in claims)
print('changed files with no named owner: %d (new files of the B series, tests, reports); on two or more branches: %d' % (
    len(unowned), sum(1 for (r, f), v in changed.items() if f not in claims and len(v) > 1)))
for (r, f), v in sorted(changed.items()):
    if f not in claims and len(v) > 1:
        print('  no owner, %d branches: %s (%s)' % (len(v), f, ' '.join(sorted(v))))

print()
print('## Hunks (changes written for a file the writer does not own)')
target = {}
total = 0
for d in sorted(os.listdir(BUILD)):
    h = os.path.join(BUILD, d, 'HUNKS')
    if not os.path.isdir(h):
        continue
    for n in sorted(os.listdir(h)):
        if not n.endswith('.diff'):
            continue
        total += 1
        t = re.sub(r'^(WP\d\d|ALL-on-pkg-WP\d\d|palette)-', '', n)
        t = re.sub(r'(\.for-WP\d\d)?(\.on-WP\d\d)?(\.hunk)?\.diff$', '', t)
        target.setdefault(t, set()).add(d)
print('hunk files %d from %d packages, for %d targets' % (total, len(set(p for v in target.values() for p in v)), len(target)))
for t, v in sorted(target.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:12]:
    print('  %-28s from %d: %s' % (t, len(v), ' '.join(sorted(v))))
