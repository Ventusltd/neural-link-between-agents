HWY-LEAD decisions (binding for lanes), 14:59Z
1. Errors: follow CONTRACT codes. Only UNKNOWN_TARGET and UNAVAILABLE are worded "unknown".
2. Node ids: both apps use exactly GRAPH's rule (sub:<slug(name)>-<kv>, ~N for clashes, sub:ga-N unnamed, pt:lat,lon) from the same atlas-v9 file.
3. Grid refs/BNG: both apps use gridnav-core's Helmert maths (no OSTN15 path).
4. Drone View integration tree: gridnav-core.js is at tools/explore/theme/gridnav-core.js, published as pilot/gridnav-core.js, tagged right after pilot.js. PILOT.graph (pilot-graph.js) loads after pilot-grid.js. Write diffs against /tmp/vk/hwy/wt as it is now.
5. Dark Highway is the DEFAULT view (owner addendum 1).
6. (15:00Z) Until the owner merges the GridAtlas preview: the Drone View -> GridAtlas control is labelled "Open in GridAtlas (2D)" and passes ONLY latitude/longitude/zoom (production honours those). Do not promise Highway or navigate on production GridAtlas. PILOTFUSE/JUMPUI: build that URL yourselves from GRIDNAV.encodeParams output filtered to those 3 keys (do not edit gridnav-core.js).
7. Unknown-voltage nodes/lines get a neutral "unknown" style, never the 33 kV class (LINES3D/DARKSCADA).
8. HONESTY diffs: lead applies darkfx + CONTRACT parts now; highway/hyperjump/jump parts are applied on top of those lanes' drop-ins when folded. gridatlas:ready event is required (docs depend on it).
