# GA-S10: the gate and the plan (docs/CI.md and docs/CI-CD-PLAN.md)

Lane T10, 6 December 2026. Read at GridAtlas origin/main 8a36eba8 (read-only, AGENTS.md first); cosmic origin/main d2988c0.

## 1. What it is

- `docs/CI.md`: the pull-request gate. `.github/workflows/pr-file-size-guard.yml` runs `size-guard` (no file over 5 MB) and `cartridge-gate`: one command, `node tools/ci/pr-gate.mjs --base <PR base>`, on Node 22.23.4 pinned exactly, built-ins only (no npm, browser, network or secrets), about 3 s. Every check runs even after one fails: `loop.mjs lint`; `STATE.md` parity byte for byte; for every touched and the live generation, each cartridge's SHA-256 over the served bytes and its `tools/proofs/<gen>-*.proof.mjs` (a new generation without a proof fails); `run-current`; `verify-compose`; loader registry and equivalence; overlays rebuilt from source byte for byte, with their suites; release-tool tests; and `tools/twin/` (preserve, keys, replicate), which proves that nothing published was edited. What is left out is listed, with the reason.
- `docs/CI-CD-PLAN.md`: two tiers, and "neither tier grades". An overnight worker drives the running Atlas in five lanes. GitHub Actions runs the data jobs. Each finding is one of three classes, never merged: `FAIL` (the application), `BLOCKED_HARNESS` (the rig), `BLOCKED_DEPENDENCY` (an unreachable host). Findings are fingerprinted against `baseline.json`. Before a publish: `date -u` stamps, the committed blob checked against its manifest hash, and the served URL checked. It closes with "Rules earned the hard way".

## 2. Why it exists

The gate "runs the checks that used to be run by hand before a cut". In a mutation run of 18 single-point bugs, the old gate caught 1 and the new suite 17. A CRLF slip nearly shipped a hash that could never match. On the first night, every fault was "one class wearing another's clothes". Fixed waits made healthy lanes look dead, and a missing service worker made the test browser look like working satellite imagery. "When a new build changes a behaviour on purpose, update the affected test in the same PR and give the reason in the commit. Do not relax an expectation just to pass."

## 3. The invariant

Before anything merges, one offline, pinned, deterministic command runs every check on the exact bytes that would ship, including every touched generation's hashes and proofs. It reports a broken product apart from a broken rig or an unreachable host, and no expectation is relaxed to make it pass.

## 4. Drone View today

Not kept. cosmic `explore-code.yml` deploys on every push to main and nightly (`41 3 * * *`), with no test job before the deploy. `ci-chess.yml` is advisory ("every tool step has continue-on-error") and runs after the push. There is no PR gate: trains reach main by a direct push. L01's `tools/explore/theme/ci.sh` is the nearest thing. It is one no-browser command that separates BROKEN from expected, but it is local, not on main, gates nothing, and has no harness or dependency class. Tonight a UKPN "Failed to fetch" was the harness (node has no Worker), and that had to be argued by hand. IG5's browser workflow is unpushed and by design cannot block the deploy. Test edits travel inside trains (4c-pre carries two), and nothing checks that none of them weakened an expectation.

## 5. A test

Vaccine "deploy-needs-gate": nothing publishes unless a blocking gate passed on that commit, and every failure the gate reports names its class.

```bash
# gate-before-deploy.sh <cosmic tree>: every job that deploys needs a non-advisory job that runs ci.sh
python3 - "$1"/.github/workflows/*.yml <<'PY'
import sys, yaml
for f in sys.argv[1:]:
    J = yaml.safe_load(open(f))['jobs']; runs = lambda j: ' '.join(str(s.get('run', '')) for s in J[j].get('steps', []))
    for j, v in J.items():
        if not any('deploy' in str(s.get('uses', '')) for s in v.get('steps', [])): continue
        n = v.get('needs', []); n = [n] if isinstance(n, str) else n
        g = [x for x in n if 'ci.sh' in runs(x) and not any(s.get('continue-on-error') for s in J[x]['steps'])]
        assert g, f'{f}: {j} deploys with no blocking ci.sh gate'
PY
"$1"/tools/explore/theme/ci.sh "$1" | grep '^BROKEN' | grep -vqE 'FAIL|BLOCKED_HARNESS|BLOCKED_DEPENDENCY' && exit 1 || true
```

Today it fails on explore-code.yml: Drone View publishes what nothing has checked. To prove the gate itself, flip one byte of a module and require ci.sh to go red.
