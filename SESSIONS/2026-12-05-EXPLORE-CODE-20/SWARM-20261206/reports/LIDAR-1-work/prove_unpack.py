#!/usr/bin/env python3
"""Dry-run proof for the explore-code.yml "LiDAR tiles from the lidar-tr06 release" step (LIDAR-1).

Runs the step's own shell text, taken from the patched workflow, in both jobs that carry it (fast and build), against a
site that holds a REAL sealed Drone View generation (built with inject.sync_pilot from the tree's theme and sealed with
drone_seal.seal, as drone_fast.py publish does), with a stand-in `gh` on PATH. Three cases per job:
  ok       the release tarball has lidar/index.json and a tile      -> lidar/ added
  none     no release (gh fails)                                    -> nothing added, step succeeds
  noindex  a tarball without lidar/index.json                       -> nothing added, step succeeds
  evil     a tarball whose other members try to escape (../, explore-code/) -> only lidar/ is extracted
For each: every file outside _site/lidar/ is byte-identical before and after (SHA-256 of every file), and
drone_seal.verify() of the generation finds no problem. Exit 0 only if every case holds.
Usage: prove_unpack.py <worktree with the patched workflow>
"""
from __future__ import annotations

import hashlib, importlib.util, io, json, os, shutil, subprocess, sys, tarfile, tempfile
from pathlib import Path

import yaml

TREE = Path(sys.argv[1]).resolve()
WF = TREE / '.github' / 'workflows' / 'explore-code.yml'
CI = TREE / 'tools' / 'explore' / 'ci'
THEME = TREE / 'tools' / 'explore' / 'theme'
GEN = '202612070110-05bac4e'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m


sys.dont_write_bytecode = True
seal = load('drone_seal_proof', CI / 'drone_seal.py')
inj = load('inject_proof', THEME / 'inject.py')


def steps():
    d = yaml.safe_load(WF.read_text())
    out = {}
    for job in ('fast', 'build'):
        for s in d['jobs'][job]['steps']:
            if str(s.get('name', '')).startswith('LiDAR tiles from the lidar-tr06 release'):
                out[job] = s
    assert set(out) == {'fast', 'build'}, f'step missing in {set(("fast", "build")) - set(out)}'
    for s in out.values():
        assert s['env'] == {'GH_TOKEN': '${{ github.token }}'} and 'shell' not in s
    return out


def make_site(root: Path) -> Path:
    site = root / '_site'
    ec = site / 'explore-code'
    ec.mkdir(parents=True)
    (ec / 'index.html').write_text('<!doctype html><title>Explore Code</title>')
    (ec / 'estate-build.json').write_text(json.dumps({'schema': 'explore-estate-build-v1', 'sha': '0' * 40}))
    (site / 'robots.txt').write_text('User-agent: *\nAllow: /\n'); (site / '.nojekyll').write_text('')
    (site / 'README.md').write_text('root copy of the repository (stand-in)\n')
    inj.sync_pilot(ec, {})                                    # the Pilot page and its modules, as assemble does
    gen = ec / f'pilot-{GEN}'
    shutil.copytree(ec / 'pilot', gen)
    seal.seal(gen, GEN, None, THEME)                          # a real seal: integrity tags + manifest.json
    shutil.rmtree(ec / 'pilot'); shutil.copytree(gen, ec / 'pilot')
    (ec / 'pilot-generations.json').write_text(json.dumps({'schema': 'explore-pilot-generations-v1', 'live': GEN,
                                                           'generations': [{'id': GEN}]}))
    assert seal.verify(gen) == [], seal.verify(gen)
    return site


def tarball(path: Path, members: dict[str, bytes]):
    with tarfile.open(path, 'w:gz') as t:
        for name, data in members.items():
            ti = tarfile.TarInfo(name); ti.size = len(data); t.addfile(ti, io.BytesIO(data))


