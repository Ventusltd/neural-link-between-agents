# GA-LAYERS: how GridAtlas's layers panel adds views without taking any away

TF15, 7 December 2026, 01:0xZ by the machine clock. Owner addendum 62 (00:53): "Not withdraw additional views add them as additional layers and additional views learn from gridatlas layers panel". Read at gridatlas origin/main 1bccceba (generation 202612062355).

## 1. What it is (paths at origin/main)
- The engine builds the controls (`atlas/releases/202608300453-atlas-v9/ventus-corev8engine.js`, buildDOM and buildLayerRow, :989-1020). Groups (TOPOLOGY, ASSETS, TRANSIT and others) each have a title. Each layer is a checkbox with `data-layer-id` and a label that keeps its base name in `data-base-label`. The label adds a live state: `[WAIT]`, `[LOAD]`, `[OK]`, `[FAIL]`, or `[count | MW]` once the data is in (updateUIState, :621-640). A failed row is dimmed. The basemap is a separate radio group (Dark | Satellite).
- The menu bar (`atlas/modules/202609031958-menu-bar.js`, :1428-1475) shows the same layers again in its Grid panel. Each row there is a proxy: a tap on it calls `original.click()`, so the engine's own listener still owns loading. The proxy then mirrors the original's ticked, disabled and name state (syncLayer, :419).
- Search (`unified-layer-search-ui.mjs` over `unified-layer-catalogue.mjs`) is "an additive search projection over the existing native Grid menu". It loads no layer. If the native menu is incomplete it hides itself ("never conceal an incomplete native menu").
- `202611281342-satnav-layers.js`: the SatNav field map keeps the Layers button and shows the engine's original, synchronised controls. It doesn't make copies.
- `202609030048-pipeline-news-layers.js`: a PIPELINE NEWS (REPD) group of its own. It uses its own attribute `data-pn-layer`, never `data-layer-id`, so the engine never receives an id it doesn't know: "borrow the styling, never the attribute that another owner dispatches on".
- V9.216's compact dock (`g203-compact-dock.js`): "one native layout owner; original controls and listeners retained". SATNAV, GRID, SUBS and LAYERS are the existing buttons, rearranged.

## 2. Why it exists
Labels carry live counts and states, so code that searched label text broke whenever a count changed. Hence `layer-control-found-by-data-layer-id` (sld-without-layout.js :5044). A substation card once said "no mapped project within 40 km" beside an 840 MW scheme, because the project layer was off. Hence `unloaded-layer-reported-as-unloaded`: "absence from a layer that is not loaded is not absence on the ground" (:3839). A test audit measured the native checkboxes at 17 px, so the proxies stretch across the full 44 px row.

## 3. The invariant
A view or a layer is added as one more row next to the existing ones, and that row reports its true state. The original control and its listener stay the only implementation; nothing is moved, copied or hidden to make room.

## 4. Drone View today (cosmic train/4c-pre 62f03fb)
- Partly kept. The sheet (`pilot-sheet.js`) already borrows the GridAtlas pattern: categories GO, VIEW, SUBS, GRID and MORE. Controls are moved there, never cloned, and the Display switches relay to their originals.
- What it doesn't have:
  - No single place lists what is drawn and in what state. The grid files have states (`pilot-grid.js` st[k]: off, loading, ready, failed, offline), but pylons, REPD, flow animation, LiDAR ground and labels each report their state in their own panel, or nowhere.
  - The VIEW radio has three views (`pilot-view.js`: Satellite | Grid Highway | Map). TF1's imagery switch and slate ground (pkg/TF1-ground, `PILOT.groundViews()`) are not in the tree yet, and the LiDAR measured ground (`pilot-lidar.js`) has no row.
- A layer that has never loaded shows no state at all, so "nothing drawn" can be mistaken for "nothing there".

## 5. A test
In A2's headless harness, open Drone View, open the GRID sheet, and require one row each for 400, 275, 132 and 66 kV, substations, pylons, REPD projects, flow animation and labels. Each row must carry its state words, and a switched-off file must read "not loaded", never "0". A tap on a row must change the original module's own state (`_api.on[k]`). The VIEW radio must still hold its three views. Before the module, the rows are missing (red); after it, the test passes, and the existing rows are counted unchanged.

vaccine filed: none yet. Proposed CVAA vaccine "unloaded-layer-reported-as-unloaded": in the shipped tree, a layer row's state text never reads 0 for a source that has not loaded.
