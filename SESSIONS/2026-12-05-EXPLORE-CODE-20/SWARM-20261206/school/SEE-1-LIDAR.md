# SEE-1-LIDAR: would newer LiDAR help? (ST-4)

ST-4, the LiDAR lane of SEE-1. 7 December 2026, 09:36Z to about 10:45Z. Order: orders/SEE-1.md.
Read only: nothing was changed in any code or data repository, and nothing was dispatched.

The owner, verbatim: "maybe newer lidar images will help?"

Inputs:
- data-grid-gb main ad65a33: `lidar-substations/202612070303-47738562099` (run 47738562099, PR #22) and PR #23 (merged 09:20:50Z).
- kuiper-belt 55cd1ee: see-through/202611020012 (model.js blob f4f93e96).
- V2-L2: VERDICT.txt (about 10:10Z) and V2-L2-SUBSTATION-MODELS.md.
- ST-2's ledger notes: the first-cut ranked gaps (n0-n4, 09:45Z) and the second cut (n5-n6, 10:07Z). school/SEE-1-COMPARE.md was not yet written when this was filed.
- ST-1: school/SEE-1-SEETHROUGH.md and school/SEE-1-FOR-ST3.md.
- The EA's survey index (OGC API Features): 17 requests through WebFetch (one collection list and 16 item queries), most of them about 40 s apart. Listed in the appendix.
- The EA LIDAR Survey Plan layer: 5 requests. Three more were refused before they were sent (see Refusals).
- Published pages, listed under Sources.

## Short answer

1. **Not for what the owner sees at his pose.**
   - Drone View 5 draws no substation equipment: `BY_RULE = false` (cosmic 5e6c11a pilot-pylons.js:100-101). It draws a marker, a light column and, behind a seen gate, a 2.4 m fence (ST-2 gaps 1 and 2).
   - The camera at `#at=53.57809,-1.08390,68,300` looks along bearing 300. Dead ahead are row 3458 (unnamed 275 kV, 142 m away) and row 3446 ("Thorpe Marsh" 66 kV, 244 m). Row 3459 (unnamed 400 kV, 334 m) is at bearing 279. No LiDAR product covers any of them yet.
   - The 400 kV compound we did model (row 530) is 463 m away at bearing 232, 68 degrees off the heading.
   - Drone View's focal length is 0.62 x the longer screen side (pilot.js:988). That gives a half-width view of about 20 degrees in portrait (390 x 844) and 39 degrees in landscape. ST-2 used the landscape lens, 77.8 degrees. So row 530 is out of frame in both orientations.
   - No survey, new or old, changes this. What changes it first is the model, which ST-3's cartridge brings (ST-2: "Gap 1 confirmed as the model, not the camera"), then the camera and the motion (gaps 3-4).
2. **The LiDAR we have is not too old at two of the three sites.**
   - Thorpe Marsh heights come from the National LIDAR Programme (NLP) flight of 22-23 March 2020. The compound was in service by June 2007.
   - Cleve Hill heights come from NLP flights of November 2016 and 2 December 2019. The National Grid compound's grid connection was completed in September 2011.
   - At 1 m this LiDAR already measures several things See Through estimates: building and hall heights, where transformer blocks and gantries stand, and the platform ground.
3. **Newer LiDAR would fix Bicker Fen, but none exists.**
   - Its only NLP flight was on 29 March 2019. National Grid's 400 kV extension was built after that (expected September 2021 to October 2022), and a new transformer was planned to finish in October 2025. This fits V2-L2's hold on the site.
   - The EA index lists no later survey there. The EA survey plan, last edited 6 November 2024, plans none.
4. **Newer EA LiDAR exists at Cleve Hill.**
   - The South East Coastal Monitoring Programme flew the area at 1 m on 18 October 2020, 11 October 2022 and 18 October 2024. The 2024 flight is indexed as a point cloud only.
   - The 2022 and 2024 flights are not in the composite at all. The 2020 flight feeds only its DTM.
   - The 2024 flight would likely show the Cleve Hill Solar Park substation (built April 2023 to July 2025) standing or nearly finished, if it covers it. Its coverage area is not indexed.
   - It is only on the EA's own download service, not on Source Cooperative.
5. **Denser LiDAR exists only at Thorpe Marsh, and it is older.**
   - A 0.5 m survey flown 21-30 November 2018 has a 1 km point cloud of 10,804,511 points, about 10.8 per m². The EA publishes "at least 1 per m²" for a 1 m survey.
   - It would read thin steel, such as gantry tops, better, but only as a point cloud. It is 16 months older than the NLP flight.
6. **What to do:**
   - Let the LiDAR we have drive See Through's model where it passes (section 3).
   - Add the rows in the owner's view to the next run.
     - 3459 and 3138 need no extra requests.
     - 3458 and 3446, the two dead ahead, need four more. That fits the cap of 16 if Bicker Fen sits this run out (section 4).
   - Record the survey dates (section 4).

## 1. The LiDAR we use now

Generation 202612070303-47738562099 comes from run 47738562099 (02:53-03:03Z).
- Products: the EA LIDAR Composite First Return DSM 1 m and DTM 1 m, read from Source Cooperative COGs (rebalance-earth/ea-dem).
- Requests: 16 to data.source.coop, none to the EA.
- Files, each FZ_DSM and DTM: Thorpe Marsh SE50ne and SE60nw; Cleve Hill TR06ne, nw, se and sw; Bicker Fen TF13ne and TF23nw.
- Every manifest has `survey.years: []`, `inputs[].survey_year: null`, `point_density_per_m2: null` and an as-built check of "unknown".
- Why: in sourcecoop mode the pipeline contacts no EA host, so `ea_survey_years()` (sources.py:374) is not called. The code says so at cli.py:375-378: "the composite names no survey year; the EA index is not asked".

What the composite is, as published:
- It covers about 99 % of England at 1 m.
- The first return DSM uses NLP surveys from 11 November 2016 to 5 May 2022. The DTM also uses the EA's time-stamped archive.
- "Where repeat surveys have been undertaken the newest, best resolution data is used."
- Each survey has a vertical accuracy of +/-15 cm RMSE.
- The index catalogues "show for any location which survey was used".
- The talk that announced the Source Cooperative copy does not say which composite edition it holds. It is probably the 2022 composite, but that is not verified.

### Survey dates and resolution behind each site (EA survey index, read 7 December 2026)

| | Thorpe Marsh (row 530) | Cleve Hill (row 1810) | Bicker Fen (row 1326) |
|---|---|---|---|
| OS 5 km tile (NLP name) | SE60NW (SE6005) | TR06SW (TR0060) | TF13NE (TF1535) |
| First return DSM in the composite (our heights) | NLP P_10727, 1 m, flown 22-23 Mar 2020 | NLP P_10799, 1 m, flown 11-30 Nov 2016, and NLP P_11895, 1 m, flown 2 Dec 2019. Both come back even for a 20 m box at the compound's centre, so which one supplies the compound is not resolved. | NLP P_10758, 1 m, flown 29 Mar 2019 |
| DTM in the composite (our ground) | P_11618 (0.5 m survey, flown 21-30 Nov 2018, tile SE6009) and NLP P_10727 (1 m, 2020). Not resolved per cell. | Six polygons, all 1 m: NLP P_11895 (Dec 2019); coastal P_11721 (19-20 Apr 2019) and P_12113 (18 Oct 2020); a sixth whose properties fell outside the page read (probably NLP P_10799) | NLP P_10758, 1 m, 29 Mar 2019 |
| NLP point cloud | SE6005_P_10727_20200322_20200323.laz | TR0060_P_10799_20161111_20161130.laz and TR0060_P_11895_20191202_20191202.laz | TF1535_P_10758_20190329_20190329.laz |
| EA survey newer than the composite | none indexed | Yes: coastal 1 m DSM and point cloud of 18 Oct 2020 (its DTM feeds the composite's DTM) and 11 Oct 2022; point cloud of 18 Oct 2024 (P_13476, the only record flagged `latest: Yes`) | none indexed |
| Point cloud denser than 1 m | Yes, but older: the 0.5 m survey of Nov 2018. Its SE6009 file holds 10,804,511 points on a 1 km² tile, about 10.8 per m². | A little: the 2 km tile TR0464 holds 7.2 M (2020), 8.3 M (2022) and 9.0 M (2024) points. That is about 1.8-2.3 per m² if the whole 4 km² is covered. | No: the only other point cloud is from 2005, spacing 1.40, about 0.5 per m² |
| Planned (EA survey plan, last edited 6 Nov 2024) | none | P_13476 "Sheerness", season 2024/25, shown as Planned. The point cloud index shows it has since been flown. | none |
| Built or changed after the survey | A battery (BESS) 400 kV AIS substation with supergrid transformers and a buried 400 kV cable: construction from July 2025, operational mid- to end-2027 (Fidra; H&MV). Where it stands is not established. | Cleve Hill Solar Park and its substation: construction from April 2023, commissioned 1 July 2025 | 400 kV extension (double busbars, bus coupler, two interconnector bays): construction expected Sept 2021 to Oct 2022, completion reported Feb 2024. A new small transformer, planned completion Oct 2025. Little Hale Fen connection, expected summer 2026. |
| As-built check for the compound we modelled | The 400 kV and 275 kV substations were operating in June 2007 (2007 floods), so the 2020 survey postdates them. Works after 2020 are missing. | The National Grid compound's grid connection was completed in Sept 2011 (London Array), so the 2016 and 2019 flights postdate it | The survey predates the 400 kV extension, which fits V2-L2's finding that the 400 kV yard is missing (hold). Whether all of the mapped 400 kV yard was built after 2019 is not established. |

Notes:
- **Point density, as published:** "For a 1 m DSM surface model the point cloud will have an average point density" of at least 1 per m². It is 4 per m² for 50 cm and 16 per m² for 25 cm. Density is computed on the last or only return, and is higher where flight lines overlap (EA FAQ).
- **What the NLP point cloud holds:** it is classified into ground and low, medium and high vegetation, automatically. It has no building class. The index does not give per-tile densities for the NLP files, so those are unknown.
- **The time-stamped densities above are my arithmetic:** the index's point count divided by the tile area that the DSM index gives (1 km² for SE6009 in 2018; 4 km² for TR0464 in 2020 and 2022). The 2024 coverage area is not indexed.
- **The `latest` flag:** it reads "No" on every record at Thorpe Marsh and Bicker Fen, including the newest. It reads "Yes" only on Cleve Hill's 2024 point cloud. So it is not evidence of a newer survey.
- **Resolution:** everything we use is 1 m, except the 0.5 m survey of 2018 that may feed parts of Thorpe Marsh's DTM.
- **Is a newer survey due?**
  - The NLP page says: "There is not curretly a plan to capture all the origianl phase 1 survey blocks over a rolling programme" (sic). Repeats depend on need.
  - The EA's FAQ says the survey programme is published each autumn. The survey plan layer has not been edited since 6 November 2024.
  - Cleve Hill's coastal block was flown every second October from 2020. A flight in October 2026 would fit that pattern, but nothing says it happened: unknown.
  - Defra is procuring two new airborne lidar and camera systems (market engagement July-August 2026). That renews capacity; it names no areas.

## 2. Would newer or denser LiDAR fix what makes Drone View's substations look worse?

ST-2's first-cut ranked gaps (ledger notes n0-n4, from code and A2's harness on cosmic 5e6c11a), and what can fix each.

ST-2's second cut (n5-n6, 10:07Z, from pictures at the owner's pose with Drone View's 77.8 degree lens) adds two things:
- "Gap 1 confirmed as the model, not the camera."
- "See Through is flat too where no GridAtlas line lands within 40 m: Cleve Hill 1810 = fence only, 220 segments ... adoption will not fix it."

At Cleve Hill, the LiDAR we already have is what would fix it (next table).

| # | Gap (ST-2) | What fixes it | LiDAR's part |
|---|---|---|---|
| 1 | The model is switched off. `BY_RULE = false`, so Drone View 5 draws none of See Through's plant. | Model: ST-3's cartridge, under the owner's adoption ruling (addendum 71) | None. LiDAR can only size and place what a model draws. |
| 2 | The seen gate: the fence is drawn only where `PILOT.seen` is 'seen' | Gate logic | None today. A recorded survey date could later count as evidence. |
| 3 | The camera hovers at 68 m and a 2.4 m fence is about 5 px tall. See Through frames the compound and orbits it. | Camera and renderer | None |
| 4 | Motion: See Through has a build-up and an energise flash | Model and renderer | None. But LiDAR-derived parts are not estimates, so GRIDATLAS-WAY rule 12 ("estimates never animate") would let them rise. |
| 5 | Renderer: both draw #9cdbff hairlines; this is not the main gap | n/a | None |
| 6 | LiDAR data: See Through uses none, and Drone View's LiDAR ground covers only TR06 | Data | The existing 1 m composite: ground and platform heights across about 99 % of England |
| 7 | OSM data: See Through asks Overpass live; Drone View reads none | Data | LiDAR can stand in where OSM maps no buildings or transformers |

ST-1 reached the same conclusion: what makes See Through better "is content, not rendering", and "Newer LiDAR would not change this".

### What See Through draws by rule, against what the LiDAR shows

- **See Through:** SeeModel.substation was run in Node with osm = null, which is what these sites get when Overpass returns nothing (none has a saved answer). Script: reports/ST-4-work/byrule.cjs. Output: reports/ST-4-work/byrule.json.
- **LiDAR:** V2-L2's measurements of the generation.

| Site | See Through by rule | LiDAR (V2-L2) | Reading |
|---|---|---|---|
| Thorpe Marsh 530 | Fence; 2 busbars at 10 m; 2 gantries to 14 m; 2 bays. No transformers, no buildings. | Three flat roofs of 456-829 m² at h50 7.8-8.0 m, and two more at 5.0-5.3 m. Two transformer-like blocks of 227-243 m² (body 4.9-5.7 m, steel to 11.3 m) where the 275 kV lines land. 11 thin structures to 10.3-11.3 m. Switchgear rows of 1-4 m. A platform at about 7 m ODN, against 4-5 m outside. | LiDAR adds real buildings and blocks that the rule leaves out |
| Cleve Hill 1810 | Fence and 2 short by-rule busbars on posts at 10 m: 220 segments, 144 of them the fence. No gantries, transformers, buildings or bays, because no GridAtlas line is found landing (ST-2: none within 40 m). | A hall of about 25 x 37 m at h50 10.47 m and h95 10.93 m. Two lattice landing structures with a maximum of 15.5 m. London Array's page describes "two steel lattice gantries" and a switchgear building in the National Grid compound. | The rule puts outdoor busbars across the middle of the compound, where the LiDAR shows the hall. LiDAR is the better model here. |
| Bicker Fen 1326 | Fence; 3 busbars; 4 transformers to 10.5 m; 9 gantries to 16 m; 9 bays; 60 towers | In 2019, only the 132 kV yard. No 400 kV yard (14 % support along it, against 17 % for random points), and mounds and hollows. | The rule is closer to today's site than the 2019 LiDAR: hold |
| The owner's view: 3458 / 3459 / 3446 | 13 / 11 / 9 gantries to 16 m; 2 / 2 / 1 busbars; 67 / 74 / 68 towers | Not built: they are not in sites.pilot.json, although the SE60nw files already fetched cover them. What 3458 and 3459 are (no name, no operator) is not established. | Add them to the next run |

**What the data can fix.** No new survey is needed for this at Thorpe Marsh or Cleve Hill:
- the true heights of buildings, halls and transformer bodies (1 m resolves them);
- footprints, and where plant actually stands (the blocks);
- gantry positions where mapped lines land;
- the platform ground;
- whether a site has an indoor hall rather than an open yard (Cleve Hill);
- whether a survey predates works (Bicker Fen), once survey dates are recorded.

**What the data cannot fix:**
- busbars, conductors, insulators and bushings. They are thinner than the point spacing at 1 m, and mostly still at 0.5 m.
- thin lattice, which reads low at 1 m (Thorpe Marsh gantries at 8-11 m). A denser point cloud helps here.
- identification. A block is not a transformer until a map or a rule says so.

**What only the model or the renderer can fix:**
- completeness: drawing the plant at all;
- silhouettes and hairlines;
- the fade and the fog;
- the framing camera, the build-up and the orbit;
- Drone View's seen gate.

**Where newer LiDAR would help:**
- Bicker Fen: none exists or is planned.
- The Cleve Hill solar park and its battery: the EA's 2022 and 2024 coastal flights exist.
- The Thorpe Marsh battery: it is being built, and there is no survey after it.

**Where denser LiDAR would help:** gantry and switchgear heights (the 2018 Thorpe Marsh point cloud).

## 3. Proposal: LiDAR heights and footprints drive See Through's procedural model

This builds on LIDAR-1-PROCEDURAL-SPEC.md and its "One rule":
- every drawn thing keeps its procedural form;
- LiDAR replaces a number or a shape only where it measured one;
- the label says measured, LiDAR-derived or procedural.

### 3.1 Where: a site gate

All of these must hold. Otherwise the model stays procedural, and the label gives the reason.
- `verify` passes, and every file's SHA-256 matches its manifest.
- At least 80 % of footprint cells are measured (spec section 2).
- The survey dates are recorded in the manifest from the EA index (section 4), and the site's last known works year is earlier, with the source cited in the manifest.
  - Where the works year is unknown, V2-L2's yard-line test stands in: LiDAR support along the mapped busbars and bays must be clearly above random points.
  - Thorpe Marsh (71 % against 41 %) and Cleve Hill (88 % against 52 %) pass. Bicker Fen (14 % against 17 %) fails.
- A satellite check by eye (VR-1). This is not yet done at any site.

Today, Thorpe Marsh and Cleve Hill would pass the first three once the dates are recorded. Bicker Fen fails, with the label "LiDAR survey (29 March 2019) predates the 400 kV extension (2021-22)".

### 3.2 What changes, part by part (model.js)

**Ground 0, the platform** (m:210-219)
- Today: AWS Terrarium z15 (z12 in Drone View).
- With LiDAR: the median of ground.png inside the ring.
- Label: measured, "Ground: LiDAR (EA DTM 1 m, survey <date>)".
- Without LiDAR: the terrain model, labelled.

**Fence** (m:213-220)
- Today: the OSM ring, or a square by voltage, drawn dashed.
- With LiDAR: the OSM ring is kept. The LiDAR fence fit is recorded as a check (V2-L2: best shift 1.5 m or less).
- Label: "Outline: OSM (ODbL), checked against LiDAR".
- Without LiDAR: as today.

**Buildings** (m:380-389)
- Today: drawn only where mapped. Height is levels x 3.5 m, else the height tag, else 6 m.
- With LiDAR:
  - a mapped building takes roof height = block h95 minus ground;
  - an unmapped building-like block becomes a box on the minimum rectangle of its cells. Building-like means: at least 150 m², a flat roof (h95 - h50 1 m or less) and h50 at least 2.5 m. That picks Cleve Hill's hall and the three flat roofs V2-L2 found at Thorpe Marsh. A fill test would miss the hall: its fill is 0.48.
- Label: LiDAR-derived, for example "Building 25 x 37 m, 10.5 m (LiDAR-derived, EA <date>)".
- Without LiDAR: as today.

**Gantries** (m:269-306)
- Today: placed where a mapped line lands. Height by class (400 kV: 16 m).
- With LiDAR:
  - The gantry snaps to a thin block within 15 m of the landing, and the offset is recorded.
  - Height = the block's maximum, if that is at least 0.9 x the class height and inside the class band. A 1 m first return DSM reads thin lattice low (V2-L2), so a lower peak is kept only as a note and the height stays procedural.
    - Cleve Hill passes: 15.5 m against 16 m.
    - Thorpe Marsh does not: its thin structures peak at 10.3-11.3 m, against 14 m for its two by-rule gantries (the 220-275 kV class height). The denser 2018 point cloud could settle which is right (section 4).
  - A thin block on a mapped line inside the ring, with no gantry, gets one. At Cleve Hill that adds 2.
- Label: "Gantry: procedural form; height 15.5 m LiDAR-derived (EA <date>)", or "Gantry 14 m, procedural (LiDAR peak 11.3 m; thin steel reads low at 1 m)".
- Without LiDAR: procedural.

**Transformers** (m:356-378)
- Today: drawn where mapped, else by rule between voltage classes (count by area).
- With LiDAR:
  - Each by-rule transformer moves to the nearest compact solid block (15-250 m², body h50 3.5-7 m) within 40 m. It takes the block's extent and body height, clamped to 0.5-2 x plant(kv).tx.
  - With no block, it is not drawn.
  - Blocks that match no transformer are drawn as plain LiDAR blocks, not identified.
- Label: "Block 15 x 16 m, body 5.7 m (LiDAR-derived); transformer form procedural".
- Without LiDAR: procedural.

**Busbars** (m:308-348)
- Today: drawn where mapped, else by rule along the long axis.
- With LiDAR:
  - The busbars are kept; they are too thin to measure.
  - No by-rule part may stand inside a LiDAR roof. A post that falls on a building block is dropped, and a bar left with fewer than two posts is not drawn.
- Label: procedural.
- Without LiDAR: procedural.

**Bays** (m:391-406)
- Today: procedural.
- With LiDAR: still procedural. The 1-4 m LiDAR rows only confirm that they are there.
- Label: procedural.
- Without LiDAR: procedural.

**Towers** (m:415-450)
- Today: height by class.
- With LiDAR: the height h from towers.json (spec section 3), with the procedural tower scaled uniformly by h/top.
- Label: LiDAR-derived, with the survey date.
- Without LiDAR: procedural.

### 3.3 How, without breaking the photon rule

- **data-grid-gb adds `blocks.json` per site.**
  - What it holds: the joined cells 1 m or more above ground inside the ring. For each block: area, fill, h50, h95, max, minimum rectangle, centroid, roughness, and the input survey polygon it sits on.
  - V2-L2's blobs.py is the reference implementation.
  - It is derived from the run's own rasters, so it costs no requests.
- **kuiper-belt publishes a new dated See Through edition.**
  - Its `SeeModel.substation(rec, data)` takes an optional `data.lidar = { gate, survey, ground0, blocks, label }`.
  - Without `data.lidar`, its output is identical to 202611020012. A test checks this.
  - Drone View vendors that edition verbatim, with repo@sha, as ST-3 does now.
  - There is no site-specific code: the same function runs for all 5,800 rows. Only sites whose gate passes get `data.lidar`.
- **Labels.**
  - Each group gains `src: 'lidar' | 'rule' | 'osm'` and keeps `est`. See3d's label and Drone View's card read them.
  - Once the manifest records the survey date, every LiDAR label carries it (spec section 5).
  - Until then, V2-L2's rule stands: never print a year.
- **One drawing per site.**
  - A site shows either this fitted model or V2-L3's raw massing, never both on top of each other.
  - This extends spec section 2's "no mixing": the fitted model puts LiDAR numbers inside procedural forms, so it is still one drawing.
  - It needs a ruling from ART-1 or the coordinator.
- **Tests:**
  - With no `data.lidar`, the model is identical.
  - A gate failure gives the procedural model, with the reason.
  - Cleve Hill fixture: the hall is drawn, no by-rule busbar post stands inside it, and there are 2 gantries at about 15 m.
  - Thorpe Marsh fixture: the three flat roofs (456-829 m², 7.8-8.0 m) become buildings. The two by-rule gantries stay at 14 m, procedural, each with its nearest LiDAR peak as a note.
  - A removed blocks.json gives the procedural model, never an empty site.
- **Thresholds.** They are starting values taken from V2-L2's blocks at the three sites. The fixtures above pin them, and none was tuned on any other site.

## 4. The next lidar-substations run: a proposal for the coordinator, not dispatched

R5 allows the next run after 00:00Z on 8 December.

**Keep:**
- #23's fence rule;
- towers;
- the Overpass mirrors;
- the three sites (but see option (a) below for Bicker Fen);
- R5 pacing: 40 s apart, 16 per host per day.

**Add the rows in the owner's view, and two Cleve Hill neighbours.**

The pipeline caches each 5 km file and each 2,048 m R5 tile for the whole run (`_SC_CACHE` and `_TILE_CACHE`, cli.py:197-237). A site takes every R5 tile that its box touches, and the box is its footprint plus 25 m (`r5_tiles`, geo.py:94-99; cli.py:246-247). The R5 tiles fetched in run 47738562099 are [458752-460800] x [407552-409600] at Thorpe Marsh and [604160-606208] x [163840-165888] at Cleve Hill (manifest `tile_bng`). Each footprint below was checked against them, vertex by vertex.

All six rows have 'contains' footprints in the pinned footprints file.

1. **No extra requests:**
   - 3459 (400 kV, 247 x 144 m, bearing 279 from the camera);
   - 3138 ("Thorpe Marsh 275", 110 x 103 m);
   - at Cleve Hill, 5653 (Cleve Hill Solar Park Substation, built 2023-25). It must come out as "pre-construction ground", which makes it a live test of the as-built check;
   - at Cleve Hill, 5562 (London Array OWF substation, built 2009-11).
2. **Four extra requests:** 3458 (275 kV, 176 x 144 m) and 3446 ("Thorpe Marsh" 66 kV, 59 x 37 m). These two are dead ahead of the camera.
   - Their footprints lie inside the fetched tile, but their 25 m margin crosses 409600 N, by 11 m and 13 m. That touches the next R5 tile north, whose 5 km files include SE51se and SE61sw: 2 files x 2 products.
   - With them, the run needs 20 requests to data.source.coop, over the cap of 16.
   - Two ways to fit:
     - (a) Bicker Fen sits this run out. Its four requests go to the northern tile instead. Its 2019 survey cannot change, the fence rule does not lift its hold, and its current generation stays as it is.
     - (b) 3458 and 3446 go in the run after.
   - I recommend (a).

If 3458 or 3459 is the battery's 400 kV substation (under construction since July 2025), the 2020 survey shows pre-construction ground there, and the checks will say so.

**Add on the EA host.** This has its own budget and is best effort, never fatal.

3. **Survey dates from the EA index, read before streaming (R5 rule 9).** `ea_survey_years()` needs fixing first:
   - It takes the first collection whose id matches /lidar/ and /composite|dsm|national/. In alphabetical order that is `LIDAR_Composite_1m_DTM_2022_extents`, and `LIDAR_DSM_Time_Stamped_Extents` matches too. Neither is the First Return DSM composite that the heights come from.
   - It harvests any year-like value. The `year` field can differ from the flight: F0211106 reads `year` 2019 but was flown 21-30 November 2018.

   Instead:
   - read `LIDAR_Composite_1m_First_Return_DSM_2022_extents` for height.png, and `LIDAR_Composite_1m_DTM_2022_extents` for ground.png;
   - take only `sd_flown`, `ed_flown` and `polygon_id`;
   - intersect each polygon with the footprint, to give each survey's share;
   - store each response's SHA-256.

   That is about 2 requests per site group, 40 s apart. Section 1 gives the expected answers, as a check. The risk: environment.data.gov.uk refused the runner's WCS requests in run 47722099392. The index is a different service on the same host. If it refuses, the dates stay unknown.
4. **Works years, with sources, in sites.pilot.json** (`site_works_years`). The as-built check then reads the latest works year.
   - Thorpe Marsh 400 kV: in service by 2007 (Wikipedia, citing a National Grid memorandum).
   - Cleve Hill National Grid compound: 2009-2011 (London Array).
   - Bicker Fen: 400 kV extension 2021-22 (National Grid; Linxon), and a new transformer planned for 2025 (National Grid).
   - Cleve Hill Solar Park substation: 2023-25.

**Add, derived, 0 requests:**
5. `blocks.json` per site (section 3.3).

**Not in this run:**
- **The Last Return DSM.** It is not on Source Cooperative: the slides list "Add Last Return DSM" as a future improvement. The EA WCS is the only route.
- **The EA's time-stamped and coastal products.** These are Cleve Hill's 2022 DSM and 2024 point cloud, and Thorpe Marsh's 2018 0.5 m point cloud. They are only on the EA's download service. I propose them as a separate, ruled step after the satellite check:
  - first Cleve Hill 2024 (P_13476). The compound straddles 164000 N, so this needs the 2 km tiles TR0462 and TR0464: two requests. It is the site's only survey after 2023.
  - then Thorpe Marsh SE6009 2018, for gantry heights.
- **No national or 275/400 kV expansion.** The five-site rule (the LIDAR-1 plan; the ChatGPT letter) still applies, and no satellite check has been done yet.

**Budget:**
- data.source.coop: 16, the same as run 47738562099. That is Thorpe Marsh 4, Cleve Hill 8, and either Bicker Fen 4 or, under option (a), the northern Thorpe Marsh tile 4.
- environment.data.gov.uk: 4-6, for the index (2 per site group: Thorpe Marsh, Cleve Hill and, unless it sits out, Bicker Fen).
- Overpass: one per site for towers, 9 sites, paced per mirror.

## Refusals (verbatim) and unknowns

**Refusals:**
- **gisrest.defra.gov.uk.** WebFetch of https://gisrest.defra.gov.uk/server/rest/services/EA/LIDAR_Composite_Catalogues/MapServer returned: `{"error_type":"ROBOTS_UNREACHABLE","source":"target","message":"This site's rules for automated access (robots.txt) could not be read, so the page was not fetched. Possible causes: the site had an error or did not answer in time, or the web address does not exist."}`
  - It was not retried and not worked around. The same facts came from the OGC API Features index on environment.data.gov.uk.
- **Long query URLs.** WebFetch of three long ArcGIS query URLs returned: `{"error_type":"PROXY_REJECTED","source":"proxy","message":"The WebFetch proxy rejected the request (HTTP 403): url exceeds the maximum fetchable length"}`
  - The same queries went through with shorter URLs.

**Unknown:**
- which NLP polygon supplies Cleve Hill's compound cells;
- which survey supplies Thorpe Marsh's DTM under the ring;
- the per-tile densities of the NLP point clouds;
- the area the 2024 coastal flight covers;
- whether an October 2026 coastal flight happened;
- which composite edition the Source Cooperative copy holds;
- whether any survey is planned for SE60NW or TF13NE after 6 November 2024;
- what rows 3458 and 3459 are.

**How far to trust the index values.**
- They came through WebFetch, which summarises a page with a small model.
- They agree across four independent collections (composite extents, NLP index, point cloud index, survey plan) and with the dates in the file names.
- Still, the pipeline should read them itself before any label prints a date.

## Appendix: the survey index queries (WebFetch, 7 December 2026, 09:40-10:00Z)

Base: `https://environment.data.gov.uk/spatialdata/survey-index-files/ogc/features/v1/collections/<id>/items?bbox=<w,s,e,n>&f=json`

Bboxes:
- Thorpe Marsh: -1.0905,53.5745,-1.0880,53.5765
- Cleve Hill: 0.939486,51.337605,0.941429,51.338807, and 0.9395,51.3376,0.9414,51.3388
- Bicker Fen: -0.223841,52.929242,-0.217997,52.933524, and -0.2238,52.9292,-0.218,52.9335

| Collection | Thorpe Marsh | Cleve Hill | Bicker Fen |
|---|---|---|---|
| LIDAR_Composite_1m_First_Return_DSM_2022_extents | 1: P_10727 (2020-03-22/23, 1 m) | 2: P_10799 (2016-11-11/30), P_11895 (2019-12-02). The same 2 for a 0.0003 x 0.0002 degree box at the centre. | 1: P_10758 (2019-03-29) |
| LIDAR_Composite_1m_DTM_2022_extents | 2: P_11618 (F0211106, SE6009, 0.5 m, 2018-11-21/30), P_10727 | 6: P_11721 x2 (2019-04-19/20), P_11895, P_12113 x2 (2020-10-18), one whose properties fell outside the page read | 1: P_10758 |
| National_LIDAR_Programme_Index_Catalogue | 1: P_10727, SE6005, delivered 20201117 | 2: P_10799 (TR0060, delivered 20190218), P_11895 (TR0060, delivered 20201117) | 1: P_10758, TF1535, delivered 20191206 |
| LIDAR_Point_Cloud_Index_Catalogue | 4: 2006 (P_4329), 2008 (P_5605), 2018 SE6008 (11,567,258 pts), 2018 SE6009 (10,804,511 pts) | 19, from 2007 to 2024. The newest: TR0462 and TR0464, P_13476, 2024-10-18, 5,821,721 and 9,025,023 pts, latest Yes | 1: 2005, TF1938, P_4055, 511,006 pts, spacing 1.40 |
| LIDAR_DSM_Time_Stamped_Extents | 5: 1999, 2001 x2 (2 m), 2008 (0.5 m), 2018-11-21/30 (D0211106, 0.5 m, 1 km², last return) | 19, from 2001 to 2022-10-11. 2020 and 2022: 1 m, last return, TR0464 4 km² | 2: 2005 (2 m) |

EA LIDAR Survey Plan (FeatureServer layer 1, `query?geometry=<bbox>&inSR=4326&outFields=*&f=json`):
- Thorpe Marsh: P_11618 Standard LIDAR (0.5 m, 2018/19, surveyed, released) and P_10727 NLP Phase 1 (1 m, 2019/20). Nothing planned.
- Cleve Hill: NLP P_10799 and P_11895. South East Coastal Monitoring Programme, all 1 m: P_7229 (2010/11), P_9128 (2013/14), P_10258 (2016), P_11721 (2019), P_12113 (2020), P_12687 (2022), and P_13476 (2024/25, Planned, not released).
- Bicker Fen: P_10758 NLP Phase 1 (1 m, 2018/19). Nothing planned.

## Sources

EA LiDAR products and indexes:
- Environment Agency, "National LIDAR Programme" (data.gov.uk): https://data.gov.uk/dataset/f0db0249-f17b-4036-9e65-309148c97ce4/national-lidar-programme
- Environment Agency, "LIDAR Composite First Return Digital Surface Model (FZ_DSM) 1m" (data.gov.uk): https://www.data.gov.uk/dataset/92534f24-0b92-4b28-9986-347cf6678b39/lidar-composite-first-return-digital-surface-model-fz-dsm-1m
- Google Earth Engine catalogue, "England 1m Composite DTM/DSM (Environment Agency)": https://developers.google.com/earth-engine/datasets/catalog/UK_EA_ENGLAND_1M_TERRAIN_2022
- Environment Agency, "Survey index files", OGC API Features: https://environment.data.gov.uk/spatialdata/survey-index-files/ogc/features/v1/collections
- Environment Agency, "EA LIDAR Survey Plan" (ArcGIS FeatureServer layer 1): https://services1.arcgis.com/JZM7qJpmv7vJ0Hzx/ArcGIS/rest/services/EA_LIDAR_Survey_Plan/FeatureServer/1
- Environment Agency, "Survey Data Catalogue - point density considered in the LiDAR programme" (Defra Data Services Platform FAQ, mirror): https://dsp.agrimetrics.co.uk/support/faqs/275879146
- Environment Agency, "Survey Data Catalogue - LiDAR data survey schedule" (mirror): https://dsp.agrimetrics.co.uk/support/faqs/275879146/302907765
- Environment Agency blog, "Reaching new heights" (7 December 2018): https://environmentagency.blog.gov.uk/2018/12/07/reaching-new-heights/
- Find a Tender, "Manned Aircraft Mounted Lidar and Camera Instrumentation Retender" (Defra): https://www.find-tender.service.gov.uk/procurement/ocds-h6vhtk-06d38d
- FOSS4G:UK 2026, "Open cloud-native access to Environment Agency DEM data using STAC and COG" (Robin Wilson): https://talks.osgeo.org/foss4g-uk-2026/talk/PRL3TZ/
- The same talk's slides (Speaker Deck): https://speakerdeck.com/robintw/open-cloud-native-access-to-environment-agency-dem-data-using-stac-and-cog

Construction and works dates:
- London Array, "Cleve Hill substation": https://londonarray.com/cleve-hill-substation/
- Wikipedia, "Cleve Hill Solar Park": https://en.wikipedia.org/wiki/Cleve_Hill_Solar_Park
- National Grid, "Bicker Fen Viking Link connection project": https://www.nationalgrid.com/electricity-transmission/bicker-fen-viking-link-connection-project
- T&D World, "Linxon Extends Bicker Fen 400 kV AIS Substation For Viking Link Between UK and Denmark" (22 February 2024): https://www.tdworld.com/substations/article/21283262/linxon-extends-bicker-fen-400-kv-ais-substation-for-viking-link-between-uk-and-denmark
- National Grid, "Bicker Fen substation works": https://nationalgrid.com/electricity-transmission/network-and-infrastructure/bicker-fen-substation-works
- Wikipedia, "Thorpe Marsh Power Station": https://en.wikipedia.org/wiki/Thorpe_Marsh_Power_Station
- Wikipedia, "Thorpe Marsh Green Energy Hub": https://en.wikipedia.org/wiki/Thorpe_Marsh_Green_Energy_Hub
- IET EngX partner news, "H&MV Engineering appointed as principal designer and contractor for the delivery of the 400 kV grid connection and electrical infrastructure for the Thorpe Marsh BESS": https://engx.theiet.org/b/partner-news/posts/h-mv-engineering-appointed-as-principal-designer-and-contractor-for-the-delivery-of-the-400-kv-grid-connection-and-electrical-infrastructure-for-the-thorpe-marsh-battery-energy-storage-system-bess

In the estate:
- data-grid-gb ad65a33 `lidar-substations/` (manifests, run-report.json, lidarsub/sources.py, cli.py).
- data-grid-gb PR #23.
- kuiper-belt 55cd1ee see-through/202611020012/model.js.
- school/LIDAR-1-STUDY.md, LIDAR-1-PROCEDURAL-SPEC.md, reports/LIDAR-1.md and LIDAR-1-r2.md, and reviews/CHATGPT-LIDAR-1-LETTER-20261207.md.
- V2-L2's VERDICT.txt and report.
- ST-2's notes and ST-1's study.
- reports/ST-4-work/: byrule.cjs and byrule.json (See Through by rule), rows.py (the camera bearings; an approximate Helmert, good to a few metres).
