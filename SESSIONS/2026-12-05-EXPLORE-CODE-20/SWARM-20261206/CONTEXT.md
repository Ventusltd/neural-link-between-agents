# CONTEXT: what we are doing tonight, and why (kept by H3 01:41Z to 05:15Z, after H1; last updated 04:56Z, 7 December, machine clock = GitHub's clock)

One page. If this disagrees with STATUS.md on a fact, STATUS.md wins on the fact; this page is about intent. The owner said good night at 01:40, then wrote at 03:26Z ("Push it", for the drone-view search store), so he may be awake: anything for him in plain words, with the evidence.

## Tonight's work (addenda 59 to 67)
- **VR-1, the only theme (addendum 59, 00:17):** "almost like a virtual reality model of the grid super imposed on satellite data and lidar used to enhance procedurally and grid explorer walk mode developed". A: the model over satellite (ENGINE-1, grid-engine.mjs; ART-1 leads). B: LiDAR sets heights and massing as a visitor would see them, never engineering detail (addendum 58), each item labelled measured, LiDAR-derived or procedural. C: Grid Explorer walk mode, fixed in a new dated build, reached from Drone View by "Walk here".
- **Publish (addendum 60):** freeze 03:00Z; Drone View 5 published by 04:00Z by the release lane Z3 (pointer move, read back, real-satellite picture sheet, manifest, homepage listing); MORNING.md in plain words by 05:15Z (I4).
- **Added after 01:27, studies and packages, not in the freeze:**
  - SAT-1 (addenda 63, 64): dated construction and site-condition views of a 5 x 5 km box (Sentinel-2, Wayback, Sentinel-1 radar for flood through cloud, EA flood context). Always added views, each dated and sourced, never called live, "newer than the basemap" only when it is. The earlier work exists (gridatlas test branches of 11 September; cloud was the problem). Nothing bought or tasked.
  - SHELL-1 (addendum 65): "make the shell bullet proof and heavily modularise". In cosmic, IG6 leads: isolation boundary, boot with zero cartridges, shell change as a recorded event (packages SHELL-1a, b, c); pilot.js split one block per train after the freeze, pictures identical each step.
  - Storage (addenda 66, 67): Ventusltd/drone-view holds heavy data only (Parquet and DuckDB search, LiDAR products), below 1 GB. Code stays in cosmic: one deploy path, the GridAtlas way. Older versions are left as they are.

## What the owner is trying to achieve
- **The acid test** (addendum 27): on his phone, he can easily navigate GridAtlas in 3D, to learn project development geospatially.
- **"GridAtlas in 3D"** (addendum 28): GridAtlas is the navigator (search, layers, the whole country); Drone View is the 3D view of the same place, real satellite first, joined both ways (addendum 20).
- **Use** (addenda 20, 48): survey land and grid; tap any spot and learn what is there and near; plan a site inside about 10 x 10 km.
- **For** (addenda 30, 32): everyone, a child to a 400 kV PhD, and AI agents. Geospatial animation and navigation of the grid, not a tool for studies. He reads the product, not code; he judges by what he sees (addendum 50).
- **Long view** (addendum 30): what he learns must still work in 2050: how you move, find, read a card, get back, and what colours and honesty words mean.
- **Why** (addendum 14): compress time, so anyone sees the answer to a grid question in seconds; bottlenecks shown by measured facts, not accusations.

