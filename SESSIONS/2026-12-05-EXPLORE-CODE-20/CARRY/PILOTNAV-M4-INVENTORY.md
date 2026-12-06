> Carried verbatim by VELLUM-53 at 2026-12-06T01:34Z from session-local `/tmp/vk/pilotnav/m4/INVENTORY.md` (sha256 `1dbcb7714716d836a82e0c7e32362313b17514e1d89ffa1292f74928770a9ec1`, 3090 bytes). Author: Pilot+Nav M4. Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable.

# M4 ISOKERAUNIC-24: public handles in V9.223 (wt-v9223 @ 08f11b2), PLAN step 3.1

Paths are relative to atlas/modules/ unless stated otherwise.

| need | handle | file:line | used by screening |
|---|---|---|---|
| lightning feed, period, coverage | `__GRIDATLAS_MODULES__.ukLightning` = {schema, generation, state, install, setOn, load, windowFor} | 202610291043-uk-lightning-overlay.js:400 | `state.on`, `state.res` (`mode`, `ev` = loaded features, `fl` = failures, `w` = window, `cl` = clustered); `setOn(true)` from the card button. Screening never fetches the feed. |
| REPD records | `__GRIDATLAS_MODULES__.repdRecords` | 202610291043-uk-lightning-overlay.js:235 | not used |
| nearest substation, engine distance | `__GRIDATLAS_NEON_LINKS__` (link), `.measure` = {distanceKm, voltagesKv, representativePoint}, plus `.nearestSubstations` / `.MIN_KV` (33) / `.MAX_LINK_KM` (40) / `.LINK_COUNT` (5) | 202612020205-secondary-neon-engine.js:3515-3555, :3656, :3798-3826, :3869-3872 | `vicinity()` calls `nearestSubstations(lon, lat, link.substations)` and reports its km unchanged (browser: 0.07610114684959843 km from both paths) |
| qualifying substations (>=33 kV) | `link.substations`, `link.substations_loaded`, `link.substations_qualifying` | same file :3770-3788 | bands 2/5/10/25 km, unclassified = loaded - qualifying |
| `link.scope` (named in CONTRACT/PLAN) | **does not exist**. There is `link.grid_scope` (null until the GRID panel runs) | :3555, :6001 | not used. Bands are computed from `link.substations` with `link.measure.distanceKm`, so no new geodesy is added. |
| substation loading trigger | none public (`loadSubstations` is private, :3762) | | `vicinity()` waits up to 4 s, then answers UNKNOWN ("not measured") |
| shell geodesy | `__GRIDATLAS_MODULES__.geodesy` {distanceKm, destinationPoint, initialBearingDeg} | 20261204-kuiper-ukpn-retry-native-viewport.js:1887 | not used. Bearings come from the pinned engine copy of the same function. |
| vicinity | `__GRIDATLAS_MODULES__.ukOfftakers` {install, setOn, openProjectVicinity, openSecondaryVicinity} | 202612012118-secondary-vicinity-engine.js:477 | not wrapped (it opens its own panel; no second panel added) |
| UKPN secondary | `__GRIDATLAS_MODULES__.ukpnSecondary` {normalize, unpack, extend, detailsFor, viewportFeatures, archive, sha256, source} | g203-regional-data-viewport.js:218 | layer toggled only through its control |
| layer controls | `input[data-layer-id]`, rendered by buildLayerRow; ids `subs`, `400`, `275`, `132` (:876), `ukpn_secondary` (:1198), REPD ids (ventus-grid-engine deeplink/contract.js:51, e.g. `solar`) | 20261204-kuiper-ukpn-retry-native-viewport.js:1058-1065 | `toggleLayer(id)` clicks the first matching control. Browser check: all 4 present. |
| grid lines | the shell layers `400` / `275` / `132` (the neon engine draws the links) | | toggled through the controls only |

Pilot modules that are NOT ported (CONTRACT section 0): pilot-ukpn, pilot-grid, pilot-repd, pilot-vicinity, pilot-estate. pilot-lightning is replaced by the GridAtlas lab's engine call, not ported.
