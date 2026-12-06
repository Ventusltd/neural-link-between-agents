> Carried verbatim by VELLUM-53 at 2026-12-06T01:55Z from session-local `/tmp/vk/pilotnav/CONTRACT.md` (sha256 `92d6b3eb98d9d21fa74bc2a62caffe14911f0bcbe9d548035e5248b77fe1d7e8`, 22512 bytes). Author: M1 SEXTANT-71 v1-v1.1; M5 GANTRY-91 v1.2+. Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable.

# PILOTNAV module and state contract v1.3 (M1 / SEXTANT-71 v1-v1.1; owner from v1.2: M5 / GANTRY-91; v1.3 2026-12-06 01:50Z)

Everyone (M2 HOMING-46, M3 YAWRATE-29, M4 ISOKERAUNIC-24, M5 GANTRY-91) builds against this file.
To change it, post a REQUEST to SEXTANT-71 (outbox `/tmp/vk/neural/outbox/<CODENAME>.md`). Do not reach into another
owner's cartridge. Read with PLAN.md, which maps each step to the acceptance tests.

## 0. Decision: which way the merge goes, and why

- **GridAtlas is the host and the source of truth.** Pilot features are ported INTO GridAtlas. Nothing goes the
  other way. Reasons:
  - GridAtlas AGENTS.md: changes are cartridges plus a manifest. Nothing else.
  - BRIEF: the photon rule says no duplicated code.
  - The GridAtlas originals already exist for most of Pilot's layers. Pilot's copies are ES5 transliterations of them
    (/tmp/vk/reuse/STAR-SUMMARY.md: "almost no hash-level identity", 0/14 for pilot-estate.js).
- **Base:** V9.223, generation `202612041613`.
  - Branch `engineering/claude-kuiper-v9223-rc` @ `08f11b2`, PR #164, draft, not accepted.
  - Local worktree: `/tmp/vk/pilotnav/wt-v9223`.
- **New version:** development **V9.224** (`v9.224` is unused on every ref, checked 21:30Z).
  - Generation G = the UTC minute when M5 cuts it. It must be later than `202612041613`.
  - `parent_generation` = `previous_generation` = `202612041613`.
  - `acceptance: "UNVERIFIED"`, `candidate_status: "DEVELOPMENT_ONLY"`.
- **Production is never touched:**
  - `atlas/current.json` stays V9.197, generation `202611222343`, blob `7b4174dfeafaa7cd80df215e070a77deee7a1e1a`.
  - `STATE.md`, the homepage, `atlas/index.html` and `atlas/releases/**` are never touched either.
  - Every proof asserts the pointer blob.
