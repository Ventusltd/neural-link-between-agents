# LIDAR-1 study: 3D models of major substations from open LiDAR

LIDAR-1, 6-7 December 2026. Owner addendum 57. Read with orders/LIDAR-1.md and school/GRIDATLAS-WAY.md.

## What exists
- cosmic: `tools/lidar/fetch_dtm.py`, `tools/lidar/build_tiles.py` and `.github/workflows/lidar-tr06.yml` turn one OS 10 km square (TR06, Cleve Hill) of the EA Composite DTM 1 m into Terrarium height tiles z14-z16, run by hand, published as a Release asset. `pilot-lidar.js` (306 lines) streams those tiles into Drone View's ground, gated behind the arrival countdown and `?lidar=1`. It is bare-earth terrain only: no surface model, no point cloud, no structures.
- ventus-grid-engine `docs/site-tile.md` (rule R5, countersigned): stream measured ground only where someone arrives, fixed 2,048 m BNG tiles, one request per product per tile, 40 s apart, at most 16 a day, backoff on 403/429, no bulk or national mirror, keep only the derived product and a receipt (source, product, survey year, tile, request, time, SHA-256 of decoded values, OGL attribution). Survey year before scanning: if the survey predates the asset, or either year is unknown, the heights are "pre-construction ground" and are never read as the asset. Outside coverage is said, never 0 m.
- data-grid-gb: immutable timestamped snapshot folders (`<dataset>/<YYYYMMDDHHMM>-<run>/`) with a `manifest.json` (schema id, publisher, licence, retrieval time, field list, SHA-256), a `fetch.py`, a README, a workflow per dataset with pinned actions, standard-library tests run by `python -m unittest discover`, fail-closed verifiers, Apache-2.0 code and data under its own licence.
- data-gridatlas: `grid_substations.parquet` has 5,800 OSM substations as points only (name, operator, voltage), not polygons. Thorpe Marsh, Cleve Hill, Bicker Fen, Pembroke and others are present by name.
- GridAtlas AGENTS.md: search and drawing are separate data planes; Parquet/DuckDB may serve search, large drawing layers need a browser-native delivery path with measured time and memory budgets.
- ventusltd/world-lidar is an empty README.

## What open LiDAR can and cannot give
- England, EA National LIDAR Programme: 1 m DTM and DSM rasters and classified LAZ point clouds, about 1 point per square metre at 1 m resolution in the published product, vertical accuracy about +/-15 cm RMSE, survey years about 2016 onwards, Open Government Licence v3. Older Composite products fill gaps.
- Wales: Natural Resources Wales LiDAR (DataMapWales), DTM/DSM and some point clouds, OGL with NRW attribution.
- Scotland: Scottish Remote Sensing Portal, phases 1-6 of public-sector LiDAR, coverage patchy outside the phases flown; open licence per phase, recorded per tile.
- Can give: heights and footprints at metre scale. Buildings, transformer blocks, gantries and pylons as massing, fences sometimes, vegetation, the ground under them. Good enough for a drone view at 50-500 m.
- Cannot give: equipment-level engineering models. Busbars, conductors, insulators, bushings are thinner than the point spacing and appear as scattered points or not at all. A survey older than the build shows the site before construction (Cleve Hill is a likely case). So every product says "estimated from LiDAR, not a survey".

## Plan
1. Pipeline in data-grid-gb under `lidar-substations/`, branch `lidar/substations-pilot`, draft pull request. Python 3.12, pinned: numpy, laspy, lazrs, pyproj.
2. Per site: footprint from OSM (Overpass, polygon nearest the GridAtlas point); if none, a 300 m square labelled "estimated footprint". Clip with a 25 m margin.
3. Fetch on GitHub Actions only. This shell's proxy refused environment.data.gov.uk (CONNECT 403, one try, not retried). The workflow queries the EA survey catalogue for point-cloud tiles, falls back to DSM+DTM rasters, records every request, and paces requests per rule R5.
4. Classify: honour the file's ASPRS classes where present (2 ground, 3-5 vegetation, 6 building); otherwise a grid-minimum ground filter, then above-ground cells split into structure and vegetation by the share of multiple returns and height roughness. Classes are labelled estimated.
5. Output per site: a height raster (Terrarium PNG, alpha 0 = no data, never 0 m) plus a ground raster, a simplified mesh as binary glTF (ground as a coarse grid, structures and vegetation as greedy-merged 1 m columns, three named primitives), and `manifest.json`.
6. Pilot: Thorpe Marsh, Cleve Hill, Bicker Fen, Pembroke (Wales), Denny North (Scotland, coverage to be confirmed by the workflow). Then every 275 and 400 kV site.

## Manifest
Schema `data-grid-gb.lidar-substation.v1`: site id, name, voltages, footprint and its source, CRS EPSG:27700 and the transform used (OSTN15 grid or Helmert, stated), source tile ids, products, survey dates (unknown stays null and blocks "as built"), per-tile licence and attribution, measured point density, class counts, SHA-256 of every output and of decoded inputs, and the label "estimated from LiDAR, not a survey".

## Sizes (estimates, to be measured by the workflow)
- Source: one 5 km LAZ tile at 1-4 points per square metre is about 75-400 MB; a 1 km DSM+DTM float pair is 8 MB. Not kept (rule R5).
- Per site (a 400 kV site is about 300 x 400 m): height raster PNG 40-150 kB, mesh 50-400 kB, manifest 3 kB. Under 1 MB per site.
- All 275/400 kV sites (about 400 in NESO's list): about 100-250 MB. That is too large for comfortable commits, so the derived products live as Release assets (one per generation) with only manifests and an index committed; the pilot's 5 sites (under 3 MB) can be committed as a snapshot folder.

## Licences
Code Apache-2.0 (repo). EA data OGL v3, "Contains Environment Agency information (c) Environment Agency and/or database right". NRW and Scottish data their own open terms, per tile. OSM footprints ODbL 1.0, share-alike on products that republish them.

## Drone View
Through ENGINE-1 only, lazily loaded below about 2 km, never in the first-load budget, as a cartridge with SHA-256.
