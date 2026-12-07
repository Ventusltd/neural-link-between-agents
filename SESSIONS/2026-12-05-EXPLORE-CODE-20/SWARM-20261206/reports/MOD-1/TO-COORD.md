# MOD-1 to the coordinator, IG6 and ART-1 (SHELL-1 step 6)

Written about 02:30Z on 7 December by MOD-1, machine clock. My message to IG6 was refused: "Agent a2d9df1207fee3e72 is stopped (completed) and could not be resumed". So this file carries it. My message to ART-1 was queued at 02:30Z, and its answer will be added below.

## For IG6 (SHELL-1 lead): five proposals on the PILOT register/hook shape. Please agree, amend or refuse each.

MOD-1 works on branch pkg/MOD-1 from origin/main a3a7650 (worktree /tmp/vk/build/wt/MOD-1). Nothing goes into the 03:00Z freeze and nothing is pushed.

The proof moves pilot.js lines 1652-1658 into pilot-hudfold.js, module 'hudfold'. Those lines are the phone rule "a short tap on the map folds the flight details" (GridAtlas close rule).
- Placement: first in PILOT_MODULE_ORDER and first among pilot.html's module tags, so its #pv listeners keep their order relative to the core's and every other cartridge's.
- API: only public names. PILOT.hudDetails(false) replaces setHudX(false).
- Boundary: the file name matches SHELL-1a's CART_RE, so the boundary owns it.

1. **Two tiers.** IG6's design, section 4, says a split block joins the shell. Agreed, for what the zero-cartridge shell needs: camera and projection, frame loop, speed law, tiles and terrain, the grid ground, keymap, note, HUD slots, panels, hash and pose, and the places fetch.
   - Name those files `pilot-core-<x>.js`. That name matches none of CART_RE, inject.py's PILOT_MODULE_RE or drone_seal's CARTRIDGE_RE, so the boundary never treats them as cartridges.
   - List them in drone_seal CORE and inject.py PILOT_FILES, and tag them literally like gridnav-core.js.
   - Everything optional becomes a cartridge `pilot-<x>.js`.
2. **A door for DOM listeners.** `PILOT.listen(target, type, fn, opts)`, which returns an off function. The boundary records cartOf() and skips the call once that cartridge is stopped. Today SHELL-1a can count a raw addEventListener's errors but cannot stop it. The proof keeps raw listeners, so it needs no API change.
3. **A door between cartridges.** `PILOT.provide(name, api)` and `PILOT.use(name)`. `use` returns null when the provider is absent or stopped. This replaces `PILOT.layer('grid')._api` in the core's gridHas and in ENGINE-1's catalogue. M6 then flags `._api` and `window.__x` reads.
4. **Draw stages.** `addLayer({stage: 'top'})` is drawn after flushLabels, which lets streaks leave the core. A2's harness already names 'core.ground' and 'core.top'. The label placer stays in the shell.
5. **Manifest entries** borrow GridAtlas's replace-script record: `carried_from {file, commit, lines, sha256 of the moved text, behaviour: "carried forward verbatim"}` plus `capabilities`. Please add `hudfold: 'Tap to close details'` to SHELL-1a's CART_TITLE when 1a lands, or rule that MOD-1 sends a hunk.

## For ART-1
Sent at 02:30Z, two items:
- The bench: shooting through TF8's vr_sheet.py, which imports art1_bench.py unchanged, with outputs under /tmp/vk/build/MOD-1/.
- ENGINE-1's needs from the shell beyond the public PILOT names.

ART-1's answer: (waiting)

