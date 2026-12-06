# Scope: lane POLISH (4 packages)

Written 2026-12-06 about 15:30 London by a scope writer. Read only; nothing built, nothing committed.
All paths are under the integration tree `/tmp/vk/hwy/wt/tools/explore/theme/` (branch hwy-integration) unless a full path is given.

## Goal

Finish the Drone View polish that round 3 held back, so the first thing 220 testers see is calm, plainly worded and honest:

1. Land the five round-3 fixes that were waiting for a visual check (DESKTOP, SUBS-CHIPS, GO, VIEW, PERF).
2. Remove jargon (AMSL / AGL) and give the dark layer one name, changing text and tests together.
3. Land the hand-off buttons ("Open in GridAtlas (2D)"), the provenance keys on node cards, and idle pacing.
4. Link Drone View from the Explore Code main page and llms.txt, and add one guard test so new Highway controls never become permanent buttons.

## Current state

### Verified in this session (by command or by reading the file)

- Round-3 lead commit 3d674be applied 9 lanes and skipped these five; reasons are in `/tmp/vk/ui3/lead/SUMMARY.md`.
- `git apply --check` against the integration tree as it stands now (31af584 plus uncommitted folds):
  - DESKTOP `fix.diff`: applies. Files: pilot-sheet.css, pilot-stick.css.
  - SUBS-CHIPS `fix.diff`: applies. Files: pilot-sheet.css, pilot-sheet.js (+43 lines).
  - GO `fix.diff`: applies. Files: pilot.js, pilot-goto.js.
  - VIEW `fix.diff`: applies. Files: pilot-dark.js, pilot-sheet.js.
  - PERF `fix.diff`: the pilot-ticker.js hunk is fine; the **pilot.html hunk does NOT apply** (the head line changed). It is one line and must be redone by hand.
  - PILOTFUSE `pilotfuse.diff` (832 lines, 15 files): applies.
  - EXPLORE `core-pace.diff`, `inject.diff`, `pilot-html.diff`: all apply.
- Jargon is still in place: `pilot.js:398` (`'AGL' : 'ALT'`), `pilot.js:401` (`m AMSL · you N m AMSL`). Tests that pin it: `test_pilot_hud.py:254,257` and `test_pilot_fullscreen.py:155`.
- The dark layer still has three names: "DARK GRID ..." (`pilot-dark.js:200,228,273,305,412,413,436`), "Dark Pilot: ..." (`pilot-darkfx.js:209,225,284,390`), "Dark grid" (sheet heading, `pilot-sheet.js:64`). Tests that pin "DARK GRID": `test_pilot_dark.py:230`, `test_pilot_declutter.py:48`. ARRIVAL (folded) adds a fourth word, "Highway" (`pilot-arrival.js:27,225`).
- PILOTFUSE's button text is `'Open in GridAtlas 2D'` (`/tmp/vk/hwy/PILOTFUSE/pilot-fuse.js:231`). Lead decision 6 and the contract wording say **"Open in GridAtlas (2D)"**. They do not match.
- Folded Highway modules that add buttons: `pilot-hyperjump.js:280-282` (a previous / next pill outside any sheet), `pilot-arrival.js:41-42` (Now / Skip, countdown only) and `:223` (view choice inside VIEW), `pilot-zoomout.js:240` (a sheet row), `pilot-offline.js:286-291,346` (panel plus a sheet row).
- The Explore Code main page has no link to Drone View; only `more.html` does (`/tmp/vk/ui3/LIVE/FINDINGS.md` item 1; hub card at `/home/claude/cosmic/tools/explore/extras.py:298`). The main page nav is written at `/home/claude/cosmic/tools/explore/build.py:3328` and llms.txt near `build.py:3600`. `extras.py:786-799` `link_index` appends an "Explore more" line to llms.txt that says "Pilot", not "Drone View".
- EXPLORE's `pilot_api.py:193-199` adds its own marked "Drone View (Grid Highway) for agents" block to llms.txt, pointing at `pilot/llms-pilot.txt`.

### Assumed (not checked here)

