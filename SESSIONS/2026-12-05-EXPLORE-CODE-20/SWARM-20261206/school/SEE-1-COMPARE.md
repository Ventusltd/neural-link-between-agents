# SEE-1 compare: the same substations in See Through and in Drone View 5 (ST-2)

ST-2, the comparison lane of SEE-1 (owner addendum 69; Eggborough added and addendum 71, "adopt See Through's code
verbatim", relayed by the coordinator at about 09:55Z). Machine clock, 7 December 2026, 09:36Z to 10:47Z
(the after half was dropped: addendum 74).
Everything below was measured here unless it names another source.

## For the owner, in five lines

- Drone View 5's substations are flat because the part that draws the plant is switched off: `var BY_RULE = false;`
  in pilot-pylons.js (line 101). See Through draws that plant (gantries, busbars, transformers, bays) by rule.
- Even the fence is drawn only where the data says the substation can be seen: 1,591 of 5,800. Eggborough is one of
  the 853 marked hidden, so Drone View draws it as a square and a light column only.
- Put See Through's model behind Drone View's own camera and lens at your pose, and it still reads as a substation.
  The camera makes it smaller (Drone View's wide lens shows things 2.4 times smaller at the same distance), but it
  is not the reason it looks flat.
- Newer LiDAR would not have changed this: See Through uses no LiDAR at all, and Drone View has it only near Cleve Hill.
- See Through is little better where no mapped line reaches the fence: at Cleve Hill 400 kV it draws the fence and two
  by-rule busbars, with no gantry, bay or tower.

## What was compared (pinned)

| | See Through | Drone View 5 (live) |
|---|---|---|
| code | Ventusltd/kuiper-belt 55cd1ee `see-through/202611020012/` (no change in `see-through/` up to origin/main 2b2d48d), worktree /tmp/vk/build/wt/ST-2/kb | Ventusltd/cosmic 5e6c11a, the pointer to generation 202612070246-a6ce9a7 (5e6c11a changes only pilot-live.json and pilot-state.md from a6ce9a7), built with the tree's own inject.py into /tmp/vk/build/ST-2/site/dv5 |
| proof of bytes | model.js d66749b2..., see3d.js 336f2378..., descent.js f2a01deb..., pf.js 41040e53..., vendor/maplibre-gl.js be9633c4... (MapLibre GL JS 4.7.1) | 69 of the 71 files in the manifest of generation 202612070313-5e6c11a (sha256 e1f2df93..., printed by explore-code run 47740773785's preview-check, built from 5e6c11a) are byte-identical to the local build; build.json and index.html differ by their build stamp. The live generation 202612070246-a6ce9a7 was built from a6ce9a7, whose tree differs only in the two pointer files. pilot.js a4e714ff..., pilot-pylons.js 4f654cb0..., pilot-grid.js 22ec66cb..., pilot-lines3d.js 59aa4023... |
| drawing | MapLibre custom layer, WebGL GL_LINES, on a DEM terrain | Canvas 2D |
| substation | SeeModel.substation(record, data): one function for all 5,800 rows | pilot-grid.js S07 marker squares, pilot-lines3d.js beacons, pilot-pylons.js mapped fence (equipment flag off) |

Shared data: GridAtlas atlas-v9 202608300453 (local clone 7425d712); the OSM outline file
substations-footprints.odbl.json, sha256 455d08e81b85..., the same bytes in See Through's data/, in
globalgrid2050@9a12d0e (which Drone View streams) and in ART-1's copy; both key it by the GridAtlas row.
Drone View also: line points 202612061900 (ART-1's copy) and the TR06 LiDAR tiles from the lidar-tr06 release
(lidar-tr06-tiles.tar.gz, 18,972,513 bytes, sha256 9231f23a...), unpacked at /lidar as the live deploy does
(explore-code run 47740773785, job fast, 03:13:23Z: "21M _site/lidar").

The four sites (row = GridAtlas atlas-v9 grid_substations row; See Through's index is the same, checked on its nine
saved Overpass files):

| site | See Through link | row | OSM outline | Drone View pose (#at=lat,lon,height,heading) |
|---|---|---|---|---|
| Thorpe Marsh | `#sub=Thorpe%20Marsh&view=3d` | 3446 "Thorpe Marsh", 66 kV (the exact name wins the search) | 59 x 37 m | 53.57809,-1.08390,68,300: the owner's, verbatim. Row 3446 is 245 m ahead at bearing 301: the pose looks at the same site |
| Cleve Hill | `#sub=Cleve%20Hill&view=3d` | 1810 "Cleve Hill 400kV Substation" | 77 x 88 m | 51.33710,0.94352,68,300: the owner's geometry, 245 m short of row 1810 |
| Bicker Fen | `#sub=Bicker%20Fen&view=3d` | 1326, 400/132 kV | 332 x 432 m | 52.93031,-0.21779,68,300: the same geometry |
| Eggborough | `#sub=Eggborough%20Substation&view=3d` | 2057, 400 kV | 249 x 296 m | 53.71774,-1.11650,320,242: the owner's height and heading (09:37 screenshot); the position is mine, 1 km short of row 2057 by the Drax to Eggborough line. ST-5 used 53.73018,-1.07702 on the line, 3.9 km out |

The 400 kV Thorpe Marsh Substation (row 530, 204 x 185 m) is 460 m behind the owner's camera, out of view.

## How it was seen

- Five browser runs of the six granted (the sixth not used: addendum 74), each through brun.sh: headless Chromium
  158.0.8127.88 with SwiftShader (`--use-angle=swiftshader --enable-unsafe-swiftshader`), 390 x 844, DPR 2, touch,
  iPhone user agent, reduced motion off, service workers blocked. Script: /tmp/vk/build/ST-2/scripts/st2_bench.py.
  Run 1 (09:50Z): See Through's end states and its model through Drone View's camera. Run 2 (09:58Z): Drone View 5's
  arrival and frame time, and See Through on the real clock. Runs 3 (10:14Z) and 4 (10:19Z): void sequences (my clock
  error, below). Run 5 (10:21Z, 48 s): void, my pause margin of 10 ms was already past; Playwright's words: "Clock.pause_at:
  Error: Cannot fast-forward to the past". Run 6: not used.
- The proxy refuses the outside hosts. Its words, from curl, for basemaps.cartocdn.com, server.arcgisonline.com,
  s3.amazonaws.com, overpass-api.de, ventusltd.github.io and code.globalgrid2050.com:
  `curl: (56) CONNECT tunnel failed, response 403`. Not retried or routed round. So, in these pictures:
  - See Through: CARTO's dark-matter style is answered by a stand-in with one black background layer; without it the
    map never loads and the 3D view never opens (descent.js enter3d needs mapState 'ready'). Esri imagery (88 to 139
    tile requests a site) and AWS terrain (19 to 31) are refused: **the model stands on black, at height 0**, under
    the caption "REAL MAP NEEDS THE INTERNET". Overpass is refused (one request a site) and none of the four sites is
    among the nine saved answers (rows 9, 201, 229, 259, 324, 350, 463, 578, 2392), so every interior part here is
    by rule. On the owner's phone Overpass answers live, and mapped busbars, transformers, portals and buildings
    replace by-rule parts where OpenStreetMap has them.
  - Drone View 5: Esri and AWS refused, so the ground is its "Imagery offline: stylised grid"; GridAtlas, line
    points, outlines and LiDAR are answered locally.
- Live, with imagery (GitHub logs, read only; ST-2 dispatched nothing): drone-view-browser run 47740773735 (push of
  5e6c11a, 03:13Z), job "sheet chromium-mobile": the live page and that commit give the same cells, Thorpe Marsh
  233 m tilt 12: 34 Esri tiles, 0 failed; Cleve Hill: 43 tiles, 0 failed. ST-5's walk run 47793676625 (09:48Z): live
  Drone View 5 at the owner's pose, 43 Esri tiles, 0 failed (ST-5's ledger note). Imagery is the one layer the local
  Drone View pictures lack; it changes nothing drawn at a substation.
- A2's headless harness (no browser) for Drone View's draw records and script cost:
  /tmp/vk/build/ST-2/scripts/probe_dv5.mjs, output /tmp/vk/build/ST-2/probe_dv5.out.

## Site by site: what each draws

Counts are the renderers' own: See Through's `SeeThrough3D.state().stats`, Drone View's `PILOT.pylons.stats().frame`.

**Thorpe Marsh, row 3446 (66 kV)** (sheet-thorpe.png)
- See Through: fence MAPPED (2.4 m rails, posts every 8 m) on the OSM outline; 9 bays with 9 lattice gantries by rule
  (66 kV class: 8 m high, 8 m bays: corner posts, frames, X bracing); 1 busbar by rule (5.5 m high) with droppers; bay plant
  (boxes) and insulator strings; no transformer or building (none mapped, none by rule at this class); 68 towers
  (66 at mapped vertices, 2 infill) on 7 arms (8.8 km) with sagged 66 kV conductors that land on the gantries;
  17,873 segments. On a 59 x 37 m outline the 9 by-rule bays do not fit: one bay's gantry and plant stand outside the
  fence (crop_thorpe_final.png).
- Drone View 5: a 66 kV marker square (3.8 px, violet, constant size) with a light column and the label "Thorpe Marsh";
  the mapped fence of row 3446 and two other seen outlines (3 fences); no gantry, busbar, transformer, bay or
  building; 49 towers in view (10 lattice, 7 frame, 18 bar, 14 mast) with conductors, at the mapped points of the lines;
  each line also drawn flat on the ground in its voltage colour to the substation's point.

**Cleve Hill 400kV, row 1810** (sheet-cleve.png)
- See Through: fence MAPPED and two busbar runs by rule (three phases on posts), nothing else: BAYS 0, TOWERS 0,
  220 segments. No GridAtlas line comes within 40 m of the outline (model.js:52 CAPTURE_M, :230-246), so no bay,
  gantry or tower is made; the busbar rows run past the outline's southern edge (crop_cleve_final.png).
  **Nearly as flat as Drone View.**
- Drone View 5: the same fence (row 1810 is seen), a marker and column, labels for five neighbours (Cleve Hill Solar
  Park 5653 is "not recorded", so no fence; London Array substation and SVC pods), 7 towers and the 400 kV line passing.

**Bicker Fen, row 1326 (400/132 kV)** (sheet-bicker.png)
- See Through: fence MAPPED; 9 bays, 9 gantries (400 kV class: 16 m high, 26 m bays), 3 busbars (10 m), 4 transformers
  by rule (14 x 9 m boxes, 7 m high), droppers, bay plant; 60 towers (59 mapped, 1 infill) on 9 arms (16.6 km) in 400 kV
  blue and 132 kV green; 17,480 segments. Seen through Drone View's camera it still reads as a substation.
- Drone View 5: fence, marker and column, "Bicker Fen Substation"; 400 and 132 kV ground strokes meeting at the point;
  32 towers in view; no plant.

**Eggborough Substation, row 2057 (400 kV)** (sheet-eggborough.png)
- See Through: fence MAPPED; 3 bays, 3 gantries, 2 busbars, droppers, bay plant; 40 towers (all at mapped vertices)
  on 3 arms (13.8 km); 10,707 segments.
- Drone View 5: **no fence**: PILOT.seen answers 'hidden' for row 2057. A marker, a column and the label; the pylons
  are drawn well (54 in view: 20 lattice, 16 frame, 18 bar), which is what the owner saw at 09:37; the one fence in
  view is Eggborough Glass's (row 3133, 66 kV).

## Scale and placement against OpenStreetMap

- Fence: both draw the same OSM outline, keyed by the same row, at its mapped place. With See Through's map given
  Drone View's camera and lens (pitch 18.3 degrees down, vertical field 77.8 degrees), row 3446 comes out about
  135 css px across at the owner's pose, as the same outline does in Drone View 5 (about 140 to 160 px).
- Interior plant, See Through only: sizes by voltage class (model.js `plant()`: 400 kV gantries 16 m, bays 26 m,
  busbars 10 m high, transformers 14 x 9 m and 7 m high; 66 kV gantries 8 m, bays 8 m), laid out by rule along bays that face the
  landing lines; nothing surveyed, and the page says so (BY RULE). Mapped OSM portals, busbars and transformers are
  used where Overpass answers (none here). The layout can overflow a small outline (Thorpe Marsh 3446).
- Towers: See Through infers them along GridAtlas line geometry (pylons-real.js rules: vertices merged under 60 m,
  infill at the class span); Drone View 5 stands them at the line-points release's mapped points. Heights by class
  in both (400 kV 50 m, 275 kV 46 m, 132 kV 27 m; 66 kV 20 m in See Through, a mast with one bar in Drone View).
- Ground: flat in both pictures here (terrain refused). Live: See Through drapes on AWS terrarium to z15; Drone View
  on AWS z12, blended with EA LiDAR 1 m only inside TR06 (Cleve Hill).

## Motion on arrival

- See Through: a flight down through the Kuiper field to the site (about 8 s), then the map tips to pitch 60 over
  2.2 s while the porthole opens (1.3 s), then the build-up on model.js's timeline (line 54): the fence draws itself
  from 1.0 s over 1.6 s; gantries rise from 2.3 s (0.8 s each, 0.07 s apart); busbar posts and transformers from
  3.0 s; busbars draw themselves from 3.5 s; bays and droppers from 3.6 s; towers rise outward from 4.1 s to 8.3 s
  (0.7 s each), each span strung when both its towers stand (0.55 s); the busbars flash as the last span is strung and
  settle to full colour. The camera reframes (pitch 62 over 2 s), draws back as the towers march (pitch 64, zoom -0.4
  over 4.2 s), then orbits, easing up to 4.5 degrees a second. No picture-by-picture record: runs 3 to 5 failed on my
  clock handling (below), and run 2's real-clock frames show only the end state here; the schedule below is exact.
The build-up per site, from model.js itself run in node with the inputs the page gave it here (outline, GridAtlas
lines, no Overpass detail; /tmp/vk/build/ST-2/scripts/st_timeline.cjs, output st_timeline.json). It reproduces the
page's segment counts exactly (17,873, 220, 17,480, 10,707). Times in seconds from the start of the build-up:

| part (motion) | Thorpe Marsh 3446 | Cleve Hill 1810 | Bicker Fen 1326 | Eggborough 2057 |
|---|---|---|---|---|
| fence (draws along) | 1.00-2.60 | 1.00-2.60 | 1.00-2.60 | 1.00-2.60 |
| gantries (rise) | 9: 2.30-3.66 | none | 9: 2.30-3.66 | 3: 2.30-3.24 |
| busbar posts (rise) | 1 run: 3.00-3.70 | 2: 3.00-3.75 | 3: 3.00-3.80 | 2: 3.00-3.75 |
| transformers (rise) | none | none | 4: 3.00-4.16 | none |
| bay plant (rise) | 9: 3.30-3.90 | none | 9: 3.30-3.90 | 3: 3.30-3.90 |
| busbars (draw along, then flash) | 3.50-4.10 | 3.50-4.10 | 3.50-4.10 | 3.50-4.10 |
| bays and droppers (draw along) | 3.60-4.20 | none | 3.60-4.20 | 3.60-4.20 |
| towers (rise, nearest first) | 68: 4.10-8.77 | none | 60: 4.10-7.68 | 40: 4.10-7.92 |
| spans (strung) | 4.59-9.11 | none | 4.59-8.02 | 4.59-8.26 |
| end (energise) | 9.55 | 5.59 | 8.47 | 8.71 |

- Drone View 5 with a pose link: no camera motion (the pose is put back at once, hovering: pilot.js 1680-1682); a note
  card about pylons for the first seconds; fences rise to 2.4 m (0.7 s) and draw along (1.6 s) from about 1 s; pylons
  rise nearest first in a wave (0.24 s a span, 0.7 s each). Thorpe Marsh: 0 standing at 0.3 s, 23 at 2.0 s, 325 at
  6.0 s, 354 at 10 s. Nothing inside a fence moves, because nothing is there (arrival-<site>.png, bottom rows).
- On this machine SwiftShader draws See Through at 2 to 3 frames a second, and its timeline runs on absolute time, so
  on the real clock the build-up is over before a few frames are drawn (run 2's pictures, kept as evidence of that);
  a phone with a GPU draws every frame. Run 1's sequence was void for another reason (below).

## Frame time

Not phone numbers: this machine has two cores under load and no GPU. ST-5's GitHub runs and a phone give those.
- Drone View 5, Canvas 2D in headless Chromium: frame intervals median 33 ms at Thorpe Marsh, 17 at Cleve Hill, 33 at
  Bicker Fen, 83 at Eggborough (p90 50, 33, 67, 100); its own budget meter's work per frame P50 4.8, 1.5, 2.7, 2.4 ms
  (P95 10.6, 8.6, 14.1, 11.3). On A2's harness (script only, no painting) 2.1, 2.5, 2.5 and 5.6 ms.
- See Through, WebGL in SwiftShader: frame intervals median 483, 300, 433, 483 ms (p90 0.87 to 1.32 s); the model
  layer's own render call takes 0.0 to 0.4 ms for 166, 5, 159 and 94 GL_LINES draw calls, so the time is the CPU
  rasteriser's, not the model's. Building the model at arrival: 33 to 147 ms, packing 1 to 259 ms.

## Ranked gaps: what makes Drone View 5 look worse

Kinds: MODEL (what is built), RENDERER (how it is drawn), DATA (LiDAR, OSM, GridAtlas), CAMERA.

1. **MODEL, switched off: no plant.** pilot-pylons.js:100-101 `var BY_RULE = false;` ("Equipment by rule inside a fence
   (See Through model.js:269-413) is assumed: ONE flag, off until the owner rules"). Drone View 5 draws no gantry,
   busbar, transformer, bay, dropper or building anywhere. At the owner's pose with Drone View's own lens, See
   Through's model of the same row reads as a substation; Drone View's is a fence, a square and a column.
   Closed by ST-3's adoption (addendum 71).
2. **DATA rule in the renderer: the seen gate.** Drone View draws even the fence only where PILOT.seen(substation) is
   'seen' (pilot-pylons.js:406): 1,591 of 5,800 rows in SEEN_SUB (pilot-lines3d.js:72), from the substations' own
   OSM tags (location, building, layer: pilot_lines3d_place.py sub_tag). Eggborough 2057 is one of 853 'hidden';
   3,356 are 'not recorded'. See Through draws every row and labels it (FENCE MAPPED or ESTIMATED, BY RULE). The
   adoption closes this only if the model is not gated on PILOT.seen.
3. **RENDERER: lines arrive on the ground, not at height.** Drone View strokes each route flat to the substation's
   point (lines are never lifted, owner addendum 5) and the conductors stop at the last pylon ("the line lands here: no
   tower, no span", pilot-pylons.js:168). See Through stops a line
   at the outline and strings its conductors from the last tower to a gantry at height, with droppers to the busbar,
   so the lines visibly land. Closed with 1 if the adopted model carries its bays and spans.
4. **CAMERA: wide lens, low and unframed.** Drone View's lens is 77.8 degrees vertical (f = 0.62 x 844 px,
   pilot.js:988) against MapLibre's 36.9 (focal lengths 523 and 1,266 css px): everything is 2.4 times smaller at the
   same distance. The owner's pose is 68 m up, 18 degrees down and 254 m from row 3446, so a 2.4 m fence is about
   5 px tall, an 8 m 66 kV gantry would
   be 16 px and a 16 m 400 kV gantry 33 px. See Through frames the compound (fit to 140 to 700 m, pitch 60 to 64,
   about 360 m away at Thorpe Marsh with the narrower lens), then orbits. Needs a framing move on arrival or a lens
   choice in Drone View; it does not need WebGL.
5. **MOTION (MODEL timeline, RENDERER): no build-up.** Drone View's only arrival motion is pylons and fences rising;
   See Through's fence, gantries, plant, busbars drawing themselves, bays, towers marching, energise flash, draw-back
   and orbit are what read as "the animation". Comes with 1 if the timeline is adopted. Needs a ruling first:
   GRIDATLAS-WAY rule 12 says estimates never animate, and all of See Through's plant here is by rule.
6. **RENDERER: line look.** Both use #9cdbff hairlines at alpha 0.85. See Through draws antialiased GL_LINES with
   premultiplied blending and a depth fade (450 m plus 2.5 m per metre of height, to 4 km) and lights busbars when
   energised; Drone View strokes 1.25 px Canvas 2D paths with no depth fade at substations. Small next to 1 to 5.
7. **DATA, OSM detail.** See Through asks Overpass live for mapped busbars, transformers, portals and buildings inside
   the outline (nine sites saved in data/osm); Drone View reads none. The adopted cartridge needs the same query, or
   every interior part stays by rule. GridAtlas lines decide the rest: where no line comes within 40 m of the outline
   (Cleve Hill 1810) See Through builds no bay, so the adoption alone leaves such sites nearly flat.
8. **DATA, LiDAR: not the cause.** See Through uses no LiDAR (AWS terrarium to z15). Drone View has EA LiDAR 1 m only
   in TR06 (Cleve Hill). Newer LiDAR (ST-4: Cleve Hill has EA point clouds from October 2020, 2022 and 2024 newer
   than the composite) would improve the ground and could later size and place plant, but it would not have made
   these substations less flat: the plant is switched off (1) and gated (2).

## Pictures and their SHA-256

Under /tmp/vk/build/ST-2/ on the build machine (PNG; the Neural repository takes text only). Device pixels
780 x 1688 for single frames. Run 1 frames are the end state reached through the clock error (valid as end states);
run 2 frames are on the real clock. The dvcam frames of run 2 drifted 3.6 to 4 degrees in bearing while the orbit ran.

```
af164a5b6a0d1b674d325cb37af65a9937cd98f0406f370b209f11d2be0da88f  sheets/sheet-thorpe.png  Thorpe Marsh: See Through own camera | its model through Drone View camera and lens | Drone View 5, same pose
17e904d4da06322821638c412390973468988b963b521acdd4145c16113466f4  sheets/sheet-cleve.png  Cleve Hill, the same three columns
8b4aa20d8b80011d0e4ccf10815b0e405e685e591247c02092bfb2c4f1d6ed9c  sheets/sheet-bicker.png  Bicker Fen, the same three columns
ef64ff135da019ec1ddd21fd1511238670e5ffc6fa6555b13b6caedcf5f97d09  sheets/sheet-eggborough.png  Eggborough, the same three columns
b6190d2735be6f4ec92356b8c9d4322696195ad562034ba02f7c6d35f561597a  sheets/arrival-thorpe.png  arrival: See Through on the real clock (end state only on SwiftShader) above Drone View 5 at 0.3 to 10 s
b1a2fafd5bc98b385f6e02f15625398adffdddbbeefc0be201af24b38aafdf9a  sheets/arrival-cleve.png  arrival, Cleve Hill
d4bc5aaa26b5ad9761a53db50bb070c9cdbcf325c998c96909c0ad3768215072  sheets/arrival-bicker.png  arrival, Bicker Fen
cdab28ffd983160237f3b7d2615a8fec2353b8308e6f6d977068e9655f3b4777  sheets/arrival-eggborough.png  arrival, Eggborough
44a5e3b0bcf4f127017ba2bb765bba96b2ab9dbaafcf71f8eb341ace39510d7a  crop_thorpe_final.png  See Through, Thorpe Marsh 3446 enlarged: one by-rule bay outside the mapped fence
ecdaf53a1edfaae0950fc549430036da5d54371f7e3b3f84d13c42b0d058745c  crop_cleve_final.png  See Through, Cleve Hill 1810 enlarged: fence and two by-rule busbar runs
1a7da4d15ba35c33b5940bb0fd039cd065eb5c21d04d6180d7d6c459f3897ba2  shots/both/see_thorpe_final.png  See Through, end of arrival, own camera (run 2)
107ec94eb4e0465c449b453de73a55fd3baa9ac7a2bb7288d7eb29f4f0ad538c  shots/both/see_thorpe_dvcam.png  See Through's model through Drone View's camera and lens (run 2)
3ea116f3ddf7a0834098c43cb96f2d8ca6217097dabc57cf69c66d0153397205  shots/both/dv5_thorpe_t10.0.png  Drone View 5, 10 s after ready (run 2)
806a95564e92995119ef570ddc5bff9c5569e80fe6cf162e2b510c5a5b063b75  shots/see/see_thorpe_final.png  See Through, end of arrival, own camera (run 1)
18ef7bc1ba431ef99703a560e9ccd594fb9b8834ae7101134e18a007d0ea77e4  shots/see/see_thorpe_dvcam.png  See Through's model through Drone View's camera and lens (run 1)
1048feb9478e5dcec1ccaabb107cf4ebb8a7548afcbe6ec039c2a819637f9be4  shots/both/see_cleve_final.png  See Through, end of arrival, own camera (run 2)
dda8416869d0688b457add0d98fc72dd620224318e1bb8736d0e40d3db97362b  shots/both/see_cleve_dvcam.png  See Through's model through Drone View's camera and lens (run 2)
e5691a3643aa6382f4fa1d7dcf227e4d61085e8482df79b08619ed6551c6b127  shots/both/dv5_cleve_t10.0.png  Drone View 5, 10 s after ready (run 2)
5cc7c46c6d55c8f43a9cf6b1004a1ee9a139aaab1f04bb3e0b44977876c42000  shots/see/see_cleve_final.png  See Through, end of arrival, own camera (run 1)
cb50c6b36fd61a4731430946b480c82f5c376fe3de44642524911fa229ea0d3f  shots/see/see_cleve_dvcam.png  See Through's model through Drone View's camera and lens (run 1)
7bb8164048b7816ac485e5a8ab261aca3ac3662ad8266054ae55d758a4357c5f  shots/both/see_bicker_final.png  See Through, end of arrival, own camera (run 2)
03f3c5d400e11290a4c517aa205d025a4fa5e2d51a855ba1de61e08b6baf5a06  shots/both/see_bicker_dvcam.png  See Through's model through Drone View's camera and lens (run 2)
69b3724c9d5043dfd17236768043a73dbc823913917272fab4d6362b1bde6ba6  shots/both/dv5_bicker_t10.0.png  Drone View 5, 10 s after ready (run 2)
7b0561291bf2e1aac0dcd815184c27473ddf5c400961005e0d78b44359db3e20  shots/see/see_bicker_final.png  See Through, end of arrival, own camera (run 1)
cca8eb352245c16bd38d97ef34ea71f86c0e72dee024ab8f413b0be9726d9110  shots/see/see_bicker_dvcam.png  See Through's model through Drone View's camera and lens (run 1)
54352e38bb76f40238e80f78702ac87e7bf11c704b0be1be3a9c699391cd518b  shots/both/see_eggborough_final.png  See Through, end of arrival, own camera (run 2)
9ef089f5bd6f6029c60cc5dd9e31d09787a679b09c2414ed02c2ac9656d14e93  shots/both/see_eggborough_dvcam.png  See Through's model through Drone View's camera and lens (run 2)
f0181ce54075ab153fbc1b06b1f764f43b0a9b6749aa3791a0572d91c232cba0  shots/both/dv5_eggborough_t10.0.png  Drone View 5, 10 s after ready (run 2)
2f2fb1fdcc809ca9b43eee6d6e95e9e7423a49b351e20c69152f309175046a50  shots/see/see_eggborough_final.png  See Through, end of arrival, own camera (run 1)
2eaa887cabd786ccd2389a3ab281572422dbd8e9a47df9f94c99c88983bfb10a  shots/see/see_eggborough_dvcam.png  See Through's model through Drone View's camera and lens (run 1)
```


## Not run, and what only a person or a phone can accept

- No imagery, terrain or Overpass locally (proxy, above); no WebKit and no phone here (ST-5 and V2-QA run those on
  GitHub). Frame times above are this machine's, not a phone's.
- My error, three times: runs 1, 3 and 4 passed Playwright's `clock.pause_at` a time in milliseconds, and
  Playwright for Python reads a number there as seconds (`playwright/_impl/_clock.py` parse_time: `int(time * 1000)`),
  so the page clock jumped about 56,000 years. Run 1 and run 4 (paused after the build) threw the timeline straight to
  its end: their "sequence" frames all show the finished model, which stand as end states, not as a sequence. Run 3
  (paused before the build) fired every pending timer, the line files' 30 s abort timers among them, so its models were
  built without lines (LINES OFFLINE): its pictures are not used. Run 5 passed seconds with too small a margin and
  stopped at once (above). Not a vaccine for the
  products; a lesson for the rig, filed with the run.
- The Eggborough position is a reconstruction; the owner's screenshot gave heading and height only.
- `gh release view lidar-tr06` was refused, word for word: "non-200 OK status code: 403 Forbidden body: GitHub GraphQL is
  not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...)". The REST route it names
  (`gh api repos/Ventusltd/cosmic/releases/...`) listed and gave the release asset.
- Rule 1: nothing in either product was changed; nothing committed to cosmic or kuiper-belt; nothing pushed except the
  Neural ledger and this page through neural.py, which pushes the Neural repository by design.
- Not a vaccine: a comparison of designed behaviour (the BY_RULE flag and the seen gate are deliberate), evidence for
  ST-3 and a ruling, not a code fault.

## Black cells in the satellite ground (for FLY-1)

- My local Drone View pictures cannot show them: Esri imagery was refused here, so every Drone View picture above
  stands on its "Imagery offline: stylised grid" ground; no black mark in them is an imagery fault.
- The live satellite renders exist only on GitHub (pictures not downloadable here). Their logs give a dark share:
  pixels under grey 12 in the box (20,150)-(370,650) of the 390 x 844 phone picture (drone-view-browser.yml:594-600).
  Run 47740773735, job "sheet chromium-mobile", 03:13-03:15Z, live page and 5e6c11a identical:
  | place (pose) | 233 m, tilt 12 | 500 m, tilt 35 | 2,500 m, tilt 35 |
  |---|---|---|---|
  | Thorpe Marsh (53.5755438,-1.0894264, hdg 240) | 34 tiles, dark 0.058 | 9 tiles, 0.060 | 0 tiles, 0.107 |
  | Abham | 40 (34 live), 0.003 | 14, 0.003 | 0, 0.081 |
  | Cleve Hill | 43, 0.013 | 0, 0.007 | 0, 0.118 |
  | 275 kV line W of Thorpe Marsh | 29, 0.006 | 14, 0.002 | 5, 0.137 |
  All with 0 tiles failed and the credit naming Esri.
- Where and why (my reading, not verified on a picture): the near-black share jumps to 8 to 14 % at 2,500 m, tilt 35,
  at all four places, and there the cell counted no new tile (or 5). At tilt 35 the horizon is above the box
  (y about 56 px), so the box is all ground: about a tenth of the ground then shows near-black. That fits ground left
  outside the imagery tile window at that height, showing the dark base colour (#020507), rather than tiles that failed
  (0 failed). At 233 m the share is 0.3 to 6 %, Thorpe Marsh highest (its fields, water and the sky edge are candidates).
  FLY-1 can confirm from the sheet cells (artifacts of run 47740773735) at those poses.

## After: not taken

The owner ruled at 10:35 (addendum 74) to leave See Through unchanged and deep-link to it from Drone View, and ST-3
stopped at 10:40Z, so run 6 was not used. What exists: ST-3's pkg/ST-3 6533527 with WP01's three hunks (inject.py,
pilot.html, LICENSE-MANIFEST.md, as in ST-3's ST-3-ci tree) built at /tmp/vk/build/ST-2/site/st3; on A2's harness the
cartridge picks Eggborough row 2057 although PILOT.seen says hidden (gap 2 would close), and the vendored script does
not load there, so only a browser could show it.
