# INTEGRATION lane scope: how 40 builders ship safely into cosmic

Written 2026-12-06 ~15:26Z by the INTEGRATION scope writer. Read only; nothing in any repo was changed.

## 1. Goal

Every change from 40 builders reaches cosmic `origin/main` through one push holder, in small trains, each one tested on a
machine that cannot take parallel browser runs, deployed, read back live, and reversible by a plain revert. First: get
Highway stage 2 out of `/tmp/vk/hwy/wt` today, then stage 3.

## 2. Current state

### Verified (commands run 15:21-15:25Z)

| Fact | How checked |
|---|---|
| cosmic `origin/main` = `3d7d81d` (data-host fix, pushed 15:18:06Z by another session). | `git rev-parse origin/main` |
| `/tmp/vk/hwy/wt` is branch `hwy-integration` at `31af584`, **1 behind** origin/main, with 12 modified + 18 untracked files, nothing committed. | `git status -sb` |
| The tracked diff in wt is byte-identical to the lead snapshot `/tmp/vk/hwy/lead/wt-uncommitted.diff`. | `cmp` |
| That diff applies cleanly on `3d7d81d` (both touch `pilot.js` and `test_pilot_static.py`; no conflict). | `git apply --check` in `/home/claude/cosmic` |
| The machine has **2 cores, 7 GB RAM**. Load average was 9 fifteen minutes earlier, 0.5 now, no browser running. | `nproc`, `uptime`, `pgrep` |
| A deploy takes 12 to 31 minutes (six runs today: 13, 20, 12, 31, 21, 16 min). The workflow `explore-code.yml` runs on every push to main, concurrency group `pages`, `cancel-in-progress: false`. It runs **no tests**. | `gh run list`, workflow file |
| The deploy of `31af584` finished at 15:21:48Z. The deploy of `3d7d81d` was still in progress at 15:25Z. | `gh run view`, deployments API |
| At ~15:24Z the live `pilot/pilot.js` still had the old data host (`ventusltd.github.io/gridatlas/`), no `gridatlas.globalgrid2050.com`, no `flyCaps`. So the data-host fix was **not live yet**. | WebFetch of the live file |
| `curl` from this machine to `code.globalgrid2050.com` is refused by the egress proxy (403 on CONNECT). `gridatlas.globalgrid2050.com` also failed. | `curl` |
| `gh api repos/Ventusltd/cosmic/deployments?environment=github-pages` returns the deployed sha. The Pages artifact (`github-pages`, 81 MB) is listed per run. | `gh api` |
| `test_pilot_arrival.py` is **not** in the wt theme folder; it lives at `/tmp/vk/hwy/ARRIVAL/test_pilot_arrival.py`. | `ls` |
| `sw.js` calls `skipWaiting()` and `clients.claim()`, and owns only `pilot-offline-*` caches. | `grep` |
| Playwright and pytest 9.1.1 are installed. `pytest-xdist` and `pytest-timeout` are not. | `pip list` |
| A cosmic checkout is 12 MB, so 40 worktrees cost about 0.5 GB. | `du` |

### Assumed (not checked)

- `wt-untracked.tgz` matches the untracked files now in wt (only the tracked diff was compared).
- The lead's "102 passed" (static + hyperjump + zoomout) still holds; nothing was re-run by me.
- Playwright against the live site is blocked the same way `curl` is.
- The Pages artifact holds the pilot page at `explore-code/pilot/` inside `artifact.tar`.
- The service worker registers only after the user taps "Make available offline" (file header says so; `pilot-offline.js:370` calls `register()` in a path I did not trace).
- Per-suite run times, except `test_pilot_declutter.py` (21 tests, 156 s, from the round 3 summary).

## 3. Structure

### Integrators: one push holder, three helpers