- That the five fixes look right on screen. Nobody has taken a screenshot of any of them. This is the whole reason they were held.
- PILOTFUSE "9 tests pass" and EXPLORE's pacing figures (about 40% of frames skipped at rest, fps reading stays 60) are the lanes' own reports from before the later folds.
- PERF's claim that the preload is reused and not fetched twice (the round-3 lead doubted it).
- That hiding the HYPERJUMP pill when pilot-jump loads (JUMPUI's CSS) will be in the tree; JUMPUI is not READY (3 test failures).
- That no other scope lane also claims the folds of PILOTFUSE or EXPLORE. If a FUSE or API lane owns them, POLISH-3 shrinks to the visible parts only (see its note).

## File ownership

These files are touched by many lanes (DARKSCADA, JUMPUI, PILOTFUSE, EXPLORE, ARRIVAL): `pilot.js`, `pilot.html`, `inject.py`, `pilot-sheet.js`, `pilot-sheet.css`, `test_pilot_static.py`.
**Single owner: the cosmic integrator.** POLISH builders never edit them in the integration tree. Each builder works in its own worktree copy under `/tmp/vk/scope/build/POLISH-<n>/wt` and hands the integrator one diff plus screenshots. Inside the lane, each shared file has one POLISH package:

| File | POLISH package |
|---|---|
| pilot-sheet.js, pilot-sheet.css, pilot-stick.css, pilot-ticker.js, pilot.html (preload line only) | POLISH-1 |
| pilot.js (HUD text and tour.card hunk), pilot-goto.js, pilot-dark.js, pilot-darkfx.js, pilot-lightning.js, pilot-arrival.js (label text only), test_pilot_hud.py, test_pilot_fullscreen.py, test_pilot_dark.py, test_pilot_declutter.py (name map line 48 only) | POLISH-2 |
| pilot-fuse.js, test_pilot_fuse.py, pilot-provenance.js/.css, pilot-pace.js, test_pilot_explore.py | POLISH-3 |
| /home/claude/cosmic/tools/explore/build.py (nav and llms lines only), extras.py (`link_index` text only), new test_pilot_v2_guard.py | POLISH-4 |

Sheet wording changes that POLISH-2 needs in pilot-sheet.js are listed in POLISH-2 and typed in by POLISH-1, so the file has one editor.

## Work packages

### POLISH-1: Land the layout, chips and first-load fixes with a visual check

- Files owned: pilot-sheet.css, pilot-stick.css, pilot-sheet.js, pilot-ticker.js; one line of pilot.html (delivered to the integrator).
- Inputs: `/tmp/vk/ui3/DESKTOP/fix.diff`, `/tmp/vk/ui3/SUBS-CHIPS/fix.diff`, `/tmp/vk/ui3/VIEW/fix.diff` (pilot-sheet.js hunk only), `/tmp/vk/ui3/PERF/fix.diff`, and each lane's FINDINGS.md. Before shots: `/tmp/vk/ui2/shots/push2-1366x768.png` and `-sheet.png`.
- Steps:
  1. Apply DESKTOP. Screenshot 1366x768 and 1280x600 with each of the five sheets open. The right cluster must stay at the right edge; the sheet sits above it.
  2. Apply SUBS-CHIPS. Screenshot SUBS at 390x844 and 1366x768. Chips must be 44 px targets and must not push "Find substations" off a 390x844 screen. Decide the open point in its FINDINGS: a chip tap with no search yet only sets the filter. Keep that; add the hint "applies to the next search" under the row.
  3. Apply the VIEW sheet hunk (MutationObserver to `syncDisplay`). Read `syncDisplay` first and confirm it writes only `aria-checked` on the switches and never a body class. If it does write a body class, guard with a re-entry flag. Disconnect the observer when the sheet closes.
  4. PERF: apply the ticker hunk. Redo the preload line by hand in pilot.html head: `<link rel="preload" href="places.json" as="fetch" crossorigin>`. Check in Playwright that places.json is requested exactly once; if twice, match `pilot.js`'s fetch mode or drop the preload and say so.
  5. Type in the sheet wording from POLISH-2's list (headings and the REPD hint).
- Acceptance:
  - `test_pilot_stick.py`, `test_pilot_sheet.py`, `test_pilot_sheet_display.py`, `test_pilot_ticker.py`, `test_pilot_static.py`, `test_pilot_declutter.py` pass on the builder's tree (one file at a time; the machine is loaded).
  - New assertions: sheet open at 1366x768 leaves the cluster's right edge within 24 px of the viewport edge; with the VIEW sheet open, pressing I flips the matching switch's `aria-checked` within 200 ms and the page stays responsive (no observer loop: fewer than 5 `syncDisplay` calls per key press); places.json fetched once.
  - Eight screenshots saved under `/tmp/vk/scope/build/POLISH-1/shots/` (before and after, phone and desktop).
- Dependencies: integrator has folded DARKSCADA and JUMPUI into pilot-sheet.js first, or the builder rebases the diff after they land. Not blocked by POLISH-2.
- Risk: medium. Short desktop windows (under about 330 px) make the sheet very short (it still scrolls). Preload double fetch. Observer loop.

### POLISH-2: Plain words: heights, one name for the dark layer, small text fixes

- Files owned: pilot.js (lines 398-401 and the `PILOT.tour.card` hunk), pilot-goto.js, pilot-dark.js, pilot-darkfx.js, pilot-lightning.js, pilot-arrival.js (label strings), test_pilot_hud.py, test_pilot_fullscreen.py, test_pilot_dark.py, test_pilot_declutter.py line 48.
- Inputs: `/tmp/vk/ui3/WORDING/FINDINGS.md` items 1, 2, 5, 7, 8; `/tmp/vk/ui3/GO/fix.diff` and FINDINGS items 1-3, 6; `/tmp/vk/ui3/VIEW/fix.diff` (pilot-dark.js hunk).
- Steps:
  1. Heights. HUD label stays short: `ALT` when the ground is unknown, `HEIGHT` when it is known (replaces `AGL`). The ground row reads `ground N m above sea level · you N m above sea level`; unknown stays `unknown (terrain not loaded)`. Change `test_pilot_hud.py:254,257` and `test_pilot_fullscreen.py:155` in the same diff to assert "above sea level" and "HEIGHT". Check the glass strip does not grow wider at 390 px (screenshot).
  2. One name. Recommended: the owner's own words, **"Grid Highway"**, for the default view everywhere a person can read it. The pure-dark choice in VIEW is "Grid Highway, dark ground". Layer titles become sentence case: "Grid Highway: ground", "Grid Highway: voltage glow", "Grid Highway: asset halos", "Grid Highway: focus", "Grid Highway: night sky (decorative)", "Grid Highway: line glow and decorative moving dots (not measured power flow)", and so on, keeping every honesty clause already there. Remove "DARK GRID" and "Dark Pilot" from visible text and aria labels. Code comments, module ids, layer ids, CSS classes and hash keys (`#dark=`) stay as they are. Update `test_pilot_dark.py:230` and the name map at `test_pilot_declutter.py:48` together.
  3. Sheet strings for POLISH-1 to type in: heading "Dark grid" becomes "Grid Highway"; GRID row hint gains "REPD (the Renewable Energy Planning Database)"; first "UKPN" in SUBS reads "UK Power Networks (UKPN) secondaries".
  4. GO: apply both hunks (Card button brings back the place card; overview opener refreshed). Add "Where am I": when terrain is not loaded say "height above ground unknown", never a number. Tap chip: unknown distance reads "unknown", never "0 m".
  5. Goto error: replace the raw `e.message` with "Search failed: place search is unavailable. Try a postcode or coordinate."
  6. Lightning: replace the two em dashes with a colon.
  7. VIEW: apply the pilot-dark.js hunk (FX chip state after a tap).
- Acceptance: `test_pilot_hud.py`, `test_pilot_fullscreen.py`, `test_pilot_dark.py`, `test_pilot_darkfx.py`, `test_pilot_goto.py` (if present), `test_pilot_declutter.py` pass. `grep -n "AMSL\|\bAGL\b\|DARK GRID\|Dark Pilot" pilot*.js` shows hits only in comments, constants or ids. New test: tap FX, `aria-pressed` flips in the same tick; H after a GO TO card shows the place card.
- Dependencies: the name needs the owner's yes (see below). If no answer, build with "Grid Highway". DARKSCADA's pilot-highway.js must use the same name when folded; send its builder the string list.
- Risk: low to medium. Tests in other files may assert old strings; grep `test_pilot_*.py` for each old string before finishing. "HEIGHT" is longer than "AGL" on a 320 px screen.

### POLISH-3: Hand-off buttons, provenance keys on cards, idle pacing

- Files owned: pilot-fuse.js, test_pilot_fuse.py, pilot-provenance.js, pilot-provenance.css, pilot-pace.js, test_pilot_explore.py. Hunks in pilot.js, pilot.html, inject.py, pilot-sheet.css, pilot-grid/ukpn/repd/nav/opening/subfind.js and test_ide/static/subfind are delivered as diffs to the integrator.
- Inputs: `/tmp/vk/hwy/PILOTFUSE/{pilotfuse.diff,READY,pilot-fuse.js,test_pilot_fuse.py}`; `/tmp/vk/hwy/EXPLORE/{INTEGRATE.md,TECHNIQUES.md,apply_explore.py,*.diff,pilot-*.js,pilot_api.py,test_pilot_explore.py}`; `/tmp/vk/hwy/LEAD-DECISIONS.md` item 6; `/tmp/vk/hwy/STAR/STAR-VIEW.md` (cards no taller than 35% of the screen, never over the crosshair).
- Steps:
  1. Button label: change `TXT` at pilot-fuse.js:231 to "Open in GridAtlas (2D)" and fix the header comment and test strings. Confirm the URL carries only latitude, longitude and zoom until the owner merges the GridAtlas preview. Make `gridatlas.handoff()` delegate to `PILOT.fuse.gridatlasURL()` (lead note).
  2. Placement: the button appears only inside the GO sheet and inside a node card. Never at rest. Phone and desktop screenshots of both.
  3. Provenance key line on a substation card: confirm it shows only for a graph substation matched by id or exact name within 150 m; a UKPN or REPD card beside a substation shows no key. A card with the key and the hand-off button must still fit the 35% cap at 390x844; if not, the key line folds behind a "Source" disclosure.
  4. Idle pacing: run `apply_explore.py` on the builder's tree. Check `?pace=0` turns it off; a key, touch or stick input brings full rate back within one frame; the arrival countdown, the ticker scroll and a hyperjump are not slowed (add hold hooks if they are). Record the measured skip rate at rest as measured, not as a promise.
  5. Module order: `fuse` after `subfind`; `provenance`, `pace` after `graph`. Give the integrator the exact order string.
- Acceptance: `test_pilot_fuse.py` (9 tests) and `test_pilot_explore.py` pass on the builder's tree; `test_pilot_static.py` passes with the new modules; rest-state button count unchanged (use POLISH-4's guard if ready, else `test_pilot_declutter.py::test_zones_budget_one_search_no_duplicates`). Screenshots under `/tmp/vk/scope/build/POLISH-3/shots/`.
- Dependencies: pilot.js hunks collide with POLISH-2 (different lines) and with HYPERJUMP/ZOOMOUT core edits already folded; rebase last. If another lane owns the PILOTFUSE or EXPLORE fold, this package keeps only steps 1-3 and the pacing checks in step 4.
- Risk: medium-high. pilotfuse.diff is the largest diff here and also switches the GridAtlas data host and RECEIVER; origin/main 3d7d81d already changed the data host, so that hunk may now be a duplicate or a conflict. Pacing can make flaky tests that wait on frames.

