# LIDAR-1 with ART-1: how LiDAR drives the procedural model (VR-1 part B)

LIDAR-1, 7 December 2026, revised 01:3xZ. For ART-1 (engine lead), TF20 (labels), TF1 (ground), TF2 (placement). It builds on ENGINE-1-DESIGN.md section 5 (`meshes` slot) and LIDAR-1-HANDOFF-ART-1.md.
Revision: Drone View draws on a 2D canvas, so the engine takes **height rasters and polygons**; the glTF mesh is an extra for other viewers (H2). The surface is now the EA **First Return** DSM (data-grid-gb PR #17), so tower heights are LiDAR-derived, not lower bounds. The pipeline uses Grid Explorer's r5.mjs receipt and measured-cell rule (GE1, GE-WALK-STUDY.md), so one tile has one receipt in the browser and in the pipeline. Inside TR06, Drone View already drapes the EA 1 m DTM after the arrival countdown; the relief layer (pkg/LIDAR-1) shades it over the satellite picture with the label below.

## One rule
Every drawn thing keeps its procedural form. LiDAR may replace a **number or a shape** only where it measured one, and the label always says which it is:
- **measured**: a LiDAR value read directly (a ground height, a surface height at a return);
- **LiDAR-derived**: computed from LiDAR (a tower height as surface minus ground, a massing block);
- **procedural**: the engine's model (typical tower height for the voltage, procedural substation blocks, flat or coarse ground).
Where LiDAR has nothing (no coverage, no data, a refused fetch, survey predates the build), the procedural form stays, labelled procedural. Unknown is never 0 m and never an invisible tower.

## 1. Ground
Order of preference at any point: LiDAR DTM (Grid Explorer's lidar-stream R5 tiles, or data-grid-gb `ground.png` inside a site box) -> the existing terrain model (AWS Terrarium, labelled "terrain model, not LiDAR") -> flat, labelled. Alpha 0 cells fall through to the next source; they are never drawn at 0 m. Where two sources meet, feather over 30 m (pilot-lidar.js already does this). Datum: EA heights are ODN; record the offset to the engine's terrain at each site origin in the cartridge, so meshes and pylons stand on the same ground the camera walks on.

## 2. Substations (from data-grid-gb `mesh.glb` / `height.png`)
- Use the LiDAR massing for a site when all of these hold: `verify` passes; at least 80 % of footprint cells are measured (`stats`: footprint cells minus no data); `survey.as_built_check` is not "pre-construction ground".
- Otherwise draw the procedural blocks, labelled procedural, and if a mesh exists but failed only on the as-built check, say "LiDAR survey predates this site".
- No mixing inside one site: either the LiDAR massing or the procedural blocks. No-data holes inside a LiDAR site are drawn as ground, not filled with invented blocks.
- Placement: the mesh sits at `origin_bng` + the site's datum offset; the base of each block is the lowest ground under it (already in the mesh). TF2 checks the footprint against the OSM polygon.
- Label: "Massing from open LiDAR (EA, survey <years>), metre scale; estimated from LiDAR, not a survey", plus OGL attribution, plus OSM (ODbL) wherever the footprint outline is drawn.

## 3. Pylons (new product: `towers.json`, next pipeline step)
Pylon positions stay the mapped OSM points (TF2 owns placement); LiDAR sets only the height.
- Sample: for each mapped tower, within a 5 m radius, top = highest surface value (point cloud: max of all returns; raster: DSM max), base = median ground in a 10-15 m ring. Height = top - base.
- Accept as **LiDAR-derived** when: at least 3 above-ground returns over 10 m in the radius (point cloud) or a DSM peak of 15 m or more (raster), and 15 m <= height <= 80 m.
- Lattice steel is thin. The pipeline now reads the EA **First Return DSM** (status `lidar_derived`; a thin top can still read low at 1 m). Only if a run had to fall back to a last-return surface would a height be a **lower bound** (status `lidar_lower_bound`): then keep the procedural height when it is taller and label "procedural (LiDAR lower bound <h> m)".
- Using a height: scale the procedural tower uniformly by h / top (Drone View's class tops: 400 kV 50 m, 275 kV 46 m, 132 kV 27 m, 66 kV 16 m, 33 kV 11 m, pilot-lines3d.js GEO), so the conductor attachment H and the sag stay attached. Bounds: towers 15-200 m (river crossings reach about 190 m), poles 6-30 m.
- Record per tower: osm id, height, method, returns counted, survey year, peak offset from the mapped point (evidence for TF2; the tower is not moved), and the label.
- Conductors and sag stay procedural (wires are too sparse at about 1 point per square metre), attached at the tower's chosen height.
- Scope: towers within the site's R5 tile (2,048 m) around each pilot site first, inside the same 16-requests-a-day budget. No national tower run until the five sites are checked.

## 4. Data contract for the engine
- `setData({ lidar: { index: '<data-grid-gb generation>/index.json' } })`. The index is a few kB; nothing more loads until the camera is below about 2 km of a site (rasters) or 6,000 m (tower heights).
- Per site, for the 2D canvas: `height.png` (surface) and `ground.png` (ground), Terrarium RGBA, 1 cm steps, 1 m cells, alpha 0 = no data, georeferenced in BNG in `manifest.raster`; `classes.png` (0 no data, 1 ground, 2 built form, 3 trees) to extrude blocks from the height raster; the footprint polygon in `manifest.footprint.rings_bng` (ODbL); `towers.json` (PR #17): a list of `{osm_id, kind, lon, lat, line_voltages_kv, h_m, status, label, peak_offset_m, ...}`. `mesh.glb` is an extra for 3D viewers, not the engine's input.
- Engine lookups: `towerHeight(osmId) -> {h, label}`, falling back to the procedural height; `siteMassing(siteId) -> mesh or null`, falling back to procedural blocks. Every return carries its label.
- The cartridge records each file's SHA-256 from the manifest; a mismatch means "no LiDAR here" (procedural), not a broken picture.

## 5. Labels (TF20 owns the words)
Per object, in the card or sheet: "Height 48 m, LiDAR-derived (EA, 2019)"; "Height 50 m, procedural (typical 400 kV)"; "Ground: LiDAR / terrain model / flat". A legend line when any LiDAR is on screen. Survey year always shown with a LiDAR value.

## 6. Checks
- Satellite check of the English models (VR-1): **not done**. Build run 47721102547 built no site (PR #16 fixed the cause); run 47722099392 was still in its fetch step after an hour (PR #17 removes the long back-off); this shell cannot reach imagery or LiDAR hosts, and the browser here shows "Imagery offline". PR #17 adds an indirect check per site (`cross_check_osm`: LiDAR blocks against OSM building outlines, which are mostly traced from aerial imagery). When a build succeeds: compare each site's `preview.png` and structure cells against the satellite picture and the OSM footprint at the same box, in TF8's fixed-pose sheet; a site whose blocks do not match visible buildings is held back (procedural) until explained.
- Engine side (ART-1, FX1): bytes, triangles, draw cost, memory and frame rate at 390x844 in WebKit and touch Chromium, with LiDAR on and off at Thorpe Marsh.
- A test that the fallback works: remove a site's mesh, require procedural blocks with the procedural label, never an empty site.
