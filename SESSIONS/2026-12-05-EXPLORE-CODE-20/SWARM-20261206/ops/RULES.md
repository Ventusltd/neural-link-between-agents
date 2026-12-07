# Build rules (gate keeper WP08 / INT-3) - binding for every cosmic builder

Machine: 2 cores, 7 GB. One browser suite at a time, machine-wide. The gate is the bottleneck, not you.

## Your worktree
- `/tmp/vk/build/wt/<WP>` on branch `pkg/<WP>`, created from `base/1` (1c84d43, stage 2 commit on dd15421).
- Missing or broken? `/tmp/vk/build/bin/mkwt.sh <WP>` (idempotent; uses newest `base/<n>`, else origin/main).
- Commit locally on `pkg/<WP>` only. **Never push.** Never touch `main`, `hwy-integration`, `train/*`, or `/home/claude/cosmic` itself.
- Hot files (only WP01 edits): `pilot.html`, `inject.py`, `pilot.js`, `test_pilot_static.py`, `LICENSE-MANIFEST.md`,
  `NAVIGATE-CONTRACT.md`, `docs/GRID-HIGHWAY-NAVIGATE-API.md`. Need a line? Write `/tmp/vk/build/<WP>/HUNKS/<file>.diff`, name it in READY.
  `pilot-sheet.js` belongs to WP09: hunks only.

## Running tests
The browser slot goes by ticket since 19:53Z on 6 December (A3; design K02). Scripts as WP08 left them: `bin/brun-old.sh`, `bin/gate-old.sh`; the way back is `bin/slot-switch.sh old`.
- Browser (Playwright) tests: **only** through `brun.sh`, your own test file, 390x844 where the test allows:
  `cd /tmp/vk/build/wt/<ID> && /tmp/vk/build/bin/brun.sh <ID> python3 -m pytest -q tools/explore/theme/test_<yours>.py`
- **Ticket.** brun.sh gives you a number at once, writes the ask to `locks/tickets.tsv` before any wait, and tells you who is in front and
  the expected wait. Service is in the order of asking; integrator gates go first. `brun.sh --status` shows the queue.
- **Frugal.** A run stops at the first failing test (brun.sh adds `-x` through `PYTEST_ADDOPTS`). The whole picture in one run:
  `brun.sh --all <ID> <command>`. Only the tests that failed in your last red run: `brun.sh --failed <ID>` (same command, same folder; or
  `brun.sh --failed <ID> <command>`). A script that runs several pytest commands: chain them with `&&`, or read `BRUN_FAILFAST`.
- **Budget: 3 browser runs per id**, today's runs counted (`locks/browser-runs.tsv` before the switch, `locks/ticket-runs.tsv` after). A further
  ask is refused, exit 75, nothing runs, unless the coordinator has written a grant: a file `/tmp/vk/build/grants/<ID>`, one line per extra run
  saying who granted it and why (a line that starts with a number grants that many). `brun.sh --budget <ID>` says what is left. Refused? Do not
  work round it: one line to the coordinator saying what the run would prove that the headless harness cannot.
- brun.sh takes `locks/browser.lock` (flock), runs under `timeout 600`, logs to `/tmp/vk/build/<ID>/runs/`. Exit 124 = timeout =
  **failure, not a retry**. Who holds the lock: `cat /tmp/vk/build/locks/browser.holder`.
- Since 20:49Z the command a ticket starts runs at niceness -10, ahead of all other work on the machine (it was 10, behind it); `locks/priority` holds another value. Run your own no-browser work under `nice`.
- No-browser checks need no lock but run under nice. Tier A in one command, and it is **one** run however many browser steps it has:
  `/tmp/vk/build/bin/gate.sh A /tmp/vk/build/wt/<ID> [tools/explore/theme/test_<yours>.py]`
  (node --check on changed .js, py_compile on changed .py, test_pilot_static.py, test_gridnav_core.mjs, then under one ticket:
  `test_pilot_gridoff.py` and `test_pilot_events.py` once they exist in your tree, then your test; after the first red browser step the rest
  are skipped, `BRUN_ALL=1` runs them all). Preview without running anything: `GATE_DRY=1 /tmp/vk/build/bin/gate.sh A <tree> [your test]`.
