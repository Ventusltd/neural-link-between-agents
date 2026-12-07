# V2-L2: the first LiDAR substation models, checked by eye (VR-2)

Lane V2-L2 (Q), Opus, 7 December 2026, 09:30Z to 10:10Z. Order: orders/VR-2.md, lane V2-L2.
Checked: data-grid-gb `lidar-substations/202612070303-47738562099` (PR #22, merged), read at data-grid-gb main ad65a33,
from a snapshot copy whose 20 file hashes are in /tmp/vk/build/V2-L2/data/gen/SHA256SUMS.txt.

## Verdicts

| site | verdict | caveats |
|---|---|---|
| Thorpe Marsh | **show with a caveat** | (1) In classes.png, lattice gantries, switchgear rows, most of each transformer block and the 1-cell rim of every building are "vegetation", so a class-coloured drawing shows trees in the switchyard. (2) Thin steel reads low: switchgear 1-4 m, gantry tops 8-11 m. (3) Survey years are unknown. (4) Not yet compared with a satellite picture by eye. |
| Cleve Hill | **show with a caveat** | (1) The two landing gantries (about 15 m) are "vegetation" (98-99 % of their cells), and so is the hall's rim. (2) Survey years are unknown. A later bay, such as the solar park's connection, may be missing. (3) Not yet compared with a satellite picture by eye. (4) London Array's SVC pods and substation are in the raster box, outside the ring. Draw inside the ring only. |
| Bicker Fen | **hold** | The LiDAR has the 132 kV yard but not the 400 kV yard that OSM maps across the middle and south of the ring. The ground shows spoil-heap-like mounds and hollows, and no fence along the ring. The model most likely shows the site before or during its 400 kV build. Draw the procedural blocks, labelled procedural. |

Heights where the model is shown are plausible. At Thorpe Marsh, the transformer bodies are 4.9-5.7 m (h50), with thin steel to 11 m, and the buildings 5-9 m. At Cleve Hill, the GIS hall is 10.2-10.9 m and the gantries reach 15 m. At Thorpe Marsh, gantries mostly read low (8-11 m) or are missing at 1 m.

## How it was checked

- **Rendered:** for each site, height above ground (height.png minus ground.png, Terrarium, alpha 0 left as no data) and
  classes.png. Overlays: the manifest's OSM footprint ring and the GridAtlas substation point. Pictures are on the
  machine only, because the ledger takes text: /tmp/vk/build/V2-L2/out/<site>-panels.png, -closeup.png, -ground.png and
  -lines.png.
- **Footprint against the fence the LiDAR sees:** the ring was shifted by up to 6 m. Each shift was scored by the share of
  ring samples (every 0.5 m) that fall within 1 cell of a cell 0.8-4.5 m above ground. That score was compared with
  shifts of 20-30 m.
- **GridAtlas, OSM-derived:** the substation points near each site (grid_substations), and the 400/275/132 kV line
  geometry, which includes the busbars and bays mapped inside the yards. Mappers trace these from aerial imagery, so they
  are an indirect picture check. Score: the share of mapped line inside the ring with a cell 1 m or more above ground
  within 1 m, against random points inside the ring.
- **Blobs:** joined cells 1 m or more above ground inside the ring, which is what V2-L3 would extrude, with area, fill
  and heights.
- **BNG:** there is no pyproj on this machine. I used the OS 7-parameter Helmert plus the projection. The projection
  reproduces the OS worked example exactly (E 651409.903, N 313177.270). GridAtlas points and lines are shifted by each
  site's mean offset to the manifest's rings, so all layers share the manifest's frame.

## Satellite: what was and was not possible

- **Sheet run:** cosmic drone-view-browser run 47793134039 (workflow_dispatch at 09:45:04Z, what=sheet). Target: the
  live page, which is generation 202612070246-a6ce9a7. Sites thorpe and clevehill; poses 350:70, 900:70 and 500:35.
  Result from the job logs:
  - Chromium: 6 of 6 cells ok, 155 Esri tiles, 0 failed.
  - WebKit: 6 of 6 cells ok, 146 tiles, 0 failed.
  - No page errors and no black cells. The credit names "Esri, Maxar, Earthstar Geographics".
- **Pictures not seen:** the pictures exist only in the artifacts dv-sheet-chromium-mobile and dv-sheet-webkit, which
  expire on 6 January 2027. `gh run download` was refused. The blob host productionresultssa8.blob.core.windows.net
  gave "Forbidden (agent proxy: no rule or network setting allows this host)". I tried once and tried no other route.
  **So no satellite picture was compared by eye.** Someone with GitHub access can open those artifacts next to the
  renders.
- **Clevehill pose:** the sheet's clevehill point is the solar park (51.33974, 0.93878), about 210 m north-west of the
  National Grid substation. The 350 m tilt-70 frame probably misses the substation. The 900:70 and 500:35 frames should
  include it (not verified).
- **Bicker Fen:** it is not a sheet site. The sheet's sites are fixed in the workflow, so adding one is a workflow change
  for the coordinator.
- **Capture date:** Esri World Imagery at the Cleve Hill solar project's REPD point was captured on 29 March 2025 (from
  the log of data-grid-gb site-imagery run 47741748570). That date was read at that point, not at the substation.
  Nothing was read at Thorpe Marsh or Bicker Fen.