### POLISH-4: Links to Drone View, and a guard for the v2 clean UI rules

- Files owned: `/home/claude/cosmic/tools/explore/build.py` (the nav line near 3328 and the llms.txt writer near 3600 only), `/home/claude/cosmic/tools/explore/extras.py` (`link_index` text only), new `test_pilot_v2_guard.py`, new `V2-RULES.md` beside it (one page).
- Inputs: `/tmp/vk/ui3/LIVE/FINDINGS.md` item 1; `/tmp/vk/hwy/EXPLORE/pilot_api.py:193-230`; `/tmp/vk/ui2/BRIEF.md`; `/tmp/vk/hwy/QA/_v2rules.py` and `test_highway_rules.py` test H8 (reuse, do not rewrite).
- Steps:
  1. Main page: add a "Drone View" link to the nav using the existing probe pattern (`<a data-probe="pilot/index.html" hidden>Drone View</a>`), so it shows only when the page exists.
  2. llms.txt: one line in the main routing index, "Drone View (3D flight over Britain's electricity grid; illustrative public data, not live): pilot/index.html". In `link_index`, "Pilot" becomes "Drone View". Do not duplicate EXPLORE's marked block; if `pilot/llms-pilot.txt` exists the line points to it as the agent guide. Keep llms.txt under its 15k-token budget.
  3. Guard test, phone 390x844 and desktop 1366x768, at rest with the default view: exactly one bottom row with at most 5 buttons named GO, VIEW, SUBS, GRID, MORE; outside the HUD strip, stick cluster, row, ticker and attribution there are no visible buttons. Allowed short-lived exceptions, each with a stated lifetime: the arrival countdown's Now / Skip (only while counting), next / previous node (only after a jump, and only one set). Everything else from ARRIVAL, COMPASS, OFFLINE, ZOOMOUT, JUMPUI, DARKSCADA, PILOTFUSE and LANDMARK must be a row or chip inside a sheet.
  4. Run the guard against the integration tree and report each breach with file and line. Known candidate: the HYPERJUMP pill (`pilot-hyperjump.js:280-282`) if it shows at rest.
  5. Write V2-RULES.md: the rules above in ten lines, for every builder of a new control.
