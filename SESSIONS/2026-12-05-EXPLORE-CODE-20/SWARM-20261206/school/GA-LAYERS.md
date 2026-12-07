# GA-LAYERS: how GridAtlas's layers panel adds views without taking any away

TF15, 7 December 2026, 01:0xZ (machine clock), for owner addendum 62. Read at gridatlas origin/main 1bccceba (generation 202612062355).

## 1. What it is (paths at origin/main)
- The engine builds the controls (`atlas/releases/202608300453-atlas-v9/ventus-corev8engine.js` buildDOM, :989-1020): titled groups, each layer a checkbox with `data-layer-id`, its name kept in `data-base-label`, and a live state appended: `[WAIT]`, `[LOAD]`, `[OK]`, `[FAIL]`, or `[count | MW]` once loaded (updateUIState, :621-640). A failed row is dimmed. The basemap is its own radio group (Dark | Satellite).
- The menu bar (`atlas/modules/202609031958-menu-bar.js`, :1428-1475) shows them again as proxies: a tap calls `original.click()`, so the engine's listener still owns loading, and the proxy mirrors ticked, disabled and name (syncLayer, :419).
- Search (`unified-layer-search-ui.mjs`, `unified-layer-catalogue.mjs`) is "an additive search projection over the existing native Grid menu": it loads nothing, and hides itself rather than "conceal an incomplete native menu".
- `202611281342-satnav-layers.js`: the field map keeps the Layers button and shows the engine's original controls, not copies.
- `202609030048-pipeline-news-layers.js`: its own REPD group with its own attribute `data-pn-layer`: "borrow the styling, never the attribute that another owner dispatches on".
- V9.216's dock (`g203-compact-dock.js`): "original controls and listeners retained"; SATNAV, GRID, SUBS and LAYERS are the existing buttons, rearranged.

## 2. Why it exists
Labels carry live counts, so code that searched label text broke: hence `layer-control-found-by-data-layer-id` (sld-without-layout.js :5044). A card said "no mapped project within 40 km" beside an 840 MW scheme because the project layer was off: hence `unloaded-layer-reported-as-unloaded`, "absence from a layer that is not loaded is not absence on the ground" (:3839). Native checkboxes measured 17 px, so proxies span the 44 px row.

## 3. The invariant
A view or a layer is added as one more row next to the existing ones, and that row reports its true state. The original control and its listener stay the only implementation; nothing is moved, copied or hidden to make room.

## 4. Drone View today (cosmic train/4c-pre 62f03fb)
- Partly kept. The sheet (`pilot-sheet.js`) borrows the pattern: categories GO, VIEW, SUBS, GRID, MORE; controls moved, never cloned; Display switches relay to their originals.
- What it doesn't have:
  - No one place lists what is drawn and its state. Grid files have states (`pilot-grid.js` st[k]: off, loading, ready, failed, offline); pylons, REPD, flow, LiDAR ground and labels report in their own panels or nowhere.
  - VIEW has three views (`pilot-view.js`: Satellite | Grid Highway | Map). TF1's imagery switch and slate ground (pkg/TF1-ground, `PILOT.groundViews()`) are not in the tree yet; the LiDAR ground (`pilot-lidar.js`) has no row.
- A layer never loaded shows no state, so "nothing drawn" reads as "nothing there".

## 5. A test
A2's harness: open the GRID sheet; require a row each for 400, 275, 132, 66 kV, substations, pylons, REPD, flow and labels, each with state words; a switched-off file reads "not loaded", never "0"; a tap changes the original's own state (`_api.on[k]`); VIEW still holds its three views and existing rows are unchanged. Red before the module, green after.

vaccine filed: none yet; proposed CVAA "unloaded-layer-reported-as-unloaded" (a row never reads 0 for a source not loaded).