| Role | Package | What it does |
|---|---|---|
| Push holder | INT-1 | The only agent that runs `git push` to cosmic. Owns `/tmp/vk/hwy/wt` and the hot shared files. |
| Fold integrator | INT-2 | Builds the next train in a separate worktree while INT-1 pushes and waits. Backup push holder if INT-1 stops. |
| Gate keeper | INT-3 | Builds the test gate, the browser lock, the worktree and queue tooling. |
| Live sentinel | INT-4 | Reads back every deploy, keeps the live log, owns the rollback drill. |

Two agents pushing is how `3d7d81d` landed under the stopped lead. So there is one push token: the file
`/tmp/vk/build/PUSH.lock` names the holder, and every push by **any** session is written to `/tmp/vk/build/PUSH-LOG.md`
(time, sha, train, holder) before the next one is planned.

### Worktrees and branches

- One worktree per package: `/tmp/vk/build/wt/<PKG-ID>`, branch `pkg/<PKG-ID>` (for example `pkg/INT-3`), created by INT-3's script from the tag `base/<n>`.
- `base/<n>` is a local tag on the integration tip after push n (`base/2` after stage 2). Builders rebase onto the newest base before they declare READY.
- Train worktree: `/tmp/vk/build/train`, branch `train/<n>`, owned by INT-2.
- Push worktree: `/tmp/vk/hwy/wt`, branch `hwy-integration`, owned by INT-1. It only ever fast-forwards to a gated `train/<n>`.
- Builders commit locally on their own branch. They never push, never touch `main`, `hwy-integration` or `train/*`.
- Guard: a local `pre-push` hook in `/home/claude/cosmic/.git/hooks` (shared by all worktrees, not committed) that refuses unless `COSMIC_PUSH_HOLDER` matches `PUSH.lock`.
- GridAtlas is outside this structure: branch plus draft PR only, the owner merges.

### Hot files: single owner

These files are touched by almost every lane. Only INT-1 edits them. A builder who needs a line writes
`/tmp/vk/build/<PKG-ID>/HUNKS/<file>.diff` and names it in READY.

`tools/explore/theme/pilot.html`, `inject.py` (module order, `PILOT_FILES`), `pilot.js` (core), `test_pilot_static.py`
(`ALLOWED_HOSTS`), `LICENSE-MANIFEST.md`, `NAVIGATE-CONTRACT.md`, `docs/GRID-HIGHWAY-NAVIGATE-API.md`.

Other shared modules (`pilot-sheet.js`, `pilot-grid.js`, `pilot-dark.js`, `pilot-lidar.js`, `pilot-ukpn.js`,
`pilot-modes.js`) belong to whichever package the other lane scopes name. If two scopes name the same file, INT-2 is the
tie-break owner and applies both as hunks.

### Merge queue

1. Builder finishes: rebased on newest `base/<n>`, own test green, writes `/tmp/vk/build/<PKG-ID>/READY` (branch sha, files changed, test command, result, hunks wanted).
2. Builder appends one line to `/tmp/vk/build/QUEUE.tsv` (append only).
3. INT-2 takes packages in queue order, squashes each to **one commit per package** on `train/<n>`, applies the hunks, and rejects any package that touches a file it does not own.
4. INT-2 runs the gate (section 5) on the train. A failing package is dropped from the train and sent back; the train does not wait for it.
5. INT-1 fast-forwards `hwy-integration` to the gated train and pushes.

One commit per package means one package can be reverted without losing the rest of the train.

## 4. Push order

| Push | Content | Earliest time | Condition |
|---|---|---|---|
| 1b (done) | `3d7d81d` data-host fix | pushed 15:18Z | Read back first. Nothing else goes out until the grid loads live. |
| 2 | Stage 2 from wt: ZOOMOUT, HYPERJUMP, PERF, ARRIVAL, COMPASS, OFFLINE | 15:38Z and after 1b is read back | Missing tests re-run green (section 7). |
| 3 | Stage 3: DARKSCADA, PILOTFUSE, LINES3D v2, ARRIVAL default per addendum 4, HONESTY highway hunk, PERF cross-lane fixes 2-4 and 7 | 20 min after push 2 and after its read-back | CROSSTEST with `HWY_STRICT=1 HWY_GA_ROOT=/tmp/vk/hwy/GATLAS/wt HWY_GA_PATH=atlas/v/202612061500/`. |
| 4 onward | Builder trains | every ~35 min | Suggested order: JUMPUI (after its 3 fails are fixed), LANDMARK, PARQUET, EXPLORE, then STAR and QA polish. The lane scopes decide the content. |