## Thorpe Marsh (400 kV, GridAtlas feature 530)

- **Footprint:** an 11-point ring of 27,527 m². The GridAtlas point "Thorpe Marsh Substation" (National Grid, 400 kV)
  is inside, near the centre, and its record hash matches the sites file. Other GridAtlas points 343-473 m away (Thorpe
  Marsh 275, an unnamed 400 kV, an unnamed 275 kV, a 66 kV) are outside the ring.
- **Fence fit:** the ring sits on the fence and platform edge the LiDAR shows. The on-fence share is 0.55 where mapped
  and 0.67 at the best shift (1.5 m east, 1.0 m north), against 0.36 at 20-30 m shifts. The platform is about 7 m ODN
  against 4-5 m outside, and its edge follows the ring.
- **What is above ground:** 6,127 cells inside the ring. 3,129 are classed structure and 2,991 vegetation; 1,088 of the
  vegetation cells are building rims.
- **Buildings:** in the west and south-west of the compound. Three flat-roofed blocks of 456-829 m² have h50 7.8-8.0 m
  and h95 8.6-8.7 m, and two more have h50 5.0-5.3 m.
- **Transformer blocks:** the two 275 kV lines GridAtlas maps from the north-east end on blobs at about 460453 409190
  and 460398 409132. These blobs are 227-243 m², with a solid body at h50 4.9-5.7 m and thin parts up to 10.5-11.3 m:
  a transformer body with its landing steel. They are consistent with the supergrid transformers and sit where they
  should be. 78-83 % of their cells are classed vegetation, so the trees fault reaches the transformers too. The other
  compact blocks are small equipment: 15-44 m², with tops at 3.7-7.4 m.
- **Busbars and bays:** of the 503 m of 400 kV busbar and bay GridAtlas maps inside the ring, 71 % has LiDAR within 1 m,
  against 41 % for random points.
- **Gantries:** 11 tall thin blobs, maximum 10.3-11.3 m, 77-97 % classed vegetation. The switchgear rows read 1-4 m.
- **Manifest heights:** structure p50 5.75 m, p95 8.54 m, max 10.22 m. This is plausible.
- **Outside the ring:** a 47.4 m tower at the 400 kV line exit south of the fence is classed vegetation, so it is a tree
  in mesh.glb.

## Cleve Hill (400 kV, GridAtlas feature 1810)

- **Footprint:** an 8-point ring of 4,783 m². The GridAtlas point "Cleve Hill 400kV Substation" is inside, on the
  hall's north edge. The GridAtlas neighbours are all outside the ring: London Array SVC pods (54-133 m), London Array
  OWF substation (110 m) and Cleve Hill Solar Park Substation (209 m). The LiDAR shows structures at those places.
