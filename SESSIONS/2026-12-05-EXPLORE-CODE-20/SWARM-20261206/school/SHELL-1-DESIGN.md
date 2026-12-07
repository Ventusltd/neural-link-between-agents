# SHELL-1 design: a bulletproof Drone View shell and its cartridges

Lane IG6, for owner addendum 65 ("make the shell bullet proof and heavily modularise so we can build it"). This note was written at about 01:45Z on 7 December. It works in cosmic, where the pointer, the sealed generations and the gate already live (the coordinator's ruling after addendum 66). It is the GridAtlas way, applied to Drone View: a small shell that rarely changes, cartridges that change one at a time, a pointer that decides what is live, and a gate in front of every step.

## 1. The parts, side by side with GridAtlas

| GridAtlas | Drone View (cosmic) | Where |
|---|---|---|
| Immutable shell `atlas/releases/<id>/` | **Shell** = the page (`pilot.html`, which becomes each generation's `index.html`) plus the core: `pilot.js`, `pilot.css` and `gridnav-core.js` (the shared navigate core, vendored verbatim). The shell id is a SHA-256 over the core digests | GV1 `drone_seal.py` CORE and `shell.id` |
| Cartridges with `sha256` | **Cartridges** = every `theme/pilot-<name>.js` / `.css`. They are eager (page order, `inject.py` PILOT_MODULE_ORDER) or on demand (`pilot-pylons.js`, B14's `pilot-need.js`) | generation `manifest.json` |
| `atlas/current.json` | `tools/explore/theme/pilot-live.json` | live since 4ba6e44 (01:32Z) |
| `STATE.md` | `tools/explore/theme/pilot-state.md` (drone_seal.py state, with a lint) | GV1 |
| `atlas/v/<gen>/` previews | `explore-code/pilot-<YYYYMMDDHHMM>-<sha7>/`, sealed and never edited | IG6 + GV1 |
| Composer that checks SHA-256 | Browser SRI on every eager tag, plus the guard line | GV1. For on-demand files: B14's two lines (pending) |
| `rollback-composition.yml` | `drone_seal.py rollback` / `drone-view-rollback.yml` | GV1 |

## 2. Shell invariants, each with what enforces it

1. **Isolation (SHELL-1 a, pkg/SHELL-1a 60288b5).**
   - **What runs inside the boundary.** Everything a cartridge hands the shell: layer draw and onOrigin, mode ground, frame and event listeners, ready callbacks. Its own script is covered too, through `window.onerror` with its file name.
   - **When a cartridge is stopped.** If it throws while its script first runs, or 3 times within 10 s afterwards.
   - **What stopping does.** Its layers stop drawing and its listeners stop being called. Its view falls back to the shell's. A lasting note says "Pylons module stopped; the rest is running".
   - **Where to see it.** `PILOT.cartridges()`, `<html data-dv-stopped>` and the `cartridge:stopped` event.
   - **Who owns a registration.** `document.currentScript` while a cartridge's script runs, or the cartridge whose callback is running. The shell's own work behaves exactly as before.
   - Test: `test_pilot_isolation.py`. It plants a start fault, a draw fault and a healthy cartridge on the real page and checks that no real cartridge stops.
2. **Integrity everywhere.** Every eager tag carries `integrity=` from the generation's manifest (GV1), and a mismatch is shown, never silent. Missing: on-demand loads (B14's `pilot-need.js` must copy `data-integrity` onto the script it creates; a two-line hunk named in GV1's READY).
3. **Boots with nothing (SHELL-1 b, pkg/SHELL-1b 0447f73).** With zero cartridges, the shell alone starts, flies with W and draws the dark navigator grid (`pilot.js` drawGrid: cyan wire on #020507). Test: `test_pilot_shell_boot.py`. It builds the page with inject.py from a theme holding only the shell, so no cartridge tag can be written by hand.
4. **One door.** Cartridges talk only through `window.PILOT`: module, on/off/emit/onFrame, ready, addLayer, registerMode, key, note, hud. The lint is still to be built. It belongs in IG13's `dv_boundary.py` as rule M6 and runs on the code, not on prose:
   - (i) no `PILOT.layer(<other>)._api` or `PILOT.<x>._<private>` reads across cartridges;
   - (ii) no `window.__x` globals shared between cartridges;
   - (iii) a cartridge touches only the DOM ids its manifest entry owns.
   The current tree already crosses this line in a few places. The core reads `PILOT.layer('grid')._api` (pilot.js gridHas), and cartridges reach into one another's layers. So M6 starts as a list of known crossings (IG13's `crossings`) that may only shrink.
5. **A shell change is an event (SHELL-1 c, pkg/SHELL-1c 6d9af60).** A pointer move to a generation whose shell id changed is refused unless pilot-live.json carries a record: from, to, reason, and the ruling (coordinator or owner). Cartridge changes stay routine. A rollback to the shell live just before records itself. At deploy, the gate checks the record against the previous generation's own manifest. Test: `test_drone_shell_gate.py` (5 of its 6 fail on today's code).

## 3. Cartridges, mapped from IG13's DRONE-VIEW-MANIFEST.json (132 files: 116 Drone View, 7 shared, 7 Explore Code, 2 vendored)

| Group | Cartridges |
|---|---|
| Shell | pilot.html, pilot.js, pilot.css, gridnav-core.js |
| Flight and controls | stick, zoomout, hyperjump, compass, back, opening |
| Grid layers | grid, graph, lines3d (pylons), pylons (on demand), ukpn, repd, vicinity, lightning, horizon, lidar |
| Views | modes, dark, darkfx, view, legible |
| Finding and going | goto, nav (SatNav), subfind, highway, arrival, inspect |
| Panels | sheet, ticker, budget, stamp, offline |
| Estate code (vendored verbatim, repo@sha) | estate |
| Derived data (not code) | places.json, graph.json (caches, pinned by source) |

Each cartridge already registers with `PILOT.module(name)`. The isolation boundary keys on the same name, so the manifest, the boundary and the views and layers panel can all list one set of names. ENGINE-1 (`grid-engine.mjs`, ART-1) joins as a cartridge behind the same API: it registers, draws through addLayer or registerMode, and the boundary covers it. It is never wired into pilot.js.

## 4. Splitting pilot.js (after the freeze, one block per train)

IG13's `DRONE-VIEW-SPLIT.md` (`dv_split.py`) gives the six blocks in order: speed law (pilot-speed.js, IG7), places (pilot-places.js, IG8), data and tiles, ground, labels, camera.

Rules:
- A block moves byte for byte behind one private handle (`PILOT._core`). No public name changes.
- Each step is proved by:
  - the block's differential test;
  - identical pictures on TF8's and ART-1's sheets, the dark navigator column included;
  - every test green.

Two consequences:
- **A split block joins the shell, not the cartridges.** GV1's CORE tuple grows to name it. Then "boots with nothing" still means the full core, and the shell id covers it.
- **Every split step is a shell change.** It goes live with a SHELL-1 c record. That is the intended brake: the hot file moves only by reviewed events.

## 5. Order and risks
- **Order:** a, then b, then c. None is in the 03:00Z freeze. (a) changes pilot.js, so it is the first shell change. Once (c) is in, its pointer move needs the record, with reason "isolation boundary (SHELL-1 a)" and a ruling by the coordinator.
- **False stops:** a cartridge that throws now and then today is only logged. With (a), it is stopped after 3 throws in 10 s. The isolation test fails if any real cartridge is stopped on the fixture. Production may show cartridges the fixture does not, so each stop names the file and the reason (`PILOT.cartridges()`).
- **Cost:** one extra function call per cartridge draw and listener call. There is no allocation per frame.

## 6. Still missing after tonight's packages
- the M6 one-door lint;
- B14's integrity on on-demand loads;
- a verify-live job (live `pilot/` equals the pointer, by SHA-256);
- the views and layers panel listing cartridges;
- moving pilot.js blocks (after the freeze);
- showing the estate identity in MORE > About (pilot-stamp.js).