Stage 3 notes from the lead status, to keep: ARRIVAL's 3-way VIEW row is the only one (wire DARKSCADA's Y key to it); drop
`hwy-national` in favour of ZOOMOUT zoom-wide; neutral grey for unknown kV; "Open in GridAtlas (2D)" passes latitude,
longitude and zoom only.

Known gap in stage 2: ARRIVAL's default turns satellite **off**. Addendum 4 wants satellite near the camera by default.
Stage 2 as folded follows addendum 1, not addendum 4. Stage 3 corrects it. See section 9 for the owner decision.

## 5. Test gate

The workflow runs no tests, so the gate on this machine is the only one.

### Machine rules (2 cores)

- **One browser suite at a time, machine-wide.** Every Playwright run goes through `flock /tmp/vk/build/locks/browser.lock`. An integrator gate run takes `/tmp/vk/build/locks/GATE` first; while it exists, builders wait.
- Builders run their **own test file only**, at 390x844 only where the test allows, with `-x`. Never a full suite. Budget: 3 browser runs per package before asking INT-3.
- No-browser checks (`node --check`, `py_compile`, `test_pilot_static.py`, `test_gridnav_core.mjs`) need no lock but run under `nice`.
- Every run is wrapped in `timeout 600`. A run that hits it is a failure, not a retry.
- Honest limit: at 1 to 3 minutes per browser run, 40 builders with 3 runs each is 2 to 6 hours of browser time through one slot. The gate, not the builders, is the bottleneck. Builders should lean on static checks and node-level tests.

### Tiers

| Tier | When | What |
|---|---|---|
| A | every package, by the builder | `node --check` on changed `.js`; `py_compile` on changed `.py`; `test_pilot_static.py`; the package's own test file. |
| B | every train, by INT-2 | Tier A for the whole tree, then one at a time: `test_pilot_sheet.py`, `test_pilot_declutter.py` (v2 UI rules), plus the test file of every module the train touches. |
| C | pushes 2 and 3, and any train touching `pilot.js`, `inject.py` or `pilot.html` | Tier B plus the whole Highway set: flyhere, horizon, lines3d, graph, zoomout, hyperjump, compass, offline, arrival, perf (`HWY_PERF_STRICT=0`), parity. |

Never gated: the older suites (`test_ide.py`, `test_theme.py`, `test_seethrough.py`, `test_pilot_browser.py`) unless a
train touches their files. `3d7d81d` changed one line of `test_ide.py`; nobody has run it since.

## 6. Spacing, read-back, rollback

### Spacing

- At least 20 minutes between pushes (binding rule), **and** the previous deploy finished and read back. With 12 to 31 minute deploys this means about two pushes an hour.
- Train cut-off: 10 minutes before the planned push. Late packages take the next train.
- Do not push while a run is in progress unless it is a rollback. Queued runs replace each other, so an intermediate sha may never deploy and cannot be read back.

### Read-back after each deploy (INT-4)

1. Wait for the run: `gh run list -R Ventusltd/cosmic -w explore-code -L 3 --json headSha,status,conclusion`.
2. Deployed sha equals pushed sha: `gh api 'repos/Ventusltd/cosmic/deployments?environment=github-pages&per_page=1' --jq '.[0].sha'`.
3. Bytes: `gh run download <run-id> -R Ventusltd/cosmic -n github-pages -D /tmp/vk/build/live/<sha7>`, unpack `explore-code/pilot/`, compare sha256 of each `pilot*.js`, `sw.js`, `gridnav-core.js` with the theme files at that commit.
4. Served: WebFetch `https://code.globalgrid2050.com/explore-code/pilot/pilot.js?rb=<sha7>` and the page itself, asking only for marker strings. `curl` is blocked here, and WebFetch caches a URL for 15 minutes, hence the query string. WebFetch answers through a small model, so it confirms markers, not bytes.
5. Write the result to `/tmp/vk/build/LIVE-LOG.md`. A push without a line there is "unverified live".

