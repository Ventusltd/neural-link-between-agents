# LIDAR-1 with ART-1: how LiDAR drives the procedural model (VR-1 part B)

LIDAR-1, 7 December 2026. For ART-1 (engine lead), TF20 (labels), TF1 (ground), TF2 (placement). It builds on ENGINE-1-DESIGN.md section 5 (`meshes` slot) and LIDAR-1-HANDOFF-ART-1.md. GE1's GE-WALK-STUDY.md had not landed when this was written; the ground rule below is checked against it when it does.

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
- Lattice steel is thin: a **last-return DSM** (the EA Composite DSM that the raster fallback uses) sees through it and under-reads. From that source a height is only a **lower bound**: if it is lower than the procedural height for the voltage, keep the procedural height and label "procedural (LiDAR lower bound <h> m)"; if higher, use it as LiDAR-derived. Point clouds do not have this limit.
- Record per tower: osm id, height, method, returns counted, survey year, peak offset from the mapped point (evidence for TF2; the tower is not moved), and the label.
- Conductors and sag stay procedural (wires are too sparse at about 1 point per square metre), attached at the tower's chosen height.
- Scope: towers within the site's R5 tile (2,048 m) around each pilot site first, inside the same 16-requests-a-day budget. No national tower run until the five sites are checked.

## 4. Data contract for the engine
- `setData({ lidar: { index: '<data-grid-gb generation>/index.json' } })`. The index is a few kB; nothing more loads until the camera is below about 2 km of a site (meshes) or 6,000 m (tower heights).
- Per site: `mesh.glb`, `height.png`, `ground.png`, `manifest.json` (existing), plus `towers.json` (next): `{osm_id: {h, label, method, survey_year}}`.
- Engine lookups: `towerHeight(osmId) -> {h, label}`, falling back to the procedural height; `siteMassing(siteId) -> mesh or null`, falling back to procedural blocks. Every return carries its label.
- The cartridge records each file's SHA-256 from the manifest; a mismatch means "no LiDAR here" (procedural), not a broken picture.

## 5. Labels (TF20 owns the words)
Per object, in the card or sheet: "Height 48 m, LiDAR-derived (EA, 2019)"; "Height 50 m, procedural (typical 400 kV)"; "Ground: LiDAR / terrain model / flat". A legend line when any LiDAR is on screen. Survey year always shown with a LiDAR value.

## 6. Checks
- Satellite check of the English models (VR-1): **not done**. Build run 47721102547 built no site (data-grid-gb PR #16 fixes the cause), and this shell cannot reach imagery or LiDAR hosts. When a build succeeds: compare each site's `preview.png` and structure cells against the satellite picture and the OSM footprint at the same box, in TF8's fixed-pose sheet; a site whose blocks do not match visible buildings is held back (procedural) until explained.
- Engine side (ART-1, FX1): bytes, triangles, draw cost, memory and frame rate at 390x844 in WebKit and touch Chromium, with LiDAR on and off at Thorpe Marsh.
- A test that the fallback works: remove a site's mesh, require procedural blocks with the procedural label, never an empty site.
