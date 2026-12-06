#!/usr/bin/env python3
"""Resolve every key cited in the report against git objects at the stated commits and print the cited lines' starts.
Usage: python3 -I keys_check.py REPORT KUIPER_BELT_DIR COSMIC_DIR"""
import re, subprocess, sys
rep, kb, co = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(rep, encoding='utf-8').read()
def show(repo, ref, path):
    r = subprocess.run(['git', '-C', repo, 'show', '%s:%s' % (ref, path)], capture_output=True)
    if r.returncode: return None
    return r.stdout.decode('utf-8', 'replace').split('\n')
FILES = {
 'd': (kb, '2bc002f1', 'see-through/202611020012/descent.js'), 'm': (kb, '2bc002f1', 'see-through/202611020012/model.js'),
 's': (kb, '2bc002f1', 'see-through/202611020012/see3d.js'), 'p': (co, '1b975ca3', 'tools/explore/theme/pilot.js') }
cache = {}
def lines_of(key):
    if key not in cache: cache[key] = show(*key)
    return cache[key]
cites = []
for m in re.finditer(r'(?<![A-Za-z0-9/.])([dmsp]):([0-9][0-9,\-]*)', text):
    cites.append((FILES[m.group(1)], m.group(1), m.group(2)))
for m in re.finditer(r'\b(ST|LK|DV)/([A-Za-z0-9_./-]+?):([0-9][0-9,\-]*)', text):
    root = {'ST': (kb, '2bc002f1', 'see-through/202611020012/'), 'LK': (kb, '2bc002f1', 'learn-the-kuiper/202610050609/'), 'DV': (co, '1b975ca3', 'tools/explore/theme/')}[m.group(1)]
    cites.append(((root[0], root[1], root[2] + m.group(2)), m.group(1) + '/' + m.group(2), m.group(3)))
for m in re.finditer(r'cosmic@171d4835 pilot\.js:([0-9,\-]+)', text):
    cites.append(((co, '171d4835', 'tools/explore/theme/pilot.js'), 'cosmic@171d4835 pilot.js', m.group(1)))
for m in re.finditer(r'test_pilot_static\.py:([0-9,\-]+)', text):
    cites.append(((co, '1b975ca3', 'tools/explore/theme/test_pilot_static.py'), 'DV/test_pilot_static.py', m.group(1)))
bad = 0
for key, label, spec in cites:
    L = lines_of(key)
    if L is None:
        print('MISSING FILE', label, key); bad += 1; continue
    for part in spec.strip(',').split(','):
        if not part: continue
        a, _, b = part.partition('-')
        a = int(a); b = int(b) if b else a
        if a < 1 or b > len(L) or b < a:
            print('OUT OF RANGE %s:%s (file has %d lines)' % (label, part, len(L))); bad += 1; continue
        first = L[a - 1].strip()[:95]; last = L[b - 1].strip()[:70]
        print('%-34s %-9s | %s%s' % (label, part, first, ('  ...  ' + last) if b != a else ''))
print('citations checked: %d; problems: %d' % (len(cites), bad))
