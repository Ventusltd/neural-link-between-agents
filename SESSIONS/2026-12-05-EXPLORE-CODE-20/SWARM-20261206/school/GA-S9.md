# GA-S9: GridAtlas `tools/ci/*`, the local CI and the deep scans

Lesson S9 of GRIDATLAS-SCHOOL (owner addendum 53). Written by lane N6, 6 December 2026, read-only, from
`git show origin/main:<path>` in the GridAtlas clone (origin/main at the time of writing; GridAtlas's AGENTS.md read first).

## 1. What it is (paths at GridAtlas origin/main)
- `tools/ci/pr-gate.mjs` (489 lines): the pull-request gate. Every check that used to be run by hand before a cut, run on
  every PR to main by the `cartridge-gate` job of `.github/workflows/pr-file-size-guard.yml`, on Node 22.23.4 pinned exactly.
  Node built-ins only: no browser, no network, no secrets, about 3 s (65 s when overlay suites apply). Every check runs
  even after one fails, so one run lists everything wrong. Checks: lint (`tools/scope/loop.mjs lint`), state parity
  (`state --stdout` equals `STATE.md` byte for byte), generations (each touched or live generation's pinned composition
  hashes and has a proof; a new generation with no proof fails), run-current, verify-compose, loader registry (a loader
  that exists at the base is never rewritten), lightning and offtakers sources rebuild byte for byte, overlay suites,
  release tools, and, when atlas/, data/, compiler/ or tools/ change: preservation (`tools/twin/preserve.mjs --base`:
  nothing published at the base is edited or removed, the previous live generation still composes), twin-offline and keys.
  Run by hand: `node tools/ci/pr-gate.mjs [--base <sha>]`. Documented in `docs/CI.md`.
- `tools/ci/unified-preservation-gate.py`: an additive-change gate for one release line. Against a fixed baseline commit,
  every changed path must be listed in `tools/ci/unified-authorised-changes.json` with its status (A or M) and a purpose;
  nothing under `atlas/v/`, `atlas/releases/`, `atlas/cartridges/`, `data/` may be modified or deleted; the pointers
  `atlas/current.json` and `atlas/index.html` may not change; the nine workflows stay the same nine; no file mode changes.
- `tools/ci/202609012200-local-ci.mjs`: the laptop CI. Three passes over the real git history: churn per generation;
  every blob ever committed at a computing path read out of git and checked for the two constants that must never vary
  (the Earth radius and the form of the haversine), which found a real one-unit-in-the-last-place defect; and the proof
  suite. Non-zero exit on a flaw, so it can be a hook.
- `tools/ci/202609012230-deep-scan.mjs` and `202609012240-estate-deep-scan.mjs`: screening scans of the whole estate,
  origin to today: eras, the life of each file, today's monoliths, every `window.__X__` surface ever registered, copies of
  the same function, the deep-link contract, every click handler. They label themselves screening: regex findings are
  candidates until an executable proof confirms them, and a pass that matched nothing reports a zero, not an absence.
- `tools/ci/live-bytes-issue.mjs`: opens, refreshes or closes one `live-bytes` issue from the verify-live job (S6).
- `tools/ci/lightning/`, `tools/ci/offtakers/`: the overlay suites the gate runs, with fixtures and a tiny DOM.

## 2. Why it exists
Before the gate, the checks were run by hand before a cut, and a cut could skip one. The local CI's header records the
defect that only a whole-history scan could find: an extracted geodesy module that differed from every other copy by one
unit in the last place, invisible to a proof that compared it only with the file it came from. The preservation gate came
with numbered releases (V9.201, December 2026): owner-test generations had to add files without touching anything already
published. `docs/CI.md` says plainly what is not in the gate and why (the browser proofs need Chromium and other
checkouts; one proof has three known failures that would make every PR red).

## 3. The invariant
Nothing reaches main unless one offline command, run by the runner on every pull request, proves that every published
byte is unchanged, the live composition still composes, and every new generation carries its own proof.

## 4. Drone View today
Partly. Drone View has a strong local CI: `tools/explore/theme/ci.sh` (lane L01; one line per broken check, expected
failures listed apart, CVAA vaccines pinned) and A2's headless harness. But `ci.sh` lives only on cosmic `pkg/L01`, not on
main, and nothing runs it on a pull request. cosmic `.github/workflows/explore-code.yml` rebuilds and deploys the whole
site from main on every push, with no gate in front (`test_pilot_release.py::test_r22_deploy_waits_for_the_pilot_gate`
is still "expected", waiting for B10's hunk). There is no preservation check: nothing proves that a published Drone View
file keeps its SHA-256, and no register of authorised changes. That is how a rebuild from main broke the owner's work.

## 5. A test
A preservation gate for Drone View, run on every pull request before `explore-code.yml` may deploy:

```
# base = the commit that is live (the one pilot-live.json names); head = the PR
git diff --name-status --no-renames "$BASE" "$HEAD" -- tools/explore/theme \
 | awk '$1!="A"' | grep -E 'pilot-(live\.json|[a-z0-9-]+\.(js|css|html))$' \
 | grep -vFf tools/explore/theme/authorised-changes.txt && { echo "FAIL: published file changed without authorisation"; exit 1; }
tools/explore/theme/ci.sh "$PWD"          # must print "ci.sh GREEN"
```

The first part is GridAtlas's unified gate in miniature: an existing published file may change only if the PR names it
and its purpose. The second makes the local CI the PR gate. Both would have turned the rebuild that broke the owner's work red.
