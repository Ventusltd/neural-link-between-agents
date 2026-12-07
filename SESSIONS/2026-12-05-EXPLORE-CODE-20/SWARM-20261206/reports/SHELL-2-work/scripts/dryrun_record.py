#!/usr/bin/env python3
"""SHELL-2: a dry run of the "shell change" record that SHELL-1a's pointer move will need, with the real trees and the real
tools. No network, no browser; nothing is committed or pushed. Scratch folder: /tmp/vk/build/SHELL-2/dryrun.

  1. deploy 05bac4e (train 4b, live today)       drone_fast.py of Drone View 5 (main's); pointer made by main's drone_seal.py
  2. deploy 6a0a960 (Drone View 5) as a preview  same tools
  3. Drone View 5 goes live                      main's drone_seal.py live (no SHELL-1c): the pointer carries no record
  4. deploy d3e9f6f (DV5 + SHELL-1a/b/c)         SHELL-1c's drone_fast/drone_seal: the publish gate meets DV5's pointer
                                                 (and, for comparison, IG6's first cut of SHELL-1c on the same site)
  5. SHELL-1a goes live                          SHELL-1c's drone_seal.py live: refused without the record, then with it
  6. rollback                                    records itself
The check records are SYNTHETIC (the dry run has no browser): each says so in its own fields.
"""
from __future__ import annotations

import hashlib, importlib.util, json, shutil, subprocess, sys
from pathlib import Path

W = Path('/tmp/vk/build/SHELL-2/dryrun')
COSMIC = '/home/claude/cosmic'
REASON = ('cartridge isolation boundary (SHELL-1 a): a cartridge that throws while it starts, or 3 times in 10 s, is switched off '
          'by itself with one plain line on screen and the rest runs; a cartridge may name itself (PILOT.module title)')
NOTE = 'DRY RUN by SHELL-2: not a ruling'


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def tree_of(ref: str) -> Path:
    d = W / 'trees' / ref
    d.mkdir(parents=True)
    subprocess.run(f'git -C {COSMIC} archive {ref} tools/explore | tar -x -C {d}', shell=True, check=True)
    return d


def full(ref: str) -> str:
    return subprocess.run(['git', '-C', COSMIC, 'rev-parse', ref], capture_output=True, text=True, check=True).stdout.strip()


def check(ec: Path, gen: str) -> dict:
    raw = (ec / f'pilot-{gen}' / 'manifest.json').read_bytes()
    ok = {'result': 'pass', 'utc': '2026-12-07T00:00:00Z', 'note': 'SYNTHETIC: SHELL-2 dry run, no browser ran'}
    return {'generation': gen, 'manifest_sha256': hashlib.sha256(raw).hexdigest(), 'chromium_mobile': ok, 'webkit': ok}


def deploy(tree: Path, label: str, prev: Path | None, ptr: Path | None, ref: str, built: str, df) -> tuple[Path, dict]:
    ec = W / 'sites' / label / 'explore-code'
    ec.mkdir(parents=True)
    (ec / 'index.html').write_text('<!doctype html><title>Explore Code</title>')
    load('inj_' + label.replace('-', '_'), tree / 'tools/explore/theme/inject.py').sync_pilot(ec, {})
    (ec / 'pilot' / 'build.json').write_text(json.dumps({'sha': full(ref), 'built_utc': built}))
    return ec, df.publish(ec, prev, ptr if ptr and ptr.is_file() else None, full(ref), built, tree / 'tools/explore/theme')