| Push | Markers |
|---|---|
| 1b | `gridatlas.globalgrid2050.com` in `pilot.js` |
| 2 | `flyCaps` in `pilot.js`; page tags `pilot-budget.js`, `pilot-zoomout.js`, `pilot-hyperjump.js`, `pilot-arrival.js`, `pilot-compass.js`, `pilot-offline.js`; `pilot/sw.js` answers |
| 3 | page tags `pilot-highway.js`, `pilot-fuse.js` |

What this cannot prove: that grid layers load in a real browser on the live domain. Only the owner's phone, or a session
with open network access, can.

### Rollback

- Method: `git revert --no-edit <sha>` for the package or train, then a normal push. No force-push, ever.
- A rollback skips the 20-minute spacing but still takes one deploy (12 to 31 minutes) to reach users. There is no faster switch.
- Triggers: page does not boot, bottom row GO | VIEW | SUBS | GRID | MORE missing, grid layers fail, markers of the previous push gone, or an owner report. INT-1 or INT-4 may roll back without asking and then tell the coordinator.
- Service worker: once push 2 is live, **never delete `sw.js` in a rollback**. A deleted worker file leaves installed workers serving old caches. To withdraw offline, ship a `sw.js` that deletes `pilot-offline-*` caches and unregisters itself.
- After a rollback, re-tag `base/<n>` so builders rebase onto the reverted tip.

## 7. Exact first actions (INT-1)

Step 0: read back the data-host fix. Do not start step 2 pushes before this passes.

```
gh run list -R Ventusltd/cosmic -w explore-code -L 2 --json headSha,status,conclusion
gh api 'repos/Ventusltd/cosmic/deployments?environment=github-pages&per_page=1' --jq '.[0].sha'   # want 3d7d81d7...
```
Then WebFetch `.../explore-code/pilot/pilot.js?rb=3d7d81d` and confirm `gridatlas.globalgrid2050.com`. Ask the owner to load the page on his phone.

Step 1: commit locally and move onto `3d7d81d` (commit first, so nothing sits in a stash).

```
cd /tmp/vk/hwy/wt
git status --short                       # expect 12 M + 18 ??, all under tools/explore/theme and docs/
git add -A tools/explore/theme docs/GRID-HIGHWAY-NAVIGATE-API.md
git commit -m "Drone View Grid Highway (2/3): zoom out to the whole network, hyperjump, arrival countdown, compass, offline, phone budget"
git fetch origin && git rebase origin/main      # verified: the tracked diff applies cleanly on 3d7d81d
```

Step 2: re-run the missing tests, one at a time, in this order (cheap first).

```
T=tools/explore/theme; cd /tmp/vk/hwy/wt; mkdir -p /tmp/vk/build/locks
for f in $T/pilot*.js $T/sw.js $T/compass-glue.js $T/gridnav-core.js; do node --check $f || echo FAIL $f; done
python3 -m pytest -q $T/test_pilot_static.py
node $T/test_gridnav_core.mjs
run() { flock /tmp/vk/build/locks/browser.lock timeout 600 "$@"; }
run python3 -m pytest -q -x $T/test_pilot_sheet.py
run python3 -m pytest -q -x $T/test_pilot_flyhere.py
run python3 -m pytest -q -x $T/test_pilot_horizon.py
run python3 -m pytest -q -x $T/test_pilot_lines3d.py
run python3 -m pytest -q -x $T/test_pilot_compass.py
run python3 -m pytest -q -x $T/test_pilot_offline.py
THEME=$PWD/$T ARRIVAL_TREE= run python3 -m pytest -q -x /tmp/vk/hwy/ARRIVAL/test_pilot_arrival.py
HWY_PERF_STRICT=0 run python3 -m pytest -q -x $T/test_pilot_hwy_perf.py
run python3 -m pytest -q -x $T/test_pilot_zoomout.py $T/test_pilot_hyperjump.py     # re-run: the base moved
run python3 -m pytest -q -x $T/test_pilot_graph.py
run python3 -m pytest -q -x $T/test_pilot_declutter.py                              # v2 UI rules, ~156 s
run python3 -m pytest -q $T/test_gridnav_parity.py                                  # non-strict; strict is for push 3
```
(`VAR=x run ...` needs `env VAR=x` inside the function on some shells; use `env` if the variable does not reach pytest.)