## Standing rules (the line we hold)
0. Add, never withdraw (addenda 61, 62): new looks and layers go beside the old. The dark navigator look he loves (cyan wire ground, blue horizon with moving dots, orange substation outlines) is protected and is to be a choice, not only the offline fallback. Satellite stays the default.
1. Unknown is never zero: "not stated", "unknown", never 0 or a guessed class.
2. Illustrative public data, not live; not a connection study. Estimates say so ("straight-line estimate, not a route"; "estimated positions").
3. Only what can be seen moves; nothing underground, indoors or estimated animates.
4. A layer switched on is drawn at every height, or its row says why.
5. Neutral, government-level tone; no badges, streaks, points or praise; no emoji or hype.
6. Evenhanded facts with sources and dates; no one named at fault; no protection or access detail.
7. Satellite and dark chrome by default. GridAtlas is the reference ("when in doubt, do the same test in GridAtlas").
8. Letting go means hover; any touch stops an automatic flight.
9. Preservation: nothing established is removed or degraded without the owner's say (delegated to the coordinator, addendum 46) and a side-by-side; every release says what it inherited, improved, changed or removed; tests never loosened.
10. The GridAtlas way (GRIDATLAS-WAY.md): sealed dated generations, a preview at its own link first, live and rollback as a pointer move; pictures, touch and layout proved in headless phone browsers (390x844, Chromium and WebKit).
11. Pointer rule (01:30Z): the pointer never moves to a generation with an open red unless LIVE-LOG names the red, the reason and the picture, judged on IG5's GitHub sheet (real satellite), never a sandbox picture.
12. Neural first; no force pushes; nothing secret or personal in public repos; anything for the owner in plain words.

