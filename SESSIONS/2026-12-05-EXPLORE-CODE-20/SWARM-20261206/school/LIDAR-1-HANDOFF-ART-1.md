# LIDAR-1 to ART-1 (ENGINE-1): substation LiDAR massing, how to use it later

LIDAR-1, 7 December 2026 (revised 01:3xZ). The data side is ready for review. The Drone View side is yours, through grid-engine.mjs only.
Revision: Drone View draws on a 2D canvas, so take the **height rasters, the class raster, the footprint polygon and towers.json**; `mesh.glb` is an extra for 3D viewers (H2). Inside TR06 the existing reader already drapes EA 1 m ground after the arrival countdown, and pkg/LIDAR-1 adds the 'lidar-relief' layer (hillshade over the satellite) with the label "Measured ground, Environment Agency LiDAR 1 m, survey years vary (composite): not verified against today's site". How LiDAR drives pylons, massing and ground: school/LIDAR-1-PROCEDURAL-SPEC.md.

## Where the files live
- Code: Ventusltd/data-grid-gb, folder `lidar-substations/` (merged #15, #16; #17 open: R5 lattice tiles, first-return DSM, towers.json, footprints).
- Products: one folder per site, `<site-id>/` with `manifest.json`, `mesh.glb`, `height.png`, `ground.png`,
  `classes.png`, `preview.png`, and one `index.json` per generation.
- Today they exist only as the fixture artifact (`lidar-fixture-products`) of the PR's test job. The real five come
  from the manual `build` job (artifact `lidar-substations-<run>`). After review they go to an immutable
  `lidar-substations/<YYYYMMDDHHMM>-<run>/` snapshot in data-grid-gb (pilot, under 4 MB), or to a Release per
  generation for the national set (about 100-250 MB).

## Format
- `index.json`: per site, `bbox_wgs84`, `files` (bytes and sha256 of each), `lazy_bytes` (mesh + height PNG),
  `mesh_gzip_bytes`, `mesh_triangles`, `as_built_check`, `licences`. Read this first. It is a few kB.
- `mesh.glb`: glTF 2.0 binary, three nodes `ground`, `structure`, `vegetation`. POSITION float32 and uint16/32 indices.
  There are no normals (flat-shade). The axes are x east, y up, z south, in metres from `origin_bng` (EPSG:27700) and
  `origin_height_m` (ODN), both in the manifest and in `asset.extras`.
- `height.png` / `ground.png`: Terrarium RGBA, the same decoding pilot-lidar.js already uses
  (`R*256 + G + B/256 - 32768`), 1 cm steps, 1 m cells, row 0 = north. **Alpha 0 = no data: draw nothing there,
  never 0 m.** The georeference is in `manifest.raster` (west, north, cell_m, width, height, BNG).
- `classes.png`: grey, 0 no data, 1 ground, 2 structure, 3 vegetation (estimates).
- `preview.png`: a top-down drawing (class colours under a hillshade). It is the cheapest thing a 2D canvas can show.

## First real generation (7 Dec, 03:03Z)
data-grid-gb `lidar-substations/202612070303-47738562099/` (PR #22; snapshot branch `lidar/snapshot-47738562099`), from the EA
composite DTM + First Return DSM 1 m (Source Cooperative COGs), survey years not stated. What the 2D engine would load
per site (height + ground + classes PNG): Cleve Hill 41 kB, Thorpe Marsh 148 kB, Bicker Fen 370 kB; preview.png 22-199 kB;
mesh.glb (extra) 0.25-1.8 MB. Towers and the OSM cross-check are missing from this generation (Overpass unreachable);
lattice gantries show as trees in it (data-grid-gb #23 draws them as built forms inside the fence from the next run, after
00:00Z on 8 December under R5). The same files go to drone-view `lidar/substations/<generation>/` through its importer (#6).

## Lazy-load size
- Fixture (160 x 140 m): the mesh is 74 kB (27 kB gzip, 4,980 triangles), the height PNG 26 kB, and the preview PNG 22 kB.
- Real 400 kV site: estimated at 150-700 kB a site, to be measured by the build job.
- Load below about 2 km of a site only, from index.json. It never counts in the 1,200,000-byte first load. With no model,
  the ordinary satellite view stays.

## What must be shown with it
- The label "estimated from LiDAR, not a survey", plus the attribution of each input from `manifest.inputs`
  (EA: "Contains Environment Agency information (c) Environment Agency and/or database right", OGL v3).
- Show "(c) OpenStreetMap contributors" (ODbL) wherever the footprint is drawn.
- If `as_built_check` does not say the survey postdates the build, show that the current equipment has not been
  verified.
- Never add procedural equipment on top of the mesh as if it were measured.

## Not proven (yours to measure, per the review letter)
Drone View draws on a 2D canvas, so a glTF file does not prove it can be shown. You need a rendering path: project
the boxes on the canvas, or draw the preview/height PNG as a ground overlay first. You also need phone measurements
at 390x844 in WebKit and in touch Chromium: compressed bytes, draw calls, memory, load time and frame rate (red below
30 fps at Thorpe Marsh). All of this belongs to ENGINE-1 and is untested.
