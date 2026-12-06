**Development preview only. Do not merge without owner review. Production is not touched.**

This adds generation `202612061500`, which implements the Grid Highway developer API `window.gridatlas.navigate(target, opts)` in GridAtlas (2D). It follows the shared contract v1 that Drone View (3D) also implements, so the two apps can hand off to each other at the same place.

It uses the same additive mechanism as the V9.216 preview (`f944f8d`) and #162. The new composition is the V9.216 preview (`202612040127`) byte-identical, with two cartridges appended after `g203-compact-panel`:

| cartridge | file | role |
|---|---|---|
| `gridnav-core` | `atlas/modules/gridnav-core.js` | shared pure core GRIDNAV 1.0.0, vendored verbatim (sha256 `7d9e1862…f5d5`): target parsing, resolution order, geodesy on R = 6378.137 km, Helmert OS grid maths, flight profile, URL params, hand-off links |
| `gridnav-navigate` | `atlas/modules/202612061500-gridnav-navigate.js` | `window.gridatlas = {version:'1', app:'gridatlas', navigate, here, step, handoff, on, off, core}`, `gridatlas:navigate:*` events, one **HWY** control in the free dock slot, one sheet (go to, previous/next along the highway, readout, Highway mode = all grid layers on, **Open in Drone View (3D)**), incoming `node=` / `mode=highway` / `source_app=pilot` links |

- **Node ids** follow the GRAPH rule, so both apps give the same id to the same substation in atlas-v9 `grid_substations`: `sub:<slug(name)>-<class kV>`, with `~N` added on clashes, `sub:ga-N` when the substation has no name, and `pt:lat,lon` for inferred junctions. Ids are unique across all 5,800 substations.
- **Graph**: `tools/gridnav/pilot-graph.json` holds the inferred links. They come from OpenStreetMap lines and are illustrative only. The file is pinned by sha256 in the cartridge and in `runtime_dependency_pins`. A substation with no inferred link has `neighbours: null` (unknown), never "none".
- **Hand-off** goes to `https://code.globalgrid2050.com/explore-code/pilot/?latitude=…&longitude=…&zoom=…&node=…&layers=all&mode=highway&source_app=gridatlas` in the same tab.
- **Honesty label**, visible in the sheet: "Illustrative network model from public data. Not live telemetry, not a connection study." Unknown values are shown as unknown, never as zero.
- Links that carry `repd_ref` are left to the existing exact REPD receiver.

`atlas/current.json` (V9.197, blob `7b4174df`), `STATE.md`, `atlas/index.html` and `atlas/releases/**` are unchanged. The proof asserts this.

## Evidence (local)
- `node tools/scope/loop.mjs lint` passes. `state --stdout` equals `STATE.md`. `verify-compose.mjs` passes on production.
- `node tools/proofs/202612061500-gridnav-preview.proof.mjs` passes: 21 cartridges and 54 pins hash-verified, the core is verbatim, production is unchanged.
- `node test_gridnav_core.mjs atlas/modules/gridnav-core.js` (lane CONTRACT) passes 27 checks, with an identical sha256.
- `tools/gridnav/gridnav-browser.py` passes all 27 checks in Chromium at 390×844. MapLibre 3.6.2 was served locally, the basemap was stubbed and postcodes.io was answered from a fixture. It covers CONTRACT §9 items 1 and 3–10, plus step along the graph, an incoming highway link, Highway mode layers, the dock slot and no page errors.
- The cross-app parity test (lane CROSSTEST) skips its Drone View half until the Drone View side is integrated.

Not covered here: WebKit, real CDN tiles, and the live Drone View receiving the hand-off.

Development only. Not accepted.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015ELZDE6TmnksKXryh91ALT