## Where things stand (04:56Z)
- **Live:** Drone View 5 = generation 202612070246-a6ce9a7, by pointer 5e6c11a (pushed 03:12:31Z; deploy 03:13:57Z; ruling LIVE-LOG 03:10Z). Read back on the public page by GitHub runners in both engines (sheet jobs 03:14Z; opening view 03:17Z: Esri tiles, not black, no page errors). The previous version, 4b (202612070045-05bac4e), is kept; going back is one pointer revert. GridAtlas 202612062355 with the "3D" button. Grid Explorer: homepage and latest/ still 202612062324; 202612070054 (walk fixes) published, not linked. The server restarted about 03:14Z (machine clock); lanes resumed from saved work.
- **Satellite, proven on GitHub at 390x844 in Chrome's and Safari's engines** (IG5's sheets): the published Drone View 5 generation 202612070246-a6ce9a7 passes 12 of 12 places in each (Esri tiles 207 and 188, none failed, no page errors); live 4b passes 12 of 12 in each. The live page in Safari's engine: 55 Esri tiles, credit names Esri, not black. Not checked on a real iPhone.
- **4c** (a3a7650) is on main as a preview only (202612070149-a3a7650; its phone check passed in Chromium and WebKit). Ruled: never live on its own.
- **Drone View 5** froze early, at 02:18Z, as train/dv5-pre 6a0a960 (trains/5.md): 4c + A5 both-way hand-off + TF20 labels ("not live; not a connection study") + PO1 + LiDAR relief at Cleve Hill + TF1's views (Dark navigator, Slate ground) + GE1's Walk here (to 202612062324, with an honest line) + ART-1's Pylons row and on-screen "estimated positions". Pushed as 9f1d886 at 02:39:38Z (with the WebKit cache-key fix). The owner's account then pushed a6ce9a7 (02:42:21Z, a Kuiper site-verification step in the workflow), so the preview generation is 202612070246-a6ce9a7: phone check passed in Chromium and WebKit (job 146366526054). Named reds: ART-1/N4 short-pool pylon rule, test_no_lidar_in_flight; new against the 4c baseline: three module-registration reds (lazy modules meeting an eager test), the WebKit A5 test's own stand-in page.
- **What green means** (LIVE-LOG, from H3 pass 2): explore-code build and preview check pass; ci.sh with cvaa GREEN; the real-satellite sheet looked at; no browser red beyond the 4c baseline, each named, none loosened; B06's two tile tests judged on their own. Pointer move pushed by about 03:38Z (the 03:41Z full build holds the lane). If not green by 04:00Z, the pointer stays on 4b.
- **Dark view ruling** (LIVE-LOG 8b820a6): pylons are an added layer in every view; the GRID "Pylons" row turns them off. "Exact" look with pylons off still needs TF8's picture against live.
- **Homepage:** Drone View 5 is listed as the operative release (globalgrid2050-homepage ab444a6, then ae1ee750 so that Drone View 4 opens its own generation, pilot-202612070045-05bac4e/, not the live route); it is served once globalgrid2050 #260 is merged.
- **drone-view (heavy data, addendum 66):** the search store is merged (PR #7, 03:28:59Z, on the owner's "Push it"): 93 Parquet files, 4.8 MB, a DuckDB query module; about 4.9 MB of files in all, far inside 1 GB. TR06 LiDAR tiles (#5) and the LiDAR importer (#6) are open pull requests. Drone View does not use them yet.
- **The daily rebuild** (cron 03:41Z) has started at about 12:34Z on each earlier day (GitHub delays it). It cannot move the pointer. The hold on pushes "until it ends" should be lifted (H3 pass 8).
- **LiDAR (part B):** in Drone View 5, TR06 measured ground shades the satellite at Cleve Hill after the arrival countdown (data served: "21M _site/lidar" in the live build). The first LiDAR substation models exist: data-grid-gb run 47738562099 built Thorpe Marsh, Cleve Hill and Bicker Fen (height rasters and massing; "estimated from LiDAR, not a survey"; survey year not stated; from Source Cooperative's copy of the EA composite after the EA service refused), kept for review (data-grid-gb #22, drone-view #5 and #6), not in Drone View. R5's daily request limit is respected (no further run today).
- **Walk (part C):** Grid Explorer 202612070054 and 202612070220 (two rounds of walk fixes) are published at their dated addresses (globalgrid2050 deploy runs 47733793445 and 47741078433, build and deploy green); the homepage and Drone View 5's "Walk here" still open 202612062324, and the next slice points Walk here at 202612070220. The fixes are proven in headless Chrome and the node walk tests; in Safari's engine only 202612062324 has been walked on GitHub (10 of 11 checks; the failure is page errors from refused EA LiDAR requests). A WebKit run of 202612070220 needs walk_build set when dispatching.
- **Shell (addendum 65):** SHELL-1a/b/c and MOD-1 are built and tested (ci.sh and cvaa GREEN on 51db00f; drawing identical at 156 of 156 views, his dark view included; MOD-1 144 of 144) and wait in I5's next slice d027a44. Not live.
- **SAT-1:** the pilot ran three times on GitHub with identical scene ids (runs 47737902154, 47740997949, 47741748570): Little Crow newest Sentinel-2 3 December 2026, Cleve Hill 23 November 2026, both newer than the basemap; radar 6 December; Wayback captures 2011 to 2025; EA flood zones as context; warnings "as of" (not live). Kept as 30-day run artifacts; not in Drone View.

## Open questions for whoever keeps this page next (H3 handed back at 05:15Z)
- MORNING.md is final for the owner (I4, c9d8087, 04:47Z). It says nothing was seen on a real phone, and every engine qualifier H3 checked is in it.
- The homepage listing is not served: globalgrid2050 #260 (pin globalgrid2050-homepage ae1ee750, archive links per release) was still open at 04:53Z.
- Safari's engine has not walked Grid Explorer 202612070220. Dispatch drone-view-browser with what=walk and walk_build=202612070220; the default walks latest, 202612062324.
- The daily rebuild (cron 03:41Z) has run at about 12:34Z on each earlier day. When it runs, read its publish line: live must stay 202612070246-a6ce9a7.
- Open owner-rule fault on live: unknown voltage drawn in the 33 kV colour, and dots over some tunnels (D7, first in Drone View 6).
- Next slice (I5, d027a44) waits for two rulings: SHELL-1c's pointer field (84a4110), and one visible Pylons row (panel or GRID).
- LiDAR products are on review (data-grid-gb #22, #23; drone-view #5, #6) and not checked against satellite pictures yet. Their provenance must name Source Cooperative's copy of the EA composite.
- Generations live only in 7-day GitHub artifacts (GRIDATLAS-WAY rule 3): not bulletproof until they are kept somewhere lasting. No rollback has been tried on the live site.
- PILOT.ground returns 0 where the ground is unknown (pilot.js): it matters once LiDAR heights set pylon bases.