def main() -> int:
    shutil.rmtree(W, ignore_errors=True); W.mkdir(parents=True)
    t_live, t_dv5, t_next, t_first = tree_of('05bac4e'), tree_of('6a0a960'), tree_of('d3e9f6f'), tree_of('1c17631')
    df_old = load('df_old', t_dv5 / 'tools/explore/ci/drone_fast.py'); ds_old = df_old.seal          # main's (no SHELL-1c)
    df_new = load('df_new', t_next / 'tools/explore/ci/drone_fast.py'); ds_new = df_new.seal         # SHELL-1c with 7b1798c
    ds_first = load('ds_first', t_first / 'tools/explore/ci/drone_seal.py')                          # IG6's first cut
    out = {'about': __doc__.strip().splitlines()[0], 'steps': []}
    say = lambda k, v: (out['steps'].append({k: v}), print(f'{k}: {v}'))
    ptr = W / 'pilot-live.json'

    ec1, r1 = deploy(t_live, 'd1-05bac4e', None, None, '05bac4e', '2026-12-07T00:45:00Z', df_old)
    g1 = r1['new']; ds_old.move(ptr, g1, str(ec1), check(ec1, g1))
    say('1 live 4b', {'generation': g1, 'shell': json.loads(ptr.read_text())['shell']['id']})

    ec2, r2 = deploy(t_dv5, 'd2-6a0a960', ec1, ptr, '6a0a960', '2026-12-07T03:00:00Z', df_old)
    g2 = r2['new']; say('2 DV5 preview', {'generation': g2, 'live': r2['live']})

    ds_old.move(ptr, g2, str(ec2), check(ec2, g2))
    p = json.loads(ptr.read_text())
    say('3 DV5 live (main drone_seal)', {'shell': p['shell']['id'], 'previous_generation': p['previous_generation'],
                                         'has previous_shell key': 'previous_shell' in p, 'has shell_change key': 'shell_change' in p})
    pre = W / 'pilot-live.pre-rule.json'; shutil.copyfile(ptr, pre)

    first_gate = None
    try:
        ec3, r3 = deploy(t_next, 'd3-d3e9f6f', ec2, ptr, 'd3e9f6f', '2026-12-07T04:00:00Z', df_new)
        g3 = r3['new']; say('4 deploy landing SHELL-1c (7b1798c): publish', {'generation': g3, 'live': r3['live'], 'result': 'published'})
    except SystemExit as e:
        say('4 deploy landing SHELL-1c (7b1798c): publish', {'result': 'REFUSED', 'why': str(e)}); return 1
    first_gate = ds_first.gate(ptr, ec3)
    say('4b the same pointer and site under IG6 first cut gate', first_gate or 'pass')
    roll_first = W / 'pilot-live.first-cut-rollback.json'; shutil.copyfile(pre, roll_first)
    try:
        ds_first.move(roll_first, None, str(ec3)); say('4c rollback from DV5 pointer, first cut', 'ok')
    except SystemExit as e:
        say('4c rollback from DV5 pointer, first cut', 'REFUSED: ' + str(e)[:160])

    try:
        ds_new.move(ptr, g3, str(ec3), check(ec3, g3)); say('5a SHELL-1a live without a record', 'MOVED (wrong)'); return 1
    except SystemExit as e:
        say('5a SHELL-1a live without a record', 'REFUSED: ' + str(e))
    p = ds_new.move(ptr, g3, str(ec3), check(ec3, g3), REASON, 'coordinator', NOTE)
    say('5b SHELL-1a live with the record', {'shell_change': p['shell_change'], 'previous_shell': p['previous_shell'],
                                              'gate --site': ds_new.gate(ptr, ec3) or 'pass'})
    line = [x for x in ds_new.state_md(json.loads(ptr.read_text())).splitlines() if x.startswith('- Shell change')]
    say('5c pilot-state.md line', line)
    shutil.copyfile(ptr, W / 'pilot-live.with-record.json')
    r = ds_new.move(ptr, None, str(ec3))
    say('6 rollback', {'generation': r['generation'], 'shell_change': r['shell_change'], 'gate --site': ds_new.gate(ptr, ec3) or 'pass'})
    r0 = ds_new.move(pre, None, str(ec3))
    say('6b rollback from the DV5 pointer (made before the rule), 7b1798c', {'generation': r0['generation'], 'kind': r0['shell_change']['kind']})
    (W / 'dryrun.json').write_text(json.dumps(out, indent=1) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