def digest(site: Path) -> dict[str, str]:
    return {str(p.relative_to(site)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(site.rglob('*')) if p.is_file() and not str(p.relative_to(site)).startswith('lidar/')}


def run_case(job: str, script: str, mode: str, base: Path, fix: Path) -> dict:
    with tempfile.TemporaryDirectory() as td:
        w = Path(td)
        shutil.copytree(base, w / '_site', symlinks=True)
        (w / 'bin').mkdir()
        gh = w / 'bin' / 'gh'
        gh.write_text('#!/usr/bin/env bash\n'
                      'set -e\n'
                      '[ "$1 $2 $3" = "release download lidar-tr06" ] || { echo "unexpected gh $*" >&2; exit 9; }\n'
                      'while [ $# -gt 0 ]; do case "$1" in -D) shift; dest="$1";; esac; shift; done\n'
                      f'case "{mode}" in none) echo "release not found" >&2; exit 1;;\n'
                      f'  *) cp "{fix}/{mode}.tar.gz" "$dest/lidar-tr06-tiles.tar.gz";; esac\n')
        gh.chmod(0o755)
        before = digest(w / '_site')
        env = dict(os.environ, PATH=f'{w / "bin"}:{os.environ["PATH"]}', GITHUB_REPOSITORY='Ventusltd/cosmic', GH_TOKEN='x')
        r = subprocess.run(['bash', '-e', '-c', script], cwd=w, env=env, capture_output=True, text=True)
        after = digest(w / '_site')
        lid = w / '_site' / 'lidar'
        stray = sorted(str(p.relative_to(w)) for p in w.rglob('*') if p.is_file()
                       and not str(p.relative_to(w)).startswith(('_site/', 'bin/')))
        return {'job': job, 'mode': mode, 'rc': r.returncode, 'same_outside_lidar': before == after,
                'changed': sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k)),
                'lidar_index': (lid / 'index.json').is_file(), 'lidar_files': sorted(str(p.relative_to(lid)) for p in lid.rglob('*') if p.is_file()) if lid.exists() else [],
                'seal_problems': seal.verify(w / '_site' / 'explore-code' / f'pilot-{GEN}'), 'stray_files': stray,
                'escaped': (w / 'evil.txt').exists() or (w / '_site' / 'evil.txt').exists(),
                'stderr_tail': r.stderr.strip().splitlines()[-2:], 'warning': '::warning::' in r.stdout}


def main() -> int:
    st = steps()
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        base = make_site(root / 'base')
        fix = root / 'fix'; fix.mkdir()
        idx = json.dumps({'schema': 'cosmic.lidar-index.v1', 'squares': [{'id': 'TR06'}]}).encode()
        tarball(fix / 'ok.tar.gz', {'lidar/index.json': idx, 'lidar/tr06/16/1/2.png': b'\x89PNG fixture'})
        tarball(fix / 'noindex.tar.gz', {'lidar/tr06/16/1/2.png': b'\x89PNG fixture'})
        tarball(fix / 'evil.tar.gz', {'lidar/index.json': idx, '../evil.txt': b'x', 'explore-code/index.html': b'replaced',
                                      f'explore-code/pilot-{GEN}/pilot.js': b'tampered', 'evil.txt': b'x'})
        results = [run_case(job, s['run'], mode, base, fix) for job, s in st.items() for mode in ('ok', 'none', 'noindex', 'evil')]
    bad = []
    for r in results:
        want_lidar = r['mode'] in ('ok', 'evil')
        okc = (r['rc'] == 0 and r['same_outside_lidar'] and not r['seal_problems'] and r['lidar_index'] == want_lidar
               and not r['escaped'] and not r['stray_files'] and (r['warning'] or want_lidar))
        print(f"{'ok  ' if okc else 'FAIL'} {r['job']:5} {r['mode']:8} rc={r['rc']} outside-lidar identical={r['same_outside_lidar']} "
              f"lidar/index.json={r['lidar_index']} lidar files={r['lidar_files']} seal problems={r['seal_problems']} "
              f"escaped={r['escaped']} stray={r['stray_files']} changed={r['changed'][:3]}")
        if not okc:
            bad.append(r)
    print(f"prove_unpack: {len(results) - len(bad)} of {len(results)} cases hold "
          f"(sealed generation pilot-{GEN} verified by drone_seal.verify after every case)")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
