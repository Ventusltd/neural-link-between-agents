# MOD-1 plan: pilot.js as a shell and cartridges (SHELL-1 step 6)

MOD-1, with SHELL-1 (IG6, SHELL-2) and ART-1, 7 December.

- **Base.** cosmic 5e6c11a (Drone View 5, live): pilot.js, 1,739 lines, changed by 42 commits, most often in "HUD + card" (14), flights (9), drawing (9) and start (7).
- **Proof.** pkg/MOD-1 e158dd6. Not pushed.

## 1. The shape

GridAtlas's shape: an immutable shell, and every other part a cartridge pinned by SHA-256.

- **Page.** pilot.html.
- **Loader.** The PILOT bus, the registry and the layer loop. SHELL-1a's boundary lives here.
- **Core.** Only what starts, flies with W and draws the dark navigator grid with no cartridges (SHELL-1b).
  - Split core files are named pilot-core-<x>.js, which no regex takes for a cartridge.
  - They are listed in drone_seal's CORE, so each change to them needs a SHELL-1c record.
- **Cartridge.** pilot-<name>.js, an IIFE.
  - It calls PILOT.module(name, {title}), uses public PILOT names only, and is optional.
  - drone_seal already writes its SHA-256 into each generation manifest.
  - A moved section's entry adds GridAtlas's replace-script fields: carried_from {file, commit, lines, sha256, "carried forward verbatim"}, and capabilities.

## 2. The map (5e6c11a lines)

| Section | What it does | State it owns | Hooks and events | Called by | Goes to |
|---|---|---|---|---|---|
| Prelude, state, origin, helpers, projection, view (1-37, 85-117, 182-200, 344-396) | constants, origin, camLL, projection, layer view | cam, flight, lat0, basis | emits origin | 33 modules | core |
| Tower geometry (39-65) | KV table; lattice and attach (vendored, results unused) | KV | | places | places, moved whole |
| Contract (67-83) | bus, ready, module | bus, mods | emits ready | 36 modules | loader |
| Terrain (119-180) | AWS terrain, groundSource | dems, gsrc | | goto, lidar | core |
| Tiles, satellite ground (202-342, 1049-1135) | tile cache, prefetch, drawSat, litExtent | tiles, gstat | online, visibilitychange | horizon | sat |
| Place build, places layer (398-415, 1137-1171) | routes, substations round a tour place | routes, subs | reads the grid's _api | tour | places |
| Beacon (1172-1184) | marker at the flyTo target | target | | | beacon |
| Flights, steer (417-521, 1392-1404) | flyTo, the arc, stop, steer | flight, steerFn | emits depart, arrive | 20 modules | core |
| FAST (523-554) | hold-to-boost button, F key | boost | emits fast, boost | stick | fast |
| HUD strip, credits, note (556-608, 649-667) | readout, credit line, note | creditReg | | 21 modules | core |
| Cards (609-648) | place card, module card | cardMode | | 7 modules | module card: core; place card: tour |
| HUD slots (669-733) | slots, details, alerts | slots | | 17 modules | core |
| Panel dock (735-794) | panels, tabs | panels | emits panel | 15 modules | core |
| Data (796-914) | fetchAny; GridAtlas hosts, failure box | memo, gaSt | emits data:host, data:fail | 15 modules | fetchAny: core; rest: gadata |
| Hash, pose (916-958) | address keys, #at= | poseOn | pagehide | 13 modules | core |
| Registry, layer loop (960-980, 1266-1277) | addLayer, modes, detail gate | layers, modes | emits mode | 22 modules | loader |
| Ground (982-1048) | sky, the navigator grid, ground views and underlay (TF1) | groundStyle, imgOff | emits ground, resize | view, horizon | core |
| Streaks (1186-1193) | FAST streaks | streaks | | frame | streaks |
| Labels (1194-1264) | one text placer | lq, lstat | | 12 modules | core |
| Law, frame (1279-1390) | speed law, frame loop | LAW | emits frame | stick, inspect | core |
| Keys, Esc (1406-1507) | key registry, back chain | keymap, backQ | hears panel | 12 modules | core; N, P, H: tour |
| Pointer (1509-1581) | tap pick, look, wheel, pinch | down, pinch | emits tap, pick, zoom | hyperjump, zoomout | core |
| Touch, tour (1583-1612) | stickInput, PILOT.tour, card close | stick | | stick, sheet | stickInput: core; rest: tour |
| Debug (1614-1636) | debug(), tile helpers | | | 4 modules, tests | core; tiles part: sat |
| Start, boot (1638-1693, 1702-1739) | #at, hand-off, ?file/#sec/#place, places.json | DATA, idx | emits places | opening, zoomout | start: core; places: tour |
| Tap fold (1694-1701) | folds the details on phones | | #pv pointer | | hudfold (done) |

