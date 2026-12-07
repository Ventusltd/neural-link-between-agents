# SAT-1 design: from two pilots to the top 2000 REPD ids, and a dated construction view in Drone View

SAT-1, 7 December 2026, about 02:10Z (machine clock). Builds on school/SAT-1-STUDY.md and data-grid-gb pull request #18
(`site-imagery/`). For ART-1 (ENGINE-1 lead), TF15 (the panel), LIDAR-1, and the coordinator.

## For the owner, in five lines
- Each of the top 2,000 REPD projects gets a 5 x 5 km box of dated pictures: newest clear Sentinel-2, one a year earlier, a change picture, radar through cloud, Esri archive versions with capture dates, and flood context.
- On arrival, Drone View offers these as extra views to flick through. Nothing you have now is replaced.
- Every view shows its capture date and source. "Newer than the basemap" appears only when it really is newer, and nothing is ever called live.
- All free public data, fetched on GitHub. A fresh sharp scan on demand is paid and needs your own account; we never buy one.
- Piloted at Little Crow and Cleve Hill on 7 December: both have a clear picture from the last two weeks, newer than the basemap.

## 1. The top 2000, measured
- The source is Pipeline News V9.56 (globalgrid2050 uk_renewables_pipeline/202611191418). Its research-priority ranking (1,000) followed by Solar-1000 (1,000, the first solar REPD ids by number: a selection, not a ranking) gives exactly 2,000 ids with no overlap. 1,977 of them have a valid REPD point.
- `python -m siteimg sites-from-pn` builds one box per development (Pipeline News `gg_development_id`, so solar and its battery share a box). From the 2,000 ids that gives **1,726 boxes**: 199 ids fold into a sibling's box, 67 offshore wind ids are skipped (a box of sea shows no construction at 10 m), and 8 ids with no point are listed as unplaced, never put at 0,0. 20 developments are wider than 5 km; for those the box is centred on the primary point and says so.
- By nation: 1,205 boxes in England, 370 in Scotland, 131 in Wales, 20 in Northern Ireland. Flood zones and warnings are England-only for now. Wales (NRW), Scotland (SEPA) and Northern Ireland (DfI Rivers) are separate services, and their views say "not built".
- Every manifest carries the GridAtlas deep link (`repd_ref` first, in Pipeline News' parameter order), so a box opens GridAtlas at the project, where the straight-line nearest-substation measurement already fires.

## 2. Running it for 2,000 boxes
- **Pinned input.** The workflow checks out globalgrid2050 at a named commit and runs `sites-from-pn`. The sites file has its own SHA-256 and is never hand-edited.
- **Shards.** The 1,726 boxes are split into shards of about 60, one matrix job each, at most 4 at once. That is polite to the free catalogues and to Esri and the EA, and well within the free Actions minutes of a public repository. Expected cost per box: 6 to 10 catalogue searches, 15 to 40 range reads of cloud-optimised files from S3 or Azure (not counted against anyone's API), about 40 to 80 Esri requests at 0.5 s pacing, and about 15 EA requests. That is 2 to 4 minutes per box: an estimated 60 to 115 runner-hours per full refresh, about 15 to 29 hours of wall time with 4 jobs at once. The weekly subset is about 40 runner-hours. All of these are estimates until the pilot run measures them.
- **Cadence.** Sentinel-2 passes every 5 days, but clear days are rare in winter. Weekly for boxes the REPD calls awaiting or under construction (about 768 ids); monthly for the rest. Wayback is only re-walked monthly.
- **Storage (GRIDATLAS-WAY rule 3).** Artifacts expire, so each refresh becomes an immutable generation: one Release per generation, a zip per shard, with `index.json` and the manifests committed (small). A national run uses `--zooms none`: one 500 x 500 image per view, which the canvas engine draws directly. The pilot measured 6 MB per box with tiles (section 5). Tile pyramids stay for the pilots and for boxes someone opens.
- **Gates.** `verify` passes for every box before a generation is indexed. A failing box keeps its last good generation, and the index names it.

## 3. The construction view in Drone View, through ENGINE-1
- **Data contract.** `setData({ siteViews: { index: '<generation>/index.json' } })`. The index holds id, repd_ref, the box and the newest optical date (an estimated 300 kB for 1,726 boxes) and loads lazily below about 20 km near a box. A box's manifest and pictures load when the camera is over the box below about 6 km. None of this counts against the 1,200,000-byte first load.
- **Catalogue.** `catalogue()` gains a third list, `views`, beside `grounds` and `layers`: one entry per manifest view (`id`, `title`, `state`, `how`, `date`, `date_kind`, `credit`, `newer_than_basemap`). State is `not loaded` until the manifest arrives, then `off`; `on` is drawn; `not found`, `failed` and `not built` come straight from the manifest. `set(id, on)` draws one picture view at a time inside the box, over the existing ground, with the box outline. Flood zones are an overlay. Switching a view off restores exactly what was there. No ground or layer is replaced or removed (addenda 61 and 64).
- **Labels (TF20's words).** Each view shows its title and credit, with its capture date always in the title. "Newer than the basemap" appears only when `newer_than_basemap` is true, and "older than the basemap" when it is false. The flood snapshot reads "as of <time>". Warnings and levels are shown live only when the browser reads the EA API itself, each value with its own time. If that fails: "not reached". Radar water reads "an estimate". The change picture reads "not a classification". Nothing reads "live" unless it is.
- **Arrival (addendum 64).** GridAtlas hands over `repd_ref`, the engine finds the box in the index, and TF15's panel lists the views newest first. The person flicks through them with next and previous. An optional "play the dates" steps every 1.5 s, stops on any touch, and is off under reduced motion. Unseen things never animate (D7).
- **Drawing.** One georeferenced BNG image through the satellite ground's path (B06's windows in pilot.js). Frame cost is measured at 390 x 844 before shipping; the Thorpe Marsh 30 fps rule applies.

## 4. With LiDAR and net-zero tracking
- **LiDAR (LIDAR-1).** A strong vegetation-index fall in the box after a LiDAR survey date is evidence that the survey predates construction. It feeds the existing "pre-construction ground" check; it never overrides it.
- **Net-zero tracking.** Per box and date, the share with a strong vegetation-index fall, shown beside the REPD status as "visible change in pictures, not a status". Change against an old REPD record becomes a neutral research note, never an accusation (CONTEXT rule 6).

## 5. Pilot results (data-grid-gb run 47737902154, main be6e1a0a, 02:47 to 02:53Z, verify "2 of 2 sites pass")
- **Little Crow (REPD 6557).** Newest clear Sentinel-2 picture 3 December 2026: scene cloud 2.8 %, box cloud 0.1 %. It is newer than the Esri basemap, captured 13 June 2025. Earlier picture 28 November 2025; extras 22 September and 8 August 2026. Change: 3.7 % of the box fell strongly and 12.9 % rose. Radar 6 December 2026, 0.2 % radar-dark. 20 Wayback releases hold 7 distinct captures (2011 to 2025). Flood zones: 10 areas. As of 02:47Z: no warnings, no gauge within 5 km.
- **Cleve Hill (REPD 6502).** Newest clear 23 November 2026, with scene cloud 69.8 % but box cloud 1.7 %: the box rule chose a picture that a scene rule would have refused. It is newer than Esri, captured 29 March 2025. Earlier 23 November 2025; extras 25 August and 9 July 2026. Change: 31 % fell strongly. The box holds the tidal Swale, and the farm has been operational since July 2025, so this is not construction. Radar: 11 % radar-dark (the estuary). 18 releases hold 8 captures. Flood zones: 222 areas. As of 02:51Z: no warnings, 1 gauge.
- **Size.** 6.0 and 6.2 MB per box with z11 to z14 tiles; 164 and 168 requests. One metadata request at Little Crow failed, with no step error; the run does not say whether a retry recovered it. A national generation of PNGs would be several GB, so national runs use `--zooms none`, WebP after measurement, and fewer extra scenes.
- **Not seen here.** The pictures are in artifact site-imagery-47737902154 (11.2 MB, until 6 January 2027). This shell is refused at the artifact host, so a person or a browser lane should look before ENGINE-1 draws them.

not a vaccine: a design; its checks (verify, the newer-than rule, not live) are already tests in pull request #18.
