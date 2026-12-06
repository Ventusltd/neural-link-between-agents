#!/usr/bin/env python3
"""push2proof.py: from a cosmic push to proof, as far as this machine can (L02, CICD-18).

  push2proof.py follow <sha> [--wait-min 40] [--poll 120]   find the explore-code run of <sha>, wait for it, report
  push2proof.py prove  <sha> [--train ID] [--markers FILE]  read the built site back from the run's own evidence
  push2proof.py log    <sha> [--served TEXT] [--verdict TEXT] [--dry]   append the result to ops/LIVE-LOG.md (Neural Link)
  push2proof.py back   [--train ID] [--keep]                dry run of the way back for the newest train, on a scratch clone
  push2proof.py all    <sha> [--wait-min 40]                follow, then prove

What each step can and cannot prove is printed with its result. In short:
  - follow: the run, its jobs and steps, the github-pages deployment record for the sha (GitHub REST via gh; no GraphQL).
  - prove:  the artifact zip lives on *.blob.core.windows.net, which this sandbox's proxy refuses (HTTP 403, measured
            2026-12-06 19:58Z). The step tries the download every time and, if it works, checks the artifact's own bytes.
            If not, it reads what the workflow itself wrote: the build job log (reachable) holds the artifact's full file
            list (tar -cv in upload-pages-artifact), the uploaded zip's digest and the checkout of the sha; and it rebuilds
            the Pilot folder exactly as the workflow does (the same inject.py at the same sha), so the page's script tags,
            the markers and the hashes are those of what the workflow copied. It never proves that the host SERVES it:
            for that it prints the few addresses and strings the coordinator must fetch.
  - back:   a local scratch clone with its push address disabled; nothing is ever pushed.
Work files: /tmp/vk/build/live/proof/<sha7>/ (follow.json, prove.json, build.log, expect/, hashes.tsv, back/).
Exit codes: 0 good, 1 a check failed / run failed, 2 could not run, 3 still running or not found.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

R = 'Ventusltd/cosmic'
COSMIC = Path(os.environ.get('P2P_COSMIC', '/home/claude/cosmic'))
SW = Path(os.environ.get('P2P_SW', '/home/claude/neural-link-between-agents/SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206'))
WORK = Path(os.environ.get('P2P_WORK', '/tmp/vk/build/live/proof'))
THEME = 'tools/explore/theme'
WORKFLOW = 'explore-code.yml'
SITE = 'https://code.globalgrid2050.com/explore-code/'
KEEP_SW_PATCH = SW / 'ops/live/rollback-keep-sw.patch'


# ---------------------------------------------------------------- helpers
def now():
    return dt.datetime.now(dt.timezone.utc)


def hhmm(t=None):
    return (t or now()).strftime('%H:%MZ')


def ptime(s):
    return dt.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc) if s else None


def tclock(s):
    t = ptime(s)
    return t.strftime('%H:%M:%SZ') if t else '-'


def mins(a, b):
    a, b = ptime(a), ptime(b)
    return round((b - a).total_seconds() / 60, 1) if a and b else None


def sh(*cmd, cwd=None, check=True, timeout=600, binary=False):
    r = subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=not binary, timeout=timeout)
    if check and r.returncode:
        err = r.stderr if not binary else r.stderr.decode('utf-8', 'replace')
        raise RuntimeError('%s failed (%d): %s' % (' '.join(map(str, cmd[:4])), r.returncode, err.strip()[-500:]))
    return r


def git(*a, cwd=COSMIC, check=True, binary=False):
    return sh('git', '-C', str(cwd), *a, check=check, binary=binary)


def gh_api(path, raw=False, timeout=120):
    """REST only (GraphQL is refused here). Returns parsed JSON, or text when raw."""
    for attempt in range(3):
        r = subprocess.run(['gh', 'api', path], capture_output=True, text=True, timeout=timeout)
        if r.returncode == 0:
            return r.stdout if raw else json.loads(r.stdout or 'null')
        if 'HTTP 404' in r.stderr or 'not permitted' in r.stderr:
            break
        time.sleep(5 * (attempt + 1))
    raise RuntimeError('gh api %s: %s' % (path, r.stderr.strip()[-300:]))


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def resolve(sha_in):
    git('fetch', '-q', 'origin', check=False)
    r = git('rev-parse', '--verify', '-q', sha_in + '^{commit}', check=False)
    if r.returncode:
        raise SystemExit('unknown commit %s (not in %s after fetch)' % (sha_in, COSMIC))
    return r.stdout.strip()


def workdir(sha):
    d = WORK / sha[:7]
    d.mkdir(parents=True, exist_ok=True)
    return d


def say(lines, out=None):
    text = '\n'.join(lines)
    print(text)
    if out:
        Path(out).write_text(text + '\n')


# ---------------------------------------------------------------- trains
def trains():
    """[(id, base_sha, head_sha, path)] from SW/trains/*.md ('base/N = <sha>' and 'Train head: <sha>')."""
    out = []
    for p in sorted((SW / 'trains').glob('*.md')):
        t = p.read_text(encoding='utf-8')
        base = re.search(r'base/\w+\s*=\s*`?([0-9a-f]{7,40})', t) or re.search(r'origin/main ([0-9a-f]{7,40})', t)
        head = re.search(r'(?:Train head|^- Head):\s*`?([0-9a-f]{7,40})', t, re.M)
        if not head:   # train 2 style: last row of the commit table
            rows = re.findall(r'^\| ([0-9a-f]{7}) \|', t, re.M)
            head = rows[-1] if rows else None
        else:
            head = head.group(1)
        if base and head:
            try:
                h = resolve_quiet(head)
                prev = pushed_before(h)   # what was live before: the push before the head in PUSH-LOG wins over the text
                out.append((p.stem, prev or resolve_quiet(base.group(1)), h, p))
            except Exception:
                pass
    return out


def pushed_before(head):
    """The sha pushed just before <head>, from PUSH-LOG.md (rows marked NOT PUSHED are skipped)."""
    p = Path('/tmp/vk/build/PUSH-LOG.md')
    if not p.is_file():
        return None
    shas = []
    for l in p.read_text().splitlines():
        m = re.match(r'\|[^|]*\|\s*([0-9a-f]{7,40})\s*\|', l)
        if m and 'NOT PUSHED' not in l:
            shas.append(m.group(1))
    for i, s in enumerate(shas):
        if head.startswith(s) and i:
            r = git('rev-parse', '--verify', '-q', shas[i - 1] + '^{commit}', check=False)
            return r.stdout.strip() or None
    return None


def resolve_quiet(s):
    return git('rev-parse', '--verify', '-q', s + '^{commit}').stdout.strip()


def train_for(sha, want=None):
    for tid, base, head, p in trains():
        if (want and tid == want) or (not want and head == sha):
            return tid, base, head, p
    return None


def load_markers(tid, path=None):
    p = Path(path) if path else SW / 'ops/live/markers' / ('%s.json' % tid)
    if p.is_file():
        return json.loads(p.read_text(encoding='utf-8')), str(p)
    return None, None


# ---------------------------------------------------------------- follow
def find_run(sha):
    runs = gh_api('repos/%s/actions/workflows/%s/runs?head_sha=%s&per_page=10' % (R, WORKFLOW, sha))['workflow_runs']
    push = [r for r in runs if r.get('event') == 'push'] or runs
    return sorted(push, key=lambda r: r['created_at'])[-1] if push else None


def deployment_for(sha):
    deps = gh_api('repos/%s/deployments?environment=github-pages&per_page=15' % R)
    newest = deps[0] if deps else None
    mine = next((d for d in deps if d['sha'] == sha), None)
    st = None
    if mine:
        sts = gh_api('repos/%s/deployments/%d/statuses?per_page=5' % (R, mine['id']))
        st = sts[0] if sts else None
    return mine, st, newest


def cmd_follow(a, quiet=False):
    sha = resolve(a.sha)
    d = workdir(sha)
    t0 = time.time()
    deadline = t0 + a.wait_min * 60
    calls = 0
    run = None
    while True:
        run = find_run(sha)
        calls += 1
        if run and run['status'] == 'completed':
            break
        if time.time() >= deadline:
            break
        # Sleep without burning calls: until about 13 minutes after the run started (the deploy took 12 to 18 min today),
        # polls are a.poll seconds apart; after that, every 45 s; no run yet: every 30 s (a push shows a run in seconds).
        if not run:
            nap = 30
        else:
            age = (now() - ptime(run.get('run_started_at') or run['created_at'])).total_seconds()
            nap = a.poll if age < 13 * 60 else 45
        nap = max(5, min(nap, deadline - time.time()))
        if not quiet:
            print('  %s run %s: %s; next look in %ds' % (hhmm(), run['id'] if run else 'none yet',
                                                        run['status'] if run else '-', nap), flush=True)
        time.sleep(nap)
    res = {'sha': sha, 'checked': now().strftime('%Y-%m-%dT%H:%M:%SZ'), 'api_calls': calls}
    lines = []
    if not run:
        res['state'] = 'no-run'
        lines.append('follow %s: no explore-code run for this sha (waited %d min). A queued run can be replaced by a newer '
                     'push (concurrency group "pages"); an intermediate sha may never deploy.' % (sha[:7], a.wait_min))
        (d / 'follow.json').write_text(json.dumps(res, indent=1))
        say(lines)
        return 3, res
    commit_t = git('show', '-s', '--format=%cI', sha).stdout.strip()
    res.update(run_id=run['id'], status=run['status'], conclusion=run.get('conclusion'), event=run['event'],
               created=run['created_at'], started=run.get('run_started_at'), updated=run['updated_at'],
               url=run['html_url'], commit_time=commit_t)
    if run['status'] != 'completed':
        res['state'] = 'running'
        lines.append('follow %s: run %s still %s after %d min (created %s). Run follow again.' % (
            sha[:7], run['id'], run['status'], a.wait_min, tclock(run['created_at'])))
        (d / 'follow.json').write_text(json.dumps(res, indent=1))
        say(lines)
        return 3, res
    jobs = gh_api('repos/%s/actions/runs/%d/jobs' % (R, run['id']))['jobs']
    calls += 1
    res['jobs'] = []
    for j in jobs:
        bad = [s['name'] for s in j.get('steps', []) if s.get('conclusion') not in ('success', 'skipped', None)]
        res['jobs'].append({'id': j['id'], 'name': j['name'], 'conclusion': j['conclusion'], 'started': j['started_at'],
                            'completed': j['completed_at'], 'minutes': mins(j['started_at'], j['completed_at']),
                            'bad_steps': bad,
                            'steps': [[s['name'], s.get('conclusion'), mins(s.get('started_at'), s.get('completed_at'))]
                                      for s in j.get('steps', [])]})
    mine, st, newest = deployment_for(sha)
    calls += 2
    res['deployment'] = {'id': mine['id'] if mine else None, 'state': st['state'] if st else None,
                         'at': st['created_at'] if st else None,
                         'newest_sha': newest['sha'] if newest else None, 'is_newest': bool(newest and newest['sha'] == sha)}
    res['api_calls'] = calls
    ok = run['conclusion'] == 'success' and res['deployment']['state'] == 'success'
    res['state'] = 'deployed' if ok else 'failed'
    total = mins(run['created_at'], run['updated_at'])
    lines.append('follow %s: run %d %s/%s; created %s, done %s (%s min); %d API calls' % (
        sha[:7], run['id'], run['status'], run['conclusion'], tclock(run['created_at']), tclock(run['updated_at']), total, calls))
    for j in res['jobs']:
        lines.append('  job %-6s %s %s-%s (%s min)%s' % (j['name'], j['conclusion'], tclock(j['started']), tclock(j['completed']),
                                                          j['minutes'], '; FAILED steps: ' + ', '.join(j['bad_steps']) if j['bad_steps'] else ''))
        slow = sorted((s for s in j['steps'] if s[2]), key=lambda s: -s[2])[:2]
        if j['name'] == 'build' and slow:
            lines.append('    longest steps: ' + '; '.join('%s %s min' % (s[0][:40], s[2]) for s in slow))
    dep = res['deployment']
    lines.append('  deployment %s: %s at %s; newest github-pages deployment is %s%s' % (
        dep['id'], dep['state'], tclock(dep['at']), (dep['newest_sha'] or '?')[:7], ' (this sha)' if dep['is_newest'] else ' (NOT this sha)'))
    lines.append('  proves: GitHub built and deployed this sha by its own record. Does not prove what the host serves.')
    (d / 'follow.json').write_text(json.dumps(res, indent=1))
    if not quiet:
        say(lines, d / 'follow.txt')
    else:
        (d / 'follow.txt').write_text('\n'.join(lines) + '\n')
    return (0 if ok else 1), res


# ---------------------------------------------------------------- prove
TAG_RE = re.compile(r'<script[^>]*\bsrc="([^"]+)"|<link[^>]*rel="stylesheet"[^>]*href="([^"]+)"')


def try_artifact(run_id, d):
    """Download the run's github-pages artifact; returns (unpacked explore-code dir or None, note)."""
    arts = gh_api('repos/%s/actions/runs/%d/artifacts' % (R, run_id))['artifacts']
    art = next((x for x in arts if x['name'] == 'github-pages'), None)
    if not art:
        return None, None, 'no github-pages artifact on run %d' % run_id
    meta = {k: art.get(k) for k in ('id', 'size_in_bytes', 'digest', 'expires_at', 'expired')}
    if art.get('expired'):
        return None, meta, 'artifact expired (retention one day)'
    dl = d / 'artifact'
    shutil.rmtree(dl, ignore_errors=True)
    dl.mkdir(parents=True)   # its own new empty folder: downloaded data is untrusted, nothing in it is run
    r = subprocess.run(['gh', 'run', 'download', str(run_id), '-R', R, '-n', 'github-pages', '-D', str(dl / 'zip')],
                       capture_output=True, text=True, timeout=600)
    if r.returncode:
        why = 'Forbidden (proxy refuses *.blob.core.windows.net)' if 'Forbidden' in r.stderr else r.stderr.strip()[-200:]
        return None, meta, 'artifact download BLOCKED: ' + why
    tarf = dl / 'zip' / 'artifact.tar'
    up = dl / 'unpacked'
    up.mkdir()
    rr = subprocess.run(['tar', '-xf', str(tarf), '-C', str(up), '--no-same-owner', '--no-same-permissions',
                         './explore-code/pilot'], capture_output=True, text=True)
    p = up / 'explore-code'
    if rr.returncode or not (p / 'pilot').is_dir():
        return None, meta, 'artifact downloaded but no explore-code/pilot inside (%s)' % rr.stderr.strip()[-120:]
    return p, meta, 'artifact downloaded and unpacked'


def read_log(job_id, d):
    txt = gh_api('repos/%s/actions/jobs/%d/logs' % (R, job_id), raw=True, timeout=300)
    (d / 'build.log').write_text(txt)
    lines = [re.sub(r'^\ufeff?\S+Z ', '', l) for l in txt.splitlines()]
    listing, inarch = [], False
    for l in lines:
        if l.startswith('##[group]Archive artifact'):
            inarch = True
            continue
        if inarch:
            if l.startswith('##[endgroup]'):
                inarch = False
                continue
            if l.startswith('./'):
                listing.append(l[2:])
    dig = next((m.group(1) for l in lines for m in [re.search(r'SHA256 digest of uploaded artifact zip is ([0-9a-f]{64})', l)] if m), None)
    size = next((int(m.group(1)) for l in lines for m in [re.search(r'Final size is (\d+) bytes', l)] if m), None)
    theme_ok = sum(1 for l in lines if re.search(r'\[extras\] theme: ok', l))
    warns = sorted({re.sub(r'^##\[warning\]', '', l)[:160] for l in lines if l.startswith('##[warning]')})
    return {'listing': listing, 'digest': dig, 'size': size, 'theme_ok': theme_ok, 'warnings': warns, 'text': txt}


def rebuild(sha, d):
    """The Pilot folder exactly as the workflow makes it: inject.py of <sha> run on <sha>'s own theme folder."""
    tree = d / 'tree'
    shutil.rmtree(tree, ignore_errors=True)
    tree.mkdir()
    arch = git('archive', '--format=tar', sha, THEME, binary=True).stdout
    p = subprocess.run(['tar', '-xf', '-', '-C', str(tree)], input=arch, capture_output=True)
    if p.returncode:
        raise RuntimeError('tar: %s' % p.stderr.decode()[-200:])
    site = d / 'expect'
    shutil.rmtree(site, ignore_errors=True)
    site.mkdir()
    # inject.py wants an explore-code site; a bare index.html is enough for the Pilot folder, which depends on theme files only
    (site / 'index.html').write_text('<!DOCTYPE html><html><head></head><body></body></html>\n')
    inj = tree / THEME / 'inject.py'
    sh(sys.executable, '-I', str(inj), '--site', str(site), '--quiet', cwd=str(d))
    spec = importlib.util.spec_from_file_location('inject_at_sha', inj)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    here = tree / THEME
    pairs = [(s, dst) for s, dst in mod.PILOT_FILES if (here / s).is_file()]
    pairs += [('pilot-%s.%s' % (n, e), 'pilot/pilot-%s.%s' % (n, e)) for n, e in mod.pilot_modules(here)]
    pairs.append((mod.PILOT_PAGE[0], mod.PILOT_PAGE[1] + ' (generated)'))
    return site, pairs


def auto_markers(base, head):
    """Markers from the diff itself: files new in the train, and for each changed shipped file one long added line not in
    the base version (present) and one removed line not in the head version (absent)."""
    m = {'files_present': [], 'strings': [], 'coordinator': []}
    for line in git('diff', '--name-status', base, head, '--', THEME).stdout.splitlines():
        st, path = line.split('\t')[0], line.split('\t')[-1]
        name = path.rsplit('/', 1)[-1]
        if not re.match(r'^(pilot[^/]*\.(js|css)|sw\.js|gridnav-core\.js)$', name):
            continue
        served = 'pilot/' + name
        if st.startswith('A'):
            m['files_present'].append(served)
        if st.startswith('D'):
            continue
        new = git('show', '%s:%s' % (head, path)).stdout
        old = git('show', '%s:%s' % (base, path), check=False).stdout if not st.startswith('A') else ''

        def pick(src, other):
            for l in src.splitlines():
                s = l.strip()
                if 24 <= len(s) <= 80 and re.search(r'[A-Za-z]{4}', s) and s not in other and src.count(s) == 1 and '"' not in s:
                    return s
            return None
        add, rem = pick(new, old), pick(old, new) if old else None
        ent = {'file': served, 'present': [add] if add else [], 'absent': [rem] if rem else [], 'why': 'auto: %s in this train' % ('new file' if st.startswith('A') else 'changed')}
        m['strings'].append(ent)
        m['coordinator'].append(ent)
    return m


def cmd_prove(a):
    sha = resolve(a.sha)
    d = workdir(sha)
    s7 = sha[:7]
    fpath = d / 'follow.json'
    fol = json.loads(fpath.read_text()) if fpath.is_file() else None
    if not fol or fol.get('state') not in ('deployed', 'failed'):
        a.wait_min, a.poll = getattr(a, 'wait_min', 0) or 0, 120
        rc, fol = cmd_follow(a, quiet=True)
        if fol.get('state') not in ('deployed', 'failed'):
            print('prove %s: the run is not finished (%s); run follow first' % (s7, fol.get('state')))
            return 3
    tr = train_for(sha, a.train)
    tid, base, head = (tr[0], tr[1], tr[2]) if tr else (a.train or '?', git('rev-parse', sha + '^').stdout.strip(), sha)
    marks, mpath = load_markers(tid, a.markers)
    auto = auto_markers(base, sha)
    res = {'sha': sha, 'train': tid, 'base': base, 'run_id': fol['run_id'], 'checked': now().strftime('%Y-%m-%dT%H:%M:%SZ'),
           'markers_file': mpath, 'checks': [], 'fails': []}
    out = ['prove %s (train %s, %s..%s), run %s, %s' % (s7, tid, base[:7], sha[:7], fol['run_id'], hhmm())]

    def check(ok, what, src):
        res['checks'].append([bool(ok), what, src])
        if not ok:
            res['fails'].append(what)
        out.append('  %s %s  [%s]' % ('PASS' if ok else 'FAIL', what, src))

    # 1. the artifact itself
    art_dir, meta, note = try_artifact(fol['run_id'], d)
    res['artifact'] = {'meta': meta, 'note': note, 'read': bool(art_dir)}
    out.append('  artifact: %s; %s' % (note, ('id %s, %s bytes, %s, expires %s' % (meta['id'], meta['size_in_bytes'], meta['digest'], meta['expires_at'])) if meta else ''))
    # 2. the workflow's own log
    build = next(j for j in fol['jobs'] if j['name'] == 'build')
    lg = read_log(build['id'], d)
    names = {p for p in lg['listing']}
    pilot_listed = sorted(p[len('explore-code/'):] for p in names if p.startswith('explore-code/pilot/') and not p.endswith('/'))
    res['log'] = {k: lg[k] for k in ('digest', 'size', 'theme_ok', 'warnings')}
    res['log']['files_listed'] = len(names)
    res['log']['pilot_listed'] = pilot_listed
    check(('+%s:' % sha) in lg['text'] or ('%s -> origin' % sha) in lg['text'], 'build checked out %s (log)' % s7, 'build log')
    check(lg['theme_ok'] >= 1, 'inject.py ran and said ok (%d times)' % lg['theme_ok'], 'build log')
    if meta:
        check(lg['digest'] and meta['digest'] == 'sha256:' + lg['digest'], 'uploaded zip digest in the log = artifact digest from the API (%s...)' % (lg['digest'] or '?')[:12], 'build log + API')
    check(len(pilot_listed) > 0, 'artifact file list read from the log: %d files, %d under explore-code/pilot/' % (len(names), len(pilot_listed)), 'build log')
    # 3. rebuild the Pilot folder as the workflow does
    site, pairs = rebuild(sha, d)
    expect = sorted(str(p.relative_to(site)) for p in (site / 'pilot').rglob('*') if p.is_file())
    missing = sorted(set(expect) - set(pilot_listed))
    extra = sorted(set(pilot_listed) - set(expect))
    check(not missing, 'every file the rebuild makes is in the artifact list (%d expected%s)' % (len(expect), '; missing: ' + ', '.join(missing) if missing else ''), 'log list vs rebuild')
    if extra:
        out.append('  note: in the artifact but not made by inject.py: %s' % ', '.join(extra))
    # 4. hashes: tree at sha vs rebuild vs artifact (when readable)
    rows, hbad = [], 0
    for src, dst in pairs:
        gen = dst.endswith('(generated)')
        dstp = dst.replace(' (generated)', '')
        built = sha256((site / dstp).read_bytes()) if (site / dstp).is_file() else 'MISSING'
        tree = sha256(git('show', '%s:%s/%s' % (sha, THEME, src), binary=True).stdout) if not gen else 'generated'
        artb = sha256((art_dir / dstp).read_bytes()) if art_dir and (art_dir / dstp).is_file() else ('ABSENT' if art_dir else 'BLOCKED')
        okrow = (gen or built == tree) and (artb in ('BLOCKED',) or artb == built)
        hbad += 0 if okrow else 1
        rows.append('\t'.join([dstp, src, tree, built, artb, 'ok' if okrow else 'DIFF']))
    (d / 'hashes.tsv').write_text('served\tsource\tsha256_tree_at_sha\tsha256_rebuilt\tsha256_artifact\tresult\n' + '\n'.join(rows) + '\n')
    check(hbad == 0, '%d Pilot files hashed: tree at %s = rebuilt copy%s (hashes.tsv)' % (len(rows), s7, ' = artifact' if art_dir else '; artifact bytes not readable here'), 'hashes')
    # 5. page tags
    page = (art_dir or site) / 'pilot/index.html'
    html = page.read_text(encoding='utf-8')
    tags = [m.group(1) or m.group(2) for m in TAG_RE.finditer(html)]
    res['page_tags'] = tags
    res['page_tag_markers'] = (marks or {}).get('page_tags', [])
    (d / 'page_tags.txt').write_text('\n'.join(tags) + '\n')
    src_label = 'artifact' if art_dir else 'rebuild'
    for t in (marks or {}).get('page_tags', []):
        check(any(x.split('?')[0].rsplit('/', 1)[-1] == t for x in tags), 'page tags %s' % t, src_label)
    for t in tags:   # every tag points at a file in the artifact
        nm = t.split('?')[0]
        if not nm.startswith(('http', '//', '../')):
            if 'pilot/' + nm not in pilot_listed:
                check(False, 'page tag %s has a file in the artifact' % nm, 'log list')
    out.append('  page: %d script/style tags (%s); page_tags.txt' % (len(tags), src_label))
    # 6. markers
    allm = {'files_present': list(dict.fromkeys((marks or {}).get('files_present', []) + auto['files_present'])),
            'files_absent': (marks or {}).get('files_absent', []),
            'strings': (marks or {}).get('strings', []) + auto['strings']}
    for f in allm['files_present']:
        check(f in pilot_listed or ('explore-code/' + f) in names, 'file present: %s' % f, 'log list')
    for f in allm['files_absent']:
        check(f not in pilot_listed, 'file absent: %s' % f, 'log list')
    def body_of(f):
        p = (art_dir or site) / f
        return p.read_text(encoding='utf-8', errors='replace') if p.is_file() else None
    for ent in allm['strings'][:len((marks or {}).get('strings', []))]:   # the manifest's own markers, one line each
        body = body_of(ent['file'])
        for s in ent.get('present', []):
            check(body is not None and s in body, '%s contains "%s"' % (ent['file'], s[:60]), src_label)
        for s in ent.get('absent', []):
            check(body is not None and s not in body, '%s lacks "%s"' % (ent['file'], s[:60]), src_label)
    # markers taken from the diff itself (one added and one removed line per changed file): one summary line
    an, abad = 0, []
    for ent in auto['strings']:
        body = body_of(ent['file'])
        for s in ent.get('present', []):
            an += 1
            if body is None or s not in body:
                abad.append('%s lacks added line "%s"' % (ent['file'], s[:50]))
        for s in ent.get('absent', []):
            an += 1
            if body is None or s in body:
                abad.append('%s still has removed line "%s"' % (ent['file'], s[:50]))
    check(not abad, 'diff markers: %d added/removed lines over %d changed files are as the train says%s' % (
        an, len(auto['strings']), ('; ' + '; '.join(abad[:5])) if abad else ''), src_label)
    # 7. the coordinator's part
    coord = ((marks or {}).get('coordinator') or []) or sorted([c for c in auto['coordinator'] if c['present']], key=lambda c: 'new file' not in c['why'])
    seen, todo = set(), []
    for c in coord:
        if c['file'] in seen:
            continue
        seen.add(c['file'])
        todo.append(c)
    todo = todo[:5]
    tag = '%s-%s' % (s7, now().strftime('%H%M'))
    res['coordinator'] = []
    out.append('')
    out.append('WHAT THIS PROVES: run %s built %s and handed the host an artifact (%s bytes, %s) whose file list includes every '
               'Pilot file; the Pilot files and page tags shown are what inject.py at %s copies%s.' % (
                   fol['run_id'], s7, (meta or {}).get('size_in_bytes', '?'), (meta or {}).get('digest', '?')[:19] + '...', s7,
                   ' and were read from the artifact itself' if art_dir else ' (artifact bytes not readable from this machine: rebuilt, not read)'))
    out.append('WHAT IT CANNOT: that code.globalgrid2050.com serves it (CDN, cache, a later deploy), nor anything in a real browser '
               '(the owner\'s phone; WP07\'s live smoke workflow once it is on main). The coordinator fetches:')
    for i, c in enumerate(todo, 1):
        url = '%s%s?rb=%s' % (SITE, c['file'], tag)
        want = '; '.join(['has "%s"' % s for s in c.get('present', [])] + ['lacks "%s"' % s for s in c.get('absent', [])])
        res['coordinator'].append({'url': url, 'want': want, 'why': c.get('why', '')})
        out.append('  %d. %s  -> %s' % (i, url, want))
    out.append('  (script tags do not come through the page fetch: the tag list above stands for them.)')
    out.append('RESULT: %s' % ('BUILT OK, %d checks passed; served: pending the coordinator\'s fetches' % len(res['checks'])
                               if not res['fails'] else 'FAILED %d of %d checks: %s' % (len(res['fails']), len(res['checks']), '; '.join(res['fails']))))
    (d / 'prove.json').write_text(json.dumps(res, indent=1))
    say(out, d / 'prove.txt')
    return 0 if not res['fails'] else 1


def cmd_all(a):
    rc, fol = cmd_follow(a)
    if rc == 3:
        return 3
    return max(rc, cmd_prove(a))


# ---------------------------------------------------------------- log
def neural():
    spec = importlib.util.spec_from_file_location('neural', SW / 'ops/bin/neural.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def compose(sha, served=None, verdict=None, who='L02 push2proof'):
    d = workdir(sha)
    fol = json.loads((d / 'follow.json').read_text())
    pr = json.loads((d / 'prove.json').read_text()) if (d / 'prove.json').is_file() else None
    tid = pr['train'] if pr else '?'
    pl = PUSH_TIME(sha)
    head = '## %s read-back of train %s (cosmic main %s%s), by %s' % (hhmm(), tid, sha[:7], ', pushed ' + pl if pl else '', who)
    L = [head]
    dep = fol.get('deployment') or {}
    L.append('- Deploy: explore-code run %s %s, %s, created %s, done %s (%s min); github-pages deployment %s %s at %s, %s.' % (
        fol['run_id'], fol['status'], fol['conclusion'], tclock(fol['created']), tclock(fol['updated']), mins(fol['created'], fol['updated']),
        dep.get('id'), dep.get('state'), tclock(dep.get('at')), 'the newest' if dep.get('is_newest') else 'NOT the newest (newest is %s)' % (dep.get('newest_sha') or '?')[:7]))
    if pr:
        art = pr['artifact']
        meta = art.get('meta') or {}
        L.append('- Built (machine, %s): artifact %s, %s bytes, %s; %s. From the run\'s own log: checkout of %s, inject.py ok, '
                 '%d files in the artifact list, %d under pilot/.' % (
                     pr['checked'][11:16] + 'Z', meta.get('id'), meta.get('size_in_bytes'), (meta.get('digest') or '?')[:19] + '...',
                     'artifact bytes read' if art['read'] else 'artifact bytes not readable here (blob host refused)', sha[:7],
                     pr['log']['files_listed'], len(pr['log']['pilot_listed'])))
        ok = sum(1 for c in pr['checks'] if c[0])
        L.append('- Markers (%s; files from the artifact list, strings and page tags from %s): %d of %d checks pass%s.' % (
            os.path.relpath(pr['markers_file'], SW) if pr['markers_file'] else 'auto from the diff only',
            'the artifact' if art['read'] else 'the rebuild of the Pilot folder at this sha (same inject.py)', ok, len(pr['checks']),
            '' if not pr['fails'] else '; FAILED: ' + '; '.join(pr['fails'])))
        js = [t.split('?')[0] for t in pr['page_tags'] if t.split('?')[0].endswith('.js')]
        L.append('- Page tags: %d scripts and %d style sheets (page_tags.txt in the work folder)%s.' % (
            len(js), len(pr['page_tags']) - len(js), '; the train\'s own: ' + ', '.join(pr.get('page_tag_markers', [])) if pr.get('page_tag_markers') else ''))
        if pr['log']['warnings']:
            L.append('- Build warnings: %s.' % ' | '.join(w[:90] for w in pr['log']['warnings']))
        if served:
            L.append('- Served: %s' % served)
        else:
            L.append('- Served: not yet read. The coordinator fetches: %s.' % '; '.join('%s (%s)' % (c['url'], c['want']) for c in pr['coordinator']))
    L.append('- Not checked here: anything in a real browser (the owner\'s phone is the real test).')
    if verdict:
        L.append('Verdict: %s' % verdict)
    elif pr and not pr['fails'] and fol.get('state') == 'deployed':
        L.append('Verdict: train %s is built and handed to the host; %s' % (tid, 'served as read above.' if served else 'served: pending the coordinator\'s fetch.'))
    else:
        L.append('Verdict: NOT proven: %s.' % ('; '.join(pr['fails']) if pr and pr['fails'] else 'run %s' % fol.get('state')))
    return '\n'.join(L) + '\n'


def PUSH_TIME(sha):
    p = Path('/tmp/vk/build/PUSH-LOG.md')
    if p.is_file():
        for l in p.read_text().splitlines():
            m = re.match(r'\|\s*(\d\d:\d\d(?::\d\d)?Z)\s*\|\s*([0-9a-f]{7})', l)
            if m and sha.startswith(m.group(2)):
                return m.group(1)
    return None


def cmd_log(a):
    sha = resolve(a.sha)
    sec = compose(sha, a.served, a.verdict)
    if a.dry:
        print(sec)
        return 0
    nl = neural()
    rel = 'ops/LIVE-LOG.md'
    with nl.Lock():   # same lock as neural.py: pull, append, commit, push; nobody's lines are lost
        nl.sync()
        cur = Path(nl.swpath(rel)).read_text(encoding='utf-8')
        new = cur.rstrip('\n') + '\n\n' + sec
        nl.screen_bytes(new.encode(), rel)
        path = nl.write(rel, new)
        c = nl.commit([path], 'Swarm: LIVE-LOG read-back of %s (L02 push2proof)' % sha[:7])
    print(sec)
    print('log: appended to %s (%s)' % (rel, c))
    return 0


# ---------------------------------------------------------------- back
def cmd_back(a):
    git('fetch', '-q', 'origin', check=False)
    main = git('rev-parse', 'origin/main').stdout.strip()
    ts = trains()
    tr = next((t for t in ts if t[0] == a.train), None) if a.train else next((t for t in ts if t[2] == main), None)
    if not tr:   # newest train whose head is in main
        cands = [t for t in ts if git('merge-base', '--is-ancestor', t[2], main, check=False).returncode == 0]
        tr = max(cands, key=lambda t: int(git('rev-list', '--count', t[2]).stdout)) if cands else None
    if not tr:
        print('back: no train manifest matches origin/main %s' % main[:7])
        return 2
    tid, base, head, mpath = tr
    top = main if git('merge-base', '--is-ancestor', head, main, check=False).returncode == 0 else head
    d = workdir(top) / 'back'
    shutil.rmtree(d, ignore_errors=True)
    out = ['back: dry run of the way back for train %s (%s), %s' % (tid, os.path.relpath(mpath, SW), hhmm())]
    if top != head:
        out.append('  NOTE: origin/main %s is past the train head %s; the revert range runs to main.' % (top[:7], head[:7]))
    n = int(git('rev-list', '--count', '%s..%s' % (base, top)).stdout)
    sw_st = git('diff', '--name-status', base, top, '--', THEME + '/sw.js').stdout.split('\t')[0].strip()
    need_keep = sw_st.startswith('A')
    # scratch clone: local, its own objects, push address disabled
    sh('git', 'clone', '-q', '--no-hardlinks', '--no-checkout', str(COSMIC), str(d))
    git('remote', 'set-url', '--push', 'origin', 'DISABLED-never-push-from-a-drill', cwd=d)
    git('config', 'user.name', 'L02 drill', cwd=d)
    git('config', 'user.email', 'drill@local', cwd=d)
    git('checkout', '-q', '-b', 'scratch/l02-back-%s' % tid, top, cwd=d)
    r = git('revert', '--no-commit', '%s..%s' % (base, top), cwd=d, check=False)
    if r.returncode:
        out.append('  FAIL: git revert stopped: %s' % r.stderr.strip()[-300:])
        say(out, d.parent / 'back.txt')
        return 1
    git('commit', '-q', '-m', 'DRILL ONLY (never pushed): revert train %s (%s..%s)' % (tid, base[:7], top[:7]), cwd=d)
    if need_keep:
        r = git('am', '-q', str(KEEP_SW_PATCH), cwd=d, check=False)
        out.append('  keep-sw patch: %s' % ('applied' if r.returncode == 0 else 'FAILED: ' + r.stderr.strip()[-200:]))
    rev = git('rev-parse', 'HEAD', cwd=d).stdout.strip()
    diff = git('diff', '--name-only', base, rev, cwd=d).stdout.split()
    allowed = {THEME + '/sw.js', THEME + '/inject.py'} if need_keep else set()
    tree_ok = set(diff) <= allowed
    base_tree = git('rev-parse', base + '^{tree}').stdout.strip()
    rev_tree = git('rev-parse', rev + '^{tree}', cwd=d).stdout.strip()
    out.append('  revert of %d commits %s..%s: %s; tree %s %s base %s tree %s' % (
        n, base[:7], top[:7], rev[:7], rev_tree[:10], '==' if rev_tree == base_tree else '!=', base[:7], base_tree[:10]))
    out.append('  %s the reverted tree equals %s%s' % ('PASS' if tree_ok else 'FAIL', base[:7],
                                                      (' apart from the kept self-removing sw.js' if need_keep and diff else '') if tree_ok else ': differs in ' + ', '.join(diff[:8])))
    out.append('  sw.js in the range: %s -> %s' % (sw_st or 'untouched', 'keep-sw patch needed (never delete sw.js)' if need_keep else 'no keep-sw patch needed'))
    # checks the holder would run (no browser)
    js = [f for f in git('ls-files', THEME, cwd=d).stdout.split() if f.endswith('.js')]
    bad = [f for f in js if subprocess.run(['node', '--check', str(d / f)], capture_output=True).returncode]
    out.append('  %s node --check on %d theme scripts%s' % ('PASS' if not bad else 'FAIL', len(js), '' if not bad else ': ' + ', '.join(bad)))
    st = subprocess.run(['nice', sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', THEME + '/test_pilot_static.py'],
                        cwd=d, capture_output=True, text=True, timeout=600)
    last = (st.stdout.strip().splitlines() or ['?'])[-1]
    out.append('  %s test_pilot_static.py: %s' % ('PASS' if st.returncode == 0 else 'FAIL', last))
    out.append('  nothing pushed: the scratch clone\'s push address is "DISABLED-never-push-from-a-drill"; origin/main is still %s' % (
        git('rev-parse', 'origin/main').stdout.strip()[:7]))
    out.append('')
    out.append('THE WAY BACK for train %s, for the push holder only (returns the content to %s, the tree of the train\'s base):' % (tid, base[:7]))
    cmds = ['cd <holder worktree> && git fetch origin && git status --short          # clean tree first',
            'git checkout -B rollback/train-%s origin/main' % tid,
            'git revert --no-commit %s..origin/main && git commit -m "Revert train %s (%s..%s): <reason>"' % (base[:7], tid, base[:7], top[:7])]
    if need_keep:
        cmds.append('git am %s        # never delete sw.js' % os.path.relpath(KEEP_SW_PATCH, SW).replace('ops/', 'SW/ops/'))
    cmds += ['git diff --stat %s HEAD                       # must be empty%s' % (base[:7], ' apart from sw.js/inject.py' if need_keep else ''),
             'nice python3 -m pytest -q tools/explore/theme/test_pilot_static.py',
             'git merge-base --is-ancestor origin/main HEAD && COSMIC_PUSH_HOLDER=WP01 git push origin HEAD:main',
             'then: PUSH-LOG line; tag base/<n> on the revert; /tmp/vk/build/bin/push-follow.sh <revert sha>; push-prove.sh <revert sha> --markers SW/ops/live/markers/<previous train>.json']
    out += ['  ' + c for c in cmds]
    out.append('  It takes one deploy (12 to 31 minutes today); a run in progress delays it. There is no faster switch.')
    out.append('  Drill clone kept at %s' % d if a.keep else '  Drill clone removed (use --keep to keep it).')
    say(out, d.parent / 'back.txt')
    if not a.keep:
        shutil.rmtree(d, ignore_errors=True)
    ok = tree_ok and not bad and st.returncode == 0
    return 0 if ok else 1


# ---------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name in ('follow', 'all'):
        s = sub.add_parser(name)
        s.add_argument('sha')
        s.add_argument('--wait-min', type=int, default=40)
        s.add_argument('--poll', type=int, default=120, help='seconds between looks in the first 13 minutes')
        s.add_argument('--train')
        s.add_argument('--markers')
    s = sub.add_parser('prove')
    s.add_argument('sha')
    s.add_argument('--train')
    s.add_argument('--markers')
    s = sub.add_parser('log')
    s.add_argument('sha')
    s.add_argument('--served', help='the coordinator\'s served read-back, one sentence')
    s.add_argument('--verdict')
    s.add_argument('--dry', action='store_true')
    s = sub.add_parser('back')
    s.add_argument('--train')
    s.add_argument('--keep', action='store_true')
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'follow':
            return cmd_follow(a)[0]
        return {'prove': cmd_prove, 'log': cmd_log, 'back': cmd_back, 'all': cmd_all}[a.cmd](a)
    except RuntimeError as e:
        print('push2proof %s: could not run: %s' % (a.cmd, e))
        return 2


if __name__ == '__main__':
    sys.exit(main())
