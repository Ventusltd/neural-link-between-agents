# FOR-ST3: what see3d.js and model.js need from their host, so they run unchanged behind an adapter

By ST-1 (SEE-1 study lane), 7 December 2026, 09:50Z by the machine clock. Read only: nothing was changed, committed in a code repository, or pushed.

Source: Ventusltd/kuiper-belt@55cd1ee (main), see-through/202611020012/. The folder has not changed since b556e48. Blobs: see3d.js 76d49437, model.js f4f93e96, pf.js 786a9caf, descent.js 5a81bceb, LICENSE.md 8b08d72a, NOTICE.md 0c1fb675, vendor/maplibre-gl.js 2caee97b (MapLibre GL JS 4.7.1, read only to pin down the host contract).
Keys: s = see3d.js, m = model.js, p = pf.js, d = descent.js, h = index.html, ML = the vendored maplibre-gl.js (minified, so it is cited by function, not by line). pilot*.js are cosmic@5e6c11a tools/explore/theme.

## 0. Load order and globals

- These are classic scripts and must load in this order: pf.js, model.js, see3d.js (h:13-15). model.js reads `root.STPF` once, at load (m:27), so pf.js has to run first. The global `module` must be undefined in the page, or both files take their CommonJS path (m:27, m:489, p:218).
- Globals written: window.STPF (p:218), window.SeeModel (m:489), window.SeeThrough3D (s:388), window.__see3d (set on enter at s:198, set to null on exit at s:373).
- Globals read:
  - window.STPF (s:98).
  - window.SeeModel (s:66, s:193, s:210). At s:145 see3d compares a colour with `SeeModel.STEEL` by identity, so there must be exactly one model.js instance.
  - window.maplibregl.LngLat (s:225). This is inside a try. If maplibregl is absent the call throws, s:226 catches it, and s:227 is used instead. Nothing in cosmic's theme at 5e6c11a reads window.maplibregl (git grep finds nothing), so the adapter should not define it.
  - window.AbortController (s:31, s:67) and fetch (s:33, s:68).
  - performance.now, requestAnimationFrame and cancelAnimationFrame (s:197, s:246, s:366).
  - setTimeout and clearTimeout (s:32-33, s:67-69).
  - document.currentScript.src, or location.href as a fallback (s:20), to find BASE (s:21).
  - innerWidth and innerHeight (s:201, s:251).
  - navigator.maxTouchPoints and matchMedia (s:302).

## 1. The entry call: SeeThrough3D.enter(o) (s:165-199), as descent.js makes it (d:385-387)

`o = { map, host, mapEl, ui, att, cap, phone, port, land, rx, cx, cy, rec, caption, ping, networkStatus }`

| field | lines | what see3d does with it |
|---|---|---|
| map | throughout | see section 2 |
| host | s:292-294 | a full-screen pad is inserted with `host.insertBefore(pad, o.ui)`, so ui must be a child of host |
| ui | s:297, s:300, s:307 | the label, the numbers and the joystick are appended here |
| mapEl | s:251-253, s:372 | its style.clipPath is set during the first 1.3 s and again at exit |
| cx, cy, rx | s:170, s:252, s:372 | must be numbers. tick calls `.toFixed` on them and has no try/catch, so undefined would throw on every frame for 1.3 s |
| phone, port, land | s:261, s:296-304; s:217; s:359 | layout and camera-reach switches |
| rec | s:168, s:184, s:188-194 | the substation record (below) |
| ping, networkStatus | s:262; s:172, s:181, s:249 | optional callbacks, each guarded |
| att, cap, caption | none | passed by descent.js, never read |

- `rec = { i, name, lat, lon, volt }` (d:386). `i` indexes the outline file and `others` (s:189, m:225). `volt` is the public voltage string, for example `'400000;132000'` (m:56-60).
- Measured (Node script /tmp/st1/scripts/rows.cjs): See Through's row i is GridAtlas atlas-v9 grid_substations.geojson feature i for all 5,800 rows. Every position agrees within 2e-5 degrees and every voltage string is identical. So Drone View's grid rows can supply rec directly: pilot-grid.js S.lat, S.lon, S.name and S.volt (S.volt is used at pilot-grid.js:669).
- Only one substation runs at a time. enter() calls exit() first (s:166), and the state X (s:27) and the layer object (s:113) are module singletons.

## 2. Every MapLibre call, and what a Drone View shim must do