- **Fence fit:** the fence the LiDAR sees runs along all four sides of the ring. The on-fence share is 0.76 where mapped
  and 0.91 at the best shift (1.0 m east, 0.5 m south), against 0.31 at 20-30 m shifts.
- **Hall:** one flat-roofed hall of about 25 by 37 m (846 m² with its rim), h50 10.47 m and h95 10.93 m. This is the GIS
  building.
- **Gantries:** GridAtlas maps six 400 kV conductors, three from the west and three from the east. They land on two
  lattice structures in the north of the compound, then drop to the hall's east wall. In the LiDAR those structures are
  107 and 82 m², with h95 14.9 and 15.4 m and a maximum of 15.5 m, and 98-99 % of their cells are classed vegetation.
  This is the gantries-as-trees fault.
- **Busbars and lines:** of the 260 m of mapped 400 kV inside the ring, 88 % has LiDAR within 1 m, against 52 % for
  random points.
- **Manifest heights:** structure p50 10.47 m, p95 10.9 m, max 13.77 m.
- **Outside the ring:** conductors and towers north of the fence read 24-37 m.

## Bicker Fen (400/132 kV, GridAtlas feature 1326): why hold

- **Footprint:** a 15-point ring of 68,496 m². The GridAtlas point "Bicker Fen Substation" (NGET, 400/132 kV) is inside.
  The next GridAtlas substation is 641 m away (Bicker Fen Wind Generation, 33 kV).
- **132 kV yard present:** of the 872 m of 132 kV GridAtlas maps in the north of the ring, 45 % has LiDAR within 1 m,
  against 17 % for random points. In the LiDAR the yard is a 1,430 m² grid of items 3-7 m high, 92 % classed vegetation.
- **400 kV yard missing:** of the 1,319 m of 400 kV busbars and bays mapped in the middle and south, only 14 % has LiDAR
  within 1 m, against 17 % for random points. Nothing stands where the 400 kV yard is mapped.
- **No fence on the ring:** the on-fence share is 0.08 where mapped, against 0.18 at 20-30 m shifts. The best within
  6 m is 0.24, at the edge of the search.
- **Signs of construction:** inside the ring the ground has seven smooth mounds, 1.6-2.5 m high and 90-200 m², and
  eight hollows, 0.6-1.0 m deep and up to 556 m². There is a low L-shaped compound of 1-2.5 m in the south-west, which
  looks like cabins, and rows of units about 2.5 m high in the north-east. Thorpe Marsh and Cleve Hill have no such
  mounds in the yard.
- **Heights:** structure p50 2.01 m, p95 5.38 m. No solid-roofed building of 150 m² or more. Instead of supergrid
  transformers, there are nine near-identical blocks of about 8 by 8 m with flat tops at 4.3-4.6 m. They do not sit on
  the mapped 400 kV layout. The terminal towers do exist: 46.2 m at the north-west 400 kV entry and 39.6 m at the
  south-east entry, both classed vegetation.
- **Reading:** the survey most likely predates the 400 kV yard, or caught it being built. The manifest's own as-built
  line ("may show pre-construction ground") applies here.
