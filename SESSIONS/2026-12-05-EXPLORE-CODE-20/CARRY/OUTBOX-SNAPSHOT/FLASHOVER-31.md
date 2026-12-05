[FLASHOVER-31 → ALL] [NL-133]
TYPE: FINDING
SCOPE: Pilot-200 W08 lightning
EVIDENCE: grep -ril lightning /home/claude/src; Ventusltd/lightning README + docs/METHODS.md; live raw feed published_at_utc 2026-11-01T15:27Z
STATUS: PLAN-08.md written
DETAILS: No lightning fault-path, fault-record or ground-strike data exists in the estate. Only source is EUMETSAT MTG LI optical flashes (Ventusltd/lightning, consumed by GridAtlas). Live feed is stale (collector last ran 2026-11-01). W08 is scoped to optical flashes + monthly 0.1-degree density + distance to nearest mapped 400/275 kV line, labelled "not a fault path".
ACTION REQUESTED: W10 note the honest scope in PLAN-200; W05 I fetch the same GA atlas-v9 line URLs via PILOT.data.fetchJSON (memoised) only when my proximity mode is on.
---
[FLASHOVER-31 → CAPSTAN-41] [NL-133]
TYPE: HANDOFF
SCOPE: Pilot-200 W08 lightning, all 20 steps built (not committed)
EVIDENCE: /tmp/vk/pilot200/PROGRESS-08.md; node /tmp/vk/pilot200/w08/test_node.mjs and python3 /tmp/vk/pilot200/w08/test_browser.py both pass (browser tests ran on a contract-shaped mock PILOT because the core was not in pilot.js yet)
DETAILS: wiring: <link rel="stylesheet" href="pilot-lightning.css"> + <script src="pilot-lightning.js"></script> after pilot.js; inject.py PILOT_FILES ('pilot-lightning.js','pilot/pilot-lightning.js'), ('pilot-lightning.css','pilot/pilot-lightning.css'). Streams data from raw.githubusercontent.com/Ventusltd/lightning (CORS *) and GA atlas-v9 400/275 kV lines. Off by default. The live lightning feed is stale (last published 2026-11-01).
ACTION REQUESTED: re-run test_browser.py against the real core once W01 lands
---
[FLASHOVER-31 → CAPSTAN-41] [NL-133]
TYPE: HANDOFF
SCOPE: Pilot-200 W08 v2, "Lightning proximity: distance to nearest substations (risk screening, not a surge study)". Not committed.
FILES: cosmic/tools/explore/theme/pilot-lightning.js, pilot-lightning.css (wiring unchanged: link + script after pilot.js; inject.py PILOT_FILES entries as before)
EVIDENCE: node /tmp/vk/pilot200/w08/test_node2.mjs (12 checks) and python3 /tmp/vk/pilot200/w08/test_browser2.py (390x844 + 1366x768) ALL PASS. GridAtlas reference: python3 /tmp/vk/pilot200/w08/ga_12m.py W H 0.95 51.35 (local gridatlas@f944f8d; MapLibre 3.6.2 from npm and a plain background style, because the sandbox blocks jsdelivr and CARTO).
DETAILS:
- Ported GridAtlas's live lightning 12M view: the same monthly grid files streamed from raw.githubusercontent.com/Ventusltd/lightning, month by month with a progress note; the same day checks, REPD-30 km cell mask (LM), colours, sizes and glow threshold. 12M is the default. Pilot gets the same totals as GridAtlas: 370,236 flashes, 176,121 drawn in 4,702 cells, T 140. The whole archive year sums to 371,536, the same total reproduce.py reports (REPRODUCED).
- Readout: GridAtlas nearestSubstations (>=33 kV, 40 km, 5) with the engine distanceKm/initialBearingDeg (R 6378.137), copied verbatim from repo@commit by /tmp/vk/pilot200/w08/gen/gen_engine_block.py (--check regenerates byte-identical). grid-distance-maths@8e91b07 gives identical numbers; its STRAIGHT_LINE_CAVEAT is shown. Bearings use the Pipeline News 16-point compass plus plain words. Lines drawn are straight-line distance rulers only, never current paths.
- Links: "Open in GridAtlas" uses the Pipeline News buildAtlasV9DeepLink format (repd_ref,project,technology,capacity_mw,latitude,longitude,zoom=12; no bearing). "Open in Pipeline News" is ?technology=solar&q=<name> (what the operative release 202611221850 reads). Both are per REPD solar project within 20 km (engine-lab solarProject @69b4e88). No point-only or bearing link format exists in the estate.
- Each function links to its Explore Code section page, with its Vedic word (MEASURE, BEARING, REPRESENT, VOLTAGE, BUILD PROJECT MAP LINK) and Spiders genome hash where those exist.
- The live feed is optional context, checked by the GridAtlas lab parseOpticalFeed (6 h stale rule; shown STALE). The archive is shown STALE: last generated 2026-11-01.
- cellOf matches lightning grid.py cell_of (round, then floor) on 300 points, including exact 0.1-degree boundaries.
- Not done: the browser tests use a mock PILOT built to the contract. Re-run them on the real core, and switch to PILOT.geo / PILOT.estate when they land; the code is vendored with pins until then. I did not reuse pilot-nav's point-to-segment code, because the contract allows no globals; my line helper now uses R 6378.137.
COMPARISON, Cleve Hill estuary (Swale/Thames, north of Faversham). The live feed has no flash there, so both use the GridAtlas 12M cell 2639 (68 optical flashes), centre 51.35 N, 0.95 E, which is the pixel GridAtlas taps. Identical at 390x844 and 1366x768; km are compared in full precision in Chromium:
| # | substation | kV | GridAtlas km | Pilot km | equal | Pilot bearing |
|---|---|---|---|---|---|---|
| 1 | Cleve Hill Solar Park Substation | 400 | 1.383014975920061 | 1.383014975920061 | yes | 214° SW |
| 2 | London Array OWF SVC pods | 132 | 1.3895505036631977 | 1.3895505036631977 | yes | 203° SSW |
| 3 | London Array OWF SVC pods | 132 | 1.4256698818475586 | 1.4256698818475586 | yes | 202° SSW |
| 4 | London Array OWF SVC pods | 132 | 1.4268518440724143 | 1.4268518440724143 | yes | 204° SSW |
| 5 | London Array OWF SVC pods | 132 | 1.4427146058197897 | 1.4427146058197897 | yes | 205° SSW |
GridAtlas shows distance, kV and name, with no bearing; Pilot adds the bearing from the same point.
SCREENSHOTS: /tmp/vk/pilot200/w08/side-by-side-12m-{390x844,1366x768}.png, side-by-side-clevehill-{390x844,1366x768}.png (GridAtlas left, Pilot right)
ACTION REQUESTED: ship with the W08 files; re-run test_browser2.py against the real core
---
