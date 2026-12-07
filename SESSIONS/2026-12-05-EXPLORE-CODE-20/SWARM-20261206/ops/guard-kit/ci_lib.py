"""Drone View CI: every check that needs no browser, in one command (lane L01). Run through ci.sh, not directly.

    tools/explore/theme/ci.sh [TREE]        TREE: a cosmic tree (default: the tree ci.sh lives in)

What runs (each a job; jobs run in parallel, CI_JOBS at a time, default the number of cores):
  syntax         node --check on every .js/.mjs and a compile of every .py under tools/explore/{theme,live}
  gate           B10's release gate as it stands in TREE (tools/explore/live/pilot_gate.sh): node --check, the shared
                 navigate core, the shared pins, and the static suites (test_pilot_static.py, test_theme.py, ...)
  rules          A8's owner rules that run in node (H22 onward), from TREE when it has them, else from branch pkg/A8
                 (CI_A8_REF) run against TREE. Skipped when the gate already lists test_highway_rules.py.
  headless:<f>   A2's headless harness, one job per test file, from TREE when it has headless/, else /tmp/vk/build/A2/headless
  journey:<f>    every headless/journeys/*.mjs in TREE (the navigation lanes' journeys as they land), plus CI_JOURNEYS dirs
  four-views     A7's four-view lines check, TREE as its "after" tree (/tmp/vk/build/A7 when present)
A lane copy that is not on this machine (a GitHub runner) is reported as "not run", never as a pass.

Result: one line per failure (test, file:line, owning lane from the `owns` fields of the swarm's runs/index.json, else
"unowned"); expected failures (a check whose package has not landed, A8's distinction) are listed apart and do not
fail the run unless QA_STRICT=1. Exit 0 only when nothing is broken. 1 = red. 2 = could not run.

No browser: a watcher scans every process carrying this run's token for a browser (chrome, chromium, headless_shell,
firefox, webkit, msedge) and kills it and turns the run red; browser names on PATH are shims that record the attempt;
Playwright's import is stubbed and its browser path points nowhere. `ci.sh --self-test` proves the watcher trips.
"""
import concurrent.futures as cf, json, os, re, secrets, shutil, signal, subprocess, sys, tempfile, threading, time
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SW = Path(os.environ.get('CI_SWARM', '/home/claude/neural-link-between-agents/SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206'))
RUNS_INDEX = Path(os.environ.get('CI_RUNS_INDEX', str(SW / 'runs/index.json')))
A2_DIR = Path(os.environ.get('CI_A2_DIR', '/tmp/vk/build/A2/headless'))
A7_TEST = Path(os.environ.get('CI_A7_TEST', '/tmp/vk/build/A7/headless/test_lines_four_views.mjs'))
A7_THEMES = Path(os.environ.get('CI_A7_THEMES', '/tmp/vk/build/A7/themes'))
A8_REF = os.environ.get('CI_A8_REF', 'pkg/A8')
STRICT = os.environ.get('QA_STRICT') == '1'
BROWSER_RE = re.compile(r'^(chrome|chromium|chromium-browser|google-chrome\S*|chrome-headless-shell|headless_shell|'
                        r'firefox|firefox-bin|webkit\S*|MiniBrowser|msedge|microsoft-edge\S*)$', re.I)
SHIMS = ['chrome', 'chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable', 'chrome-headless-shell',
         'headless_shell', 'firefox', 'msedge', 'microsoft-edge']
# Hot files only WP01 edits (/tmp/vk/build/RULES.md); used when no run's `owns` names the file.
HOT = {'pilot.html', 'inject.py', 'pilot.js', 'test_pilot_static.py', 'LICENSE-MANIFEST.md', 'NAVIGATE-CONTRACT.md'}


# ---------------------------------------------------------------- owners
_owns = None
def owner(path):
    """The lane(s) whose `owns` field names this file (basename, path suffix, or a folder ending in /)."""
    global _owns
    if _owns is None:
        _owns = []
        try:
            for r in json.loads(RUNS_INDEX.read_text()).get('runs', []):
                for e in re.split(r'[,\s]+', str(r.get('owns') or '')):
                    if e: _owns.append((r['id'], e.strip()))
        except Exception:
            pass
    p = str(path).split(':', 1)[-1] if re.match(r'^[\w./-]+:', str(path)) and not str(path).startswith('/') else str(path)
    base, ids = os.path.basename(p), []
    for rid, e in _owns:
        if e.endswith('/'):
            hit = ('/' + e) in ('/' + os.path.dirname(p) + '/')
        elif '/' in e:
            hit = p.endswith(e) or p.endswith(e.split('/', 1)[-1]) and os.path.basename(e) == base
        else:
            hit = base == e
        if hit and rid not in ids: ids.append(rid)
    if ids: return ','.join(ids)
    if base in HOT: return 'WP01 (hot file)'
    return 'unowned'


# ---------------------------------------------------------------- results
class Job:
    def __init__(self, name, cmd, cwd, env=None, parse=None, source=None, timeout=300, note=None):
        self.name, self.cmd, self.cwd, self.env, self.parse, self.source = name, cmd, cwd, env or {}, parse, source
        self.timeout, self.note = timeout, note
        self.rc, self.out, self.secs, self.broken, self.expected, self.summary, self.notrun = None, '', 0.0, [], [], '', None

    def fail(self, test, where, msg, own=None):
        self.broken.append((test, where, own or owner(where.rsplit(':', 1)[0] if re.search(r':\d+$|:\?$', where) else where), oneline(msg)))

    def xfail(self, test, where, msg, own=None):
        self.expected.append((test, where, own or owner(where.rsplit(':', 1)[0] if re.search(r':\d+$|:\?$', where) else where), oneline(msg)))


