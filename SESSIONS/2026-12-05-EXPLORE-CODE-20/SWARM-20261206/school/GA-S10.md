# GA-S10: the gate and the plan (docs/CI.md and docs/CI-CD-PLAN.md)

Lane T10, 6 December 2026. Read at GridAtlas origin/main 8a36eba8, read-only, with AGENTS.md read first. Compared with cosmic origin/main d2988c0.

## 1. What it is

- `docs/CI.md` describes the pull-request gate. `.github/workflows/pr-file-size-guard.yml` has two jobs on every PR. `size-guard` refuses new or grown files over 5 MB. `cartridge-gate` runs one command, `node tools/ci/pr-gate.mjs --base <PR base sha>`, on Node 22.23.4 pinned exactly. It uses built-ins only: no npm, no browser, no network, no secrets. It takes about 3 s, or about 65 s when the lightning suites apply. Every check runs even after an earlier one fails, so one run reports everything. The checks:
  - `loop.mjs lint`: ledger, workflow budget, release checksums, cartridge hashes, size ceiling.
  - `state --stdout` must equal `STATE.md` byte for byte.
  - Every generation the PR touches, and the live one: each cartridge must match its SHA-256 over the served LF bytes, and each `tools/proofs/<gen>-*.proof.mjs` runs. A new pinned generation with no proof fails.
  - `run-current`, `verify-compose`, the loader registry and loader equivalence.
  - The lightning and offtakers overlays must rebuild from source byte for byte, and their suites must pass.
  - The release tools' own tests.
  - On `atlas/`, `data/`, `compiler/` or `tools/` changes, `tools/twin/`: preserve, keys and replicate-generation. These prove that nothing published was edited and that a generation rebuilds from its pins.
  - What stays outside the gate, and why: the browser proofs (their workflow is disabled), one parity proof with 3 failures older than the gate, and the rollback dry run.
- `docs/CI-CD-PLAN.md` describes two tiers, and "neither tier grades".
  - An overnight worker drives the running Atlas in five lanes (offline, live, map-button, study, twins), with a read-only watch on another lane's results.
  - GitHub Actions runs the data jobs on a clean checkout.
  - Every finding is one of three classes, never merged: `FAIL` (the application), `BLOCKED_HARNESS` (the rig measured wrongly), `BLOCKED_DEPENDENCY` (a host or tile was unreachable). Findings are fingerprinted and compared with `baseline.json`, so the morning report shows only what changed.
  - Publishing checks: stamp with `date -u`, verify the committed blob against the manifest hash (CRLF), and verify the served URL.
  - "Rules earned the hard way" closes the document.

## 2. Why it exists

The gate "runs the checks that used to be run by hand before a cut". A mutation run on 28 October applied 18 single-point bugs. The old gate caught 1 and the new suite 17. One CRLF slip nearly shipped a version whose hash could never match what was served. On the worker's first night, every fault was "one class wearing another's clothes at least once". Fixed waits made three healthy lanes look dead together. A navigation that bypassed the service worker reported "satellite works" when what it had measured was the test browser. A pre-existing failure was nearly hidden or claimed. Each of these is now a written rule. "When a new build changes a behaviour on purpose, update the affected test in the same PR and give the reason in the commit. Do not relax an expectation just to pass."

## 3. The invariant

Before anything merges, one offline, pinned, deterministic command runs every check on the exact bytes that would ship, including every touched generation's hashes and proofs. It reports a broken product apart from a broken rig or an unreachable host, and no expectation is relaxed to make it pass.

## 4. Drone View today

Not kept.
- cosmic `.github/workflows/explore-code.yml` deploys on every push to main and nightly (`cron: '41 3 * * *'`). No test job stands before the deploy.
- `ci-chess.yml` is advisory by design: "every tool step has continue-on-error". Its `pilot-browser` job runs three suites after the push, never before.
- There is no pull-request gate. Trains reach main by a direct push (Z1).
- The nearest thing is L01's `tools/explore/theme/ci.sh`. It runs everything that needs no browser in one command and separates BROKEN from expected (a package not landed). But it is local, is not on main, gates nothing, and has no BLOCKED_HARNESS or BLOCKED_DEPENDENCY class. Tonight's T10 journey met a UKPN "Failed to fetch". That was the harness (node has no Worker), not the product. It had to be argued by hand.
- IG5's browser workflow (`pkg/IG5`) is still unpushed. As designed, it can never block the deploy.
- Test fixes travel inside trains (train/4c-pre 39fcfe3 carries two). A reason in the commit is the GridAtlas rule, and Drone View has no check that a test change did not weaken an expectation.

## 5. A test

Vaccine "deploy-needs-gate": no workflow may publish unless a gate job on the same commit passed, and the gate must classify each failure.

```bash
# gate-before-deploy.sh <cosmic tree>
set -eu; W=$1/.github/workflows
for f in "$W"/*.yml; do
  grep -q 'deploy-pages\|actions/deploy' "$f" || continue
  python3 - "$f" <<'PY'
import sys, yaml; w = yaml.safe_load(open(sys.argv[1])); jobs = w['jobs']
dep = [j for j, v in jobs.items() if any('deploy' in str(s.get('uses', '')) for s in v.get('steps', []))]
for j in dep:
    needs = jobs[j].get('needs', []); needs = [needs] if isinstance(needs, str) else needs
    gates = [n for n in needs if any('ci.sh' in str(s.get('run', '')) for s in jobs[n].get('steps', []))]
    assert gates, f'{sys.argv[1]}: job {j} deploys with no ci.sh gate in needs'
    assert not any(s.get('continue-on-error') for n in gates for s in jobs[n]['steps']), 'the gate may not be advisory'
PY
done
# and every failure ci.sh prints names one class
"$1"/tools/explore/theme/ci.sh "$1" | grep '^BROKEN' | grep -vE '\| (FAIL|BLOCKED_HARNESS|BLOCKED_DEPENDENCY) \|' && exit 1 || true
```

Today the first assertion fails on explore-code.yml. That failure is the finding: Drone View publishes what nothing has checked. A mutation run in GridAtlas's shape, flipping one byte of a module and requiring ci.sh to go red, would prove the gate itself.