- **Rendering stays MapLibre.** Pilot's own canvas renderer and floating-origin camera (pilot.js) are NOT ported,
  because GridAtlas has one map and one camera authority (ORIENT-10; gridatlas@a80b760 "no camera move inside
  another"). Pilot's *behaviours* are ported as MapLibre camera operations:
  - flight;
  - the FAST arc;
  - tilt;
  - map, satellite and street modes;
  - fly-to-anywhere.
- **Not ported, because GridAtlas already owns them:**

  | Pilot module | Reason it is not ported |
  |---|---|
  | `pilot-nav.js` (air legs) | SatNav's guidance is the source of truth |
  | `pilot-vicinity.js` | GridAtlas modules exist: `202612012118-secondary-vicinity-engine.js` / `-focus.js`, `g203-vicinity-controls-rescue.js` |
  | `pilot-ukpn.js` | GridAtlas modules exist: `g203-regional-data-viewport.js`, `20261204-kuiper-ukpn-retry-native-viewport.js`, `202612012117-regional-card.js` |
  | `pilot-grid.js` | the neon engine `202612020205-secondary-neon-engine.js` exists |
  | `pilot-repd.js` | the shell REPD layers and the gazetteer (`unified-native-gazetteer.js`) exist |
  | `pilot-estate.js` | the Grid Engine geodesy, already pinned in the composition, is used instead |

  M4 *wires* these. It does not copy them.

## 1. Composition (V9.224 = V9.223 + exact substitutions + appended cartridges)

All V9.223 cartridges, runtime pins and the loader (`v2`) carry forward byte-identical. The only exceptions are the
successors named here.

| id | change | owner | path (new files are dated G) |
|---|---|---|---|
| `satnav-field-survey` | successor: fixes #165 (stale "Return to start on" message when the loop is turned off through `satnav:loop`) | M2 | `atlas/modules/<G>-satnav-field-survey.js` |
| `satnav-waypoint-map` | successor ONLY if M3 needs the camera-lease hook (§3). Otherwise unchanged | M2 (edits), M3 (requests) | `atlas/modules/<G>-kuiper-r02-camera.js` |
| `pilotnav-flight` | NEW, appended after `g203-compact-panel`, `type: script`, `slot: after-cartridge` | M3 | `atlas/modules/<G>-pilotnav-flight.js` |
| `pilotnav-basemap` | NEW, after `pilotnav-flight`: map / satellite / street | M3 | `atlas/modules/<G>-pilotnav-basemap.js` |
| `pilotnav-screening` | NEW, after `pilotnav-basemap`: lightning proximity screening and the vicinity/engine wiring | M4 | `atlas/modules/<G>-pilotnav-screening.js` |
| `pilotnav-substations` | NEW (v1.3), after `pilotnav-screening`, before `pilotnav-view`: substations by postcode, town or name (§9); Navigate through `nav-bridge` -> `transferSearchDestination`; Fly there through the camera lease. No global; test surface `#pilotnav-substations.pilotnavSubstations` | M2 | `atlas/modules/<G>-pilotnav-substations.js` (pins `tools/pilotnav/substation-finder.mjs`, `nav-bridge.mjs`) |
| `pilotnav-view` | NEW, last: the one "Pilot + Navigation" toggle, layout and captions. A thin UI that calls only the public APIs below | M3 (UI), M2 (nav panel placement) | `atlas/modules/<G>-pilotnav-view.js` |

Rules:
- Each cartridge is at most 500 kB (`loop.mjs` ceiling). Target under 60 kB.
- Each carries a header with:
  - SPDX `Apache-2.0`;
  - `ported_from` pins: `Ventusltd/cosmic@36b7d03 tools/explore/theme/<file>:<lines>` for anything ported from Pilot;
  - the estate pins listed in REUSE.md for anything Pilot itself ported.
- The manifest records `ported_from` for each new cartridge, and `superseded_generation` / `candidate_predecessor` as
  V9.223 does.
- Shared pure logic that is test-imported goes in `tools/pilotnav/*.mjs` and is listed in `runtime_dependency_pins`
  with sha256 and bytes. This follows the `tools/satnav/...` pattern.
- No CDN library is added. MapLibre is the shell's.

## 2. Global handles (read only; do not create new globals except those listed)

| handle | owner | meaning |
|---|---|---|
| `window.__GRIDATLAS_V9_MAP__` | shell | the one MapLibre map |
| `document.querySelector('#satnav-compact').satnavSurvey` | `satnav-waypoint-map` | the SatNav API (frozen): `getMap, getFix, getPins, getEndpoints, isTracking, isFollowing, isClosedLoop, setDestination, transferSearchDestination, replacePlan, setPanelOpen, distanceKm, maths, fixQuality` |
| panel events `satnav:*` (`pins`, `loop`, `stop`, ...) and `document` `satnav:ready` | `satnav-waypoint-map` | the nav state bus |
| `window.__GRIDATLAS_NEON_LINKS__` | neon engine (`atlas/modules/202612020205-secondary-neon-engine.js`, vge@487ec7bd geodesy) | Grid Engine (v1.2, verified in source): `.measure = {distanceKm, voltagesKv, representativePoint}` (:3656) with `.measure.nearestSubstations(lon, lat, subs)` (:3798, :3869); `.substations` (loaded features), `.substations_loaded`, `.minimum_kv`. **Scope handle:** `.grid_scope` (null until the GRID panel has run; `.grid_scope_armed`). There is no `scope()` function: screening computes the 2/5/10/25 km bands from `.substations` with `.measure.distanceKm` (no new geodesy) and reports `grid_scope` read-only when non-null |
| `window.__GRIDATLAS_MODULES__.ukOfftakers` | vicinity engine | vicinity |
| `window.__GRIDATLAS_PILOTNAV__` | **NEW**, created by `pilotnav-flight`; extended by the basemap/screening/view cartridges | §4 |

## 3. ONE camera authority (the hard rule)

- **Sole writer.** Only one code path may call `map.jumpTo / easeTo / flyTo / setBearing / setPitch / fitBounds` at a
  time. The arbiter is `__GRIDATLAS_PILOTNAV__.camera`.
- **Lease.** Every writer takes a lease first: `camera.acquire(owner, {interruptible})` returns `{token}`, or `null`.
- **Owners, in priority order:**
  1. `user` (a gesture, i.e. any MapLibre event with `originalEvent`);
  2. `flight` (Pilot flyTo/FAST);
  3. `follow` (SatNav GPS follow, R02 `centreOnFix`);
  4. `arrival` (existing declared-frame guard in the neon engine).
- **Gestures.** A user gesture always wins. It cancels a flight (the promise rejects `'cancelled'`) and pauses follow.
  Pausing follow uses R02's existing `pauseFollow` semantics: "Resume follow" is explicit and is never automatic.
- **Starting a flight pauses follow.** `followCamera=false`, through the same route a gesture takes, so the text
  becomes "Resume follow".
  - A flight never starts while another MapLibre animation is running (`map.isMoving()`). It first calls `map.stop()`
    inside its own lease. This is the a80b760 rule.
  - Arrival releases the lease. Arrival never resumes follow by itself.
- **SatNav follow never steals a flight.** While a `flight` lease is held, R02 `centreOnFix` must not move the
  camera. R02 already returns early when `followCamera` is false. M3 must PROVE that a flight sets follow off, and
  must not patch R02 unless that proof fails. If it fails, M2 makes the successor camera module consult
  `camera.holder()`.
- **Kept on every mode switch and every flight arrival:**
  - the destination;
  - the pins;
  - the closed-loop setting;
  - the active layers;
  - the GPS watch count (at most 1).
- **Zoom.** It is kept on a basemap change. A flight may change it.
- **Reduced motion.** Under `prefers-reduced-motion`, a flight is `jumpTo` (`instant`).

## 4. `window.__GRIDATLAS_PILOTNAV__` API (frozen object; each sub-object owned as marked)

```
{
  version: 'v9.224',
  extend(name, api) -> api                    // v1.2. The root object is frozen; its sub-APIs are attached ONLY through
                                              // extend(), once per name from {basemap, screening, view}; api is frozen on
                                              // attach; a second extend(name) or an unknown name throws. Implemented by
                                              // pilotnav-flight (M3) with a private registry exposed via getters.
  camera: {                                   // M3 (pilotnav-flight)
    acquire(owner, opts) -> {token}|null, release(token), holder() -> 'user'|'flight'|'follow'|'arrival'|null
  },
  flight: {                                   // M3
    flyTo(lat, lon, {zoom, pitch=0..60, bearing, fast:'auto'|true|false, source, id, instant}) -> Promise<{lat,lon}>  // rejects 'cancelled'
    stop(); setFast(0..3); fast() -> level; tilt(deg 0..60)      // FAST: Pilot levels, mapped to MapLibre flyTo speed/curve; 'auto' = FAST arc for > 5 km
    parseAnywhere(text) -> {ok, lat, lon, kind:'latlon'|'bng'|'place', label} | {ok:false, reason}  // lat/lon + OS grid ref; place names go to the existing gazetteer, not a new geocoder
  },
  basemap: {                                  // M3 (pilotnav-basemap)
    modes() -> ['map','satellite','street'], set(mode), get()   // 'map' = the shell's existing dark style (unchanged); satellite = Esri World Imagery raster; street = OSM raster
                                                                // added as a raster source + layer BELOW the first GridAtlas data layer; credits shown while visible:
                                                                // "Imagery: Esri, Maxar, Earthstar Geographics" / "© OpenStreetMap contributors". STREET is a street map, not street-level photography.
  },
  screening: {                                // M4 (pilotnav-screening); also at __GRIDATLAS_MODULES__.pilotnavScreening
    vicinity(lat, lon) -> Promise<{state:'READY'|'UNKNOWN', nearest:{name,kv,km,bearingDeg}|null, bands:{2,5,10,25}, unclassified, engine:'neon-engine@487ec7bd', caption}>  // km = measure.nearestSubstations, bit for bit; no engine -> UNKNOWN, "not measured"
    lightningNear(lat, lon, {maxKm=50, limit=20}) -> Promise<{state:'READY'|'PARTIAL'|'UNKNOWN', flashes:[{km, at}]|null, window, source, caption}>  // flashes null when UNKNOWN (never 0)
    lightningContext(flash, {radiusKm=20, minimumKv=132}) -> Promise<{state, substations, solar, bearings, issues, captions}>  // vge@69b4e88 createLightningContextEngine, vendored verbatim, called as gridatlas@f944f8d atlas/labs/lightning-grid/app.mjs:196-204 (selectFlash {solarLimit:30, substationLimit:6})
    openCard(lat, lon) / closeCard()           // one card; never moves the camera
    layerIds() -> [ids]; toggleLayer(id, on)  // through input[data-layer-id] only
  },
  view: { open(), close(), isOpen() }         // M3 (pilotnav-view)
}
```

Events: `document` gets `CustomEvent('pilotnav:<name>')`. The names are:
- `depart` and `arrive`, with detail `{lat, lon, source, id}`;
- `fast` `{level}`;
- `basemap` `{mode}`;
- `camera` `{holder}`;
- `view` `{open}`.

The `satnav:*` events are NOT re-emitted under another name.

## 5. State ownership (exactly one owner per field)

| state | owner (authoritative) | others may |
|---|---|---|
| destination (TO), FROM, waypoint pins | `satnav-waypoint-map` (R02) | read through `getPins/getEndpoints`; set only through `setDestination` / `transferSearchDestination` |
| return-to-start (closed loop) | R02 `isClosedLoop()` + `satnav:loop` | the survey control MIRRORS it (#163/#164/#165); nobody else writes it |
| GPS fix, watch, admission (TD-1) | R02 + pinned `tools/satnav/gps/*` | read `getFix()`; never call `geolocation.watchPosition` |
| compass/heading | `satnav-field-compass` | read |
| guidance mode / route | `satnav-start-walk` + pinned guidance modules | read |
| phone search results | `g203-compact-panel` successor rules (V9.223 lift) | do not overlap them; the view keeps the results tappable at 390×844 |
| camera | `__GRIDATLAS_PILOTNAV__.camera` lease (§3) | acquire a lease |
| basemap mode | `pilotnav-basemap` | read `get()` |
| FAST level, flight in progress | `pilotnav-flight` | read |
| layers on/off | the shell layer controls (`input[data-layer-id]`) | toggle through the controls only |
| lightning data | `uk-lightning-overlay` (its feed, its periods) | screening reads through it; there is no second fetcher if the overlay exposes the data. If it does not, M4 reuses its pinned feed URL and contract verbatim and says so |
| nearest substation / bands | neon engine `measure.nearestSubstations` / `measure.distanceKm` (`grid_scope` read-only) | screening calls it; no new geodesy |
| lightning click context (v1.1) | Ventus Grid Engine `createLightningContextEngine`, vendored byte-identical at `ventus-grid-engine@69b4e88` and called exactly as gridatlas@f944f8d `atlas/labs/lightning-grid/app.mjs` calls it | allowed as a pinned runtime dependency (`tools/pilotnav/vendor/ventus-grid-engine/<sha>/`, sha256 in `runtime_dependency_pins`). **Parity: PROVEN (v1.2, M5).** `engine/v9-geodesy.js` is git blob `14023f06d4ef2ea806437863bd35dee954c46b11` at both `487ec7bd` and `69b4e88`, and `engine/v9-nearest-search.js` is blob `d2ab3b111eb09f7af3df3a9fce9ad0a9dc1dea99` at both (empty `git diff`); the vendored copies hash to the same blobs. **C2 (v1.3):** `ventus-grid-engine@ad566356a44e006682e956483d569f31ddbb9630` (2026-11-29) also has `engine/v9-geodesy.js` = blob `14023f06` and `engine/v9-nearest-search.js` = blob `d2ab3b11` (`git ls-tree ad56635`). One geodesy, one distance |
| solar projects for lightningContext (v1.2) | `Ventusltd/pipelinenews@704a3c247ae58866533169488b9be7c4f920b73b` `data/atlas/202608261927-atlas-solar-partition-v9-1-00{1..8}.geojson` (the commit that last changed them; identical to main `f5e47cd`) | fetched by commit, each verified by sha256 in the cartridge (`SOLAR_SHA256`) before use; a mismatch or failure is an issue -> PARTIAL, never 0. No moving ref |

## 6. Truth rules shown on screen

- **Caveats (v1.3, one canonical set on both sides; Pilot's wording).**
  - Distances: `STRAIGHT_LINE_CAVEAT` {distance, substation, coverage, headroom} from grid-distance-maths, imported from the copy
    V9.223 already pins (`tools/satnav/vendor/9698781539e549deaa6ecaa4a2b34610c1f9fd29/vendor/grid-distance-maths/src/geodesy.mjs`,
    sha256 `69234c69`), never retyped. Pilot imports the same object through PILOT.estate (pilot-estate.js:418).
  - Lightning: Pilot's OBS + SCOPE verbatim (cosmic@7af3900 `pilot-lightning.js:386-387`): "Optical flashes seen from orbit by the
    MTG Lightning Imager; not confirmed ground strikes. Engine-computed straight-line distances and bearings from a chosen point,
    as GridAtlas shows them. Not recorded fault data, not a lightning current path and not a surge-protection study (specialist
    firms do those). Use it to open a discussion of surge-protection coordination."
  - The earlier v1-v1.2 strings below are superseded by these two sources.
- **Unknown, never zero.**
  - A missing feed shows `UNKNOWN`, not "0 flashes".
  - A missing engine shows "not measured", not 0 km.
  - A missing DEM shows nothing, not 0 m.
- **Lightning caption (verbatim intent):** "Satellite-observed optical flashes, not ground strikes. Straight-line
  distance only. Screening to open a surge-protection discussion with an engineer: not a surge, fault-current or
  fault-path study."
- **Distance caption:** "Straight-line distance. Not a route, connection offer, capacity or access assessment."
- **Unrouted legs:** guidance labels them as SatNav does today.
- **Data credits:** each layer and basemap credit is shown while it is visible.
- **No invented data:**
  - no traffic;
  - no ETA beyond what SatNav already supports;
  - no claimed physical-device acceptance.

## 7. Size, mobile, and test hooks

- **Mobile first.** The reference viewports are 390×844 (primary), 844×390, 1366×768 and 1920×1080.
- **Touch targets** are at least 44 px. No two panels overlap.
- **Collapsed by default on touch.** The view adds at most one compact control row to the existing dock.
- **Test hook:** `window.__GRIDATLAS_PILOTNAV__` is the test surface. Existing hooks are unchanged:
  `window.__lineGpsTest`, `satnavSurvey`, `#orient17a-arrow`, `#satnav-compact`.
- **Invariants every browser test asserts:**
  - one canvas and one map;
  - at most one live GPS watch;
  - no page error;
  - no reload;
  - the production pointer blob is unchanged.

## 8. One MAP deep-link builder (v1.3)

- Every "open in GridAtlas" project link on either side is `buildAtlasV9DeepLink(project)` from
  `Ventusltd/pipelinenews@ce0a1a16f0e15da5502c8b9b45b2c40fcc05056b releases/202611132345-pipelinenews/assets/202609040044-atlas-pointer-deep-link.mjs`
  (sha256 `7ab16bbc704324d177210dd45acd54a684018980df766bdebdd7689a0f7571ae`, 5847 bytes).
  - GridAtlas: vendored byte-identical at `tools/pilotnav/vendor/pipelinenews-ce0a1a1/` (runtime pin) and called by `screening.mjs`
    (`map_links`, same order as `context.nearby_solar`). The engine's own `gridatlas_project_url` (vge `deeplink/contract.js`) is
    left untouched in the engine context and NOT shown.
  - Pilot: the same function, already at `pilot-lightning.js:190-247` (verbatim) and called at :582.
  - Input shape on both sides: `{repd_ref, name, technology, capacity_mw, latitude, longitude}`.
  - Output parameter order: `repd_ref, project, technology, capacity_mw, latitude, longitude, zoom` (zoom 12); `''` when it fails
    closed (no link shown). Test: `tools/pilotnav/deeplink-caveat.test.mjs`.

## 9. Shared substation-search spec (v1.3; HOMING-46 for GridAtlas, SUBFINDER / AZIMUTH-47 for Pilot)

Both implementations must give the same answer for the same query and the same loaded data.
1. **Query kinds.** (a) a UK postcode or outcode, (b) a town or place name, (c) a substation name.
2. **Geocoder (one per host, same providers).** postcodes.io (postcodes, outcodes, places), then OpenStreetMap Nominatim on
   explicit submit, exactly GridAtlas's `unified-native-gazetteer.js` lanes. GridAtlas reads its chosen location from
   `window.__GRIDATLAS_PLACE_SEARCH__.last_location_selection`; Pilot uses its pilot-goto.js lanes, which are ported from
   gridatlas `202611180026-place-global-search-v9-5.js` with the same providers and order. No third geocoder. A postcode point is
   labelled "Approximate postcode location; check the actual entrance."
3. **Provider failure is not "no match".** A failed lookup says the search failed and nothing was checked (M2
   `searchFailureNote`). Never "0 results" for a failed request.
4. **Nearest engine.** Ventus Grid Engine `v9-nearest-search` semantics (blob `d2ab3b11`, identical at 487ec7bd / 69b4e88 /
   ad56635), distances by `v9-geodesy.distanceKm` (blob `14023f06`, R = 6378.137 km). GridAtlas reaches it through the neon
   engine's `measure.nearestSubstations` (same pinned engine); Pilot through `PILOT.estate.nearest`. No adapted copies (the ES5
   `pilot-vicinity.js` nearest() is not used for search).
5. **Eligibility.** Located substations (Point, Polygon, MultiPolygon via `representativePoint`). Minimum voltage 33 kV by default.
   A site with no declared voltage is never ranked as 0 kV: it is listed separately as "voltage unknown", or not counted, and the
   count of such sites is shown ("not counted, not zero").
6. **Ranking and limits.** Nearest first by straight-line km; ties by name then source id. Show the nearest 10 (an optional
   "more" up to 30). No radius cut on the nearest list. A name query matches case- and accent-insensitive substrings of the
   substation name, ranked exact > prefix > substring, then by distance from the current map centre.
7. **Each row.** name, declared voltages, km (2 dp below 10 km, 1 dp above), initial bearing (labelled as a bearing, from the same
   pinned geodesy), and two actions: "Fly here" (one camera lease, CONTRACT §3) and "Navigate" (GridAtlas: `nav-bridge.navigateTo`
   -> `transferSearchDestination`; never a second destination store). Captions: `STRAIGHT_LINE_CAVEAT.distance` and `.substation`.
8. **Empty and unknown.** No data loaded -> "not measured" (UNKNOWN). Loaded but none eligible -> "No eligible located substation
   in the loaded records. Not evidence that none exists."
9. **Parity test.** One fixture of 3 queries (a postcode, a town, a substation name) with fixed geocoder responses and the shell's
   `grid_substations.geojson`; both sides must produce the same ordered (name, km to 1 mm) list.

## Changes
- v1.1 (21:42Z): §5 now allows the M4 lightning click-context engine, as a pinned verbatim vendor block (BRIEF: "PILOT.estate-style verbatim engine blocks"), with a geodesy parity duty against the composition's existing vge pin.
- v1.3 (01:50Z, M5): C2 answered (ad56635 same blobs); §6 caveats = STRAIGHT_LINE_CAVEAT + Pilot lightning wording; §8 one
  deep-link builder (Pipeline News buildAtlasV9DeepLink, vendored verbatim); §9 shared substation-search spec. Base moved to
  08f11b2 (V9.223) per PARALLAX-77 audit; KUIPER-30 T01/T02 commits are not carried.
- v1.2 (21:55Z, M5 GANTRY-91, M1 finished): `extend()` on the frozen root (§4); neon handle corrected to the real `measure.*` / `grid_scope` (§2, §5); the five screening functions incl. `lightningContext` (§4); vge 487ec7bd/69b4e88 geodesy parity proven by identical blobs (§5); solar source pinned to pipelinenews@704a3c2 with per-file sha256 (§5).