def oneline(s, n=220):
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    return s if len(s) <= n else s[:n - 3] + '...'


def rel(tree, p):
    p = str(p)
    return p[len(str(tree)) + 1:] if p.startswith(str(tree) + '/') else p


def junit(job, xml, tree, shown=None):
    """pytest's JUnit file -> failures (with the failing line of the test file) and expected failures."""
    try:
        root = ET.parse(xml).getroot()
    except Exception:
        return False
    for tc in root.iter('testcase'):
        cls, name, f = tc.get('classname', ''), tc.get('name', ''), tc.get('file')
        if f:
            modfile = os.path.basename(f); dotted = f[:-3].replace('/', '.')
            inner = cls[len(dotted) + 1:] if cls.startswith(dotted + '.') else ''
        else:
            parts = cls.split('.'); k = next((i for i, x in enumerate(parts) if x.startswith('test_')), len(parts) - 1)
            modfile, inner = parts[k] + '.py', '.'.join(parts[k + 1:])
        test = f"{modfile}::{inner.replace('.', '::') + '::' if inner else ''}{name}"
        where = (shown or {}).get(modfile) or find_file(tree, modfile)
        defline = str(int(tc.get('line')) + 1) if tc.get('line') else '?'
        for kind in ('failure', 'error'):
            for el in tc.findall(kind):
                text = (el.text or '') + '\n' + (el.get('message') or '')
                line = None
                for m in re.finditer(r'^(\S*?' + re.escape(modfile) + r'):(\d+):', text, re.M): line = m.group(2)
                own = None
                if 'BROKEN' in text:   # A8's form: the failing checks carry the package that builds them
                    pk = list(dict.fromkeys(re.findall(r'"ok": false, "pkg": "([\w ,()]+)"', text)))
                    if pk: own = f'{owner(where)} (test); built by {",".join(pk)}'
                job.fail(test + (' [setup/teardown error]' if kind == 'error' else ''), f'{where}:{line or defline}', el.get('message') or text, own=own)
        for el in tc.findall('skipped'):
            msg = el.get('message') or ''
            if el.get('type') == 'pytest.xfail' or msg.lower().startswith('xfail') or 'EXPECTED' in msg:
                pk = waits_for(msg)
                job.xfail(test, f'{where}:{defline}', msg, own=('waits for ' + pk) if pk else None)
    return True


PKG = r'(?:pkg/)?[A-Z]{1,3}\d{1,3}[A-Z]?\b'
def waits_for(msg):
    """The package(s) a waiting check names: 'waiting for WP28', 'not built yet: WP06', 'not fixed in this tree: ... pkg/WP15'."""
    m = re.search(r'(?:waiting for|not built yet:?|not committed yet:?|not fixed in this tree:?|needs)\s*(.{0,160})', msg)
    if not m: return None
    ids = re.findall(PKG, m.group(1))
    return ','.join(dict.fromkeys(i.replace('pkg/', '') for i in ids)) or None


def find_file(tree, name):
    for d in ('tools/explore/theme', 'tools/explore/live', 'tools/explore/theme/headless'):
        if (Path(tree) / d / name).exists(): return f'{d}/{name}'
    return name


def node_where(text, fname, path_shown):
    """First stack line in text that points into fname -> 'path_shown:line'."""
    m = re.search(re.escape(fname) + r':(\d+)(?::\d+)?', text)
    return f'{path_shown}:{m.group(1) if m else "?"}'


def check_line(path, what):
    """The line of a headless check by its name (t.ok('what', ...)), for a check that reports no stack."""
    try:
        lines = Path(path).read_text().splitlines()
    except Exception:
        return '?'
    key = what.split(':')[0].strip() if not what.startswith('budget') else what.strip()
    key = re.split(r'\d[\d/,.]*', key)[0].strip() or key           # numbers in a message come from template strings
    code = [(i, l) for i, l in enumerate(lines, 1) if not l.lstrip().startswith(('//', '#', '*'))]
    for pool in ([(i, l) for i, l in code if re.search(r'\b(ok|say|check|xfail)\(', l)], code):
        for probe in (key[:60], key[:30], key[:15]):
            if not probe: continue
            for i, l in pool:
                if probe in l: return str(i)
    return '?'


# ---------------------------------------------------------------- parsers
def parse_gate(job, tree):
    ok = junit(job, job.xml, tree)
    for m in re.finditer(r'::error::pilot gate: (.+)', job.out):
        msg = m.group(1).strip()
        if msg == 'theme tests' and ok: continue           # its failures are listed one by one from the JUnit file
        f = re.search(r'(tools/explore/\S+|test_\w+\.(?:mjs|py)|shared_pins\.json)', msg)
        path = f.group(1) if f else 'tools/explore/live/pilot_gate.sh'
        if '/' not in path: path = find_file(tree, path)
        line = '?'
        if path.endswith(('.js', '.mjs')):
            m2 = re.search(re.escape(path) + r':(\d+)', job.out)
            if m2: line = m2.group(1)
        job.fail('pilot gate: ' + msg, f'{path}:{line}', msg)
    if job.rc not in (0, None) and not job.broken:
        job.fail('pilot gate', 'tools/explore/live/pilot_gate.sh:?', 'the gate exited ' + str(job.rc) + ' without naming a failure: ' + job.out[-300:])
    m = re.search(r'^(\d+ passed.*?) in [\d.]+s', job.out, re.M)
    job.summary = (m.group(1) if m else '') + ('; ' + 'GREEN' if 'PILOT GATE GREEN' in job.out else '; RED' if 'PILOT GATE RED' in job.out else '')