- Acceptance: a local site build shows the link on index.html and the line in llms.txt; running the build twice gives the same bytes; the guard passes on origin/main 3d7d81d at both sizes, and its run on the integration tree is recorded (pass, or a list of breaches handed to the integrator).
- Dependencies: none to start. build.py is outside the theme folder; confirm with the integrator that no other lane edits it.
- Risk: low for links. Medium for the guard: too strict and it blocks every push; keep the exception list in one constant.

## Order

POLISH-4 (guard) and POLISH-2 can start at once. POLISH-1 starts at once and takes POLISH-2's sheet strings. POLISH-3 goes last and rebases on the other three.

## What the owner must do himself

1. Say yes or no to **"Grid Highway"** as the one visible name for the dark default view (replacing "DARK GRID", "Dark Pilot" and "Dark grid").
2. Say yes or no to **"HEIGHT"** with "above sea level" in place of AGL / AMSL in the HUD.
3. Look at the before and after screenshots for the desktop sheet and the SUBS chips, and approve or reject each. These two change what he sees most.
4. Merge or decline GridAtlas draft PRs #168 and #169. Until then the hand-off button sends only a place and zoom to GridAtlas.

## Out of scope

- Folding DARKSCADA, JUMPUI, LINES3D v2, LANDMARK, PARQUET or STAR, and any push to cosmic (integrators only).
- The GridAtlas custom-domain base-path fix and the "Load failed" REPD rows.
- Lazy loading of the 19 scripts and 17 stylesheets, and the 2 MB UKPN download on the first substation search outside its coverage (PERF findings; larger than polish).
- The stick's floating origin, climb rate, and compass tape overlap (FEEL and DESKTOP low items).
- The nested form in the GO sheet and the swapped lat/lon hint (GO items 4, 5).
- Any change to GridAtlas production, `atlas/current.json` or `STATE.md`.

## Honesty notes

- Nothing in this lane has been run in a browser by the scope writer. "Applies" means `git apply --check` only.
- All data shown is illustrative public data, not live. Unknown values stay "unknown", never zero.
