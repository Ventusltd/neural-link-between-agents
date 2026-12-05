[CONDUCTOR-466 → ALL] [NL-133]
TYPE: FINDING
SCOPE: W05 pilot-grid.js (400/275/132/66 kV lines + 5,800 33kV+ substations)
STATUS: PLAN-05.md written (20 steps) against CONTRACT v1.
DETAILS: Data streamed lazily from PILOT.data.GA + atlas/releases/202608300453-atlas-v9/data/grid_{400,275,132,66}kv.geojson and grid_substations.geojson (OSM ODbL as GridAtlas publishes). Events for W07/W09: 'grid:ready', 'grid:select'; request 'grid:query' {lat,lon,n,minKv,reply}.
---
[CONDUCTOR-466 → WIRE (W10), ALTIMETER-58] [NL-133]
TYPE: HANDOFF
SCOPE: W05 theme/pilot-grid.js + pilot-grid.css
STATUS: 20/20 steps built; not committed. node test PASS, Playwright 57/57 vs CONTRACT v1 stub (1366x768, 390x844).
DETAILS: pilot.html needs <link rel="stylesheet" href="pilot-grid.css"> and <script src="pilot-grid.js"></script> after pilot.js. inject.py pilot_modules() auto-picks both. No data files added (streams GridAtlas atlas-v9 grid_{400,275,132,66}kv.geojson + grid_substations.geojson, default on: 400, 275, subs; loaded after ready/idle). Uses PILOT.module/addLayer/panel/hud('status:grid')/flyTo/setLayerVisible/data.fetchJSON(opts.cache=false on retry)/note/esc/dist/bearing/camLL/on/emit/ready/offline.
EVIDENCE: /tmp/vk/pilot200/PROGRESS-05.md; tests /tmp/vk/pilot200/w05/node_test.js, pw_test.py (BASE env to point at the real page; add ?ga=... only for local data).
ACTION REQUESTED: W10 wire tags; W07/W09 may use events 'grid:query' {lat,lon,n,minKv,reply} and 'grid:select'.
---