def parse_pytest(job, tree):
    ok = junit(job, job.xml, tree, shown=job.shown)
    if not ok and job.rc not in (0, 5):
        job.fail(job.name, (job.shown or {}).get('?', job.name) + ':?', 'pytest exited ' + str(job.rc) + ': ' + job.out[-400:])
    m = re.search(r'^=*\s*(\d+ (?:passed|failed|xfailed).*?) in [\d.]+s', job.out, re.M)
    job.summary = m.group(1) if m else job.out.strip().splitlines()[-1:][0] if job.out.strip() else ''


def parse_headless(job, tree):
    """A2's check.mjs form: '  xfail what (why): detail', '  FAIL what' (then a thrown stack), last line 'headless ...'."""
    path, shown = job.testpath, job.shown_path
    for line in job.out.splitlines():
        m = re.match(r'^(?:\S+\.mjs:)?\s+xfail (.+?) \((not (?:built|fixed)[^)]*|[^)]*pkg/[^)]*)\): (.*)$', line)
        if m:
            pk = waits_for(m.group(2)) or ','.join(dict.fromkeys(x.replace('pkg/', '') for x in re.findall(PKG, m.group(2))))
            job.xfail(f'{job.fname} :: {m.group(1)}', f'{shown}:{check_line(path, m.group(1))}', m.group(2) + ': ' + m.group(3),
                      own=('waits for ' + pk) if pk else None)
    fails = re.findall(r'^(?:\S+\.mjs:)?\s+FAIL (.+)$', job.out, re.M)
    if job.rc != 0:
        err = job.out
        what = fails[0] if fails else (re.search(r'^(\w*Error.*)$', err, re.M).group(1) if re.search(r'^(\w*Error.*)$', err, re.M) else 'exited ' + str(job.rc))
        where = node_where(err, job.fname, shown)
        if where.endswith(':?') and fails: where = f'{shown}:{check_line(path, fails[0])}'
        msg = re.search(r'^(AssertionError.*|\w*Error: .*)$', err, re.M)
        job.fail(f'{job.fname} :: {what}', where, (msg.group(1) if msg else what) + (f' (theme {rel(tree, job.theme)})' if False else ''))
    elif fails and STRICT:
        for f in fails: job.fail(f'{job.fname} :: {f}', f'{shown}:{check_line(path, f)}', f)
    if job.rc == 0 and not re.search(r'\b[1-9]\d* checks? passed', job.out):
        job.fail(f'{job.fname} :: no check ran', f'{shown}:?', 'exited 0 without "N checks passed": nothing was tested (V4 review)')
    last = [l for l in job.out.splitlines() if l.startswith('headless ') or re.match(r'^test_\S+\.mjs\s+(ok|FAILED)', l)]
    job.summary = re.sub(r'^test_\S+\.mjs\s+', '', last[-1]) if last else ''


def parse_four_views(job, tree):
    law_in_tree = job.law_in_tree
    lines = job.out.splitlines()
    for i, line in enumerate(lines):
        if line.startswith('FAIL '):
            what = line[5:]
            view = next((l for l in reversed(lines[:i]) if re.match(r'^\S.*\(segments stroked', l)), '')
            test = f'test_lines_four_views.mjs :: {view.split(" (")[0] + ": " if view else ""}{what}'
            where = f'{job.shown_path}:{check_line(job.testpath, what[:40])}'
            if not law_in_tree and not what.startswith('after: no page error') and 'no voltage below train 3' not in what:
                job.xfail(test, where, 'the level-of-detail law (pkg/A7) with B11 complete (RELAY-1939 ruling 4) is not in this tree: ' + what, own='waits for A7,B11')
            elif 'no voltage below train 3' in what and not law_in_tree:
                # the tree under test against train 3 (RELAY-1935): a regression of the tree, never "waiting" (V4 review, P4)
                job.fail(test, where, what, own='the tree under test (draws less than train 3)')
            else:
                job.fail(test, where, what, own='A7')
    if job.rc not in (0, 1) or (job.rc == 1 and not job.broken and not job.expected):
        job.fail('test_lines_four_views.mjs', node_where(job.out, 'test_lines_four_views.mjs', job.shown_path), 'exited ' + str(job.rc) + ': ' + job.out[-300:], own='A7')
    job.summary = ('law in tree' if law_in_tree else 'law not in tree') + '; ' + (lines[-1] if lines else '')


def parse_syntax(job, tree):
    for m in re.finditer(r'^SYNTAX (\S+?):(\d+|\?) (.*)$', job.out, re.M):
        job.fail('syntax ' + m.group(1), f'{m.group(1)}:{m.group(2)}', m.group(3))
    m = re.search(r'^checked (.*)$', job.out, re.M)
    job.summary = m.group(1) if m else ''
    if job.rc not in (0, 1): job.fail('syntax', 'tools/explore/theme/ci_lib.py:?', job.out[-300:], own='L01')


BASELINE = Path(os.environ.get('CI_BASELINE', str(HERE / 'ci_baseline.txt')))
_baseline = None
def baseline():
    """{nodeid: kind}, or raises ValueError naming the first malformed line: a baseline is never half read."""
    global _baseline
    if _baseline is None:
        lines = BASELINE.read_text().splitlines() if BASELINE.exists() else []
        if not lines or lines[0].strip() != '# ci.sh baseline v1':
            raise ValueError(f'{BASELINE}:1 must read "# ci.sh baseline v1"')
        b = {}
        for i, l in enumerate(lines[1:], 2):
            if not l.strip() or l.startswith('#'): continue
            m = re.match(r'^(FAILED|ERROR) (tools/explore/[\w./-]+\.py::\S+?)(?:  #.*)?$', l)
            if not m: raise ValueError(f'{BASELINE}:{i} is not "FAILED|ERROR tools/explore/...py::test": {l[:80]!r}')
            b[m.group(2)] = m.group(1)
        _baseline = b
    return _baseline


