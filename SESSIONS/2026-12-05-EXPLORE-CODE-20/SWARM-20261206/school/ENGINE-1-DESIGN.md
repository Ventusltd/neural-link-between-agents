# ENGINE-1 design: one animation engine for the UK grid, gathered from what Drone View already has

ART-1, 7 December 2026, about 00:20Z by the machine clock; revised about 01:05Z (H1's renderer-neutral advice, walk by link, owner addendum 61 on the stylised-grid view) and about 01:55Z (addenda 62 to 66: the catalogue, dated views, the shell cartridge, TF20's words, LIDAR-1's handoff). Owner addendum 55; orders/ENGINE-1.md; the coordinator's ruling at 00:05Z (H1's advice): tonight a facade only. Read with school/GRIDATLAS-WAY.md (rules 1, 8, 10 and 11 apply here).

## For the owner, in five lines
- `grid-engine.mjs` is one file that names the parts of Drone View that draw the grid, and drives them through four calls: `init`, `setData`, `frame`, `dispose`.
- Tonight it wraps the existing parts without changing any of them. Its pictures must match train 4c's exactly, and a test checks that.
- After the night's release, code moves into it one piece at a time. Each move gets a side-by-side test and is declared as kept, improved, changed or removed.
- Nothing is taken away without your say-so. The September and October pylon art is the standard each move is judged against.
- It is not a second engine. Ventusltd/ventus-grid-engine holds the grid's maths; this file holds the drawing. One reuses the other.

## 1. What already exists (read before writing)
**Ventusltd/ventus-grid-engine@ad566356** (read at that commit). It is the estate's engine for *maths and contracts*, with no DOM, no network and no drawing. engine/geo-core.js (the one haversine), geo-shapes.js, v9-geodesy.js, v9-nearest-search.js, network-topology.js, site-tile.js (wireframe rule R5: 2,048 m BNG LiDAR tiles, receipts, a polite fetch schedule, the survey-year test), and electrical modules (fault level, voltage drop, rating envelope). Drone View already reuses part of it: pilot-vicinity.js and pilot-lightning.js carry its geo-shapes bodies verbatim.
- **Reusable by ENGINE-1:** geo-core and v9-geodesy for every distance (in place of the 111,320 m-per-degree shortcuts in pilot-pylons.js and pilot-lines3d.js, but only after a side-by-side test, since the pictures would move by centimetres). v9-nearest-search for "nearest substation". **site-tile.js as the contract for LiDAR substation meshes** (see section 5). network-topology for the substation cards.
- **Not there, so not duplicated:** a renderer, level of detail, animation, a ground. Those exist only in Drone View. ENGINE-1 is their single home.

**Drone View's drawing parts today** (cosmic train/4c-pre 39fcfe3 plus pkg/ART-1 1cb2c87), all plain scripts on the `window.PILOT` bus:

| Part | File (owner lane) | What it draws or decides |
|---|---|---|
| Core camera, frame loop, satellite ground | pilot.js (core; B06's tile windows, `drawSat`) | the camera, projection, sky, imagery tiles with fine and cover windows |
| Ground to the horizon | pilot-horizon.js (A6) | the wire ground past the imagery |
| Ground modes, credit, picture date | pilot-modes.js, pilot-view.js | Satellite, Grid Highway, Map; attribution |
| Lines by voltage, substations | pilot-grid.js (W05; A7's correction) | 400/275/132/66 kV and 5,800 substations, find and jump |
| Lines in 3D, seen sections | pilot-lines3d.js (LINES3D; D6's `cls`) | routes, `seenPoints`, classify, colours, "voltage not stated" |
| Wide layer at every height | pilot-zoomout.js (B11) and pilot-budget.js (A7's law) | 132 and 66 kV at every height, thin strokes above 25 km |
| Level of detail and phone budget | pilot-budget.js (PERF, A7, ART-1) | tiers by height, the shared segment pool, the tower reserve, the frame-time governor |
| Pylons, conductors, fences | pilot-pylons.js (N4, ART-1) | the simulator's lattice, attach and sag at mapped points; the rise; the fence |
| Flow and glow | pilot-dark.js, pilot-darkfx.js (D7) | moving dots only on seen overhead sections; unknown as its own class |
| REPD pins | pilot-repd.js (W06) | projects, "not stated" when the size is unknown |
| Lazy loading | pilot-need.js (B14) | loads a module when first needed; first load at most 1,200,000 bytes |

**Grid Explorer, energy-transition-simulator/202612062324** (globalgrid2050@b6146debe70245604bcd1063c1c8b8ebf2ed2759, published 6 Dec 23:31Z; GE1 is writing school/GE-WALK-STUDY.md). Its walk, ground and wire modules are byte-identical to September's 202609282123 (SHA-256 first 12: walk-fps.js 4c98ade47981, lidar-stream.js 07050332e0f8, wire-look.js 83e1f68dcdf4, morph.js 17e9c99485d4). Its pylons-real.js differs from September's only by the GridAtlas address (gridatlas.globalgrid2050.com in place of ventusltd.github.io/gridatlas, which since GridAtlas's CNAME of 6 Dec 02:18Z answers with a cross-origin redirect that Safari refuses) and by load errors shown on screen. That is the "grid animation gone missing" the owner reported, fixed there. ENGINE-1 reuses these **vendored verbatim with repo@sha rows in LICENSE-MANIFEST.md, never rewritten**; where they need MapLibre's camera they are kept whole and wrapped:
- **mod/walk-fps.js: walk mode as the ground-level camera.** Eye 1.7 m above the terrain, 1.4 m/s walk and 6 m/s run, a body radius of 0.35 m, a WGS84 metres-per-degree, joystick and drag-to-look on phones, and solid tables. It goes in as the engine's `camera: 'walk'`; Drone View's flight camera stays as `camera: 'fly'`.
- **mod/lidar-stream.js with lidar-stream/r5.mjs: terrain draping from measured ground.** Rule R5 in the browser: the 2,048 m tile under the view, DTM then DSM at least 40 s apart, an 8 m wire grid at each node's own DTM height, DSM minus DTM as posts, and "no measured ground here" (never 0 m). It is the same rule as ventus-grid-engine's site-tile.js. It joins the ground part beside B06's imagery and A6's horizon.
- **world/bng.mjs and world/ostn15.mjs with its data**: the one BNG to WGS84 conversion (OSTN15 where loaded, Helmert otherwise, and the label says which).
- **mod/pylons-real.js and mod/morph.js: the wireframe pylons, conductors and the rise.** They are already the reference: their `lattice`, `attach`, sag and cubic ease are carried in pilot-pylons.js. The remaining parts move next, with a draw-record test against the overlay's own output. These are the infill rule (kept off: none at assumed or infill points), the footprint drop and the one-colour wire look.
- **mod/wire-look.js**: the distance fade (450 m on foot, plus 2.5 m per metre of height, up to 4 km) and the #9cdbff hairline. Drone View already uses that colour.
LIDAR-1's visitor's-eye substation meshes sit on that same ground: the walk camera, the R5 ground and the meshes share one coordinate frame (place-frame and BNG) and one receipt form.

## 2. The API (facade v0, tonight)
`grid-engine.mjs` is an ES module. Nothing in the page loads it yet: the first load is 1,198,270 of 1,200,000 bytes. Tests, the bench and later the page (through B14's loader) import it.
- `init(host = globalThis, opts)` resolves when `host.PILOT` is ready. It returns an engine object and lists which parts are present (`parts()`: name, file, version, owner), read from the bus and never assumed.
- `setData(sources)` hands over what the parts accept at run time: `{ pylons: fn(kind, box) }` goes to `PILOT.pylons.source`. Sources read only at page load (`?ga=`, `?lp=`, `?fp=`) are reported as `deferred` with the address that would carry them; nothing is silently ignored.
- `frame(camera, t)` sets the camera `{ lat, lon, agl, hdg, tilt, view? }` with the core's own instant flight (`PILOT.flyTo`, standing off `agl / tan(tilt)`), so the pose is the same as ART-1's bench. It returns what was drawn: pylon stats, budget state, level of detail. `t` is reported back but not imposed: the core owns the clock tonight.
- `dispose()` removes everything the facade added (sources, listeners) and leaves the page as it found it.
- `stats()` gives one record per part, for the sheet and the gate.

## 2b. Renderer-neutral (H1's advice, adopted 00:4xZ)
The four calls name no renderer. `frame(camera, t)` takes a camera in metres and degrees and returns counts, never canvas
calls, so a GPU back end can come later as one bounded module behind the same calls, not as a rewrite.
The 2D-canvas ceiling, measured so far, beside MapLibre GL (which GridAtlas and Grid Explorer already use, with setTerrain):

| | Drone View today: Canvas 2D (pilot.js) | MapLibre GL 4.7.1 custom layer (Grid Explorer overlay) |
|---|---|---|
| Line work per frame | budgeted: shared pool 4,000 / 4,000 / 3,500 segments by tier, plus the tower reserve 6,000 / 5,000 (ART-1); every vertex projected in script | not budgeted: one draw call per block. September at Thorpe Marsh, 294 m: 20 lattice towers = 2,920 tower segments + 672 conductor segments (bench run 1) |
| Projection | script, per vertex or per tower (affine below 220 px) | vertex shader |
| Occlusion | none: no depth buffer, so lines show through towers and ground. Ordering is by layer and by distance only | depth buffer shared with the terrain (renderingMode '3d'): terrain hides what is behind it |
| Terrain | heights read in script (PILOT.ground, bilinear), a few towers re-read each frame | DEM in the GPU (setTerrain), draped imagery, queryTerrainElevation |
| Resize | setting the canvas size clears it: the black frame (fixed: resize at a frame start) | the map handles it inside its own render loop |
| Measured cost | pylon layer 1 to 7 ms of script a frame at 300 m on A2's harness (loaded 2-core host; N4's cut 0 to 2.5 ms) | not measured tonight |

Still to measure (PF1, one browser run): segments per frame until the 90th-percentile frame passes 28 ms with CPU
throttling, the ground's drawImage cost, and overdraw. Until then, a GPU decision would be a guess. If it comes, it
will be a bounded module (a MapLibre custom layer, or a WebGL context of our own) behind the same four calls, with
the same picture sheet as its acceptance test.

## 2c. Views are first-class, and the stylised grid stays (owner addendum 61)
The owner: "Especially I love the dark view navigator mode". That is the stylised-grid look: the cyan wire ground, the blue line at the horizon with moving dots, orange substation outlines and the HUD. Today it is the 'sat' view when imagery is offline: pilot.js mode 'grid', credit "Imagery offline: stylised grid". It sits beside 'highway' (Grid Highway: pilot-dark's opaque wire ground and the glow) and 'map'.
The engine treats the view as a parameter of `frame` and `init`, never as a hidden default: `{ view: 'sat' | 'highway' | 'map' | 'grid' }` goes through PILOT.view.set, and 'grid' is TF1's selectable mode once it lands. At the same pose, each view must give the same pixels before and after any engine step. That is a column of ART-1's sheet and a cell of TF8's.
Note for the sheet: imagery hosts are refused on this machine, so every Drone View picture ART-1 takes is the stylised grid, which is the look the owner likes. A satellite column cannot be pictured from here.

## 2d. Walk stays in Grid Explorer tonight (H1)
No port of walk-fps.js into the canvas tonight. Drone View gets a "Walk here" link that opens Grid Explorer (202612062324 or its successor) at the same place and heading. Section 1's reuse list stands for later, verbatim with repo@sha.

## 2e. Dated views of a site (owner addenda 63 and 64; SAT-1 builds the data)
Arriving at a site, the person can flick through extra dated pictures of a 5 x 5 km box: construction progress or flood conditions. They are always added and never replace anything. In the catalogue this is a layer slot, `dated`: a list of entries `{ date, source, label, box }`, shown over the satellite inside the box, one at a time or as a quick flick. Each entry shows its date and source on screen. It is not built; the facade lists it as 'not built'.

## 2f. A cartridge in the shell (SHELL-1, owner addendum 65; IG6 leads)
ENGINE-1 registers as a cartridge through the PILOT API. A throw inside it stops only the engine, with one plain line on screen ("Grid engine stopped; the rest is running"), and the shell carries on. Facade 0.1.3 does that inside `frame()`, with a test, until IG6's register/hook shape lands; then it moves to that shape. One known breach of "no reaching into other cartridges' state" is said in the file: pilot-grid.js has no public switch API, so the catalogue uses the GRID panel's `_api` (on, state, setOn). The fix is a public hook on the grid cartridge in IG6's shape, not a deeper reach. Where it lives: cosmic, with the live pointer, sealed generations and gate (the coordinator's correction at 01:50Z). Ventusltd/drone-view holds heavy data only.

## 2g. Every row says what it is made of (TF20)
Each ground and layer in `catalogue()` carries a `says` line in TF20's words (VIEW_WORDS, LAYER_WORDS in pkg/TF20-4 headless/model_words.mjs). For example, Satellite reads "photographs (picture date not recorded) on the terrain model (not LiDAR)", and Pylons read "estimated positions (mapped points of the line); shape and sag procedural (by voltage class); drawn below 2,500 m". In train 4c the pylons' words are also drawn on screen beside the nearest standing pylon (pkg/ART-1 4306fdc), because the credit line keeps them out of a phone's sight.

## 3. Budgets (kept, measured)
- First load: unchanged; the engine is never in it. LiDAR meshes load below about 2 km, pylons below 6,000 m.
- Segments per frame on a phone: the shared pool 4,000 / 4,000 / 3,500 by tier, plus the tower reserve 6,000 / 5,000 / 2,500 (ART-1). Thinning is said in words.
- Frame time: the governor targets 28 ms at the 90th percentile and steps quality down and up. Its resize now comes at the start of a frame (the black-frame fix). ENGINE-1's red line is a drop below 30 fps at Thorpe Marsh on the phone profile. Measured on A2's harness at 300 m, the pylon layer costs 1 to 7 ms of script time per frame on this loaded 2-core machine (N4: 0 to 2.5 ms). Real-phone timing is not measured tonight.

## 4. What it inherits, improves, changes, removes
- **Inherits:** everything in the table above, unchanged, plus the September and October pylon art (pylons-real.js `lattice`, `attach`, sag, morph's cubic rise, carried in pilot-pylons.js with their licence rows).
- **Improves (tonight, through ART-1, not through the facade):** the lattice from 8 px; pylons up to 6 km and at speed; a tower reserve; the black frame.
- **Changes:** nothing in the facade.
- **Removes:** nothing. Retiring an old file needs a side-by-side test and the owner's say-so (GRIDATLAS-WAY rule 1).

## 5. Room for LiDAR substation meshes (LIDAR-1)
**What a 2D canvas can take (H2, checked against the code, 7 December):** Drone View draws on a 2D canvas (pilot.js:85, `cv.getContext('2d')`), and no pilot*.js on train/4c-pre uses WebGL. So until a GPU back end exists (section 2b), `setData({ meshes })` takes what the canvas can draw. Two things: (a) a Terrarium height raster, where alpha 0 means no data, never 0 m; (b) footprint polygons with heights (massing). A binary glTF mesh per substation (LIDAR-1-STUDY item 5) waits for the GPU module. Every element carries exactly one label: measured, LiDAR-derived or procedural. TR06's ground for Drone View 5 is a DTM (bare earth) only. It is drawn and labelled as ground, never as structures.
A slot, `meshes`, takes LIDAR-1's format when it lands. Expected shape: per substation, a receipt in site-tile.js's form (source, product, release, survey year, tile, sha256) and a compact mesh. It draws below about 2 km, lazily, as a cartridge with its own SHA-256, never in the first load. Labels are honest: "massing from open LiDAR, metre scale, not equipment-level". Where the survey predates the build, the mesh is said to be pre-construction ground and is not drawn as the asset (site-tile rule 9). Pylons from LiDAR, if LIDAR-1 finds them, replace "mapped point" with "measured", and the label changes with them.

**LIDAR-1's handoff (school/LIDAR-1-HANDOFF-ART-1.md), mapped onto the engine:** read `index.json` first (a few kB: bbox, files with bytes and sha256, lazy_bytes, as_built_check, licences), and only below about 2 km of a site. Draw in this order, because each is what a 2D canvas can show: `preview.png` as a ground overlay (cheapest); then `height.png` / `ground.png` (Terrarium, 1 m cells, row 0 north, alpha 0 = no data) with `classes.png` (1 ground, 2 structure, 3 vegetation, estimates) for massing; then the footprint polygons and `towers.json`. `mesh.glb` waits for a GPU module. On screen: "estimated from LiDAR, not a survey"; each input's attribution from `manifest.inputs` (EA, OGL v3); "(c) OpenStreetMap contributors" wherever a footprint is drawn; and, unless `as_built_check` says the survey postdates the build, that the current equipment has not been verified. No procedural equipment is drawn on top as if measured. Phone measurements (bytes, draw calls, memory, frame rate at 390x844, red below 30 fps at Thorpe Marsh) are ENGINE-1's to make, and are not made yet.

## 6. Order of moves (after the night's ship)
1. Facade with its identity test (tonight).
2. The pylon art: pilot-pylons.js's pure parts and Grid Explorer's remaining pylon parts (verbatim, repo@sha) (`plan`, `shape`, `lattice`, `attach`) move first, with a test that compares draw records byte for byte.
3. Level of detail and the budget (A7's law; ART-1's reserve).
4. Lines (pilot-grid's line layer, pilot-lines3d) and the wide layer (B11).
5. Flow (D7); ground (B06, A6, and Grid Explorer's lidar-stream R5 draping); the walk camera (walk-fps.js); REPD.
6. LiDAR meshes.

Each step ships as a preview generation, carries a cartridge SHA-256 (GV1), and passes the CVAA vaccines and ART-1's sheet. No cell of the sheet may get worse than N4 or ART-1.

## 7. Checks
- headless/test_grid_engine.mjs: the same page driven directly and through the facade gives the same draw records, call for call. The facade adds no layer and no listener after `dispose()`.
- headless/test_art1_gate.mjs: lattice counts, conductors at the tower top, pylons only at mapped points, thinning in words, the resize order.
- art1_bench.py: the matched-pose sheet at four places and eight heights, with animation frames.

vaccine filed: none yet (IG4 turns sections 3 and 7 into vaccines); not a vaccine: section 6 is a plan.