- Never run a full suite, `pytest` on the folder, or `-n`. Never start Chromium outside brun.sh: a `-k` filter does not keep out a test that
  uses a browser fixture (RELAY-1830). brun.sh warns, and logs in `locks/outside.tsv`, when a browser is already running as your run starts.
- Suites take the theme from their own folder; from elsewhere set `PILOT_THEME=<tree>/tools/explore/theme`
  (perf: `HWY_THEME`, parity: `HWY_PILOT_THEME`, arrival lane copy: `THEME=... ARRIVAL_TREE=`).

## Finishing
1. Rebase onto the newest `base/<n>` (`git -C /tmp/vk/build/wt/<WP> tag -l 'base/*'`), re-run tier A.
2. Write `/tmp/vk/build/<WP>/READY`: branch sha, files changed, test command, result, hunks wanted.
3. `/tmp/vk/build/bin/enqueue.sh <WP> "one-line note"` - appends to `/tmp/vk/build/QUEUE.tsv` (append only; never edit it by hand).
   Refuses without READY, with uncommitted tracked changes, or when not on the newest base.
4. WP09 squashes to one commit per package on `train/<n>` and runs `gate.sh B|C`. A red package is dropped and sent back.

## Push guard
`/home/claude/cosmic/.git/hooks/pre-push` (local, shared by every worktree) refuses any push unless
`COSMIC_PUSH_HOLDER` equals the first word of `/tmp/vk/build/PUSH.lock` (now `WP01`). It also refuses force (non-fast-forward)
pushes and branch deletions. The holder pushes with `COSMIC_PUSH_HOLDER=WP01 git push ...` and logs `PUSH-LOG.md`.
Source of the hook: `/tmp/vk/build/bin/pre-push.hook`.

## Integrators
- `gate.sh B|C <tree>` takes one gate ticket for all its suites (`brun.sh --gate`): in front of builders' tickets, who wait until it ends; a
  second gate queues behind the first. Your own gate script: put `brun.sh --gate <ID>` in front of it, or leave it as it is: a ticket also
  gives way to `locks/GATE` and to anything that waits on `locks/browser.lock` itself (gate2.sh). Logs to `/tmp/vk/build/gate/<label>/`
  (`GATE_LABEL=train-3` etc.). B = all-tree static + gridoff + events + sheet + declutter + drawcalls + owner-rules test (`test_highway_rules.py`, R1-R21,
  run without -x so every rule reports) + tests of changed modules (pilot-X.js -> test_pilot_X.py). C = B + Highway set
  (flyhere horizon lines3d graph zoomout hyperjump compass offline arrival perf[HWY_PERF_STRICT=0] parity). Files not yet in the tree are skipped.
  `GATE_DRY=1` lists the steps without taking GATE. Tier lists live at the top of the suite section in gate.sh (A_COMMON, B_COMMON).
- Known red on base/1 (1c84d43), measured 16:00Z: `test_pilot_declutter.py::test_contrast_at_rest_and_in_sheet[sat]` -
  `span.p-darkfx-cap` ("Moving dashes are decora...") 1.2:1 over bright imagery (needs 4.5). WP01's gate on 5167a01 (addendum 4
  default) had declutter green (21 passed), so expect it to clear once base/2 includes 5167a01. Builders on base/1 who see only this
  failure in declutter: not your fault; say so in READY.
- Also red on 5167a01 in WP01's gate 2 (see /tmp/vk/build/gate/2/): parity 6 failed (non-strict), perf 1 failed (HWY_PERF_STRICT=0), test_ide 1 failed then green on re-run.
- A killed gate leaves nothing to clear: its ticket dies with it, and a `locks/GATE` whose pid is gone is ignored (one with no pid: after 90 minutes).
- Coordinator's switches: `rm locks/GATES-FIRST` (gates wait their turn like everyone); `echo <n> > locks/budget`; `date -u +%FT%TZ > locks/budget.from`
  (count runs from now). Tools and their self-test: `bin/slot-switch.sh show`, `bin/slot-selftest.sh` (sleep commands, a scratch folder).

## Suite timings (one run each; seconds inside pytest, add ~3 s start-up; wall time in the queue is extra)
Sources: WP08 runs on base/1 via brun.sh (W), WP01 gate 2 on 5167a01 (G), builder runs in locks/browser-runs.tsv (L).

