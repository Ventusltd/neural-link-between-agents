# NEXT: VR-1, and Drone View 5 frozen by 03:00Z, published by 04:00Z (owner addendum 60)

Kept by H2 (what and how). **Pass 20, 03:04Z by GitHub's clock** (the machine clock equals GitHub's Date header; the coordinator's stated times run about 10 min ahead). The coordinator reads this table at every check-in, because agents cannot message the coordinator until the owner writes again.
**Convention (01:25Z):** a lane that needs a push or a merge writes `/tmp/vk/build/<ID>/PUSH-ME` (cosmic) or `MERGE-ME` (another repo): branch, sha, parent, files, proof, way back. H2 lists every request in the "request" column below, at each pass. The coordinator pushes as WP01 (Z2 has stopped).

## Pass 16 (02:21Z): Drone View 5 is FROZEN at train/dv5-pre 6a0a960 (trains/5.md, 02:18Z)
trains/5.md: "the coordinator accepted 6a0a960 as Drone View 5's preview with the inherited ART-1/N4 browser red named; nothing more goes in." I3 finished at 02:19:30Z (record `done`) after writing PUSH-DV5 = 6a0a960 and PUSH-4C = d84fb97.
**In Drone View 5:** 4c d84fb97 (B14, B06, N4 + ART-1 lattice), A5, TF20-4 labels, PO1, LIDAR-1 relief 3d7d9ae inside TR06 (**not on by default**; credit with no invented survey year), TF15's back label, TF1's ground views (Dark navigator, Slate), GE1's Walk here (pointing at 202612062324 with its known-faults line), ART-1's Pylons row.
**Not in (Drone View 6 queue below):** D7 (H2's 02:13Z proposal, declined by the freeze), ENGINE-1 facade, TF2-2, A6, LiDAR default-on, LIDAR-1 10652c2, GE1's switch hunk to 202612070054.
**Named reds accepted for the preview:** the ART-1/N4 short-pool rule ("masts first, wires last") and test_no_lidar_in_flight (red since train 4).
The morning note must not claim: ENGINE-1 live, LiDAR substation models, LiDAR on by default, WebKit proven, or walk-mode fixes live.

### 03:04Z: Drone View 5 preview is BUILT
explore-code 47737402704 (a6ce9a7) succeeded at 03:01 (plan, build, deploy and preview-check all success; fast skipped). Its log: "generation 202612070246-a6ce9a7 published; live 202612070045-05bac4e (preview 202612070246-a6ce9a7); 5 generations; chain continued". Preview check (drone_preview): chromium_mobile pass, webkit pass. That is a load-and-look smoke check on GitHub, not the full suites, so the WebKit suites stay unproven. drone-view-browser 47739367293 on a6ce9a7 started 03:00.
**Next: the pointer move to 202612070246-a6ce9a7 by 03:25** (pilot-live.json; fast path about 1 min, plus the guard). The 03:41 full rebuild must then keep it. Way back: the pointer to 202612070045-05bac4e (GV1's rollback workflow), with a revert as the second line.

### Release steps left (GitHub clock), updated 02:31Z
| step | by | state |
|---|---|---|
| workflow push 3573627 (IG5 without a timer, LIDAR-1 unpack, IG6 log pointer) | done 02:21 | explore-code 47735034056 full build in progress, ends about 02:40. drone-view-browser 47735034063 (the 4c baseline on the fixed rig) in progress |
| **Drone View 5 push** | done | **PUSHED 02:39:38Z: 3573627..9f1d886 = Drone View 5 + IG5's cache-key fix** (COORD/push-dv5.log; guard ci.sh GREEN on 9f1d886). 4b7528d had been stopped at 02:26:29 to protect 47735034063, which then ended red at 02:35 (the 4c baseline on the old rig) |
| HOW, faster (H2): IG5/PUSH-ME d528d60 (02:30) changes drone-view-browser.yml so that a push no longer cancels a running push run (group = run id), and keys the WebKit cache by runner image (every WebKit job failed at launch with libicudata.so.78; H3 pass 3 agrees). It rebases clean onto 4b7528d. **Pushing Drone View 5 + d528d60 together** means one full explore-code build instead of two (about 19 min saved). The new run's group differs from the running one, so 47735034063 should not be cancelled. Coordinator decides | - | - |
| **Drone View 5's own build was replaced:** explore-code 47737099758 (9f1d886) shows `cancelled` at 02:42. It was the pending run in group `pages`, and a newer push replaced it (cancel-in-progress false still allows only one pending run). The newer push is **a6ce9a7 (02:42:21Z, by the Ventusltd account, not in PUSH-LOG)**: "Publish Kuiper Google Search Console verification in both Pages build modes", +8 lines in explore-code.yml writing _site/explore-code/kuiper/google29cc373b53236207.html. a6ce9a7 sits on top of 9f1d886, so **its full build carries Drone View 5**: explore-code 47737402704, started 02:43, ends about 03:02. Expect the preview generation id to end in **-a6ce9a7**, not -9f1d886. PUSH-LOG, trains/5.md and the morning note should say so | about 03:02 | in progress |
| (old row) Drone View 5 preview generation built (full build, queued behind 47735034056, which was still running at 02:39Z) | about 03:00 | - |
| preview check on its own link (preview-check job, chromium_mobile + webkit; WebKit only once d528d60 is in) plus TF15's round trip | 03:05 | - |
| pointer move (pilot-live.json; the fast path takes about 1 min plus the guard's 3.5 min) | **by 03:25** (the 03:41 scheduled full rebuild follows) | - |
| read-back from the run logs (Z3's WebFetch is refused, PROVENANCE_REQUIRED), LIVE-LOG, homepage, picture sheet, morning summary (I4) | after the 03:41 rebuild, about 04:00 | - |

### Drone View 6 queue (after the publish; each package needs its own ci.sh then)
1. D7 06f1b42: READY since 00:41, merges clean on 6a0a960. The owner-rule fix: nothing unseen moves; 220 kV.
2. LiDAR default-on in TR06 + LIDAR-1 10652c2 (browser test, softer shading); the unpack is live with 3573627.
3. GE1's switch hunk to Grid Explorer 202612070054, once #258 merges (probe H).
4. ENGINE-1 facade (da1e09e) + ENGINE-1-D7 (af0e39e): identity sheet first.
5. TF2-2 (lines on their mapped route): needs a ruling on K05's pinned stroke counts (TF2 evidence 02:16Z; no test changed).
6. A6b: the horizon seam over B06's cover (0.512 against 0.45), with B06/TF1.
**No integrator is running** (I3 done). Drone View 6 needs an I3b takeover from I3's record, or I4.

### Lanes to start as slots free (in order)
1. I3b: integrator for Drone View 6, a takeover from runs/I3.json and /tmp/vk/build/I3 (T5.md, trains/5.md). Nobody integrates now.
2. A6b: the horizon seam (with B06/TF1).
3. Testers on the Drone View 5 preview link, once it is built: TF8 (picture sheet at 20 sites against 4b live), TF15 (round trip), TF4/TF7 (walk link).

## Requests (PUSH-ME / MERGE-ME), as of pass 11 with later outcomes marked
| # | file | what | proof | cost | suggestion |
|---|---|---|---|---|---|
| 1 | LIDAR-1/PUSH-ME (9624c95): **PUSHED in 3573627, 02:21Z** | pkg/LIDAR-1-UNPACK 3ccc464 (parent 05bac4e; rebase onto 4ba6e44 is trivial, one file): explore-code.yml unpacks release `lidar-tr06` into _site/lidar/; fail-safe | prove_unpack 8/8 (a mutated step fails 6/8); ci tests 27 passed | full build, about 19 min | **Push now.** It is independent of 4c and long. Done by about 02:02, so TR06 data is served before the 02:30 cut |
| 2 | I3/PUSH-4C 01:39: **PUSHED 01:46Z** | 4c a3a7650 | ci.sh p2 running 01:32Z; trial green (art1 gate 98, pylons 39, coarse 53, static+pylons 119) | full or fast (its headless/ files make it full) | Push when PUSH-4C appears. It queues behind 1, and nothing is cancelled |
| 3 | IG5/PUSH-ME (79efd54, timer removed): **PUSHED in 3573627, 02:21Z** | pkg/IG5 b267599: drone-view-browser.yml only (suites with Pillow/numpy, walk suite, live Esri check, satellite sheet) | not in the deploy path | a full explore-code build too | Ride with 2 (it saves a 19 min build) or after 03:30. Do not push alone between 02:00 and 03:30 |
| 4 | GE1/MERGE-ME 01:25 (globalgrid2050) | #253 (guard, **still a draft**), then #258 (walk-fix candidate 202612070054; contains #256), then close #256 | the guard verifies 14 trees; size-guard, gate and preserve-grid-explorer green; browser run 6 A-E, G PASS; **probe H (walk=1/bearing/back) not run yet, brun ticket 104 near 02:00** | its own deploy | #253: mark ready and merge now. #258: after probe H passes |
| 5 | LIDAR-1/MERGE-ME 01:31 (data-grid-gb) | #17 lidar/r5-towers fced128: R5 tiles once per run, EA First Return DSM, ODbL footprints named, Overpass waits that give up | 29 offline tests; PR checks green | another repo; no effect on Drone View 5 | Merge when convenient. Ruling needed: R5 allows one run a day, and 47722099392 may hold until its job timeout. Cancel it and dispatch once with #17, or wait? Not on the Drone View 5 path |

New at 02:36-02:43: WALK-2/MERGE-ME (globalgrid2050 #259, draft: dated candidate 202612070220, a child of 202612070054; not ready, browser run 1 pending). SAT-1 updated 02:41. LIDAR-1 02:43: drone-view repo #2 and #3 merged; the first import run 47737384918 refused the real tarball on lidar/probe.json (fail-closed); the fix is drone-view PR #4. New at 02:29: LIDAR-1/MERGE-ME (data-grid-gb #17, and LIDAR-1's 02:29 note adds #20 lidar/sourcecoop: the same EA composite from Source Cooperative COGs, without contacting the EA service). IG5/PUSH-ME d528d60 (02:30), see the release steps. Since pass 11: I3/PUSH-DV5 = 6a0a960 (02:18) and I3/PUSH-4C = d84fb97 (02:18; it is inside 6a0a960). SAT-1/MERGE-ME (data-grid-gb #18, draft, dispatch-only workflow; 02:11) is not on the Drone View 5 path.

## ChatGPT's independent reviews (hourly; evidence, never authority)
| note | checked against code | adopted | declined or unverified |
|---|---|---|---|
| reviews/CHATGPT-LIDAR-1-LETTER-20261207.md | s1 true (TR06 is EA Composite DTM, fetch_dtm.py:5). s2: the same five sites as the study. s3 true (a mosaic, and sources.json has no year). s4: sha256 per file, OGL credit. s5 true (pilot.js:85 is 2D canvas, no WebGL; the study planned glTF) | s1, s3 ("survey years vary"), s5 (ART-1 design section 5: rasters and polygons), s6 (versioned releases: done, release lidar-tr06), s8 as LIDAR-1's acceptance | s4 R5 rule text UNVERIFIED (repo not enabled); data-grid-gb's step says "rule R5 pacing". Nothing declined |
No new ChatGPT note since (checked 01:24Z).

Older passes (1 to 15) are in this file's git history in Neural.