def parse_sweep(job, tree):
    try:
        base = baseline()
    except ValueError as e:
        job.fail('sweep baseline format', str(e).split(' ')[0], str(e), own='L01'); base = {}
    try:
        root = ET.parse(job.xml).getroot()
    except Exception:
        job.fail(job.name, '?', f'pytest left no result (rc {job.rc}): ' + job.out[-300:]); return
    seen = set()
    for tc in root.iter('testcase'):
        f, cls, name = tc.get('file') or '?', tc.get('classname', ''), tc.get('name', '')
        dotted = f[:-3].replace('/', '.'); inner = cls[len(dotted) + 1:] if cls.startswith(dotted + '.') else ''
        nodeid = f + '::' + (inner.replace('.', '::') + '::' if inner else '') + name
        for kind, el in [('FAILED', x) for x in tc.findall('failure')] + [('ERROR', x) for x in tc.findall('error')]:
            text = (el.text or '') + '\n' + (el.get('message') or '')
            line = None
            for m in re.finditer(r'^(\S*?' + re.escape(os.path.basename(f)) + r'):(\d+):', text, re.M): line = m.group(2)
            where = f'{f}:{line or (int(tc.get("line")) + 1 if tc.get("line") else "?")}'
            seen.add(nodeid)
            if nodeid in base:
                job.xfail(nodeid, where, f'KNOWN red on base/3 ({BASELINE.name}): {kind} ' + (el.get('message') or ''), own=f'{owner(f)} (known)')
            else:
                job.fail(nodeid + ('' if kind == 'FAILED' else ' [error]'), where, el.get('message') or text)
        for el in tc.findall('skipped'):
            if el.get('type') == 'pytest.xfail':
                pk = waits_for(el.get('message') or '')
                job.xfail(nodeid, f'{f}:?', el.get('message') or '', own=('waits for ' + pk) if pk else None)
    stop = re.search(r'^!+ (stopping after \d+ failures?|Interrupted: .*?) !+$', job.out, re.M)
    if stop:   # -x or --maxfail from anywhere (an ini file, a conftest): the rest of the sweep never ran (V4 review, P5)
        job.fail(job.name + ' :: stopped early', '?', f'pytest {stop.group(1)}: the tests after it were not run, so this sweep proves nothing past that point', own='L01')
    files = {Path(a).name for a in job.cmd if a.endswith('.py') and '/' in a}
    job.fixed = [] if stop else [n for n in base if Path(n.split('::')[0]).name in files and n not in seen]
    m = re.search(r'^=*\s*(\d+ (?:passed|failed|skipped).*?) in [\d.]+s', job.out, re.M)
    job.summary = (m.group(1) if m else '') + (f'; fixed since the baseline: {len(job.fixed)}' if job.fixed else '')


def parse_drill(job, tree):
    job.summary = 'tripwire drill: ' + os.environ.get('CI_TRIPWIRE_DRILL', '')


# ---------------------------------------------------------------- the syntax job (runs in a child process)
def syntax_main(tree):
    tree, bad, n = Path(tree), 0, {'js': 0, 'py': 0}
    files = []
    for d in ('tools/explore/theme', 'tools/explore/live'):
        for p in sorted((tree / d).rglob('*')):
            if 'node_modules' in p.parts or '__pycache__' in p.parts or not p.is_file(): continue
            if p.suffix in ('.js', '.mjs', '.py'): files.append(p)
    js = [p for p in files if p.suffix in ('.js', '.mjs')]
    # node --check one file per process is slow; one node process compiles them all (scripts as scripts, .mjs as modules)
    checker = r'''
const fs=require('fs'),vm=require('vm');let bad=0;
for(const f of process.argv.slice(1)){const src=fs.readFileSync(f,'utf8');
 try{ if(f.endsWith('.mjs')||/^\s*(import|export)\s/m.test(src)&&!/^\s*(const|let|var)\s+\w+\s*=\s*require\(/m.test(src)){
   if(vm.SourceTextModule) new vm.SourceTextModule(src,{identifier:f}); else { require('child_process').execFileSync(process.execPath,['--check',f],{stdio:'pipe'}); }
 } else { try { new vm.Script(src.replace(/^#!.*/,''),{filename:f}); }
   catch(e1){ require('child_process').execFileSync(process.execPath,['--check',f],{stdio:'pipe'}); } } }   // CommonJS wraps a file in a function (a top-level return is legal): node --check decides
 catch(e){ let line='?'; const s=String(e.stderr||e.stack||''); const m=s.match(new RegExp(f.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+':(\\d+)')); if(m) line=m[1];
   else if(e.stack){const m2=e.stack.match(/:(\d+)\n/); if(m2) line=m2[1];}
   if(String(e.stderr||'').includes('SyntaxError')||e instanceof SyntaxError||/SyntaxError/.test(s)){bad++;console.log('SYNTAX '+f+':'+line+' '+(String(e.message).split('\n').find(l=>/SyntaxError/.test(l))||String(e.message).split('\n')[0]));} }
}
process.exit(bad?1:0);'''
    r = subprocess.run(['node', '--experimental-vm-modules', '--no-warnings', '-e', checker] + [str(p) for p in js], capture_output=True, text=True)
    out = r.stdout.replace(str(tree) + '/', '')
    sys.stdout.write(out); bad += r.returncode != 0
    if r.returncode not in (0, 1): sys.stdout.write(r.stderr[-500:])
    for p in files:
        if p.suffix != '.py': continue
        n['py'] += 1
        try:
            compile(p.read_bytes(), str(p), 'exec', dont_inherit=True)
        except SyntaxError as e:
            bad += 1; print(f'SYNTAX {rel(tree, p)}:{e.lineno or "?"} SyntaxError: {e.msg}')
    print(f"checked {len(js)} .js/.mjs and {n['py']} .py files")
    return 1 if bad else 0


