# HWY-LEAD (CAUSEWAY-11) status, 2026-12-06 15:14Z: stopped on coordinator STOP (usage)

Integration worktree: /tmp/vk/hwy/wt (branch hwy-integration). Snapshot of the uncommitted work:
/tmp/vk/hwy/lead/wt-uncommitted.diff (tracked changes) + wt-untracked.tgz (new files) + wt-status.txt.

## Pushed (origin/main)
- 31af584 "Drone View Grid Highway (1/3)" at 15:05Z: FLYHERE fix + test, gridnav-core.js 1.0.0 (sha256 7d9e1862...) vendored and
  published as pilot/gridnav-core.js, NAVIGATE-CONTRACT.md, docs/GRID-HIGHWAY-NAVIGATE-API.md, GRAPH (pilot-graph.js/json,
  sha c87b8b41, locked by gridatlas#169), LINES3D v1, HORIZON (+ drawSky sign fix), HONESTY darkfx part, CROSSTEST test + harness.
  Tests green before push: static, sheet, flyhere, horizon, lines3d, graph, gridnav_core.mjs, parity (1 pass / 22 skip).
- Live page readback after this deploy: NOT done.

## Folded into wt, NOT pushed (push 2 candidate)
- ZOOMOUT (zoomout.diff; MAXALT 1000 km, lod 4/5, zoomBy).
- HYPERJUMP pilot-hyperjump.js + core patch deduplicated with ZOOMOUT: one `o.duration` clamp 0.3-60 s, `o.peak`, PILOT.flyCaps;
  default arc peak now `Math.min(PILOT.maxAlt || 12000, ...)`. HONESTY hyperjump hunk skipped (refreshed module already words
  unknown neighbours honestly). test_pilot_hyperjump.py edited: peak cap is PILOT.maxAlt, not 12000.
- PERF: apply_perf.py run (pilot.js dprCap + labelCap, pilot-grid.js pool + node caps, pilot-ukpn.js gate, 'budget' first), pilot-budget.js, test_pilot_hwy_perf.py.
- ARRIVAL (all but its pilot.html hunk, tags added by hand); guard split for static shell rule.
- COMPASS (pilot-compass.js/css, builder, glue, test, 12 LICENSE-MANIFEST rows); guard split in both the generated file and compass-glue.js.
- OFFLINE (sw.js in PILOT_FILES, pilot-offline.js/css, test).
- Shell guards split in pilot-budget.js / pilot-zoomout.js; doi.org allow-listed in test_pilot_static.py (comment citation only).
- Hand-off wording "Open in Drone View (3D)" in NAVIGATE-CONTRACT.md and the API doc.
- Module order now: budget, sheet, estate, goto, modes, ukpn, grid, graph, lines3d, repd, vicinity, lightning, nav, lidar, horizon,
  dark, darkfx, ticker, subfind, stick, opening, zoomout, hyperjump, legible; then unranked arrival, compass, offline (literal tags).
- Last runs: static + hyperjump + zoomout 102 passed. Earlier in this round sheet, compass, offline passed (static failures since fixed).
  NOT yet re-run on this tree: sheet, arrival (THEME=<theme> ARRIVAL_TREE=), offline, compass, perf (HWY_PERF_STRICT=0), flyhere, horizon, lines3d.

## Not folded (READY, waiting)
- DARKSCADA (apply_darkscada.py). Reconcile: keep ARRIVAL's 3-way VIEW row only (wire Y key/state to it); drop hwy-national for ZOOMOUT
  zoom-wide; highway:focus with graph records; keep honesty lines; neutral grey unknown kV. Then apply HONESTY honesty-pilot-highway.js.diff (/tmp/vk/hwy/lead/).
- PILOTFUSE (pilotfuse.diff): "Open in GridAtlas (2D)" in GO + node cards, lat/lon/zoom only; make gridatlas.handoff() delegate to
  PILOT.fuse.gridatlasURL(); update CONTRACT section 6 to "GO and node cards".
- LINES3D v2 (incremental on 31af584) + LICENSE-MANIFEST row: OSM data (ODbL) via GridAtlas v7 repd_grid_atlasv7/data, cable feature numbers only, globalgrid2050@bec6cdd.
- JUMPUI (+ HONESTY honesty-pilot-jump.js.diff), LANDMARK, PARQUET, STAR (STAR-VIEW.md guidance), QA: not checked.
- PERF cross-lane fixes 2-4, 7 (zoom-wide cap 400 first, lines3d into pool / no per-frame setLineDash, horizon gradient cache, offline pause during jump) not applied.

## Owner addenda to honour on resume (precedence: addenda over STAR)
- Addendum 4 (latest): default = satellite ground near the camera fading into dark wireframe to the horizon, Highway lines and beacons on top;
  pure-dark Highway is a VIEW choice. ARRIVAL's default currently turns satellite OFF: change it. LiDAR only after the arrival countdown.
- Addendum 2/3: 132/66 kV first-class, aggregated (not hidden) at high LOD; regional UKPN cloud as faint 1-2 px points; landmarks switch to satellite on arrival.
- STAR pose 900 m / -28 deg, HUD minimum, neutral grey unknown kV.

## Next steps
1. Re-run the not-yet-run tests above on wt; push 2 ("Drone View Grid Highway (2/3)"), then read back https://code.globalgrid2050.com/explore-code/pilot/.
2. Fold DARKSCADA + PILOTFUSE + LINES3D v2 (+ ARRIVAL default per addendum 4); run CROSSTEST with HWY_STRICT=1,
   HWY_GA_ROOT=/tmp/vk/hwy/GATLAS/wt HWY_GA_PATH=atlas/v/202612061500/; push 3 at least 20 min after push 2.
3. Screenshots to /tmp/vk/hwy/shots/ (none taken by the lead yet; lane shots are under each lane's shots/).
