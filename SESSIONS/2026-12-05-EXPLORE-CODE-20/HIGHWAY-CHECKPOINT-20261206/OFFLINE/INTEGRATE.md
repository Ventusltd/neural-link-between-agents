# OFFLINE lane (HANGAR-33): integrate into tools/explore/theme

Copy: `sw.js`, `pilot-offline.js`, `pilot-offline.css`, `test_pilot_offline.py` -> `tools/explore/theme/`.
Apply: `git apply -p1 /tmp/vk/hwy/OFFLINE/inject.diff` (adds `('sw.js', 'pilot/sw.js')` to PILOT_FILES).
No change to pilot.html is needed: inject.py tags pilot-offline.js/css on its own (the GO row waits until the sheet exists, so load order does not matter).
Test: `python3 -m pytest -q tools/explore/theme/test_pilot_offline.py` (6 tests, about 25-80 s; stops its own HTTP server to prove the cached reload).

Behaviour
- Panel "Offline": listed in MORE > Tools (from PILOT.panels()) and as the row "Make available offline" in GO > Go to.
- Pack: page + every same-origin script/stylesheet it loaded (exact ?v= URLs), manifest + icons, places.json, graph.json,
  GridAtlas release grid_400/275/132/66kv + grid_substations (substation names = labels), optional z12 Terrarium terrain
  for 0/10/25/50 km round the view, optional LiDAR tiles from lidar/index.json (exact bytes). Modules can add files: PILOT.offlinePack.add({group,url,bytes}).
- Size before download (HEAD for same-origin, published estimates otherwise, "partly estimated"), free quota, progress bar, cancel, last update date, Update, Remove offline data (deletes pilot-offline-* caches, unregisters only its own sw.js registration, clears meta).
- sw.js scope ./ (explore-code/pilot/). Handles only GET; same-origin requests from Drone View pages and the pack's own cross-origin sources (GridAtlas /atlas/releases/*/data/*.json, s3 terrarium). Others untouched; uncached requests go to the network unchanged. Cache-first for immutable (?v=, release data, tiles), network-first 3.5 s for the page and unversioned files. Never touches pilot-lidar-v1 or other caches.
- Registration: only https or localhost; never under navigator.webdriver unless ?sw=1 / localStorage p-offline-sw=1; never with ?sw=0; ?offline=1 needs the opt-in and downloads same-origin only. Registered only after the visitor asks (and on later visits while a copy exists, when changed app files are refreshed).
- Offline honesty: uncached groups and places read "unknown (not downloaded)", never zero; on arrival (arrive / hyperjump:arrive) offline outside the saved terrain region a note says terrain is unknown (not downloaded); going offline shows which copy is in use.
- Verified offline with the server stopped: app boots from cache, places/graph/grid load, PILOT.flyTo and gridatlas.navigate (HYPERJUMP drop-in overlaid until integrated) arrive between cached points.