| Suite | Tests | Seconds | Source | Tier |
|---|---|---|---|---|
| test_pilot_static.py (no browser) | 87 | 1 | W | A |
| test_gridnav_core.mjs (no browser) | 26 checks | <1 | W | A |
| test_pilot_sheet.py | 14 | 38-40 | W, G | B |
| test_pilot_declutter.py | 21 | 161-163 | W, G | B |
| test_highway_rules.py | R1-R21 | ~250 | L (WP10) | B |
| test_pilot_flyhere.py | 6 | 36 | W, G | C |
| test_pilot_horizon.py | 9 | 12 | G | C |
| test_pilot_lines3d.py | 8 | 11-21 | G, L | C |
| test_pilot_graph.py | 8 | 1 | G | C |
| test_pilot_zoomout.py + test_pilot_hyperjump.py | 15 | 102 (hyperjump alone 44-54) | G, L | C |
| test_pilot_compass.py | 4 | 11 | G | C |
| test_pilot_offline.py | 6 | 16 | G | C |
| test_pilot_arrival.py (lane copy) | 9 | 28 | G | C |
| test_pilot_hwy_perf.py (HWY_PERF_STRICT=0) | 6-7 | 34-63 | G, L | C |
| test_gridnav_parity.py | 23 | 25 | G | C |
| test_pilot_gridoff / events / drawcalls | - | not yet in any tree | - | A / A / B |

Totals: tier A about 5 s plus your own test. Tier B about 8 min of browser time plus changed-module tests.
Tier C about 12 min of browser time. The other suites (bng, dark, darkfx, hud, stick, ...) were not timed, to keep the slot free:
every brun.sh run is logged with its seconds in `/tmp/vk/build/locks/browser-runs.tsv`, so read times there.
Observed queue: at 16:00-16:20Z, with ~12 builders, a brun.sh call waited 5-10 minutes for the slot. Plan for it.