## 3. Doors

SHELL-2 agreed to these at 02:41Z. Each is additive, like TF1's PILOT.underlay.

- **PILOT.listen(target, type, fn).** The boundary can stop a cartridge's DOM listeners. Today it can only count their errors.
- **PILOT.provide(name, api) and PILOT.use(name).** use returns null when the provider is absent or stopped. This ends the _api reaches (the core's gridHas, ENGINE-1, the harness); M6 then fails on them.
- **addLayer({stage: 'top'}).** Drawn after the labels.
- **view.lineXYZ, view.segXYZ and PILOT.target().** The beacon and places can then draw the same bytes.
- **PILOT.fetch(url, options, kind).** The core's fetchAny, for gadata.

ENGINE-1 also needs (ART-1) a camera set without a flight, a read-only PILOT.view(), governor reads, a layer:visible event and PILOT.store(name). There is no occlusion hook until a GPU module exists.

## 4. Moves, smallest risk first

Each move:
- goes in one train, with a SHELL-1c record;
- keeps TF8's sheet (with the dark navigator column), ART-1's grid and the canvas call records at their poses identical to the base;
- keeps ci.sh and headless/run.mjs green, with nothing loosened;
- has a differential test;
- adds the new file to IG13's manifest.

Tests that read pilot.js text read core and cartridge together.

1. **hudfold** (done). Tests: test_pilot_hudfold.py, headless/test_hudfold.mjs, test_pilot_hud.py.
2. **Doors** (no code moves). Tests: a unit test per door, and SHELL-1a's isolation test extended to listen().
3. **streaks** to pilot-streaks.js (stage top). Test: the 'core.top' calls, equal in a FAST flight with Math.random seeded.
4. **beacon** to pilot-beacon.js. The benches fly with the beacon off, so test its calls after a flyTo with it on, and test_pilot_arrival.py.
5. **gadata** to pilot-gadata.js. Tests: test_pilot_datahost.py, test_pilot_offline.py; requests equal in order with a failing host.
6. **fast** to pilot-fast.js; the boost state stays in the core. Tests: test_pilot_stick.py, test_pilot_hud.py, test_pilot_law.mjs.
7. **places** to pilot-places.js, with the tower geometry moved whole and LICENSE-MANIFEST updated in the same commit (photon rule). Tests: test_pilot_lines3d.py, test_h17_grid_off.mjs, test_stray_line.mjs.
8. **tour** to pilot-tour.js: places.json, pick, the place card, N, P, H. Without it the shell starts at #at, the hand-off or London. Tests: test_pilot_firstscreen.py, test_pilot_offline.py; a start differential for ?file=, #sec= and #place=.
9. **sat** to pilot-sat.js; the fallback becomes the navigator grid. It goes last, being the default view. B06's tile tests need local tiles.
10. **Core splits**, one per train: law, labels, keys, HUD, terrain (IG6's design, section 4).

## 5. The proof and its lessons

pilot.js lines 1695-1701 moved to pilot-hudfold.js, byte for byte, except two names: $('pv') became D.getElementById('pv'), and setHudX(false) became P.hudDetails(false).

**On train 4c (a3a7650), with browser runs:**
- TF8's sheet: 99 of 100 cells pixel-identical, GREEN; the 100th differs only in a timed alert band, as two runs of the base do.
- ART-1's grid: 56 of 56 identical.
- test_pilot_hud.py: the fold passes, as on base.

**On Drone View 5 (no browser run left; one asked for):**
- Canvas call records at those 144 poses: identical. An A/A run matches; a one-unit colour change flips all 144.
- headless/run.mjs: 22 files, 0 failed. ci.sh: GREEN.

- **Keep listener order.** Tests fix budget and need as first and second; my first placement broke one.
- **Prove the carry.** The test puts the private names back and checks the original lines' SHA-256.
- **Test both ways.** With the cartridge, ten tap states equal base's; without it, the shell flies and the fold is gone. Two mutations turn the test red.
- **Licence notice on its own line.** The phone downloads 682 bytes, not about 1,900.
- **Compare like with like.** Sheet cells depend on the session's history; run an A/A control.
- **Report dead code, don't remove it.** backURL() and the results of lattice() and attach() are never used. The owner decides (rule 1).