# ---------------------------------------------------------------- browser watcher
class Watcher(threading.Thread):
    def __init__(self, token, out):
        super().__init__(daemon=True)
        self.token, self.out, self.stop, self.seen = token.encode(), out, threading.Event(), []

    def scan(self):
        me = os.getpid()
        for d in os.listdir('/proc'):
            if not d.isdigit() or int(d) == me: continue
            try:
                env = open(f'/proc/{d}/environ', 'rb').read()
                if b'CI_RUN_TOKEN=' + self.token not in env: continue
                argv = open(f'/proc/{d}/cmdline', 'rb').read().split(b'\0')
                names = {os.path.basename(argv[0].decode(errors='replace'))}
                try: names.add(os.path.basename(os.readlink(f'/proc/{d}/exe')))
                except OSError: pass
                names.add(open(f'/proc/{d}/comm').read().strip())
                if any(BROWSER_RE.match(x) for x in names if x):
                    cmd = b' '.join(argv).decode(errors='replace')[:200]
                    if not any(s[0] == d for s in self.seen): self.seen.append((d, cmd))
                    try: os.kill(int(d), signal.SIGKILL)
                    except OSError: pass
            except (OSError, IndexError):
                continue

    def run(self):
        while not self.stop.is_set():
            self.scan(); self.stop.wait(0.1)
        self.scan()


def make_shims(out, token):
    sh = out / 'shims'; sh.mkdir(parents=True, exist_ok=True)
    for n in SHIMS:
        p = sh / n
        p.write_text(f'#!/bin/sh\necho "$0 $*" >> "{out}/browser-attempts"\necho "ci.sh: no browser in this run ($0 refused)" >&2\nexit 97\n')
        p.chmod(0o755)
    stub = out / 'nopw' / 'playwright'; stub.mkdir(parents=True, exist_ok=True)
    (stub / '__init__.py').write_text('raise ImportError("no browser in ci.sh")\n')
    return sh, out / 'nopw'


# ---------------------------------------------------------------- jobs
def has(tree, rel_):
    return (Path(tree) / rel_).exists()


def git(*a, cwd=None):
    return subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True)