| call | lines | what see3d uses it for | shim |
|---|---|---|---|
| getSource('see-dem'), addSource('see-dem', DEM) | s:172 | an AWS Terrarium raster-dem, maxzoom 15 (s:23) | store it and return it; fetch nothing |
| setTerrain({source:'see-dem', exaggeration:1}) and setTerrain(null) | s:172, s:370 | turns MapLibre terrain on and off | no-op |
| map.terrain (internal) | s:177-178, s:224-226 | s:177-178 wraps getElevationForLngLatZoom to ask at z15 or coarser | leave undefined. s:177 is guarded by `if (T && ...)`, and s:225 is skipped by `if (tr && tr.getElevationForLngLatZoom)` |
| queryTerrainElevation([lon, lat]) | s:227 | ground height in metres; null means unknown (s:237-239) | return `PILOT.ground(lat, lon)` (pilot.js:192) minus transform.elevation, which is 0 here. Return null while `!PILOT.groundKnown(lat, lon)` (pilot.js:180), so that see3d keeps asking. MapLibre's own version subtracts transform.elevation too (ML queryTerrainElevation) |
| transform.elevation | s:131 (uniform u_e) | MapLibre's ground height at the camera centre. MapLibre's customLayerMatrix does not include it: ML builds mercatorMatrix before its `[0, 0, -elevation]` translate | 0, together with a matrix in absolute heights |
| transform.cameraToCenterDistance | s:159 (the start of the fade) | in ML: 0.5/tan(fov/2) x height, fov 0.6435011 rad, in the world's pixel units | metres from the camera to the look point (section 4) |
| getCenter().lat | s:157, s:170, s:279 | fade units, saved camera | the anchor, {lat, lng} |
| getZoom() | s:158, s:170, s:261, s:279, s:282, s:322, s:331, s:380 | fade units, camera moves, state() | log2(C cos(lat) / 512), so that ppm = 1 at s:158 and the fade comes out in metres |
| getPitch() | s:160, s:170, s:282, s:324, s:380 | fade, camera moves | 90 + Drone View's pitch in degrees (MapLibre 0 = straight down; Drone View's pitch is negative when looking down, pilot.js:346-349) |
| getBearing() | s:170, s:279, s:281, s:285, s:324, s:380 | camera moves | Drone View's heading in degrees |
| getCanvas().clientWidth and .clientHeight | s:159 (fallback only), s:201 (fitZoom) | screen size | the overlay canvas |
| easeTo({center, pitch, zoom, bearing, duration, easing}) | s:206, called at s:185 (enter: pitch 60, bearing -24, 2.2 s), s:218 (built: pitch 62, 2.0 s) and s:261 (draw back: zoom -0.6, or -0.4 on a phone; pitch 64; 4.2 s) | See Through's camera choreography | no-op (recommended: the pilot keeps the camera), or a mapping onto a Drone View camera move, which needs a ruling |
| jumpTo({...}) | s:281-282 (keys and joystick fly), s:285 (orbits at 4.5 degrees a second after arrival), s:322, s:324, s:331 (see3d's own pad), s:371 (exit: pitch 0, bearing 0) | camera moves | no-op. Otherwise s:285 would orbit the pilot's camera and s:371 would level it at exit |
| isEasing(), stop() | s:267, s:288; s:288, s:371 | | isEasing returns false; stop is a no-op |
| map._elevationFreeze (internal) | s:267 | | leave undefined |
| triggerRepaint() | s:269, on every tick | asks for a render | set a flag; render on Drone View's next frame |
| setSky({...}) | s:179, guarded by `if (map.setSky)` | dark sky and fog | omit it: Drone View keeps its own sky and dark look |
| getLayer(id), addLayer(layer), removeLayer(id) | s:180, s:369 | the custom layer | addLayer calls `layer.onAdd(map, gl)` once; removeLayer calls `layer.onRemove(map, gl)` |
| on('sourcedata', fn), off('sourcedata', fn) | s:181, s:366 | fn reacts only to `e.sourceId === 'see-dem' && e.tile && e.tile.state === 'loaded'`, and sets X.demDirty (read heights again) and X.demOK | store fn. Call `fn({sourceId:'see-dem', tile:{state:'loaded'}})` once after enter and again on every Drone View 'ground:changed' (pilot-lidar.js:290, :294). Without that call, s:249 reports 'see-dem' as failed to o.networkStatus after 9 s, and heights are read again only during the first 20 s (s:233) |

## 3. The custom layer (s:113-155) and the matrix render receives

- The layer object is `{ id: 'see-through-3d', type: 'custom', renderingMode: '3d', onAdd(map, gl), onRemove(map, gl), render(gl, args) }`. It has no prerender. onAdd stores gl (s:115). onRemove deletes its two buffers (s:116).
- render returns at once until a model is packed (s:118). It takes the matrix as `args.defaultProjectionData.mainMatrix` (MapLibre 5's form), or else `args` itself (s:125).
- MapLibre 4.7.1 calls `render(gl, transform.customLayerMatrix(), {farZ, nearZ, fov, modelViewProjectionMatrix, projectionMatrix})` (ML drawCustom). customLayerMatrix() is mercatorMatrix.slice(): 16 numbers, column-major, mapping Mercator coordinates to clip space. In Mercator coordinates x and y run 0..1 and z = metres / (2 pi x 6371008.8 x cos(lat)).
- see3d folds the substation's anchor into that matrix in double precision (s:126: `u[12+k] = m[k]*ax + m[4+k]*ay + m[12+k]`, the method of ML's withAnchor) and uploads anchor-relative Mercator vertices (s:97-106). So pass a Float64Array(16) computed in doubles.
- Vertex shader (s:81-84): `gl_Position = u * vec4(p.xy, (g - u_e + p.z*u_rise) * u_mz, 1)`, with u_mz = 1/(C cos(anchor lat)) (s:105) and C = 2 pi x 6371008.8 (s:26). The fade is `v_a = clamp(1 - max(gl_Position.w - u_near, 0)/u_fade, 0, 1)`, so clip w must be a distance in the same units that fadeNow() returns (s:156-162; section 4).
- Fragment shader (s:85-86): discards where v_s > u_reveal, which is the "draws itself" reveal along a group, and writes premultiplied colour, vec4(rgb*a, a). The shaders are GLSL ES 1.00, so they run in WebGL1 and WebGL2 contexts.
- GL state see3d sets itself:
  - its program;
  - two ARRAY_BUFFERs: positions as vec4, uploaded STATIC_DRAW once per model (s:123), and ground heights as float, uploaded DYNAMIC_DRAW whenever they change (s:124);
  - attributes p and g;
  - BLEND with (ONE, ONE_MINUS_SRC_ALPHA) (s:135);
  - one drawArrays(LINES) per group (s:149).
- What see3d never sets: viewport, depth, stencil, cull face, framebuffer, line width or VAO. MapLibre sets these before calling render: setCustomLayerDefaults (unbinds the VAO, cull face default), stencil disabled, and for '3d' setDepthMode(LEQUAL, ReadWrite, depthRangeFor3D) (all in ML drawCustom). The adapter has to do the same:
  - create the context with `canvas.getContext('webgl2', A) || canvas.getContext('webgl', A)`, where A = `{alpha: true, premultipliedAlpha: true, antialias: true, depth: true}`. descent.js asks MapLibre for antialias: true (d:297);
  - on every frame: viewport(0, 0, width, height) in device pixels; clearColor(0, 0, 0, 0); clear(COLOR | DEPTH); enable DEPTH_TEST with depthFunc(LEQUAL) and depthMask(true); disable STENCIL_TEST and CULL_FACE; bind no VAO;
  - then call `layer.render(gl, M)`.
- Errors inside render are caught into X.err (s:152) and never thrown. X.renderMs and X.draws are recorded (s:151, s:153) and returned by api.state() (s:378-380). api.frameIntervals() (s:381) returns the last 240 frame intervals from tick, which ST-5 can use.
- How to build M from Drone View's camera:
  - Drone View's camera: pilot.js:104 `toLocal`: x = (lon - lon0) kx, with kx = 111320 cos(lat0), and y = (lat - lat0) x 111320; pilot.js:346-356 setBasis, cam3 and scr; NEAR = 2 m (pilot.js:355); F is the focal length in pixels (pilot.js:988); heights are absolute.
  - Linearise Mercator into Drone View metres at the anchor (lambda_a, phi_a): dX/dmx = 360 kx; dY/dmy = -360 x 111320 x cos(phi_a); dZ/dmz = C cos(phi_a).
  - Then camera coordinates c = rows (r, up, fw) of pilot.js:346-349 applied to (P - cam), and clip = (c0 x 2F/W, c1 x 2F/H, c2 (f+n)/(f-n) - 2fn/(f-n), c2), with n = 2 and f = 100 km, for example.
  - This puts see3d's lines on the same pixels as vProjectXYZ (pilot.js:366).
  - The linearisation error is about tan(phi) x delta-phi, roughly 1e-3 at 4.5 km (the towers' arm limit, m:52): about 4 m at the farthest tower and 2 cm at the fence, under a pixel at those distances.
  - Rebuild M on Drone View's 'origin' event (pilot.js:113).

## 4. Fade units (s:156-162)

fadeNow returns { near: camPx, fade: max(1, fadeM x ppm) }, where:
- ppm = 512 x 2^zoom / (C cos(centre lat));
- camPx = transform.cameraToCenterDistance;
- above = camPx / ppm x cos(pitch);
- fadeM = min(4000, 450 + max(0, above) x 2.5).

With the shim of section 2 (ppm = 1, near in metres, pitch in MapLibre's sense), the fade is in metres and matches clip w = c2 in metres. Lines are drawn at full strength out to the look-point distance, then fade linearly to nothing over 450 m plus 2.5 times the camera height, at most 4 km. At the owner's pose (68 m up) the fade length is about 620 m, so towers beyond about 800 m are gone, as in See Through.

## 5. Heights and grounds

- The model gives each support its own ground. Ground 0 is the compound platform, at the vertex centroid of the outline (m:210, m:217-219). Each tower then gets one more (m:423). Every vertex blends two grounds (m:13-14, m:69; s:107-111).
- readGrounds (s:231-243) reads every ground through elevation() (s:223-228): all of them every 0.4 s for the first 20 s after enter, and again whenever 'see-dem' signals a loaded tile, at most 300 per frame. A change of more than 2 cm uploads the ground buffer again (s:238, s:242, s:124).
- Grounds per site: Thorpe Marsh 400 kV (row 530) 1; Thorpe Marsh 275 (row 3138) 24; "Thorpe Marsh" 66 kV (row 3446) 69; Bicker Fen (row 1326) 61.
- Drone View's ground is AWS Terrarium at z12 everywhere (pilot.js:119-120). EA LiDAR 1 m reaches it only inside OS square TR06, through PILOT.groundSource (pilot.js:165; pilot-lidar.js:1-3, :12-14). Thorpe Marsh is outside TR06, so there the model would stand on z12 heights.

## 6. Data files and their shapes

| file | read at | shape | bytes (gzip -9) |
|---|---|---|---|
| data/substations-footprints.odbl.json | s:35-44, from BASE (the folder see3d.js was loaded from, s:20-21), on the first enter | `{licence, attribution, note, atlas: '202608300453-atlas-v9', counts: {contains: 5550, near: 62, none: 188}, f: [[i, 'c' or 'n', [[lon, lat], ...]], ...]}`: 5,612 rows, i = atlas-v9 feature index | 1,180,729 (377,488) |
| data/osm/index.json | s:62 | `[9, 201, 229, 259, 324, 350, 463, 578, 2392]` | 44 |
| data/osm/<i>.json | s:63 | Overpass answer: `{site, query, endpoint, fetched_utc (5 Oct 2026), attribution, licence, osm3s, elements[]}`; parsed by SeeModel.osmParse (m:463-477) | 9 files, 163,350 together; the largest is 463.json at 61,910. Thorpe Marsh, Cleve Hill and Bicker Fen have none |
| live Overpass POST to https://overpass-api.de/api/interpreter | s:24, s:65-71 (query from SeeModel.osmQuery, m:457-462), 15 s timeout | the same Overpass JSON | sent for any site without a saved file: a call to a third party from the page |
| GridAtlas grid_{400,275,220,132,66}kv.geojson from https://ventusltd.github.io/gridatlas/atlas/releases/202608300453-atlas-v9/data/ | s:22, s:45-58, 30 s timeout each | GeoJSON LineString and MultiLineString; properties are never read (s:53) | 1,469,778 (314,870); 1,022,297 (205,917); 62,037 (16,716); 2,835,649 (719,694); 597,394 (156,737). Together 5,987,155 raw, 1,413,934 gzip |
| see3d.js, model.js, pf.js | h:13-15 | classic scripts | 31,590 (11,302); 40,054 (13,343); 12,311 (4,753) |
| LICENSE.md, NOTICE.md, licences/globalgrid2050-CERN-OHL-S-2.0.txt | | licence texts | 619; 3,877; 15,156 |

Notes on these files:
- The outline file is the same blob (3ac172cd) as the copy Drone View already streams from globalgrid2050@9a12d0e (pilot-pylons.js:105; LICENSE-MANIFEST.md:18). see3d always asks for it at BASE, though, so a phone downloads it twice unless the cartridge serves it from one place.
- The line files come from the same release pilot-grid.js reads (REL, pilot-grid.js:19). If PILOT.data.GA is the same host, the URLs are identical and the HTTP cache may serve the files Drone View has already loaded. Drone View loads 400 kV and 275 kV by default (pilot-grid.js:56).
- The data object the model receives is `{ footprint: ring or null, lines: {kv: [{bbox, coords}]}, others: outlines within 6 km (s:75-78, s:194), osm: osmParse(...) or null }` (s:191-195; the contract is at m:3-8).
- vendor/maplibre-gl.js (803,086 bytes) is not needed when a shim is used.

## 7. The build-up clock

- X.start = performance.now() at enter (s:169).
- The model is built once the outline, the lines and the OSM detail have all arrived (s:187-196). Then X.tStart = now - min(1800, now - X.start) (s:216): the clock starts up to 1.8 s in, so the camera's tip counts as part of it.
- tick (s:244-270) runs on see3d's own requestAnimationFrame from enter (s:197) until exit (s:366). It sets X.t = (now - X.tStart)/1000 (s:257), and render reads X.t (s:136). render needs nothing else from the clock.
- For each group, x = (t - t0)/dur:
  - 'rise' scales heights by ease(x), a cubic in-out (s:94, from morph.js:30);
  - 'reveal' draws the part of the group with s <= x (s:139-141; shader s:86).
- Timeline T (m:54):

| part | starts | lasts | source |
|---|---|---|---|
| fence | 1.0 s | 1.6 s | m:54 |
| gantries | 2.3 s, plus 0.07 s for each further gantry | 0.8 s | m:301 |
| busbar posts | 3.0 s, plus 0.05 s each | 0.7 s | m:333 |
| transformers | 3.0 s, plus 0.12 s each | 0.8 s | m:373 |
| buildings | 3.2 s | 0.8 s | m:386 |
| bay plant | 3.3 s | 0.6 s | m:403 |
| busbars (reveal) | 3.5 s | 0.6 s | m:341 |
| bays and droppers (reveal) | 3.6 s | 0.6 s | m:394, m:409 |
| towers | from 4.1 s, one rank per step, step = min(0.24 s, 4.2 s / ranks) | 0.7 s rise | m:417, m:426-427 |
| spans | from 0.7 of their tower's rise | 0.55 s | m:431 |

  The model's end time is max(4.1 s + ranks x step + 0.7 s + 0.55 s, 4.6 s) (m:450-451). Measured ends: Thorpe Marsh 5.59 s (row 530), 8.71 s (3138), 9.55 s (3446); Bicker Fen 8.47 s.
- Energise: from end - 0.1 s, busbars, bays and droppers brighten from alpha 0.55 to 1 over 0.5 s, and the busbars flash (up to 1.9 times brighter, peaking at +0.35 s) (s:259, s:142, s:146). The phase becomes 'orbit' at end + 0.6 s (s:262).
- Skip: X.skip sets X.tStart = now - (end + 1.2) s (s:256). It is triggered by a tap on see3d's pad (s:327), the space key (s:332) or api.skip() (s:382).
- Reduced motion: see3d has none. To follow Drone View's rule (pilot-pylons.js:117), the adapter would call api.skip() straight after enter when prefers-reduced-motion is set.

## 8. Everything that touches the DOM

- At load, see3d reads document.currentScript.src (s:20). So load it with a real `<script src>` (not eval, not a blob), from the folder that holds data/.
- ui(o) (s:291-337) creates:
  - a full-screen pad div (inset 0, touch-action none), inserted into o.host (s:292-294). Its pointer handlers orbit, pinch-zoom, wheel-zoom (with preventDefault and passive: false) and tap to skip (s:316-331);
  - a label div (s:295-297);
  - a numbers div (s:298-300), whose text comes from setChips (s:338-350);
  - a joystick (s:301-314), shown on coarse pointers.

  Inside Drone View these would sit over the page and take its touches. Give see3d a detached host with a ui child: two document.createElement divs that are never attached. Then nothing shows and nothing takes events. Read api.state().stats (s:378) to write the honest label in Drone View's own credit line.
- phoneLayout (s:352-361) styles only those elements.
- see3d adds keydown, keyup and blur listeners on window (s:332-336) and removes them at exit (s:367):
  - W, A, S, D, the arrows, Q, E, R, F, +, - and shift get preventDefault and set X.keys; space skips the arrival.
  - Because they are on window, Drone View's keydown handler on document (pilot.js:1461-1462, which skips defaultPrevented events) runs first and is not blocked.
  - Inside see3d the only effects are X.touched = true (s:278) and jumpTo, which is a no-op in the shim.
- o.mapEl.style.clipPath and webkitClipPath are set at s:251-253 (for the first 1.3 s, a circle growing from radius o.rx to the screen diagonal, centred on (o.cx, o.cy)) and at s:372 (on exit, a circle of radius o.rx). Pass the overlay canvas to get an iris opening over the model, or a detached div for no effect. Reset clipPath if the canvas is used again.
- Nothing else in see3d touches the DOM. model.js and pf.js touch none.

## 9. model.js alone (for the 2D fallback)

- `SeeModel.substation(rec, data)` is a pure function. It returns `{ v, groups, grounds, anchor, frame, ring, stats, extent, timeline, end }` (m:450-451):
  - v holds 14 numbers per segment: x, y, z, ga, gb, gt and s for each end;
  - groups are `[{kind, kv, t0, dur, mode, col, start, count, est, rank, lights}]`;
  - grounds are `[{x, y, lat, lon, kind}]`.
- Coordinates are metres on the anchor's tangent plane, x east and y north (m:11-12). PF.fromLocal converts them to latitude and longitude (p:127-130).
- model.js also exports check, osmQuery, osmParse, KV, plant, kvList, kvCol, STEEL and T (m:488).
- Measured in Node with no browser (script /tmp/st1/scripts/site.cjs): a build takes 2 to 60 ms.

| site | segments | groups (draw calls in see3d) |
|---|---|---|
| row 530 | 1,172 | 11 |
| row 3138 | 7,262 | 69 |
| row 3446 | 17,873 | 166 |
| Bicker Fen, row 1326 | 17,480 | 159 |

## 10. Three things to settle before the adapter ships

1. The camera. see3d moves it (easeTo, jumpTo, the orbit). In Drone View the pilot owns the camera, so the shim makes those calls no-ops unless there is a ruling otherwise.
2. "Estimates never animate" (GRIDATLAS-WAY.md:85). see3d animates by-rule plant. The owner's adoption ruling (addendum 71) may cover this; record the ruling in the READY.
3. The network. On the first entry see3d fetches 1.18 MB of outlines (possibly a second copy), up to 6.0 MB raw or 1.4 MB gzip of line files, and may POST to Overpass. All of this happens after the page has loaded, so it is off the first-load budget, but a phone pays for it on arrival.

## 11. Data next to the scripts, and the photon rule (added 09:53Z)

- see3d reads data/substations-footprints.odbl.json and data/osm/ only from BASE, the folder see3d.js was loaded from (s:20-21, s:37, s:62-63). There is no override.
- The photon rule says big datasets are never copied into cosmic; they are streamed (CARRY/PILOT-200-BRIEF.md:24; pilot-grid.js:4). Vendoring the scripts beside a copied data/ folder (1.34 MB of OpenStreetMap ODbL data) would break it.
- Two ways to keep see3d.js unchanged without copying the data into cosmic:
  - (a) A narrow fetch wrapper in the adapter that rewrites only the URLs beginning with BASE + 'data/', sending them to the frozen See Through edition on GitHub Pages (https://ventusltd.github.io/kuiper-belt/see-through/202611020012/data/...). A new edition is a new folder, so those bytes stay as at 55cd1ee. The outline file could instead go to the globalgrid2050@9a12d0e copy that Drone View already streams (the same blob, 3ac172cd), which also avoids downloading it twice.
  - (b) The build puts data/ into the generation from kuiper-belt@55cd1ee. It lands in the generation, not the git tree, but it is a workflow change, which is Z1's.
- I recommend (a): it is the smallest and needs no workflow change. Either way, say which in the READY.
- Loading the three scripts straight from the edition URL (so BASE is the edition folder) would need no rewrite, but it is not vendoring, so it does not meet ruling 1 of addendum 71.

## 12. Depth against the ground

In See Through, MapLibre draws its terrain mesh with LEQUAL depth writes in depthRangeFor3D (ML drawTerrain), the same range it gives '3d' custom layers. A hill therefore hides the wires behind it. A separate overlay canvas has no such ground depth, so towers behind a hill would show through. At flat sites like Thorpe Marsh this does not matter. If it ever does, draw a depth-only ground mesh from PILOT.ground samples before render.

Not a vaccine: a reading of the code for the implementer, a one-off.
