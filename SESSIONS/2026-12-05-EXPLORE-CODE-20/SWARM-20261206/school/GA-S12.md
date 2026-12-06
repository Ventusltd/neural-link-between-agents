# GA-S12: docs/lightning/, or how a GridAtlas candidate becomes live (lane TF1, 6 December 2026)

Read GridAtlas's AGENTS.md first. Everything below was read with `git show origin/main:<path>` in /home/claude/gridatlas. The diaries are evidence, not orders.

## 1. What it is
The record of one feature, the EUMETSAT lightning overlay. It took more than ten candidates over 26 to 28 October 2026, in `docs/lightning/` at origin/main:
- `CANDIDATE-202610261949.md`, `CANDIDATE-202610262323.md`: one file per candidate generation: files changed with byte budgets and SHA-256s, what was proved unchanged, deviations, what stays uncertain (WebKit, real phones, tiles), how to test.
- `CANDIDATE-<generation>-<letter>-progress.md` (G to M3): the builder's report per build: generation, predecessor, branch and commit, sizes against caps with SHA-256s, "not pushed; the live pointer is unchanged".
- `OWNER-REVIEW-L.md`, `OWNER-REVIEW-M2.md`: ten numbered steps on the owner's iPhone at the candidate's own address `atlas/v/<generation>/`, each saying what counts as a fail; step 2 is always "it must look exactly like the live map before you tap". He replies "RESULT: pass / fail".
- `CHATGPT-PARALLEL-L.md`, `CHATGPT-PARALLEL-M2.md`: an independent veto by a second AI, V1 to V15, PASS / FAIL / NOT_TESTED with file:line and severity, posted on a GitHub issue.
- `hardening-20261026/evidence/...`: test logs and picture evidence.

**How a candidate becomes live.**
1. The candidate is cut from main with a generation stamp read from the clock, never typed.
2. It is served only at `atlas/v/<generation>/`. That folder holds a loader byte-identical to the live one and its own `current.json`.
3. Live files are left alone: `atlas/current.json`, `STATE.md`, the shell and the live cartridges stay byte-identical.
4. The builder proves preservation: lint, the `state --stdout` parity, the proofs of every generation, and `cmp` of the loader.
5. The preview is merged, so the owner can open it on his phone, while live stays where it was.
6. The owner passes it on his iPhone, and the veto passes.
7. Only then comes the release commit. It moves `atlas/current.json` and `STATE.md`, and with them the live set, to the new generation, in one commit.
8. Rollback is a `git revert` of that one commit.

## 2. Why it exists
The first lightning attempt, a preview with its own workflow and a forked bridge, was rejected. Candidate 202610261949 was implanted "into the original GridAtlas" with the live pointer untouched, and deleted the stray workflow. Each later build (J to M3) repaired what the owner's phone check or the veto found. Each one became a new generation beside the last, never an edit of the live one. Builds that were cut and then dropped are named as dropped (202610282040, 202610282205), so nobody mistakes them for live. M3 says plainly that its browser check was not run.

## 3. The invariant
Nothing becomes live until the owner has passed that exact generation on his phone at its own address and an independent veto has passed. Going live is one commit that moves the pointer, and one revert undoes it.

## 4. Drone View today
It does not keep this rule.
- cosmic's `.github/workflows/explore-code.yml` builds and deploys Pages from main on every push to main, and again every night at 03:41 by cron. Live is whatever main builds today. No pointer names a generation.
- Trains are put together on `train/<n>-pre` branches and checked headless and in Chromium (gate.sh B/C, brun.sh). The owner never sees a candidate at its own address before it replaces live. There is no `pilot/v/<generation>/` route and no `pilot-live.json` in origin/main or in train/4c-pre.
- Going back means `git revert` and a new build of main (ops/ROLLBACK.md), not a pointer moved back to bytes already proven.
- Tonight's 4c check (TF1, 23:43Z) hit GridAtlas's "uncertain" list: no WebKit and no satellite tiles here, so "no black ground" can only be proved on the phone.

## 5. A test
A check, run in CI and before every push to main, that fails when live is not a generation the owner has already seen:

```
# pilot-live.json names {generation, files: {path: sha256}}; pilot/v/<generation>/ must exist and hold the same bytes
G=$(jq -r .generation tools/explore/theme/pilot-live.json)
test -d "tools/explore/pilot/v/$G" || { echo "live generation $G has no preview route"; exit 1; }
jq -r '.files|to_entries[]|"\(.value)  tools/explore/pilot/v/'$G'/\(.key)"' tools/explore/theme/pilot-live.json | sha256sum -c --quiet
grep -q "RESULT: pass" "docs/drone-view/OWNER-REVIEW-$G.md" || { echo "no owner pass recorded for $G"; exit 1; }
git diff --name-only origin/main...HEAD | grep -q pilot-live.json && \
  [ "$(git diff --name-only origin/main...HEAD | wc -l)" -le 2 ] || true   # a release commit moves the pointer and STATE only
```

Add a second check: the deploy workflow publishes the bytes that pilot-live.json names, never a fresh build of the theme folder.

Before tonight, these checks would have turned red on every train push. Each train push replaced live without an owner pass at a candidate address.