def plan(tree, out):
    tree, th, jobs = Path(tree), Path(tree) / 'tools/explore/theme', []
    py = sys.executable
    jobs.append(Job('syntax', [py, '-I', str(HERE / 'ci_lib.py'), '--syntax', str(tree)], tree, parse=parse_syntax, source='tree'))
    gate = tree / 'tools/explore/live/pilot_gate.sh'
    gate_lists_rules = gate.exists() and re.search(r'OPTIONAL_TESTS=.*test_highway_rules\.py', gate.read_text())
    if gate.exists():
        j = Job('gate', ['bash', str(gate)], tree, parse=parse_gate, source='tree', timeout=400)
        j.xml = out / 'gate.xml'
        j.env = {'PYTEST_ADDOPTS': f'--junitxml={j.xml} -o junit_family=xunit1'}
        if gate_lists_rules and os.environ.get('CI_RULES_IN_GATE') != '1':
            # the gate would run A8's rules after its own tests, on one core; the rules job runs them beside it instead
            j.env['PYTEST_ADDOPTS'] += ' --deselect tools/explore/theme/test_highway_rules.py'
        if STRICT: j.env['RELEASE_STRICT'] = '1'
        jobs.append(j)
        # the gate's slowest tests run as jobs of their own beside it (same tests, same stub, deselected from the gate)
        for nid in [x for x in os.environ.get('CI_GATE_SPLIT', 'tools/explore/theme/test_pilot_graph.py::test_names_match_the_way_people_type').split(',') if x]:
            f = nid.split('::')[0]
            if not (tree / f).exists() or nid.split('::')[-1] not in (tree / f).read_text(): continue
            if not re.search(re.escape(os.path.basename(f)), gate.read_text()): continue
            j.env['PYTEST_ADDOPTS'] += f' --deselect {nid}'
            js = Job('gate:' + nid.split('::')[-1][:40], None, tree, parse=parse_pytest, source='tree', timeout=400)
            js.xml = out / ('gate_' + re.sub(r'\W', '_', nid.split('::')[-1]) + '.xml')
            js.cmd = [py, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-rfEx', f'--junitxml={js.xml}', '-o', 'junit_family=xunit1', nid]
            js.env = {'PILOT_GATE': '1'}; js.shown = None
            jobs.append(js)
    else:
        j = Job('gate', None, tree, source='tree'); j.notrun = 'tools/explore/live/pilot_gate.sh is not in this tree'; j.required = True; jobs.append(j)

    # the stubbed sweep (I1): every other theme test_*.py with Playwright blocked, against ci_baseline.txt
    gate_files = set(re.findall(r'test_\w+\.py', ' '.join(re.findall(r'(?:REQUIRED|OPTIONAL)_TESTS="([^"]*)"', gate.read_text())))) if gate.exists() else set()
    rest = sorted(p.name for p in th.glob('test_*.py') if p.name not in gate_files and p.name != 'test_highway_rules.py')
    # One See Through test (not Drone View) reads a whole built site for 36 s; it is left out unless CI_FULL=1 and
    # reported as not run, never as a pass.
    slow = [] if os.environ.get('CI_FULL') == '1' else [x for x in os.environ.get('CI_SWEEP_DESELECT',
            'tools/explore/theme/test_seethrough.py::IndexEvidence::test_every_match_is_on_its_line').split(',') if x and (tree / x.split('::')[0]).exists()]
    for x in slow:
        jn = Job('sweep (left out)', None, tree); jn.notrun = f'{x}: 36 s alone, See Through not Drone View; CI_FULL=1 runs it'; jobs.append(jn)
    alone = [x for x in os.environ.get('CI_SWEEP_ALONE', '' if slow else 'test_seethrough.py').split(',') if x in rest]
    groups = [[a] for a in alone] + [[x for x in rest if x not in alone]]
    for g in [g for g in groups if g]:
        nm = 'sweep:' + (g[0].replace('test_', '').replace('.py', '') if len(g) == 1 else f'{len(g)} files')
        j = Job(nm, None, tree, parse=parse_sweep, source='tree', timeout=400)
        j.xml = out / (re.sub(r'[^\w]', '_', nm) + '.xml')
        j.cmd = [py, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-rfE', f'--junitxml={j.xml}', '-o', 'junit_family=xunit1',
                 *[a for x in slow for a in ('--deselect', x)], *['tools/explore/theme/' + x for x in g]]
        jobs.append(j)

    # A8's owner rules in node
    j = Job('rules', None, tree, parse=parse_pytest, timeout=400); j.xml = out / 'rules.xml'
    rules_src = None
    if gate_lists_rules and os.environ.get('CI_RULES_IN_GATE') == '1':
        j.notrun = 'counted in the gate (pilot_gate.sh lists test_highway_rules.py; CI_RULES_IN_GATE=1)'
    elif has(tree, 'tools/explore/theme/_rules_page.mjs') and has(tree, 'tools/explore/theme/test_highway_rules.py'):
        rules_src, j.source, shown = th, 'tree', 'tools/explore/theme/test_highway_rules.py'
    else:
        repo = os.environ.get('CI_REPO') or git('rev-parse', '--show-toplevel', cwd=str(HERE)).stdout.strip() or str(tree)
        ref = next((r for r in (A8_REF, 'origin/' + A8_REF) if git('rev-parse', '--verify', '-q', r + '^{commit}', cwd=repo).returncode == 0), None)
        if ref:
            A8 = ref
            rules_src = out / 'lane-a8'; rules_src.mkdir(parents=True, exist_ok=True)
            sha = git('rev-parse', '--short', A8, cwd=repo).stdout.strip()
            for f in ('test_highway_rules.py', '_rules_page.mjs', '_v2rules.py'):
                r = subprocess.run(['git', 'show', f'{A8}:tools/explore/theme/{f}'], cwd=repo, capture_output=True)
                (rules_src / f).write_bytes(r.stdout)
            if (th / '_v2rules.py').exists(): shutil.copy(th / '_v2rules.py', rules_src / '_v2rules.py')
            j.source, shown = f'lane copy {A8}@{sha}', f'{A8}@{sha}:tools/explore/theme/test_highway_rules.py'
        else:
            j.notrun = f'A8\'s no-browser rules are neither in this tree nor on branch {A8_REF} here'
    if rules_src:
        names = subprocess.run([py, str(rules_src / 'test_highway_rules.py'), 'nobrowser'], capture_output=True, text=True, cwd=str(rules_src),
                               env={**os.environ, 'COSMIC': str(tree)}).stdout.split()
        if not names:
            j.notrun = 'test_highway_rules.py nobrowser listed no rule'
        else:
            j.cmd = [py, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-rfEx', f'--junitxml={j.xml}', '-o', 'junit_family=xunit1', *names]
            j.cwd = rules_src
            j.env = {'COSMIC': str(tree), 'RULES_NO_BROWSER': '1', 'PILOT_GATE': '1'}
            j.shown = {'test_highway_rules.py': shown, '?': shown}
    jobs.append(j)

    # A2's headless harness, one job per file
    hd, src = (th / 'headless', 'tree') if (th / 'headless/run.mjs').exists() else (A2_DIR, 'lane copy ' + str(A2_DIR))
    if (hd / 'run.mjs').exists():
        for f in sorted(p.name for p in hd.glob('test_*.mjs')):
            j = Job('headless:' + f.replace('test_', '').replace('.mjs', ''), ['node', str(hd / 'run.mjs')] + (['--strict'] if STRICT else []) + [f],
                    tree, parse=parse_headless, source=src, timeout=240)
            j.env = {'PILOT_THEME': str(th), 'HEADLESS_QUIET': '1', 'HEADLESS_NOSKIP': os.environ.get('CI_HEADLESS_NOSKIP', '1')}
            j.fname, j.testpath, j.theme = f, hd / f, th
            j.shown_path = f'tools/explore/theme/headless/{f}' if src == 'tree' else str(hd / f)
            jobs.append(j)
    else:
        j = Job('headless', None, tree, source='lane'); j.notrun = f'A2\'s harness is neither in this tree nor at {A2_DIR}'; jobs.append(j)

    # journeys (navigation lanes), in the tree and in CI_JOURNEYS folders
    # and the reviewers' checks under headless/reviews/ (REVIEW-5: V1 to V5), run the same way
    jdirs = [th / 'headless/journeys', th / 'headless/reviews'] + [Path(d) for d in os.environ.get('CI_JOURNEYS', '').split(':') if d]
    for d in jdirs:
        for p in sorted(d.glob('*.mjs')) if d.is_dir() else []:
            if p.name.startswith('_') or not re.search(r'(suite\(|process\.exit)', p.read_text(errors='replace')): continue
            j = Job('journey:' + p.stem, ['node', str(p)] + (['--strict'] if STRICT else []), tree, parse=parse_headless,
                    source='tree' if d in jdirs[:2] else 'lane copy ' + str(d), timeout=240)
            j.env = {'PILOT_THEME': str(th), 'HEADLESS_QUIET': '1', **({'HEADLESS_STRICT': '1'} if STRICT else {})}
            j.fname, j.testpath, j.theme = p.name, p, th
            j.shown_path = rel(tree, p)
            jobs.append(j)

    # A7's four views
    if A7_TEST.exists() and (A7_THEMES / 'before').exists() and (A7_THEMES / 'b11alone').exists():
        root = out / 'a7themes'; root.mkdir(parents=True, exist_ok=True)
        for n, target in (('before', A7_THEMES / 'before'), ('b11alone', A7_THEMES / 'b11alone'), ('after', tree)):
            if (root / n).is_symlink() or (root / n).exists(): (root / n).unlink()
            (root / n).symlink_to(target)
        j = Job('four-views', ['node', str(A7_TEST), str(root)], tree, parse=parse_four_views, source='lane copy ' + str(A7_TEST.parent), timeout=240)
        budget = th / 'pilot-budget.js'
        j.law_in_tree = budget.exists() and 'seenSegLL' in budget.read_text()
        j.testpath, j.shown_path = A7_TEST, str(A7_TEST)
        jobs.append(j)
    else:
        j = Job('four-views', None, tree, source='lane'); j.notrun = f'A7\'s check or its reference trees are not at {A7_TEST.parent}'; jobs.append(j)

    drill = os.environ.get('CI_TRIPWIRE_DRILL')
    if drill:
        fake = out / ('chrome-headless-shell' if drill == 'proc' else 'sleep-not-a-browser')
        cmd = {'proc': f'cp "$(command -v sleep)" "{fake}" && "{fake}" 2; true',
               'none': f'cp "$(command -v sleep)" "{fake}" && "{fake}" 1',
               'path': 'chromium --headless --version; true'}[drill]
        jobs.append(Job('drill', ['sh', '-c', cmd], tree, parse=parse_drill, source='drill'))
    only = [x for x in os.environ.get('CI_ONLY', '').split(',') if x]
    if only: jobs = [j for j in jobs if any(j.name == o or j.name.startswith(o + ':') or j.name.startswith(o) for o in only)]
    return jobs


def run_job(j, base_env, out):
    if j.cmd is None: return j
    log = out / (re.sub(r'[^\w.-]', '_', j.name) + '.log')
    t0 = time.monotonic()
    try:
        nice = os.environ.get('CI_NICE', '10')   # RULES.md: no-browser checks run under nice (the browser slot comes first)
        cmd = (['nice', '-n', nice] if nice not in ('', '0') and shutil.which('nice') else []) + j.cmd
        r = subprocess.run(cmd, cwd=str(j.cwd), env={**base_env, **j.env}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, timeout=j.timeout, start_new_session=False)
        j.rc, j.out = r.returncode, r.stdout
    except subprocess.TimeoutExpired as e:
        j.rc, j.out = 124, (e.stdout.decode(errors='replace') if isinstance(e.stdout, bytes) else (e.stdout or '')) + f'\nTIMEOUT after {j.timeout} s'
    j.secs = time.monotonic() - t0
    log.write_text(j.out)
    return j


def main(argv):
    if argv[:1] == ['--syntax']: return syntax_main(argv[1])
    if argv[:1] == ['--owner']:
        for p in argv[1:]: print(p, owner(p))
        return 0
    tree = Path(argv[0] if argv else HERE.parents[2]).resolve()
    if not (tree / 'tools/explore/theme').is_dir():
        print(f'ci.sh: {tree} is not a cosmic tree (no tools/explore/theme)'); return 2
    for tool in ('node', 'git'):
        if not shutil.which(tool): print(f'ci.sh: {tool} is not installed'); return 2
    t0 = time.monotonic()
    sha = git('rev-parse', '--short', 'HEAD', cwd=str(tree)).stdout.strip() or 'no git'
    fullsha = git('rev-parse', 'HEAD', cwd=str(tree)).stdout.strip() or 'no git'
    started = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    dirty = bool(git('status', '--porcelain', '--', 'tools/explore', cwd=str(tree)).stdout.strip()) if sha != 'no git' else None
    out = Path(os.environ.get('CI_OUT') or tempfile.mkdtemp(prefix=f'ci-{sha}-'))
    out.mkdir(parents=True, exist_ok=True)
    token = secrets.token_hex(8)
    shims, nopw = make_shims(out, token)
    inherited = os.environ.get('PYTEST_ADDOPTS')
    if inherited: print(f'ci.sh: PYTEST_ADDOPTS={inherited!r} from the caller is ignored (with -x the sweep stops at the first known red and goes green; V4 review)', flush=True)
    base_env = {**{k: v for k, v in os.environ.items() if k not in ('PYTEST_ADDOPTS', 'HEADLESS_STRICT')}, 'CI_RUN_TOKEN': token, 'PATH': f'{shims}:{os.environ.get("PATH", "")}',
                'PYTHONPATH': f'{nopw}' + (':' + os.environ['PYTHONPATH'] if os.environ.get('PYTHONPATH') else ''),
                'PLAYWRIGHT_BROWSERS_PATH': str(out / 'no-browsers-here'), 'PYTHONDONTWRITEBYTECODE': '1',
                'RULES_NO_BROWSER': '1', 'PILOT_GATE': '1'}
    jobs = plan(tree, out)
    n = int(os.environ.get('CI_JOBS') or os.cpu_count() or 2)
    print(f'ci.sh {started} sha {fullsha}', flush=True)
    print(f'ci.sh: tree {tree} at {sha}{" (with uncommitted changes)" if dirty else ""}; {len([j for j in jobs if j.cmd])} jobs, {n} at a time; '
          f'{"QA_STRICT=1: expected failures fail" if STRICT else "expected failures listed apart"}; logs {out}', flush=True)
    w = Watcher(token, out); w.start()
    # longest first, so two cores finish together; output order stays the plan's
    weight = {'gate': 0, 'sweep:seethrough': 0, 'rules': 1, 'four-views': 2}
    for j in jobs:
        if j.name.startswith('gate:'): weight[j.name] = 0
    order = sorted([j for j in jobs if j.cmd], key=lambda j: (weight.get(j.name, 3), j.name))
    with cf.ThreadPoolExecutor(max_workers=n) as ex:
        futs = [ex.submit(run_job, j, base_env, out) for j in order]
        for f in cf.as_completed(futs):
            j = f.result(); print(f'  done {j.name} in {j.secs:.1f} s (rc {j.rc})', flush=True)
    w.stop.set(); w.join(2)
    for j in jobs:
        if j.cmd is None:
            if getattr(j, 'required', False): j.fail(j.name, 'tools/explore/live/pilot_gate.sh:?', j.notrun)
            continue
        try:
            j.parse(j, tree) if j.parse else None
        except Exception as e:   # a parser bug must not turn a red into green
            j.fail(j.name, 'tools/explore/theme/ci_lib.py:?', f'ci.sh could not read this job\'s output ({e!r}); rc {j.rc}; log {out}', own='L01')
        named = (j.name == 'four-views' and j.expected and j.rc == 1) or (j.name.startswith('sweep') and j.rc == 1 and j.expected)
        if j.rc not in (0, None) and not j.broken and not named:
            logname = re.sub(r'[^\w.-]', '_', j.name) + '.log'
            j.fail(j.name, '?', f'exited {j.rc} without a failure ci.sh could name; log {out}/{logname}', own=owner(getattr(j, 'shown_path', j.name)))
    attempts = (out / 'browser-attempts').read_text().splitlines() if (out / 'browser-attempts').exists() else []
    browser = [f'process {pid}: {cmd}' for pid, cmd in w.seen] + [f'browser asked for on PATH: {a}' for a in attempts]

    # ---- report, fixed order
    print('\n== jobs (fixed order)')
    for j in jobs:
        state = 'NOT RUN' if j.cmd is None else ('RED' if j.broken else 'green')
        extra = f'  [{j.source}]' if j.source and j.source not in ('tree', 'drill') else ''
        print(f'{state:8} {j.name:28} {j.secs:6.1f} s  {oneline(j.notrun or j.summary, 110)}{extra}')
    broken = [(j.name, *b) for j in jobs for b in j.broken]
    expected = [(j.name, *e) for j in jobs for e in j.expected]
    if STRICT:
        broken += [(jn, t, wh, own, 'EXPECTED, failing under QA_STRICT=1: ' + m) for jn, t, wh, own, m in expected]
    for b in browser:
        broken.append(('no-browser', 'a browser process appeared during the run', 'tools/explore/theme/ci_lib.py:?', 'L01', b))
    print(f'\n== broken ({len(broken)}): one line each: job | test | file:line | owner | what')
    for jn, t, wh, own, m in broken: print(f'BROKEN  {jn} | {t} | {wh} | {own} | {m}')
    print(f'\n== expected ({len(expected)}): a check whose package has not landed; {"they FAIL this run (QA_STRICT=1)" if STRICT else "they do not fail the run (QA_STRICT=1 makes them fail)"}')
    for jn, t, wh, own, m in expected: print(f'EXPECTED  {jn} | {t} | {wh} | {own} | {m}')
    fixed = [n for j in jobs for n in getattr(j, 'fixed', [])]
    if fixed:
        print(f'\n== fixed since the baseline ({len(fixed)}): delete these lines from {BASELINE}')
        for n in fixed: print(f'FIXED  {n}')
    notrun = [j for j in jobs if j.cmd is None and not getattr(j, 'required', False)]
    if notrun:
        print(f'\n== not run ({len(notrun)}): never counted as a pass')
        for j in notrun: print(f'NOT RUN  {j.name} | {j.notrun}')
    secs = time.monotonic() - t0
    with open(out / 'result.tsv', 'w') as f:
        f.write(f'#tree\t{tree}\t{fullsha}\tstarted={started}\tdirty={dirty}\tseconds={secs:.1f}\tstrict={STRICT}\n')
        for jn, t, wh, own, m in broken: f.write(f'BROKEN\t{jn}\t{t}\t{wh}\t{own}\t{m}\n')
        for jn, t, wh, own, m in expected: f.write(f'EXPECTED\t{jn}\t{t}\t{wh}\t{own}\t{m}\n')
        for j in notrun: f.write(f'NOTRUN\t{j.name}\t\t\t\t{j.notrun}\n')
    verdict = 'RED' if broken else 'GREEN'
    print(f'\nci.sh {verdict}: {len(broken)} broken, {len(expected)} expected, {len(notrun)} not run; '
          f'{"no browser process seen" if not browser else "A BROWSER WAS STARTED"}; {secs:.1f} s; tree {fullsha}{" (with uncommitted changes)" if dirty else ""}; started {started}; logs {out}')
    return 1 if broken else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
