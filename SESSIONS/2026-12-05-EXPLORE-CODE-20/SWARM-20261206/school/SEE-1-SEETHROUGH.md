# SEE-1 study (ST-1): what See Through does to make a substation look good, part by part

By ST-1, the study lane of SEE-1, 7 December 2026, written 09:54-10:02Z by the machine clock. Read only: no product file was changed, nothing was committed in a code repository, and nothing was pushed. No browser was run; every figure is from the code or from Node runs of it (scripts and outputs in school/SEE-1-SEETHROUGH-work/).

The owner's question, verbatim: "compare substation animation code from see through vs https://code.globalgrid2050.com/explore-code/pilot/#at=53.57809,-1.08390,68,300 it just doesn't seem as good as see through maybe newer lidar images will help?" His ruling at 09:38 (addendum 71) is to adopt See Through's code verbatim as a fresh new version. So this study also says what that code needs from its host. The host contract itself, with file and line for every call, is in school/SEE-1-FOR-ST3.md (= /tmp/vk/build/ST-1/FOR-ST3.md).

**Sources, pinned.**
- See Through: Ventusltd/kuiper-belt@55cd1ee (main), see-through/202611020012/. The folder has not changed since b556e48. Blobs:

  | file | blob |
  |---|---|
  | model.js | f4f93e96 |
  | see3d.js | 76d49437 |
  | pf.js | 786a9caf |
  | descent.js | 5a81bceb |
  | NOTICE.md | 0c1fb675 |
  | LICENSE.md | 8b08d72a |
  | data/substations-footprints.odbl.json | 3ac172cd |
  | vendor/maplibre-gl.js (MapLibre GL JS 4.7.1) | 2caee97b |

- Drone View: cosmic@5e6c11a (Drone View 5) tools/explore/theme. Blobs: pilot-pylons.js b0e26da6, pilot-grid.js 0f3d63d2, pilot-lidar.js 2511b293, LICENSE-MANIFEST.md a70569c7.
- Lines: GridAtlas atlas/releases/202608300453-atlas-v9/data. Blobs: grid_400kv 79a00646, grid_275kv 156267fd, grid_220kv 6320cca1, grid_132kv 5110929c, grid_66kv e8fec041.

**Keys.**
- m = model.js, s = see3d.js, p = pf.js, d = descent.js, N = NOTICE.md, L = LICENSE.md (all See Through).
- PY = pilot-pylons.js, GR = pilot-grid.js, L3 = pilot-lines3d.js, LI = pilot-lidar.js, PJ = pilot.js, LM = LICENSE-MANIFEST.md (all Drone View).
- ML = the vendored MapLibre 4.7.1. It is minified, so it is cited by function, not by line.

## For the owner, in five lines

