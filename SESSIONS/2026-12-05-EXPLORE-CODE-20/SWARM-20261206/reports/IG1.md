# IG1: package genome (INTEGRATE-18), report

Opus lane IG1, 22:41Z to 22:58Z, 6 December.

## What it is
A tool that looks at every READY package (and every package I3's train 5 plan names) and works out how it stands against the candidate branch train/5-pre. It also re-runs by itself each time that branch moves.
- It test-merges each package on the candidate with `git merge-tree`, which needs no work tree and writes no branch. The package's own HUNKS files go on top through a private index. A package whose lines are already in the candidate counts as **landed**: either the trial changes nothing, or 90 % or more of the lines it adds are there already, which is what happens after a squashed train.
- For each pending package it records the files it changes and the functions those changes fall in. Functions are found with genome-spider's own extractor, copied in unchanged.
- **Edges**, each one citing the file and pattern that found it, as genome-spider requires:
  - **conflict**: the two packages each merge clean alone but not together.
  - **same-hunk**: they change overlapping lines, measured in the candidate's line numbers.
  - **re-doing**: they change a function to the same body, or a hunk to the same lines.
  - **prerequisite**: a READY or plan line says so, or one package's test names a new file of another.
  - **test-dependency**: a test names a file another package changes.
- **Markers**:
  - **drift**: the package was cut on an old base.
  - **uncomposed**: READY but in no train plan.
  - **candidate-conflict**: it does not merge on the candidate at all.
  - **hunk-not-applying**, **not-ready**, and **landed**.
- **Groups and merge order**:
  - A group holds no conflict pair, and its prerequisites are all in earlier groups. All of a group's trials are merged together to check the group really goes in.
  - Inside a group, a package whose test needs another package comes after it.
  - The plan is written in the build plan's format (ventus.build-plan.v1: one planned increment per package, with owner, module, prerequisites, evidence, gates and rollback). It is checked by the build plan's own validatePlan, copied in unchanged. Only that function's three messages about the 100-build product plan's size and apps are set aside.
- **Map**: the same graph written in Explore Code's build_graph.json format and drawn by Explore Code's own visualiser (tools/explore/visualise.py). Each merge group is a folder and colour shows the package's state.

## What it found (candidate e203ba2, 22:55Z)
- Of 67 packages, 49 are landed already, 15 are pending and 2 do not merge on the candidate.
- **No two pending train-5 packages conflict.** Group 1 can merge in parallel: A2 (only its pilot_gate.sh hunk is left), A7, T01, T02, V2, V3, D3 and A4.
- Group 2 is V1. It goes after A4 because V1's review tests load A4's new pilot-maphand.js.
- **Back to their lanes for a re-cut:** B08, and D2 (t4/D2). For each conflicted file the plan lists the candidate commits that changed it since the package was cut. (R3-1-n5 was in this list until I3 merged it at 22:55Z.)
- A7's pilot-ukpn.js hunk (T5 row 10b) and two of its pilot-grid.js hunks do not apply on the candidate.
- **READY but in no plan:** R2, L01, IG5 and IG1. WP07 and WP16 are pending too: WP07 is old workflow work and WP16 is landmarks, taken out of train 4 on purpose. Neither is in the train 5 plan, and that is the integrator's call.
- No re-doing between pending packages. One same-hunk pair, R2 and WP16 on inject.py, merges clean.

## Where things are
- Code: cosmic branch pkg/IG1 0d63410, tools/explore/integrate/. READY written and enqueued; never pushed.
- Tests (no browser): `node --test tools/explore/integrate/test_integrate.mjs tools/explore/integrate/vendor/build-plan-federation.test.mjs`, 19 of 19 pass. These include 10 tests on a small made-up repository whose answers are known.
- Live output: /tmp/vk/build/IG1/out: genome.json, plan.geojson, groups.json, PLAN.md, build_graph.json, and the map at visual/index.html. Each run copies the plan to /tmp/vk/build/I3/IG1-PLAN.md and IG1-groups.json.
- Re-run on every move of the candidate: /tmp/vk/build/IG1/bin/watch.sh, checking every 60 s, log in /tmp/vk/build/IG1/regen.log. One run takes about 30 s under nice. The watcher may stop when this lane's session ends. To restart it: `setsid nohup /tmp/vk/build/IG1/bin/watch.sh >/dev/null 2>&1 &`. A single run: `/tmp/vk/build/IG1/bin/regen.sh`.
- Proof on each run: proof.mjs, 17 of 17. genome-spider's own genome.proof.mjs gives 15 of 18 on this genome. The 3 failures are by design: a different schema name, a different generator, and "uncomposed" here means READY in no plan rather than a stale manifest hash.

## Limits
- "Landed" by the added-lines share is evidence, not proof: N4 counts as landed at 94 % although N4-recut is the version that went in.
- Prerequisites read from words follow fixed phrases (after, needs, on top of, before, waiting for, LAST). Every edge cites its line so I3 can judge it.
- The tests are not in CI yet: ci.sh and the workflows belong to L01b and IG5. The READY file asks them for one node-only step.