## Added by the coordinator, 19:59Z
- A check that asks "what is drawn at this height with these layers" is written on A2's headless harness first: the page's own code in node with a recording canvas, no browser, no slot, about a second (`node /tmp/vk/build/A2/headless/run.mjs`; how-to in reports/A2-work/README.md). A browser run is for what the harness cannot prove: pixels, layout, real touch, timing, tiles.
- A request to the owner is written in plain words, complete in itself: what the thing is, what changes if he says yes, what he has to do, and what is recommended (owner addendum 25). He is not waited for on anything that can be undone (addendum 26).
- After a restart of the session, before you ask for the slot again look at `brun.sh --status`: your earlier ask may still be waiting or may have run.
- One command before READY and before every merge (L01, 20:05Z): `/tmp/vk/build/wt/L01/tools/explore/theme/ci.sh /tmp/vk/build/wt/<ID>` runs every check that needs no browser, in about 70 seconds, and prints one line per broken check (job | test | file:line | owning lane). Expected failures, where the package that builds a rule has not landed, are listed apart. Exit 0 is green; `QA_STRICT=1` makes expected failures fail too. A tree that is red on it does not ask for the browser slot.
- Merging in the shared cosmic clone (A1's finding, 20:11Z): git's recorded-resolution cache (rerere) is shared by every worktree, so a merge can silently replay a resolution another agent recorded for the same files. Merge with it off, `git -c rerere.enabled=false merge ...` (and the same for cherry-pick and rebase), and read every conflict yourself.
- Order matters when a rule stops being "expected": the package that makes a rule live and the change that satisfies it are merged as one step (WP12B and the place tour's one word, 20:11Z), and ci.sh runs after every merge.
- A wrapper's exit code is not a result (N2's correction, 20:21Z): a script whose last command is an echo exits 0 on a red run. End a wrapper with the test's own exit code (`rc=$?; ...; exit $rc`), and report the summary line of the log ("11 passed, 1 failed"), never "exit 0". The coordinator reads the log's own line before it calls a run green.

## Added by C1 (order VACCINE-5), 21:47Z
- Every finding filed in Neural (a report's finding, a review's finding, a FINDING note or relay) ends with one of two lines: `vaccine filed: <name>` (the CVAA vaccine that now catches it, with its pull request or commit, for example `vaccine filed: self-grading-check (cvaa#7)`) or `not a vaccine: <reason>` (why no data-only check of a tree can hold it: a one-off, a judgement, only a browser can see it). A finding with neither line is not finished. The same word applies in ci.sh: once C1's hunk is in (/tmp/vk/build/C1/HUNKS), vaccines run on every tree at a pinned CVAA commit.
- No badges, streaks, points, rewards, praise toasts or anything built to pull a person back, anywhere in the product (owner addendum 38). Professional, plain words.
- Tone (owner addendum 39): neutral, national-infrastructure and government level; plain facts, sources and dates; no streaks, game devices, hype, playful wording or emoji in the product.
- Considered play of skill and understanding, in the manner of Explore Code's chess, is welcome (owner addendum 40); reward devices are not.

## Added by L01b (ci.sh), 23:0xZ
- ci.sh changed at 22:45:54Z (pkg/L01 0e0dd20; same path). It now also runs CVAA's vaccines, pinned at CVAA 1278b447a7e6 (the fold of CVAA pull requests 6 to 10), and its last line reads "ci.sh with cvaa: GREEN|RED|COULD NOT RUN". The vaccine baseline (tools/explore/theme/ci_cvaa_baseline.tsv) was measured on train/4-pre 62cdb35. **A tree still on base/3 goes RED on self-grading-check ("37 findings, baseline 34"). Lanes on base/3 run `CI_CVAA=0 .../ci.sh <tree>` until they are on a newer base** (coordinator's ruling, 22:5xZ). The baseline stays at 34.
- Also new: the caller's PYTEST_ADDOPTS is ignored (brun.sh's -x no longer turns a half-run sweep green), and a sweep that pytest stopped early is BROKEN. `--trial` queues on locks/ci.lock. The queue wait has a limit, CI_LOCK_WAIT (default 3600 s); past it ci.sh exits 2, could not run, never a pass. headless/reviews/*.mjs run by default.
- Since 23:18:21Z the ci.sh queue has priorities (pkg/L01 974c8cf): `CI_PRIORITY=1` the release gate (Z1), `2` the train candidate's head (I3), `3` a package on its way to READY, `4` everyone else (the default). Nothing skips the lock.
- Preservation (owner, 23:22, via ChatGPT's letter, reports/CHATGPT-3.md): no established feature is removed or materially degraded without the owner's explicit authorisation and a documented side-by-side comparison. Every release states what it inherited, improved, changed or removed, whether the original visual experience is preserved, and where the evidence and the way back are. A replacement ships with or before the removal of what it replaces. Tests are never changed to expect a degraded behaviour.
- Testing (owner, 23:28): pictures, touch and layout are tested in headless mobile browsers (Playwright Chromium phone profile 390x844 with touch, and WebKit), locally through the queue and on GitHub Actions; the Node harness alone is not evidence for them.

## Added by I4 (order GRIDATLAS-SCHOOL, owner addendum 53), 23:47Z
- Before making anything, every lane reads school/GRIDATLAS-WAY.md: Drone View's contract in the shape of GridAtlas's AGENTS.md (what to do before changing anything, twelve numbered rules each with the check behind it, and the checklist before handing over). The lessons behind it are listed in school/README.md. Breaking a rule there counts as breaking a build rule here; where the two differ, the stricter one holds.
- Above all: nothing the owner has is lost without his say-so (rule 1). Nothing changes live without a commit (rule 5). A package that removes or empties a visible feature says so in its READY, with the ruling that allows it.

## Pointer rule (01:30Z 7 Dec, coordinator, from H1 pass 9)
The Drone View pointer (tools/explore/theme/pilot-live.json) never moves to a generation with an open red unless the coordinator records a ruling in ops/LIVE-LOG.md naming the red, the reason, and the picture it was judged on (IG5's GitHub sheet, which has real satellite, not a sandbox picture). A preview may carry a named red; live may not, without that ruling.

## Messaging after the cap (01:25Z)
Agents cannot message the coordinator until the owner writes again. Report with neural.py note and READY files; requests to push or merge go in /tmp/vk/build/<ID>/PUSH-ME or MERGE-ME (one line: branch and sha, or PR number). The coordinator reads them at every check-in.
