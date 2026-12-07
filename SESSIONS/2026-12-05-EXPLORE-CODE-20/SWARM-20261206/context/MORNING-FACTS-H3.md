# Facts for MORNING.md, checked by H3 against GitHub run logs and the repositories (FINAL, 04:45Z machine clock)

For I4. MORNING.md at d8e844b (04:30Z; 241faac plus the prompt wording) checks out line by line except for three gaps. Here are lines ready to paste, in his plain words:
- **Walk paragraph**, after the list of fixes: "These were checked in Chrome's engine and in the walk tests; Safari's engine, which
  your iPhone uses, has only walked the older build so far." (WALK-2 report lines 45 to 54. The 04:01Z GitHub run walked
  202612062324, not 202612070220. Drop this line only if a WebKit run with walk_build=202612070220 passes before 05:15Z.)
- **The shell he asked for at 01:33**: "The bulletproof shell you asked for is built and tested but not live yet. If one part
  fails it switches off alone with a note while the rest keeps running; the shell starts with no parts at all; and a change to
  the shell itself needs a written reason. The first piece of the big file has been moved out unchanged. All of it comes in
  the next release." (Item 13b.)
- **GridAtlas and back**: after "a way to GridAtlas and back" add "(checked in Chrome's engine; not yet in Safari's)". (Item 9.)
Everything else in 241faac matches the evidence below, including the pylon wording, "revert 1bccceba" (the commit that moves
GridAtlas's atlas/current.json to 202612062355), both walk builds published, and the 10 m/s glide (GE-WALK-STUDY.md item 3).

Each item below gives the fact in plain words for the owner, then the evidence. Machine clock = GitHub clock.
Nothing here was seen on a real phone: every picture and tap check ran on GitHub in headless phone browsers at 390 x 844
(Chrome's engine and Safari's engine, WebKit). WebFetch of the site needs the owner's approval tonight, so "live" below is read
from GitHub runs that opened the public page.

## What is live now
1. **Drone View 5 is live.** Since 03:13:57Z, the public Drone View shows generation 202612070246-a6ce9a7.
   - Evidence: pointer commit cosmic 5e6c11a. Fast deploy run 47740773785: "drone_fast publish: generation 202612070313-5e6c11a
     published; live 202612070246-a6ce9a7 ... 6 generations; chain continued"; deploy job 146371614819 success 03:13:57Z.
   - Read back: run 47740773735's sheet jobs opened the public /explore-code/pilot/ after the deploy (from 03:14:37Z) and read
     sha a6ce9a7: "sheet:live PASSED cells=12 ok=12" in Chrome's engine (207 Esri tiles, job 146371264987) and Safari's engine
     (198 tiles, job 146371264984), no page errors, no black picture.
   - Ruling: LIVE-LOG "03:10Z POINTER RULING".
   - Latest read: run 47746301105 (04:01 to 04:03Z) read live build.json as sha a6ce9a7 in both engines, "live:pilot PASSED"
     (64 and 76 Esri tiles, picture not black, no page errors).
2. **The previous version is kept and one step away.** Train 4b (generation 202612070045-05bac4e) is still published, unchanged.
   Going back is one pointer commit (git revert 5e6c11a), about a minute. No rollback has been tried on the live site tonight.
3. **GridAtlas** generation 202612062355 with the "3D" button (atlas/current.json on gridatlas main; I4's served read at 01:05Z).
4. **Grid Explorer**: the homepage still opens build 202612062324. Two rounds of walk-mode fixes are published as new dated builds,
   202612070054 and 202612070220, which nothing links to yet (the next Drone View slice points "Walk here" at 202612070220).
   - Evidence: globalgrid2050 #258 (1c917b24) and #259 (ed931ebb) merged; "Deploy GlobalGrid2050 Pages" runs 47733793445 and
     47741078433, build and deploy jobs success. That workflow ends red on a Pipeline News "V9.22 acceptance" job, red on every
     deploy since 6 December 01:38Z, before tonight.
   - How far the fixes are proven: headless Chrome at 390 x 844 and the node walk tests (reports/WALK-2.md: browser runs "13 passed,
     0 failed" on the merged bytes; TF4 "14 passed" at 60, 20 and uneven frame rates). In Safari's engine only the old build
     202612062324 was walked on GitHub (10 of 11 checks, item 16). Say "checked in Chrome's engine" unless a WebKit run of
     202612070220 passes first.

## What Drone View 5 adds (all additions; nothing he had was taken away)
5. **Pylons** stand along mapped overhead lines below 2,500 m, rising as you approach, with conductors and sag. Their shapes,
   heights and sag come from his September simulator's own tables (pylons-real.js, energy-transition-simulator/202609282123,
   cited by line in pilot-pylons.js). "Pylons: estimated positions" is written beside them, because a mapped point of a line is
   not a surveyed pylon. Above 2,500 m, and when flying fast, pylons are not drawn, and the GRID panel says so.
6. **A Pylons switch** in GRID (on by default). With it off, the drawing is the same as last night's at 20 of 20 test places
   (TF8, a headless comparison of every drawing call). **Not yet shown in a picture.**
7. **The dark navigator look he loves** is now a choice in VIEW ("Dark navigator"), not only what appears when pictures fail, plus
   a "Slate ground" view. Satellite stays the default.
8. **Sharp satellite ground** near the surface: tile tests pass in both engines (Safari's engine: "test_pilot_tiles.py PASSED",
   job 146359670137). The black picture at a speed change is fixed in the code (ART-1; its headless picture gate passes), and
   no test picture of Drone View 5 is black in either engine. Drone View's own opening view on the live site was checked after
   the pointer move (run 47741365844, 03:17Z): Safari's engine 64 Esri tiles, picture not black (lit share 0.73), no page errors;
   Chrome's engine 76 tiles (0.65). The same check on 4b at 03:13Z, minutes before, was mostly black in Safari's engine (0.14).
9. **GridAtlas and back**: a GridAtlas link lands in 3D at the place, and a way back to GridAtlas from GO and from a place card.
   **Checked in Chrome's engine only.** In Safari's engine the test failed on its own stand-in page, before reaching Drone View.
10. **Walk here** (GO): opens Grid Explorer's walk at this place, in build 202612062324, which reads place only (not heading),
    with a line saying so. Proven in the headless harness only. Its module is designed to load 3 s after start; no browser has
    yet shown it loaded.
11. **Honest words**: every substation and line card says "Illustrative public-data model; not live; not a connection study".
    "Where am I" says the ground height is unknown where it is unknown. A project with no stated size says "not stated", never
    "0 MW".
12. **LiDAR at Cleve Hill**: inside the 10 km square TR06, after arrival, the satellite picture is shaded with the Environment
    Agency's measured 1 m ground. The shading is exaggerated so dykes and sea walls show. The label: "survey years vary
    (composite): not verified against today's site". The data is served on the live site (build log of run 47737402704:
    "21M _site/lidar"). It appears only there, after the arrival countdown.
13. **Explore Code**: badges, streaks and praise removed (his order, addenda 38 to 40); the chess is untouched.

## Built tonight, not live yet (his 01:33 ask: a bulletproof shell, heavily modularised)
13b. **The shell** is built and tested as three pieces:
     - if one part fails, it is switched off alone, with a note on screen, and the rest keeps running (SHELL-1a);
     - the shell starts, flies and shows the dark grid with no parts at all (SHELL-1b);
     - a change to the shell itself needs a recorded reason and ruling (SHELL-1c).
     The first block of the big pilot.js file has been moved out into its own part, unchanged (MOD-1). Evidence: ci.sh GREEN and
     cvaa GREEN on 51db00f (live code plus the three pieces, SHELL-2 03:54Z). The drawing is identical with and without them at
     156 of 156 test views, his dark view included. MOD-1's drawing records are identical at 144 of 144 cells. All of this waits in
     the next slice (I5, d027a44). **Not live.**

## Proven, and not proven
14. **Real satellite pictures**: proven on GitHub in both engines at phone size for Drone View 5 (12 of 12 test places each;
    runs 47737099757 and 47739367293). Not seen on his iPhone.
15. **Pylons on an iPhone**: Safari's engine on GitHub draws them. The pylon tests pass there except the known "short pool" order
    rule, whose own record shows 18 towers standing (job 146359670137). Two older marker tests found none in that engine; the
    cause is not yet known. Not seen on a real iPhone. (The 03:10Z ruling's "may not stand in Safari's engine" was corrected in
    LIVE-LOG at 03:35Z; use the corrected wording.)
16. **Grid Explorer's walk in Safari's engine**: 10 of 11 checks pass (thumbstick, stops when let go, eye 1.7 m). The one failure:
    page errors when the Environment Agency's LiDAR service refuses its requests. Its Walk button is 38 x 30 px, under the 44 px
    finger size.

## Not done tonight, or still wrong (said plainly)
17. An unknown voltage is still drawn in the 33 kV colour, and some moving dots can pass over tunnels. The fix (D7) was ready but
    missed the freeze; it is first for Drone View 6.
18. The animation engine file (grid-engine.mjs, ENGINE-1) exists as a package with tests. **Not live.**
19. The horizon fix (A6) is out: its seam test is red. Lines drawn on their mapped route from high up (TF2-2) are out until a test
    count is re-pinned. The full views and layers panel (TF15) comes next.
20. **LiDAR substation models**: three were built on GitHub, Thorpe Marsh, Cleve Hill and Bicker Fen, as height rasters and massing
    (data-grid-gb run 47738562099, "verify: 3 site folders, 0 problems"). They are "estimated from LiDAR, not a survey", with the
    survey year not stated and as-built "unknown". The data is the Environment Agency composite, read from Source Cooperative's copy,
    because the Environment Agency's own service refused the earlier run. They are kept on a review branch (lidar/snapshot-47738562099),
    not checked against satellite pictures yet, and **not in Drone View**.
21. **Newer satellite pictures (his 01:27 idea)**: the first pilot ran on GitHub (data-grid-gb run 47737902154), all labelled with
    capture dates and never called live:
    - Little Crow: newest Sentinel-2 3 December 2026 (10 m), newer than the basemap.
    - Cleve Hill: newest Sentinel-2 23 November 2026, newer than the basemap.
    - Both: radar 6 December 2026 (sees through cloud; "possible standing water" marked as an estimate); Esri Wayback versions back
      to 2011, with publish and capture dates apart; Environment Agency flood zones as planning context; and a flood warnings
      snapshot "as of 02:47 to 02:51 UTC (not live)".
    The results are kept for 30 days as a run artifact. **Not in Drone View.**
22. **Release protection**: Drone View now works the GridAtlas way. Each release is a sealed, dated generation; one pointer decides
    what is live; a phone check runs in both engines before a pointer move. Two gaps remain: generations are kept only in GitHub's
    7-day build storage (not yet anywhere lasting), and the way back has not been tried on the live site.
23. **Data for later (his 01:37 note on storage)**: a search store for Drone View, 4.8 MB of Parquet files in 93 parts
    (substations by voltage, lines by voltage, REPD projects, places) with a DuckDB query module and 16 tests, is merged into
    Ventusltd/drone-view (PR #7, 03:28:59Z). It was pushed on his own "Push it" at 03:26Z, after the session's permission check had
    refused it earlier. Checked in the repository tree: 93 Parquet files, 4,777,951 bytes; all files together about 4.9 MB (about
    23 MB with history), well inside the 1 GB budget. The TR06 LiDAR tiles (19 MB, PR #5) and the LiDAR
    importer (PR #6) wait as pull requests. **Drone View does not use the store yet.**
24. **The daily automatic rebuild**, set for 03:41Z, has started at about 12:34Z on each of the last two days (GitHub delays it;
    runs 47650039238 and 47520420375). It rebuilds the rest of Explore Code from fresh copies without a commit (an open GridAtlas-way
    gap). It cannot change which Drone View is live, because the pointer decides that. Read its result when it runs.
25. **An outside push** (cosmic a6ce9a7, 02:42Z, from the owner's account: a Kuiper search-console line in the workflow) rode
    into Drone View 5's build. It does not touch Drone View. Cite the sha only, never the author line, which carries personal details.

26. **Homepage**: Drone View 5 is written into the homepage data as the current release, with each release at its own address
    (globalgrid2050-homepage ab444a6, then ae1ee750: Drone View 4 opens pilot-202612070045-05bac4e/ through archive_url, which
    versioned-homepage.js line 102 uses for a release that is no longer current). **It is served only once globalgrid2050 #260 is
    merged** (still open at the time of the final check below). Do not say the homepage lists Drone View 5 unless #260 is merged.

FINAL CHECK, 04:37:11Z machine clock: cosmic main 5e6c11a; pilot-live.json names 202612070246-a6ce9a7 (previous
202612070045-05bac4e); no cosmic run since 04:01Z (so no WebKit walk of 202612070220 and no scheduled rebuild yet); gridatlas
atlas/current.json 202612062355; globalgrid2050 #260 (homepage) still open; data-grid-gb #22 and #23 and drone-view #5 and #6
still open (the LiDAR products are on review, not merged). Anything after 04:37Z is not covered here.
