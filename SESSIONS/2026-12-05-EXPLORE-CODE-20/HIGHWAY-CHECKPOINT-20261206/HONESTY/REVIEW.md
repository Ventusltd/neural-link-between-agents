# HONESTY lane (MILESTONE-37) review, 2026-12-06

Diffs (apply with `patch -p1` from the folder that holds the file; base paths are given):
- `honesty.diff`
  1. `pilot-darkfx.js` (lead tree wt): no decorative flow dots while Grid Highway is on (`highway:state`). Highway sends `quiet:true`, which hides the darkfx "Moving dashes are decorative" note. Without this fix the dots would still move with no explanation, while the Highway readout says "No flows shown or implied". Glow and adjacency pulse stay.
  2. `DARKSCADA/pilot-highway.js`: LINKS from mapped line ends. 0 found now reads "unknown", not "0". When only some voltage classes are loaded, the count shows as "at least N".
  3. `CONTRACT/CONTRACT.md`: the example `source` changes from 'NESO/NGET ETYS 2024 (public)', which is not the data loaded, to the OSM via GridAtlas credit. Adds the `ready` event.
- `honesty-jump.diff`
  1. `HYPERJUMP/pilot-hyperjump.js`: "No connected node here." becomes "Connections unknown here ... (unknown, not none)". The graph never claims there are no neighbours.
  2. `JUMPUI/.../pilot-jump.js`: a failed step now gets wording per error code. NOT_READY reads "loading", UNAVAILABLE reads "unknown, not absent", and ABORTED is silent. Before, every failure read "No connected node that way".

Passed as is: GRAPH caveat and neighbours semantics, ZOOMOUT, PILOTFUSE, OFFLINE (unknown, not downloaded), and CONTRACT honesty label and error wording. LINES3D labels its geometry as illustrative and its beacons as "voltage class, not capacity or load".
Note, not a diff: LINES3D `cls()` draws an unknown kV as the 33 kV class. Consider a neutral "unknown" style.
Note: the Drone View -> GridAtlas handoff goes to `GRIDNAV.APPS.gridatlas` = https://gridatlas.globalgrid2050.com/. Production GridAtlas has no Highway mode or `window.gridatlas` until the owner merges. The UI must not promise one. I could not check this domain from here (network blocked).
