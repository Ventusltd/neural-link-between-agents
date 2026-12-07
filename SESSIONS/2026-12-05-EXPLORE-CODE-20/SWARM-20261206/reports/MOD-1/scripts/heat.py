"""MOD-1: which sections of pilot.js each commit touched (heat), by nearest preceding section header at that commit."""
import re, subprocess, sys, collections
REPO = '/home/claude/cosmic'; F = 'tools/explore/theme/pilot.js'
def sh(*a): return subprocess.run(a, cwd=REPO, capture_output=True, text=True).stdout
HDR = re.compile(r'^\s*//\s*(-{2,}|={2,})\s*(.*?)\s*(-{2,}|={2,})?\s*$')
commits = sh('git', 'log', '--format=%h', 'origin/main', '--', F).split()
heat = collections.Counter(); lines = collections.Counter(); who = collections.defaultdict(set)
for h in commits:
    src = sh('git', 'show', f'{h}:{F}').splitlines()
    hdrs = []
    for i, l in enumerate(src, 1):
        m = HDR.match(l)
        if m: hdrs.append((i, re.sub(r'\(.*', '', m.group(2)).strip()[:48]))
    diff = sh('git', 'show', '--format=', '-U0', h, '--', F)
    touched = set()
    for m in re.finditer(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@', diff, re.M):
        s, n = int(m.group(1)), int(m.group(2) or 1)
        for ln in range(s, s + max(n, 1)):
            sec = 'header/licence'
            for i, name in hdrs:
                if i <= ln: sec = name
                else: break
            touched.add(sec); lines[sec] += 1
    for sec in touched: heat[sec] += 1; who[sec].add(h)
print(f'{len(commits)} commits touching pilot.js on origin/main')
for sec, n in heat.most_common(): print(f'{n:3d} commits {lines[sec]:5d} lines  {sec}')
