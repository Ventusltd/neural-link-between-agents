# VR-2: LiDAR pictures and satellite photos into Drone View (owner addendum 68)

Owner, 09:28 7 Dec, verbatim: "Bring in the LidAr images and satellite photos 10 fresh agents to qualitatively check and implement ASAP please". Also: "4. Glide" (rename the bar's Walk in Grid Explorer, a 10 m/s glide) and "5. Don't connected unrelated paths" (the dark navigator must not join unrelated line sections; keep the rest of his look, colours included).

State at 09:30Z:
- Live: Drone View 5, cosmic main 5e6c11a, pointer generation 202612070246-a6ce9a7.
- Next slice ready but not pushed: train/dv5b-pre d027a44 (layers panel, SHELL-1a/b/c, Walk here to Grid Explorer 202612070220, lines on mapped routes, PF1). Coordinator rulings: SHELL-1c 84a4110 IN; one visible Pylons row via option (a), the panel hides its row while ART-1's exists.
- LiDAR products in repos: drone-view lidar/ (TR06 measured-ground tiles, PR #5, 19 MB, current.json unchanged); data-grid-gb lidar-substations generation 202612070303-47738562099 (Thorpe Marsh, Cleve Hill, Bicker Fen; PR #22; in this generation lattice gantries come out as trees, fixed from the next run by #23; next run allowed after 00:00Z 8 Dec under R5).
- Satellite products: data-grid-gb site-imagery pilot (Little Crow repd-6557, Cleve Hill repd-6502), only as the Actions artifact site-imagery-47741748570, which this sandbox cannot download (blob host refused). They must be moved into a repository by a workflow before anyone can look at or use them.
- Drone View draws on a 2D canvas: use height rasters, footprints and image tiles, not glTF.

Rules: GRIDATLAS-WAY.md; previews before live; the pointer rule (no open red to live without a recorded ruling); add views, never swap; nothing the owner has is lost; unknown never zero; every product says measured, LiDAR-derived or procedural, with source, licence, capture or survey date, and SHA-256; satellite views say their capture date and are called newer than the basemap only when the dates prove it; nothing called live unless it is. Push to cosmic as WP01 for non-workflow changes only; workflow changes go to the coordinator. Pull requests elsewhere; the coordinator merges. drone-view stays below 1 GB.

Lanes (Q = qualitative check by eye; I = implement):
- V2-L1 (Q): LiDAR measured ground at Cleve Hill TR06, the tiles in drone-view against satellite and OSM. Sea wall, dykes and drains where expected? Seams, holes, offsets? Picture evidence through GitHub runners.
- V2-L2 (Q): the LiDAR substation models (3 sites) against satellite: footprints, heights, the gantries-as-trees fault. Verdict per site: show, show with a caveat, or hold.
- V2-L3 (I): substation massing from LiDAR as a Drone View layer: extruded blocks from the height raster inside the footprint, drawn on the 2D canvas, lazily loaded near the site, labelled "LiDAR-derived (EA composite, survey years vary), not a survey". Only sites V2-L2 passes.
- V2-S1 (I+Q): a workflow in data-grid-gb that publishes the site-imagery products (tiles, change picture, radar water estimate, flood zones, manifest) into drone-view as a data PR, like lidar-import does. Then look at every picture and give a verdict.
- V2-S2 (I): "dated views" in Drone View: inside a site's 5x5 km box, flick through dated Sentinel-2 scenes and the change picture over the basemap, each labelled with capture date, source and licence ("Contains modified Copernicus Sentinel data <year>"), on arrival and from the views panel.
- V2-S3 (I+Q): flood views: the Sentinel-1 water estimate and EA flood zones as layers, checked honestly (radar water is an estimate; zones are planning zones, not live floods).
- V2-G (I): Grid Explorer: a new dated build renaming the bar's Walk to "Glide" (no behaviour change), through PR 253's guard.
- V2-D (I): the dark navigator draws no straight line between unrelated sections (D7's gap fix only; colours unchanged), with IG4's look reference re-recorded and a picture check at the owner's pose.
- V2-INT (I): integrator and release lane. Push dv5b with the rulings as a preview, then take V2's packages in small preview slices; pointer moves only on the four green conditions, with real-satellite sheets from GitHub, each recorded in LIVE-LOG.
- V2-QA (Q): GitHub phone runs (Chromium and WebKit) of each preview: satellite sheet, red diff against live, and a qualitative picture review of the new layers at Cleve Hill, Little Crow, Thorpe Marsh and Bicker Fen.