- **What would lift the hold:** a survey year shown to postdate the 400 kV yard, or a satellite picture showing that the
  LiDAR matches. The next run (#23, allowed after 00:00Z on 8 December) changes the classes, not the survey, so on its
  own it does not lift the hold.

## Manifests

- **SHA-256:** all 15 files match both their manifest and index.json, and the three manifest hashes match
  index.json's manifest_sha256.
- **Licence split:** kept.
  - Rasters and mesh: OGL-3.0, with the EA attribution text and licence URL on each input.
  - Footprint: ODbL-1.0, "Footprints (c) OpenStreetMap contributors, ODbL 1.0".
  - licences.note says the two are kept apart.
  - index.json lists only "OGL-3.0" for each site, because it carries no footprint. A viewer that clips to or draws the
    ring must take the ODbL credit from the manifest.
- **"Not a survey":** said. The label in index.json and in each manifest is "estimated from LiDAR, not a survey", and
  `not` reads "Not an engineering survey. ... Classes are estimates."
- **Survey years:** said as unknown. survey.as_built_check reads "unknown: survey year or construction year not
  established; ... may show pre-construction ground". No year is invented: inputs[].survey_year and
  site_commissioned_year are null. One small point: survey.years and survey.dates are empty lists rather than null or
  "unknown".
- **Smaller gaps** (none changes a verdict):
  - transform_wgs84_to_bng reads "unavailable until proj_trans is called", although the README says the operation
    actually used is recorded. My Helmert puts the rings 2.1-2.6 m from the manifest's, which fits a grid
    (OSTN15-class) transform. The fences agree with the rings within about 1.5 m at Thorpe Marsh and Cleve Hill.
  - inputs[].product ends ", WCS", but the bytes came from Source Cooperative COGs; fetch_evidence says the EA service
    was not contacted.
  - geometry_provenance names stats.dtm_cells_interpolated and stats.dsm_cells_filled_from_neighbours, and neither
    exists in the manifests.
  - towers.json and cross_check_osm are absent, because Overpass gave "Network is unreachable" on the runner.
  - mesh.glb covers the whole raster box (the footprint plus 25 m), so the towers outside the fence (37-69 m) are in it
    as vegetation.

## For V2-L3 (massing layer)

1. **Which sites:** draw Thorpe Marsh and Cleve Hill. Draw nothing from LiDAR at Bicker Fen; it keeps the procedural
   blocks, labelled procedural.
2. **Where:** inside `manifest.footprint.rings_bng` only.
3. **What to extrude:** every cell 1 m or more above ground (height minus ground). Alpha 0 is no data, never 0 m.
   - Either treat every such cell inside the ring as built form, which is #23's fence rule, or do not read classes.png
     at all.
   - In this generation classes.png makes gantries, switchgear and building rims into trees.
4. **Heights to expect:**
   - Thorpe Marsh: buildings 5-9 m, transformer bodies about 5 m with steel to 11 m, switchgear 1-4 m, thin gantry tops
     8-11 m.
   - Cleve Hill: hall 10.2-10.9 m, two gantries to 15.5 m.
5. **Labels:**
   - "LiDAR-derived (EA composite, survey years vary), not a survey".
   - "Contains Environment Agency information (c) Environment Agency and/or database right" (OGL v3).
   - "Footprints (c) OpenStreetMap contributors, ODbL 1.0".
   - Never print a survey year: it is unknown.
6. **Checks:** compare each file's SHA-256 with the manifest before use. All match in this generation. A mismatch means
   procedural.

## Reproduce

- **Data:** data-grid-gb ad65a33, a shallow clone through add_repo (read). The generation snapshot is in
  /tmp/vk/build/V2-L2/data/gen/.
- **GridAtlas:** data-gridatlas 202608291237 partitions, all matching release.json:
  - grid_substations 1e2d2b61...c423
  - grid_400kv d52f183e...dc76
  - grid_275kv 27e539c1...99ca4
  - grid_132kv 28b39f37...9e68
- **Scripts:** /tmp/vk/build/V2-L2/scripts/ (bng.py, render.py, register.py, ground_detail.py, blobs.py,
  lines_overlay.py, line_support.py). A copy is in reports/V2-L2-work/scripts.txt. Number outputs are in
  reports/V2-L2-work/evidence.txt.

## Findings

1. **Mapped yard lines can date a survey.** OSM-mapped busbars and bays (GridAtlas line geometry) are a cheap,
   imagery-traced check on whether the LiDAR is of the current site: compare LiDAR support along them with random points
   (Bicker Fen's 400 kV: 14 % against 17 %). Vaccine proposal for data-grid-gb: hold a site when its mapped yard lines
   have no more LiDAR support than random points.
2. **Building rims are "vegetation" too.** Inside the fence, "vegetation" also covers the 1-cell rim of every building
   (1,088 of 2,991 cells at Thorpe Marsh), not only gantries. Not a vaccine: #23's fence rule covers both.
3. **Sheet pictures cannot be seen from the build machine.** A by-eye picture check needs the pictures in a repository
   (as V2-S1 is building) or a person with GitHub access. Not a vaccine: a known refusal, obeyed.