The eight suites the lead listed as not re-run are: sheet, arrival, offline, compass, perf, flyhere, horizon, lines3d.
The rest are added because the base moved to `3d7d81d` and because declutter guards the v2 UI.

Step 3: push stage 2, no earlier than 15:38Z, only if step 0 and step 2 are green.

```
git fetch origin && git merge-base --is-ancestor origin/main HEAD && git push origin hwy-integration:main
git tag base/2
```
Log it in `/tmp/vk/build/PUSH-LOG.md`, hand the sha to INT-4, and start the 20-minute clock for push 3.

If a suite fails: fix in wt if it is a one-file fix under 15 minutes; otherwise drop that lane's files from the commit
(OFFLINE and COMPASS are the most separable; ARRIVAL has hand-added tags in `pilot.html`) and push the rest.

## 8. Work packages

### INT-1: Push holder; ship stage 2, then stage 3
- **Files owned:** `/tmp/vk/hwy/wt` (branch `hwy-integration`), `/tmp/vk/build/PUSH.lock`, `/tmp/vk/build/PUSH-LOG.md`, and the hot files in section 3.
- **Inputs:** `/tmp/vk/hwy/lead/STATUS.md`, `wt-uncommitted.diff`, `wt-untracked.tgz`, this file.
- **Steps:** section 7 steps 0 to 3. Then fast-forward to INT-2's gated `train/3`, push 3, and repeat for later trains. Move `test_pilot_arrival.py` into the theme folder in push 3 with a default that points at its own folder.
- **Acceptance:** push 2 on origin/main as a fast-forward; every suite in step 2 green and its output saved under `/tmp/vk/build/gate/2/`; a PUSH-LOG line per push; no push closer than 20 minutes to the last.
- **Dependencies:** none for push 2. INT-2 for push 3. INT-4 for read-back.
- **Risk:** high. A red suite on the rebased tree, or a third session pushing in between (fetch and ancestor check before every push).

### INT-2: Fold integrator; build stage 3 and run the merge queue
- **Files owned:** `/tmp/vk/build/train` (branches `train/<n>`), `/tmp/vk/build/QUEUE.tsv` (reads; builders append).
- **Inputs:** `/tmp/vk/hwy/DARKSCADA/{apply_darkscada.py,LEAD-NOTE.md}`, `/tmp/vk/hwy/PILOTFUSE/pilotfuse.diff`, `/tmp/vk/hwy/LINES3D/` (v2), `/tmp/vk/hwy/lead/honesty-pilot-highway.js.diff`, `/tmp/vk/hwy/PERF/REVIEW.md` (fixes 2-4, 7), `/tmp/vk/hwy/STAR/STAR-VIEW.md`, `/tmp/vk/hwy/LEAD-DECISIONS.md`.
- **Steps:** start `train/3` from INT-1's stage 2 commit while INT-1 is testing. Fold DARKSCADA, PILOTFUSE, LINES3D v2 with the reconciliations in the lead status. Change ARRIVAL's default to satellite near the camera (addendum 4). Run tier C plus strict CROSSTEST. Hand over. Then run the queue for trains 4 onward.
- **Acceptance:** `train/3` passes tier C and strict parity; each later train has one commit per package and a gate log in `/tmp/vk/build/gate/<n>/`; no package in a train touches a file it does not own.
- **Dependencies:** INT-1's stage 2 commit (local is enough to start), INT-3's gate script (can start by hand without it).
- **Risk:** high. DARKSCADA, ARRIVAL and ZOOMOUT overlap in VIEW; hunks from several builders landing in `pilot-sheet.js`.