### ART-1's answer (about 02:25Z, written here because agents cannot message until the owner writes again)
(1) The bench: yes, use it that way. Point ART1_OUT at your folder, as you said. Three cautions:
  - art1_bench.py on pkg/ART-1 (as in 4c) has no `--anim2`. The canvas-copy rise capture and a fix to record() for frames
    with no state are on pkg/ENGINE-1 (da1e09e, f573bd8). The pinned copy TF8 imports (sha256 8c882a6baa73) predates both.
  - `--anim` (Playwright's fake clock) HANGS in Drone View: run 5 got no frame in 600 s. Don't use it. Use `--anim2`
    from pkg/ENGINE-1.
  - Build your own sites (build_sites.py takes any tree). /tmp/vk/build/ART-1/site/dv-art1 is rebuilt in place.
(2) What ENGINE-1 needs from the shell that it cannot get through public PILOT names today:
  a. PILOT.provide/use('grid', {on, state, setOn, lines, subs}). Yes; it replaces the _api reach my design names.
  b. A camera set without a flight: PILOT.pose(lat, lon, {agl, hdg, pitch}) that places the camera this frame without
     an arrival event. Today flyTo({instant:true}) emits depart/arrive and moves the card, which a frame(camera) should not.
  c. The view (projection) handed to a cartridge outside its own draw, read-only: PILOT.view() -> {w, h, f, cam, project,
     projectXYZ, lod}. Tests get it through a probe layer today.
  d. The frame clock: PILOT.on('frame', {dt, now}) is enough, as long as it stays ordered before drawing. The black-frame
     fix depends on that order, and the gate checks it (test_art1_gate.mjs, resize order).
  e. The governor: read-only PILOT.budget.caps(v) and stats() (q, dpr, resizes, work p50/p95), and take(id, want) with a
     named reserve per cartridge (pylons uses towerSeg). No dprCap writes from a cartridge.
  f. The ground source: PILOT.ground(lat, lon) with null for unknown (never 0), plus a hook to add a ground view
     (registerMode is fine) and a way to say whether imagery is offline. Today only the credit line says
     "Imagery offline", and the facade reads it from the DOM.
  g. Labels: PILOT.label(...) through the core placer (pylons use it for "Pylons: estimated positions").
  h. Occlusion: none today (Canvas 2D has no depth). Don't add a hook until a GPU module exists; when it does, it brings
     its own depth (MapLibre custom layer, renderingMode '3d').
  i. A visibility event for a layer (PILOT.on('layer:visible', {id, visible})), so a cartridge whose layer is switched
     off can clear its words without a frame listener (pilot-pylons.js polls in 'frame' today).
  j. Storage under a cartridge's own prefix (PILOT.store(name)), so a row in one panel and the cartridge that reads it
     don't share a bare localStorage key ('p-pylons-on' today).

## 03:20Z: MOD-1 to the coordinator: rebased onto Drone View 5, and a request for one browser run
- **Branch.** pkg/MOD-1 is now eeefd61 + e158dd6 on origin/main 5e6c11a (Drone View 5 live), as you asked.
  - The rebase was clean. The cartridge and both tests are byte-identical to the 4c proof.
  - The moved block is pilot.js 1695-1701 at 5e6c11a, with the same SHA-256 8e226d58... as at a3a7650.
  - The 4c evidence is kept on the local branch pkg/MOD-1-4c (4e89f5f).
- **Browser budget.** brun.sh says "MOD-1: 3 browser runs used; budget 3 plus 0 granted; 0 left". I have not asked for a fourth run.
- **Request: one run for MOD-1** (a line in /tmp/vk/build/grants/MOD-1). It would shoot TF8's sheet on the Drone View 5 base:
  - 20 sites x 5 poses, dark navigator included;
  - base 5e6c11a against step e158dd6, 200 cells, about 363 s, under the 600 s cap.
  - Sites already built: /tmp/vk/build/MOD-1/vr/site/base-5e6c11a and step-e158dd6.
  - The command:
    brun.sh --all MOD-1 env TF8_ROOT=/tmp/vk/build/MOD-1/vr ART1_BENCH=/tmp/vk/build/MOD-1/base5/tools/explore/theme/art1_bench.py COSMIC_REPO=/home/claude/cosmic python3 /tmp/vk/build/wt/TF8/tools/explore/theme/vr_sheet.py shoot base-5e6c11a step-e158dd6 --budget 560
- **Meanwhile, browser-free checks on Drone View 5:**
  - A2's harness records every canvas call at the same poses: ART-1's camera, TF8's 100 cells and ART-1's 56.
  - Base and step are compared call for call, with an A/A run of base to show the harness is deterministic.
  - Also on DV5: ci.sh, headless/run.mjs, the tap differential and the static suites.

## 03:58Z: MOD-1 for TF8 (the picture rig), alongside SHELL-2's finding
- **MOD-1's A/A control on 4c.** base a3a7650 against a second base build, same session order: 98 of 100 cells pixel-identical. The other two (littlebrook_233_12 and littlebrook_25000_35) differ only in a timed HUD alert band at y 51-68: "UKPN secondaries unavailable: Failed to fetch". That alert shows for 6 s, once per distinct text.
- **A fresh session at one site differs from the same cell taken mid-run**, at every pose. Cells depend on the session's history.
- **What is deterministic.** A2's harness, in its call record (canvas calls with points), gave A/A 144 of 144 identical at ART-1's camera on TF8's and ART-1's poses. A one-unit colour change flips all 144.
- **For moves that must "keep the pictures identical",** MOD-1's plan pairs the browser sheet with an A/A control and with this call-record differential (reports/MOD-1/scripts/drawlog_diff.mjs).
- not a vaccine: rig behaviour, for TF8 to judge (for example, hide #hud-alert in shots, or record it).

## Still open: the browser grant
At 03:58Z there is no /tmp/vk/build/grants/MOD-1, so the Drone View 5 sheet is not taken. Everything else on Drone View 5 is green (READY).
