# GA-S11: the hostile-amnesia archive. Why GridAtlas retired 21 workflows, and what it teaches Drone View

GRIDATLAS-SCHOOL lesson S11 (addendum 53), by TF3, 7 December 2026. Read at gridatlas `origin/main`, AGENTS.md first.

## 1. What it is
- `.github/workflow-archive/202608301321-hostile-amnesia/`: 21 retired workflow files, from `202608290716-build-verify-publish-atlas-v9.yml` to `202608300453-build-verify-promote-exact-repd-deep-link.yml`. They are kept but never run, because GitHub only runs files in `.github/workflows/`.
- The diagnosis and the cure: CVAA guide `202608301321-gridatlas-amnesia-vaccine.txt` (Ventusltd/cvaa, blob 56ff44be, named in `scope-of-works/202608301321-scope-of-works.md`, item 6: "enforce the hostile-amnesia ratchets, retain only the bounded scope and verification workflows ... retire the perpetual schedule").
- The ratchet: `tools/scope/loop.mjs` (lines 105 to 120) and `tools/scope/lib.mjs` (`ACTIVE_WORKFLOWS`, line 42). The lint fails unless the active workflow folder holds exactly the files on a frozen list, and the archive holds exactly 21. Checkout must be pinned by full SHA. A closed scope loop must carry no `schedule:`.

## 2. Why it exists
On 30 August the repository had 25 timestamped workflows and 8 full copies of the app. The live release id was written by hand in at least six places. In the archived files: 9 of 21 hard-code `RELEASE_ID` (up to 39 times in one file), 4 carry a cron, and the watchdogs carry a `MISSION_EXPIRES_AT` window that had already expired. The names show it: "repair-render-ready-browser-install" twice, 25 minutes apart; a three-hour watchdog, then a five-hour one. Pushes made with the default token do not start further runs, so each step was given its own cron. The guide calls this hostile amnesia: each AI session built a new driver because it could not see the last one, and nothing stopped it from adding more.
The cure moved memory into files a machine checks: STATE.md, one active scope file, one script with four verbs (lint, next, state, rollback), and a small fixed set of workflows. The lint fails on the four regressions amnesia produces: two active scopes, a full copy of the app at the root, a new one-off workflow, and a pointer at a release whose checksums do not verify. In the guide's words: "The AI has no memory but cannot break structure."

## 3. The invariant
Automation is a short, frozen list checked by a lint. A new workflow, a schedule or a hand-written release id is a red build, not a quiet addition.

## 4. Drone View today
- The cosmic repository has 3 workflows. `.github/workflows/explore-code.yml` rebuilds the whole site, Drone View included, from `main` on every push and every night (cron `41 3 * * *`). There is no pointer and no kept generation. Whatever `main` holds at 03:41 becomes live. This is how the owner's September and October art was damaged (addendum 50), and why the school exists.
- Tonight's real automation runs from `/tmp/vk/build/bin/` (brun.sh, gate.sh, enqueue.sh, mkwt.sh) and `ci.sh` on the worktree `pkg/L01`. Copies sit in this ledger's `ops/bin/`, but cosmic neither holds nor checks them. 56 RELAY orders changed the rules during the night. That is the archive's pattern again: each wave added a driver (a ticket slot, priorities, budgets, grants) instead of changing the last one.
- Nothing counts cosmic's workflows, and nothing forbids a new schedule or a hard-coded generation id.

## 5. A test (a CVAA vaccine outline: `drone-view-workflow-budget`)
```
# run in ci.sh and in the GitHub gate on every cosmic tree
ALLOWED=tools/explore/theme/ci/workflows.lock      # frozen list: one file name per line, changed only by a reviewed PR
diff <(ls .github/workflows | sort) <(sort "$ALLOWED") || { echo "workflow budget: new or missing workflow"; exit 1; }
grep -l 'cron:' .github/workflows/*.yml | grep -vxFf tools/explore/theme/ci/cron.lock && { echo "unlisted schedule"; exit 1; }
grep -nE '20[0-9]{10}' .github/workflows/*.yml && { echo "generation id hard-coded in a workflow; read it from the pointer"; exit 1; }
test -f tools/explore/theme/pilot-live.json || echo "expected-fail: no live pointer yet (the deploy still rebuilds from main)"
```
Once the pointer lands, the last line becomes a hard failure. This would have turned red the night a tester added a deploy schedule or a second publish path. It would also have made "rebuild Drone View from main" impossible to add without a reviewed change to the lock.
Also: move the drivers and ci.sh into cosmic under `tools/explore/ci/`, listed in the same lock, so the next session can see them and they are versioned.