- See Through looks better above all because it draws a whole substation by rule. It puts a gantry where each line arrives, then adds busbars, transformers, bays and the wires between them, and stands them all up in 3D (m:269-413). Drone View 5 draws a marker, a light column and the mapped fence (ST-2 has the pictures). Equipment inside the fence is switched off there (PY:100-101, `BY_RULE = false`), so its substations are flat.
- The look comes from three things: very fine lines (one device pixel, half a screen point on a phone), one steel colour for all structure, and colour only on the wires. Distance fades it, and it is seen from a fixed three-quarter view from above.
- The motion: it builds itself in engineering order in 5.6 to 9.6 s (fence, gantries, plant, busbars, bays, then towers marching out), lights up, then circles slowly.
- Newer LiDAR would not change this. The model takes only ground heights from terrain (m:13-14). Its equipment comes from a rule, or from OpenStreetMap where mapped. LiDAR could later give measured heights and footprints (ST-4's lane).
- At your pose, See Through's "Thorpe Marsh" is the 66 kV compound (row 3446), 243 m dead ahead at bearing 300.8. The 400 kV station (row 530, 462 m away at bearing 232) gets two gantries and no towers.

## 1. What model.js builds, and from what

### 1.1 Inputs (m:3-8; the page passes them at s:191-195)

- **record** `{ i, name, lat, lon, volt }`: one row of the public substation table (d:386).
  - Only `volt` decides sizes: it is split on `;:,`, converted to kV and sorted high to low (m:56-60).
  - A missing voltage is drawn as the 33 kV class, and the model says so: 'not in the public file: 33 kV class assumed' (m:206-207).
  - Measured: row i is GridAtlas atlas-v9 grid_substations.geojson feature i for all 5,800 rows (positions within 2e-5 degrees, voltage strings identical; rows.txt).
- **footprint**: the OpenStreetMap outline of that row from data/substations-footprints.odbl.json, which holds 5,612 rings matched by feature index (contains 5,550, near 62, none 188) (s:35-44, s:189).
- **lines**: GridAtlas atlas-v9 grid_{400,275,220,132,66}kv.geojson. Only coordinates are used; names and tags are never read (s:45-58).
- **others**: outlines of the other substations within 6 km (s:75-78, s:194).
- **osm**: one Overpass answer for the site's box, parsed into busbars, bay lines, transformers, portals and buildings (m:455-477). It comes from a saved file in data/osm/, of which there are 9 (Cowley, Leatherhead, Drumcashellone, Rodley, Bramley, Walpole, Drakelow, East Claydon, Staunch), or else from a live Overpass query, or else nothing (s:60-74). Thorpe Marsh, Cleve Hill and Bicker Fen have no saved file.

### 1.2 Sizes estimated by voltage class

Plant (m:41-50; "estimates, typical GB air-insulated values"). Transformer length and width are half-sizes; height is full.

| class | gantry height | bay width | phase pitch | busbar height | insulator | transformer [half-length, half-width, height] |
|---|---|---|---|---|---|---|
| 400 kV and up | 16 m | 26 m | 6.5 m | 10 m | 3.5 m | 7, 4.5, 7 m |
| 220 to 399 | 14 | 21 | 5.2 | 9 | 2.8 | 6, 4, 6 |
| 132 to 219 | 10.5 | 12 | 3.0 | 6.5 | 1.6 | 4, 2.8, 4.5 |
| 66 to 131 | 8 | 8 | 2.0 | 5.5 | 1.0 | 3, 2, 3.5 |
| 33 to 65 | 6.5 | 5.5 | 1.3 | 4.5 | 0.6 | 2, 1.5, 2.6 |
| below 33 | 4.5 | 3.5 | 0.7 | 3.2 | 0.3 | 1.2, 1, 1.8 |

Towers (m:31-37). The table is from the owner's pylons-real.js:19-23. The 220 kV class reuses 275's geometry with an orange wire. The 66 kV class is an estimate added in See Through (m:23-24, m:30).

| class | height | base half-width | cross-arms (m) at 0.62 / 0.77 / 0.92 of height | insulator | span | catenary a |
|---|---|---|---|---|---|---|
| 400 | 50 m | 6.0 m | 10.5 / 12.0 / 9.0 | 4.5 m | 360 m | 1500 |
| 275 | 46 | 5.5 | 9.5 / 11.0 / 8.2 | 3.4 | 340 | 1400 |
| 132 | 27 | 3.2 | 4.6 / 5.3 / 4.1 (at 0.60 / 0.76 / 0.92) | 1.8 | 280 | 1100 |
| 66 | 20 | 2.4 | 3.2 / 3.8 / 3.0 (at 0.60 / 0.76 / 0.92) | 1.2 | 220 | 900 |

Other estimates:
- A fence with no mapped outline is a square of half-side 90 m (275 kV and up), 40 m (132), 25 m (66) or 15 m (below), and is drawn dashed (m:51, m:216, m:110).
- Constants (m:52): towers within 60 m are merged (MERGE_M); each span is drawn in 12 segments (SEG); arms are followed for 4.5 km (ARM_M); a line counts if it passes within 40 m of the fence (CAPTURE_M).
- The model header states the estimates: "gantry, busbar and transformer sizes, bay layout where OpenStreetMap has no detail, the 66 kV tower class" (m:23-24).

### 1.3 The parts

1. **Fence** (m:101-115, m:213-220). The mapped outline, or the estimated square. Posts stand about every 8 m (each edge is cut into round(length / 8) panels) and are 2.4 m tall. A mapped fence has rails at 0.1, 1.2 and 2.4 m. An estimated one draws only half of each panel's top and bottom rail, so it reads as dashed (m:110). Each vertex carries s, its fraction of the way round the perimeter, so the fence draws itself round the site (m:108).
2. **Landings: where lines arrive** (m:230-267).
   - Every GridAtlas line whose box reaches within 4.5 km plus the compound's radius, and that passes within 40 m of the fence, is split at its point nearest the compound centre (m:243-251).
   - Each half that reaches at least 120 m beyond the fence counts as an arriving circuit (m:256). It is followed for 4.5 km (m:255), and its crossing of the fence is found (m:257-262).
   - Lines of every class are captured, not only the station's own voltage (m:234-236).
3. **Gantries** (m:269-306). One per landing, highest voltage first (m:271).
   - Placed just inside the crossing: inset min(8, max(2, 0.15 x the short half-side)) (m:274-275). The beam runs across the incoming line (m:276).
   - Crowded gantries are pushed aside in steps of bay width + 3 m, alternating sides (m:277-280).
   - A mapped OpenStreetMap portal within 50 m moves the gantry onto it, along with the portal's direction and width (m:281-288). Mapped portals left unused become extra gantries (m:290-294).
   - Each gantry has two lattice columns, each with four corner posts, square frames and X bracing (m:116-126). The column width is max(0.5, 0.07 x height) and the panel height is max(1.2 m, 1.4 x width).
   - A truss beam joins them, of depth max(0.6, 0.08 x height), with a zigzag web (m:127-134, m:302-304). Three insulator strings hang at the phase pitch (m:305).
4. **Busbars** (m:308-349).
   - As mapped (power=busbar, and line=busbar or bay ways) (m:311-317).
   - Otherwise one bar per voltage class, up to three classes of 11 kV and above, along the compound's long axis. Its half-length is max(8, min(hw - 6, 0.72 hw)), and it is offset across the short axis by 0, by +0.32/-0.36, or by +0.45/0/-0.45 of the half-depth. At 220 kV and above it is doubled (m:318-329).
   - Every bar has three phases on post insulators about every 20 m, with a cross-beam (m:333-340), and conductors at busbar height (m:341-347).
5. **Transformers** (m:356-379).
   - As mapped: a node, or a way turned into an oriented box (m:358-365).
   - Otherwise only at sites with at least two voltage classes. Their number is round(area / 14,000 m²) at 275 kV and up, round(area / 5,000) at 132 and round(area / 2,000) below, kept between 1 and 4, in a row across the middle (m:366-370).
   - Each has a tank, five radiators on one side, a conservator on top and three bushings rising to 1.5 times the tank height (m:374-378).
6. **Buildings** (m:380-389). Only as mapped, and only inside the fence. Height is levels x 3.5 m, else the height tag, else 6 m. "Nothing is invented where none is mapped" (m:380).
7. **Bays** (m:391-406). From each gantry's three phases to the nearest busbar of the same voltage; any other voltage is penalised by 100 km (m:350-354). The conductors sag through two posts at 0.35 and 0.65 of the way, at 0.55 and 0.6 of the busbar height. The first post carries a small box, a breaker or isolator (m:396-405).
8. **Droppers** (m:407-413). From the transformer bushings to the nearest busbar on the high side, and to the second class's busbar on the low side, sagging.
9. **Towers and spans** (m:415-446; towersOn m:170-197).
   - Placement along each arm:
     - a tower at every mapped vertex, except where vertices are under 60 m apart (m:173);
     - infill towers at the class span where vertices are far apart, flagged est (m:178-179);
     - none at the first point, where the gantry takes the line (m:184);
     - none inside its own outline (m:185);
     - the arm stops where the line enters another substation's outline (m:186-187).
   - Each tower faces along the bisector of its neighbours (m:190-195) and is drawn with the owner's lattice: four legs, diamond-braced below the waist, three pairs of cross-arms, an earth-wire peak (m:149-167).
   - Conductors: six phases and an earth wire, with parabolic sag span² / (8a) in 12 segments (m:434-441). The first span is a terminal span from the gantry's three phases: half sag, six segments, no earth wire (m:435-439).
10. **Honesty in the model** (m:206-208, m:214-216, m:296, m:314, m:328, m:365, m:370). The fence is mapped or estimated; busbars and transformers are 'n mapped', 'n by rule' or none; gantries are 'x at mapped portals, y by rule'; towers are counted as mapped vertices or infill. see3d shows a line built from these: the kV, BY RULE, BAYS n TOWERS n, FENCE MAPPED or ESTIMATED (s:338-350).

### 1.4 What it builds at the owner's site and two others (Node, model.js unchanged, the page's inputs; site.json, probe.txt)

| row | name | volt | fence | busbars | transformers | gantries (by line class) | towers (vertex / infill) | segments | groups | ends at |
|---|---|---|---|---|---|---|---|---|---|---|
| 530 | Thorpe Marsh Substation | 400 kV | mapped, 11 points | 2 by rule | none | 2 (275 kV lines) | 0 | 1,172 | 11 | 5.59 s |
| 3138 | Thorpe Marsh 275 | 275 kV | mapped | 2 by rule | none | 6 (2 x 400, 4 x 275) | 23 (21 / 2) | 7,262 | 69 | 8.71 s |
| 3446 | Thorpe Marsh | 66 kV | mapped | 1 by rule | none | 9 (2 x 400, 7 x 66) | 68 (66 / 2) | 17,873 | 166 | 9.55 s |
| 1326 | Bicker Fen Substation | 400 and 132 kV | mapped | 3 by rule | 4 by rule | 9 (5 x 400, 4 x 132) | 60 (59 / 1) | 17,480 | 159 | 8.47 s |
| 1810 | Cleve Hill 400kV Substation | 400 kV | mapped | 2 by rule | none | 0 | 0 | 220 | 5 | 5.59 s |

- The owner's link and See Through's search. The deep link `#sub=Thorpe%20Marsh` types the name and presses GO (d:926). The search prefers an exact lower-case name (d:399-418), so it lands on row 3446, the 66 kV compound named "Thorpe Marsh". The owner's Drone View pose looks straight at that row: 243 m away, bearing 300.8, against a heading of 300.
- Row 530, the 400 kV station, draws no towers. Its two landings are 275 kV lines. Their towers are cut by the rule that stops at another outline: without `others` it would draw 2 towers. Atlas-v9's 400 kV lines land at the 275 kV and 66 kV compounds instead (3138 and 3446).
- Cleve Hill draws a fence and busbars only: no GridAtlas line passes within 40 m of either Cleve Hill outline, even with `others` empty.
- A tower is "mapped" here because it stands on a mapped vertex of the line; the vertex itself is not tagged as a tower. Towers stand on lines whatever their tag. The earlier study measured 20,118 of 56,085 towers nationwide on ways tagged power=cable (reports/SEETHROUGH-STUDY.md, section C, the bullet on addenda 5 and 16).

## 2. The arrival build-up: the T timeline and its easing

- **Clock.**
  - Starts at enter (s:169). It is backdated by up to 1.8 s when the model is built, so the camera's tip counts (s:216).
  - Runs on see3d's own requestAnimationFrame (s:244-257) until exit. render reads only X.t (s:136).
- **Per group.** x = (t - t0) / dur.
  - Mode 'rise' scales every height in the group by ease(x), a cubic in-out: 4x³ in the first half, then 1 - (-2x + 2)³ / 2 (s:94, the owner's morph.js:30) (s:141, shader s:83).
  - Mode 'reveal' draws only the part of the group whose s is at most x (s:141). The fragment shader discards the rest mid-segment, so a wire grows smoothly along its length, not segment by segment (s:86).
- **Order and times** (m:54 and each group's t0):

| part | starts | lasts | mode |
|---|---|---|---|
| fence | 1.0 s | 1.6 s | reveal round the perimeter |
| gantries | 2.3 s, 0.07 s apart | 0.8 s each | rise |
| busbar posts | 3.0 s, 0.05 s apart | 0.7 s | rise |
| transformers | 3.0 s, 0.12 s apart | 0.8 s | rise |
| buildings | 3.2 s | 0.8 s | rise |
| bay plant | 3.3 s | 0.6 s | rise |
| busbars | 3.5 s | 0.6 s | reveal |
| bays and droppers | 3.6 s | 0.6 s | reveal |
| towers | 4.1 s, rank by rank outward, one rank every min(0.24 s, 4.2 s / ranks) | 0.7 s each | rise |
| spans | 0.7 of the way through their tower's rise | 0.55 s | reveal |

  Rank r of every arm starts together (m:417, m:426-431). The model ends at max(4.1 + ranks x step + 1.25 s, 4.6 s) (m:450-451).
- **Camera** (s:183-185, s:217-218, s:261).
  - The camera tips over on entry: pitch 60, bearing -24, 2.2 s.
  - When the model is ready it frames it: pitch 62, at a reach of extent x 2.2 + 80 m, kept between 140 and 700 m (x 0.75 on a portrait phone), 2.0 s.
  - When the towers start it draws back: zoom -0.6 (-0.4 on a phone) and pitch 64, over 4.2 s.
  - Each move uses the same cubic ease (s:206).
  - Computed from those constants for row 3446 on a 390 x 844 phone: framed from about 164 m up and 309 m back, 28 degrees below the horizontal; drawn back to about 202 m up and 415 m back. For row 530: 389 m up and 731 m back, then 479 and 982. These are arithmetic, not a browser measurement.
- **Energise** (s:259, s:142, s:146). From end - 0.1 s, busbars, bays and droppers brighten from alpha 0.55 to 1 over 0.5 s. The busbars flash up to 1.9 times brighter, peaking 0.35 s in. This reads as switching on.
- **Afterwards** (s:262, s:283-286). At end + 0.6 s a soft ping plays and the camera starts to orbit, easing in over 2 s to 4.5 degrees a second, until the visitor touches anything.
- **Skip** (s:256, s:327, s:332). A tap or the space key jumps the clock to end + 1.2 s.
- **Reduced motion.** see3d has no reduced-motion setting.

## 3. How see3d.js draws it

### 3.1 Map and ground
- The page's own MapLibre GL JS 4.7.1 map is tipped into 3D (d:291-298, `antialias: true`).
- Under it: Esri World Imagery as a raster layer (d:304-306, made visible for 3D at d:380) over AWS Terrarium terrain, raster-dem with maxzoom 15 and exaggeration 1 (s:23, s:172).
- MapLibre asks the terrain for height at the camera's tile zoom and gets 0 above z15, so see3d clamps those queries to z15 or coarser (s:173-178, s:221-226).
- A dark sky with fog at the horizon is set (s:179: sky #0b1830, horizon #3a5470, fog #1d2c3c, fog-ground blend 0.6).
- GridAtlas's flat line layers are off by default (d:309, d:1040 `grid: false`), so the visitor sees photograph, terrain and the wire model only.

### 3.2 Packing
- Vertices become Mercator offsets from the anchor, through pf.js's exact WGS84 tangent plane, memoised per point (s:97-106).
- Heights go in a separate per-vertex ground array, blended between each support's two grounds (s:107-111).
- Each ground is read from the terrain every 0.4 s for 20 s and whenever a terrain tile lands, at most 300 a frame (s:229-243).

### 3.3 Shaders (s:81-86)
- Vertex: `u * vec4(p.xy, (g - u_e + p.z * u_rise) * u_mz, 1)`. The anchor is folded into the matrix in double precision (s:126), the method of the owner's overlay.html:34-38 withAnchor. The matrix is MapLibre's customLayerMatrix (ML drawCustom; detail in FOR-ST3 section 3).
- Fade: alpha = clamp(1 - max(w - near, 0) / fade). near is the camera-to-centre distance; fade is 450 m + 2.5 m per metre of camera height, at most 4 km (s:156-162), the rule of the owner's world/fade.mjs.
- Fragment: discard past the reveal parameter; premultiplied colour out.

### 3.4 Lines, colour, blending
- `gl.LINES` only. see3d never sets a line width, so every line is one device pixel. MapLibre renders at min(devicePixelRatio, 2) (d:161-163, d:297), so on a phone a line is half a screen point, smoothed by MSAA (`antialias: true`).
- Structure is one colour, #9cdbff (the owner's wire-look.js:17; m:40), at alpha 0.85, premultiplied, blended (ONE, ONE_MINUS_SRC_ALPHA) (s:135, s:140).
- Conductors keep the GridAtlas voltage colour, brightened (m:31-39), then mixed 55:45 with the steel tone (0.75, 0.9, 1.0) so they read over imagery (s:144-145). The 400 kV blue becomes about (0.48, 0.68, 1.0); 275 kV red becomes (0.89, 0.57, 0.62); 132 kV green becomes (0.45, 0.90, 0.67). Spans are at alpha 0.9 (s:143).

### 3.5 Lighting and depth
- There is no lighting or shading: no normals, one flat colour per group. The fade, the fog and depth occlusion are the only depth treatment.
- For '3d' custom layers MapLibre sets depth test LEQUAL with writes, in the same depth range it uses for its terrain mesh (ML drawCustom; drawTerrain uses LEQUAL ReadWrite in depthRangeFor3D). So a hill hides the wires behind it.

### 3.6 Level of detail and frame cost
- There is no level of detail. Every segment is drawn every frame (s:137-150); far towers vanish only through the fade.
- One drawArrays per group: 11 to 166 calls and 2,344 to 35,746 vertices at the sites above.
- Positions are uploaded once per model (STATIC_DRAW, 16 bytes a vertex); ground heights are re-uploaded only when a height moves by more than 2 cm (s:123-124, s:238).
- Per frame the CPU sets uniforms per group and, for the first 20 s, runs up to 300 terrain queries. The model is built once: 1 to 84 ms in Node (the first call includes warm-up). That is not a phone figure; ST-5 measures frames.
- MapLibre's own terrain and raster drape cost more than the model does.

## 4. Why it reads well

1. **It is complete.** Every part a visitor expects is there, in a plausible arrangement: fence, a gantry where each real line arrives, busbars, transformers, bays with breakers, droppers, and towers walking away along the real route. Where OpenStreetMap is silent, the rule fills in by voltage class (m:23-24). Drone View draws the fence only (PY:100-101). This is most of the difference the owner sees, and it is content, not rendering.
2. **Things stand up, at true scale.**
   - The heights rank clearly: fence 2.4 m, busbars 3.2 to 10 m, gantries 4.5 to 16 m, transformers up to 10.5 m with bushings, towers 20 to 50 m. Everything sits on a 1:1 photograph at zoom 15.5 to 18.
   - Seen obliquely (pitch 60 to 64), the verticals give the plan a third dimension, and the size order tells the eye what is near and what is far.
   - Silhouettes: each gantry is a goalpost (two lattice legs and a truss beam, m:302-304) set across its incoming line, and each tower has the familiar three-arm outline (m:163-165). Both read as "substation" and "pylon" at a glance, before any detail resolves.
3. **Fine, uniform line work.**
   - Hairlines (one device pixel, MSAA, alpha 0.85) keep dense lattices legible. A tower is 146 segments whatever its class, and a gantry 190 to 280; at a coarser width these would clog into blobs.
   - Where steel is dense, overlapping lines build up opacity, so towers and gantries read as solid at a distance.
   - One structure colour, with colour reserved for wires, keeps the scene calm and makes the circuits stand out.
4. **Depth cues.**
   - Perspective from above at a three-quarter angle: bearing -24 avoids views where the front and back of a frame overlap.
   - Hills hide what is behind them. A distance fade (aerial perspective) dissolves far towers into the photograph. Fog at a dark horizon.
5. **Motion that explains.**
   - The build runs in construction order. Each piece eases in and out. Starts are staggered (0.05 to 0.12 s), so the compound comes up as a wave.
   - Wires draw themselves along their length. Towers march outward as the camera pulls back, which leads the eye from the compound along the circuits.
   - The energise flash marks completion. The slow orbit afterwards gives continuous parallax, the strongest depth cue a wireframe has: without motion a lattice is ambiguous.
6. **It frames every site the same way.** A reach fitted to the compound (s:217) and fixed angles mean every one of 5,800 rows arrives composed, from the same rule (m:9).
7. **It is honest in the drawing itself.** An estimated fence is dashed (m:110, m:216), and the line of words says BY RULE and FENCE MAPPED or ESTIMATED (s:343-345).

## 5. Drone View 5's substation today, for contrast (code at 5e6c11a; ST-2 makes the pictures)

- **Marker.** A filled square 3 to 6 px across by class, dark outline, nearest names labelled (GR:413-438).
- **Light column.** An additive beam 45 to 260 m tall by class, scaled up with height above ground (L3:46-47, L3:260-296).
- **Fence.** Mapped outline only, and only when the substation is "seen" (PY:403-411). Rails 2.4 m high, posts every 8 m once they are 4 px tall, a 1.6 s reveal. These numbers come from See Through (PY:31-34, PY:492-511).
- **Pylons.** Only at mapped points of seen overhead sections, below 2,500 m, in five forms from mast to exact lattice (PY:79-81, PY:427-456), within a segment budget (phone 7,000; PY:82, PY:546-549).
- **No equipment inside the fence.** `BY_RULE = false`, "off until the owner rules" (PY:100-101).
- **Lines.** 1 CSS px steel at alpha 0.9 over a 2.5 px dark edge for near towers (PY:612-621), on a canvas scaled by min(devicePixelRatio, 2) (PJ:984-987). On a phone that is 2 device pixels against See Through's 1, and 5 counting the edge.
- **Ground.** AWS Terrarium z12 everywhere (PJ:119-120). EA LiDAR 1 m only inside OS square TR06, through PILOT.groundSource (LI:1-3, LI:12-14). Thorpe Marsh is outside it.

## 6. What depends on WebGL, and what a 2D canvas can do the way pilot-pylons.js does

| feature | in See Through | 2D canvas (PILOT view: projectXYZ, PJ:366) |
|---|---|---|
| geometry | model.js, pure JS (no WebGL) | the same file, verbatim |
| projection | the matrix in the vertex shader | projectXYZ per vertex. Or, when the compound is small on screen, PY's affine form: project the origin and three axes, then each vertex is a sum (PY:449-452) |
| rise | u_rise in the shader | multiply z by ease(x) before projecting |
| reveal | fragment discard at v_s | cut each segment at (rev - s0) / (s1 - s0) on the CPU: the same picture |
| fade per vertex | interpolated varying | alpha per segment in 4 to 8 depth bands, one Path2D each, as pilot-lines3d's depth bands (L3:21) |
| hairlines with MSAA | one device pixel, antialias: true | `lineWidth = 1 / dpr` (half a CSS px). Canvas 2D antialiases |
| premultiplied blend | blendFunc | globalAlpha with source-over: the same for one colour per path |
| one draw per group | drawArrays | one stroke per colour and depth band: fewer strokes than groups |
| hills hiding wires | MapLibre's depth buffer | none in 2D. Painter's order does not hide lines. Fine on flat sites |
| terrain mesh, sky, fog | MapLibre | Drone View draws its own ground and sky (dark look kept) |
| cost | GPU: trivial | CPU: project 2 vertices a segment (2,344 to 35,746) and stroke them. Needs a budget like PY's. The compound alone (no towers) is 1,172 to 4,112 segments at these sites; towers and spans are the rest (15,304 at row 3446) |

So everything visible except hills hiding wires can be drawn in 2D. The cost is CPU per frame. A sensible 2D fallback would:
- draw the compound groups only (fence, gantry, busbar posts, busbar, transformer, building, bay plant, bay, droppers);
- leave towers and spans to pilot-pylons, which already follows the seen-overhead rule;
- use exact projection when the compound is near and the affine form when it is small.

The owner's ruling allows WebGL in an isolated cartridge with a fallback (SEE-1.md, ruling 2), so this is the fallback path, not the main one.

## 7. Can model.js (and see3d.js) be vendored verbatim? Globals, inputs, licence

- **model.js is self-contained with pf.js.**
  - Both are classic IIFEs with 'use strict' (m:25-26, m:490; p:5-6).
  - model.js reads `root.STPF` once at load (m:27), so pf.js loads first, and writes `root.SeeModel` (m:488-489).
  - No DOM, no network, no WebGL. It uses Object.assign and Math.hypot (ES2015).
  - pf.js uses ES2018 object spread (p:66) and writes `root.STPF` (p:217-218).
  - 52 KB raw, 18 KB gzip together.
  - Copied byte for byte they keep their blob ids (f4f93e96, 786a9caf), which is what Drone View's manifest records (LM:12-14).
- **see3d.js** is also a classic IIFE (s:18, s:389) and writes window.SeeThrough3D (s:388). Its host needs are in FOR-ST3: a map shim, the custom-layer render with a Mercator-to-clip matrix, detached DOM, its data/ folder, and its own clock.
- **model.js's inputs** are the record and the data object of section 1.1. Its output is `{ v, groups, grounds, anchor, frame, ring, stats, extent, timeline, end }` (m:450-451). Coordinates are metres on the anchor's tangent plane (m:11-12).
- **Licence and NOTICE.**
  - See Through is offered under CERN-OHL-S v2 (L:5-7; N:3).
  - Every code origin is Ventus Ltd's (N:4): model.js parts from globalgrid2050 pylons-real.js and substations.js (N:13; m:18-22); pf.js from place-frame.mjs at c5ac5219, with only `export` removed (N:12; p:1-3); see3d.js's method from overlay.html, wire-look.js, morph.js and perf.js (N:14; s:4-15).
  - Data is ODbL (N:16, N:22-27). MapLibre is BSD-3 (N:38-39).
  - Drone View's manifest records the owner's grant: material first published under CERN-OHL-S-2.0 keeps that licence, and Ventus Ltd additionally licenses it under Apache-2.0 to the extent it holds the rights, effective 2026-12-05; third-party material is excluded (LM:3-6).
  - So a vendored model.js, pf.js or see3d.js needs a manifest row (origin kuiper-belt@55cd1ee see-through/202611020012/<file>, its blob, its destination, grant "CERN-OHL-S-2.0 + Ventus Ltd Apache-2.0 grant (2026-12-05)", as LM:14-15). Each file keeps its own header, and the folder's LICENSE.md and NOTICE.md travel with it (SEE-1 ruling 1). The "additionally licenses" sentence goes in the cartridge's header (pattern PY:24-29).
  - **To correct:** LM:25 records the same model.js bytes (kuiper-belt@2b2d48da see-through/202610050356, blob f4f93e96) as plain "Apache-2.0", while the folder's own licence is CERN-OHL-S v2. The combined label is the accurate one.
  - With a map shim, the MapLibre library, Esri imagery and AWS terrain are never loaded, so their credits do not apply. OpenStreetMap's do (outlines, lines, saved detail): "Substations and lines © OpenStreetMap contributors, ODbL" (d:41).
  - This is a factual record, not legal advice.
- **Data and the photon rule.** see3d reads data/ only from its own folder. Copying that 1.34 MB of ODbL data into cosmic would break the photon rule (CARRY/PILOT-200-BRIEF.md:24). The options are in FOR-ST3 section 11.

## 8. To settle before the adapter ships (for ST-3 and the coordinator)

1. **The camera.** see3d moves the camera: the tip, the framing, the draw-back, the orbit, and levelling at exit (s:185, s:218, s:261, s:285, s:371). In Drone View the pilot owns it. A shim that ignores those calls keeps the pilot in control and loses See Through's framing. Mapping them onto a Drone View flight needs a ruling.
2. **"Estimates never animate"** (GRIDATLAS-WAY.md:85) against an adoption of code that animates by-rule plant. Addendum 71 says to adopt the code as it is; record that as the ruling in the READY.
3. **Towers on cables, and infill.**
   - model.js puts towers on every captured line (see 1.4). Without editing either file, the adapter can wrap `window.SeeModel.substation` (looked up at call time, s:210) so that only sections PILOT.seen calls overhead are passed in data.lines.
   - Infill towers carry est: true (m:427).
   - Both stay inside the verbatim rule: the geometry is unchanged, only the input is filtered.
4. **Network.** Overpass is queried live for every site without a saved file (s:65-71). On first entry the page also fetches up to 6.0 MB raw (1.4 MB gzip) of line files and a 1.18 MB outline file (FOR-ST3 section 6).

## 9. The three things most worth bringing across (for ST-3)

1. **The by-rule compound.** model.js's gantries, busbars, transformers, bays and droppers (m:269-413), labelled "procedural; sizes estimated by voltage class; not a survey". This alone ends the flat substations.
2. **The hairline look.** One-device-pixel antialiased lines, one steel colour (#9cdbff at 0.85, premultiplied), wire colours mixed 45% toward steel, and the distance fade (450 m + 2.5 x height, up to 4 km) (s:135-145, s:156-162). This keeps dense lattices legible over imagery.
3. **The staged build-up and its parallax.** The T timeline in engineering order, cubic in-out rises, reveals along conductors, towers marching outward and the energise (m:54; s:136-150, s:259). Then slow motion round the model: the orbit, or the pilot's own movement if the camera stays his.

## What was done, and what was not

- **Done.**
  - Read see3d.js, model.js and pf.js whole, descent.js where it feeds 3D, README, NOTICE and LICENSE.
  - Read Drone View 5's pilot-pylons.js whole, and pilot-grid.js, pilot-lidar.js, pilot-lines3d.js, pilot.js and LICENSE-MANIFEST.md where relevant.
  - Read the vendored MapLibre 4.7.1 for the custom-layer, matrix, depth and terrain contracts.
  - Ran model.js unchanged in Node for 7 rows. Checked that See Through's row index equals atlas-v9's for all 5,800 rows.
- **Not run.** No browser (that is ST-2's and ST-5's work), so there are no pictures and no frame times. The camera heights in section 2 are arithmetic from the constants. Nothing was committed to a code repository and nothing was pushed. Neural writes went through neural.py, which pushes the Neural repository by design.
- **What only a person can judge:** whether the adopted look, at the owner's pose on his phone, is the one he means.

Findings and their vaccine lines:
- Drone View's substations are flat because `BY_RULE = false` (PY:100-101), not because of LiDAR. Not a vaccine: a product state awaiting a ruling, now given by addendum 71.
- `#sub=Thorpe%20Marsh` lands on the 66 kV row 3446, and the 400 kV row 530 draws no towers, because atlas-v9's 400 kV lines land at neighbouring outlines. Not a vaccine: a data and matching fact for ST-2 and ST-4, no data-only check of a tree holds it.
- LM:25 labels See Through's model.js "Apache-2.0" while its folder is CERN-OHL-S v2. Not a vaccine yet: one row to correct when ST-3 adds its rows; a manifest check could hold it later.
- see3d's data/ beside the scripts conflicts with the photon rule. Not a vaccine: a design choice for ST-3 (FOR-ST3 section 11).