### INT-3: Gate keeper; test gate, browser lock, worktrees
- **Files owned:** `/tmp/vk/build/bin/{gate.sh,brun.sh,mkwt.sh,enqueue.sh}`, `/tmp/vk/build/locks/`, `/tmp/vk/build/RULES.md`, the local `pre-push` hook. Nothing inside the cosmic tree.
- **Inputs:** section 5; the env variables each suite reads (`PILOT_THEME`, `THEME`, `ARRIVAL_TREE`, `HWY_THEME`, `HWY_PERF_STRICT`, `HWY_STRICT`, `HWY_GA_ROOT`, `HWY_GA_PATH`).
- **Steps:** write `brun.sh` (lock, `timeout 600`, `nice`, log to the package folder). Write `gate.sh A|B|C <tree>`. Write `mkwt.sh <PKG-ID>` (worktree plus branch from the newest `base/<n>`, prints the rules). Install the hook. Create the 40 worktrees as the package list arrives. Time each suite once and publish the table in `RULES.md`.
- **Acceptance:** two `brun.sh` calls started together run one after the other; `gate.sh A` on wt matches a hand run; a push from a builder worktree is refused; a push by the holder passes; suite timings published.
- **Dependencies:** none.
- **Risk:** medium. A stuck browser holding the lock (the timeout covers it); builders bypassing `brun.sh` (RULES.md is the only control).

### INT-4: Live sentinel; read-back and rollback drill
- **Files owned:** `/tmp/vk/build/LIVE-LOG.md`, `/tmp/vk/build/live/`, `/tmp/vk/build/bin/readback.sh`, `/tmp/vk/build/ROLLBACK.md`.
- **Inputs:** section 6; `/tmp/vk/hwy/QA/poll.sh` (existing poller); PUSH-LOG.
- **Steps:** first, read back `3d7d81d` (step 0) and `31af584` (never read back). Write `readback.sh <sha>` covering steps 1 to 3 of the read-back; do step 4 by WebFetch. After each push, log the result and tell INT-1 "clear" or "roll back". Write the rollback steps including the service worker rule, and rehearse the revert on a scratch branch (no push).
- **Acceptance:** a LIVE-LOG line for `31af584`, `3d7d81d`, push 2 and push 3 with deployed sha, byte check and markers; a rehearsed revert of the stage 2 commit that leaves `test_pilot_static.py` green.
- **Dependencies:** INT-1 for shas.
- **Risk:** medium. No real-browser check of the live domain from this machine; the artifact path inside the tar is assumed.

## 9. What the owner must do himself

1. Load `https://code.globalgrid2050.com/explore-code/pilot/` on his phone once the `3d7d81d` deploy finishes and say whether the 400/275 kV lines and substations load. Nothing here can check that from a real browser.
2. Decide whether stage 2 may go live with the dark default (satellite off) for about 35 minutes until stage 3 brings the addendum 4 default. If he says nothing, stage 2 ships as folded and the push note says so.
3. Merge or decline GridAtlas draft PRs #168 and #169. Until then the hand-off to GridAtlas carries latitude, longitude and zoom only.
4. Share tester links only after a LIVE-LOG line and his own phone check agree.

## 10. Out of scope

- The content of the other 36 packages, and who owns which non-hot module (the lane scopes say).
- Any GridAtlas change, including the custom-domain base-path fix ("Load failed" on lightning REPD rows).
- Adding tests to the GitHub workflow (worth doing later; it would lengthen every deploy).
- A feature flag or instant kill switch for Drone View. None exists; rollback is a revert plus one deploy.
- Kuiper and the other cosmic worktrees (`/home/claude/cosmic-kuiper`, `/tmp/vk/ui3/*`, `/tmp/vk/ui2/wt`): left alone.
