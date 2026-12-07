# NEXT: VR-1, and Drone View 5 frozen by 03:00Z, published by 04:00Z (owner addendum 60)

Kept by H2 (what and how). **Pass 16, 02:21Z by GitHub's clock** (the machine clock equals GitHub's Date header; the coordinator's stated times run about 10 min ahead). The coordinator reads this table at every check-in, because agents cannot message the coordinator until the owner writes again.
**Convention (01:25Z):** a lane that needs a push or a merge writes `/tmp/vk/build/<ID>/PUSH-ME` (cosmic) or `MERGE-ME` (another repo): branch, sha, parent, files, proof, way back. H2 lists every request in the "request" column below, at each pass. The coordinator pushes as WP01 (Z2 has stopped).

## Pass 16 (02:21Z): Drone View 5 is FROZEN at train/dv5-pre 6a0a960 (trains/5.md, 02:18Z)
trains/5.md: "the coordinator accepted 6a0a960 as Drone View 5's preview with the inherited ART-1/N4 browser red named; nothing more goes in." I3 finished at 02:19:30Z (record `done`) after writing PUSH-DV5 = 6a0a960 and PUSH-4C = d84fb97.
**In Drone View 5:** 4c d84fb97 (B14, B06, N4 + ART-1 lattice), A5, TF20-4 labels, PO1, LIDAR-1 relief 3d7d9ae inside TR06 (**not on by default**; credit with no invented survey year), TF15's back label, TF1's ground views (Dark navigator, Slate), GE1's Walk here (pointing at 202612062324 with its known-faults line), ART-1's Pylons row.
**Not in (Drone View 6 queue below):** D7 (H2's 02:13Z proposal, declined by the freeze), ENGINE-1 facade, TF2-2, A6, LiDAR default-on, LIDAR-1 10652c2, GE1's switch hunk to 202612070054.
**Named reds accepted for the preview:** the ART-1/N4 short-pool rule ("masts first, wires last") and test_no_lidar_in_flight (red since train 4).
The morning note must not claim: ENGINE-1 live, LiDAR substation models, LiDAR on by default, WebKit proven, or walk-mode fixes live.

### Release steps left (GitHub clock)
| step | by | state at 02:21Z |
|---|---|---|
| workflow push 3573627 (IG5 drone-view-browser without a timer, LIDAR-1 unpack, IG6 log pointer; ff from a3a7650; 6bfcb50 refused before it) | done 02:21 | explore-code 47735034056 in progress: full build, about 19 min, ends about 02:40 |
| push Drone View 5 = 6a0a960 merged onto main 3573627 (theme files vs workflow files: no overlap) | push as soon as the guard (p1) is green. Its deploy queues behind 47735034056 and is never cancelled | not pushed |
| Drone View 5 preview generation built | about 03:00 if full | - |
| preview check on its own link: preview-check job (chromium_mobile + webkit) plus TF15's round trip | 03:05 | - |
| pointer move (pilot-live.json, fast path about 1 min) | **by 03:25** | - |
| scheduled full rebuild 03:41 keeps the pointer and seal; read back from the run log (Z3's WebFetch is refused, PROVENANCE_REQUIRED, 02:10Z) | 04:00 | - |
| LIVE-LOG, homepage listing, picture sheet, morning summary (I4) | 04:00+ | - |

### Drone View 6 queue (after the publish; each package needs its own ci.sh then)
1. D7 06f1b42: READY since 00:41, merges clean on 6a0a960. The owner-rule fix: nothing unseen moves; 220 kV.
2. LiDAR default-on in TR06 + LIDAR-1 10652c2 (browser test, softer shading); the unpack is live with 3573627.
3. GE1's switch hunk to Grid Explorer 202612070054, once #258 merges (probe H).
4. ENGINE-1 facade (da1e09e) + ENGINE-1-D7 (af0e39e): identity sheet first.
5. TF2-2 (lines on their mapped route): needs a ruling on K05's pinned stroke counts (TF2 evidence 02:16Z; no test changed).
6. A6b: the horizon seam over B06's cover (0.512 against 0.45), with B06/TF1.
**No integrator is running** (I3 done). Drone View 6 needs an I3b takeover from I3's record, or I4.

## Pass 15 changes (02:13Z): the 02:15 cut-off
- **Push equals preview, proven.** explore-code 47731214870 (a3a7650, full) succeeded at 02:07. WebFetch of pilot-generations.json shows live "202612070045-05bac4e", preview "202612070149-a3a7650", and three generations (05bac4e full, 4ba6e44 drone-view-fast, a3a7650 full). Live did not move, as I3's HOLD requires. (WebFetch reads markers through a small model, not bytes.)
- **train/dv5-pre 6a0a960 at the cut-off** holds: 4c a3a7650, A5, PO1 f452b16, LIDAR-1 relief 3d7d9ae, TF20-4 f77401b, ART-1 40a5898 (the "Pylons" row in GRID, on by default), TF1-ground 6939d7b, GE1's Walk here d252cba (I3 took it, so H2's base note to GE1 is moot).
  **Out:** ENGINE-1 da1e09e (facade), ENGINE-1-D7 af0e39e, TF2-2 09a173c (not READY: K05 parity red), LIDAR-1's 2 newer commits (10652c2).
- **D7 should go in (material).** pkg/D7 06f1b42 has been READY since 00:41Z (ci.sh GREEN) and **merges clean on dv5-pre 6a0a960** (git merge-tree, 02:13Z). It is the owner-rule fix "only what can be seen may move" (dots over tunnels, dashes on estimates) plus 220 kV. Today it rides only inside ENGINE-1-D7, behind the facade. Taking pkg/D7 alone keeps that fix in Drone View 5 even if ENGINE-1 misses. Told to I3.
- 4c's next step: I3's d84fb97 (a3a7650 + ART-1 40a5898) is meant to clear the browser red "masts first, wires last" (ci p2 queued). dv5-pre already holds ART-1 40a5898, so I3's dv5 browser gate decides.
- Requests now: **LIDAR-1/PUSH-ME is now 9624c95** (a fast-forward on main a3a7650; the same change as 3ccc464; prove_unpack 8/8 on it; 34 passed, 1 xfailed). **IG5 is 79efd54**, also a fast-forward on a3a7650. The two are siblings, so pushing both needs one merged on the other (different files, no conflict) or two pushes, each a full build. IG5 79efd54, GE1 MERGE-ME 02:03 (#253 draft, #258 waits on probe H), LIDAR-1 MERGE-ME (data-grid-gb #17), SAT-1 MERGE-ME 02:11 (data-grid-gb #18, draft).

## Pass 14 changes (02:06Z)
- **Do not move the pointer to 4c a3a7650.** I3/PUSH-4C now reads HOLD: in the browser (I3 run 3, 01:53Z), N4's short-pool rule is red with ART-1's towers (test_pilot_pylons.py "masts first, wires last": a 20-segment pool gives masts 16 + bars 1 + lattice 1 = 18 towers). That run came after Z3's 01:46 push, which went out on ci.sh GREEN alone. The fix is d84fb97 (a3a7650 + ART-1 40a5898), ci.sh queued at p2. The a3a7650 build (explore-code 47731214870, still running at 02:06Z, 19 min) must land as a **preview** only. I4 or Z3: read back that live is still 202612070045-05bac4e after it ends.
- **GE1's "Walk here" READY is cut on the wrong base for Drone View 5.** It is pkg/GE1 d252cba on base/3 with hunks against train/5-pre 42d85f6, while the slice is train/dv5-pre (on 4c). The package adds two new files (pilot-walkhere.js 5,730 bytes, lazy, plus a test), so only the pilot.html/inject hunk needs re-cutting on dv5-pre: I3 or GE1, by 02:30. Its link points at build 202612062324 with an honest known-faults line, until #258's fixed build is merged.
- New MERGE-ME: **SAT-1**, data-grid-gb #18 (draft): site-imagery/ + a dispatch-only workflow (contents: read, pushes nothing; 28 offline tests; actionlint clean). It must be on main to dispatch. Not on the Drone View 5 path.
- ci.lock: 16 runs. Holder TF8 (p3, off the Drone View 5 path). The withdraw rule is still unapplied (TF20 silent 64 min). The orphaned IG4 run is still queued.
- Unchanged: LIDAR-1 unpack and IG5 still waiting (suggest one push after 4c's build ends); GE1 #253 is still a draft; #258 is waiting on probe H.

## Pass 13 changes (01:58Z)
- **4c deploy**: explore-code 47731214870 (a3a7650), full build, running since 01:46. Done by about 02:06. Then the read-back (Z3, I4) and the pointer move. drone-view-browser on a3a7650 is red again (IG5's update not pushed).
- **The withdraw rule has not taken effect yet**: 15 ci.sh runs at 01:58Z. TF20-4's covered run is still queued (22 min), and so is LIDAR-1's (38 min). Holder: I3-ci-dv5d (p2, since 01:55:20Z). Off-path runs still queued: TF4 (two), TF15 ci-layers, TF8, IG4's old retest wt (41 min, although IG4 has finished), PF1, SHELL-1c.
- **Drone View 5 candidates, by 02:15:** TF1-ground 6939d7b READY (ci with CVAA GREEN). ART-1 4306fdc folded. **TF2-2 NOT READY** (01:55Z: its pilot-grid.js route copy turns A7's K05 parity red at 13 km), so the placement fix probably waits for Drone View 6 unless TF2 fixes it by 02:15. ENGINE-1 340a1ec and ENGINE-1-D7 b509d0b: no READY in the slice yet. GE1: #258 clean after merging main (3c0d6868), probe H next in the browser queue.
- **Orphaned runs for the coordinator to kill** (their lanes have finished or are silent): IG4's retest run on /tmp/vk/build/IG4/tmp/wt-2_cqpyp_ (IG4 finished), and TF20-4's covered run (TF20 silent for 55 min). H2 does not kill other lanes' processes.
- **H3 pass 1 (why):** 4c changes the owner's dark view at 10 of 20 sites (TF8's comparison against the baseline FLAGGED: pylons and conductors added; look layers unchanged per IG4). By the preservation rule this needs a line in trains/4c.md naming the ruling (4c is the owner's own pylons order), or the layer off in the dark view.
- New request (no PUSH-ME or MERGE-ME file): LIDAR-1 opened drone-view PR #3 (lidar/import-terrain: tools/lidar_import.py, 6 tests, a hand-run workflow importing the lidar-tr06 release into lidar/terrain/TR06/<gen>/). Not on the Drone View 5 path.
- **Requests now:** (1) LIDAR-1 unpack 3ccc464 and (2) IG5 79efd54 (now fast-forward on a3a7650) are both workflow-only and both force a full build. Suggest one push carrying both, right after 4c's deploy ends (about 02:06), done by about 02:26: it saves a 19 min build in the last hour. If "one by one" is kept, push the unpack first (Drone View 5 needs it), and IG5 after 03:45.
- Freeze arithmetic: if the 02:06 push is the last full build, Drone View 5's push at 03:00 is fast only if it changes Drone View files alone. headless/ test files force a full build (about 19 min), which ends by about 03:20. The pointer move (fast, about 1 min) then lands before the 03:41 scheduled rebuild either way.

## Pass 12 changes (01:48Z)
- **Rule (coordinator):** a lane whose package is folded into I3's Drone View 5 slice withdraws its own queued p3 ci.sh and kills only its own run, because I3's p2 run covers it. Individual runs are only for work after the freeze. The queue is about 2.5 h deep at p3. Noted on the TF20, LIDAR-1, ART-1, TF15, PO1 and I3 records.
- **Folded into train/dv5-pre 8acc1d2** (ancestors, checked): 4c a3a7650, A5 41957d1, PO1 f452b16, LIDAR-1 relief 3d7d9ae (its head is now 10652c2, 2 more), TF20-4 f77401b, ART-1 4306fdc, TF15's back label 8acc1d2.
  **Not in yet:** TF2-2 09a173c (I3's 01:30Z note listed it in 005b6a3; it is not an ancestor of 8acc1d2), ENGINE-1 340a1ec, ENGINE-1-D7 b509d0b, TF1-ground 6939d7b, GE1's Walk here d252cba, D7 06f1b42.
  Queued p3 runs now covered: TF20-4 (pid 15023). LIDAR-1's run tests 10652c2, so I3 should take those 2 commits and LIDAR-1 then withdraws.
- **4c pushed 01:46Z** (main a3a7650): explore-code 47731214870, drone-view-browser and ci-chess in progress. It is a full build because headless/ files changed; done by about 02:06. Then read-back and the preview, then the pointer.
- LIDAR-1's unpack PUSH-ME (3ccc464) is not pushed yet. It queues behind 4c's deploy, done by about 02:26 if pushed now. That still serves the TR06 data before I3's 02:45 take.
- IG4 finished (CVAA PR 12 open; the coordinator merges on a green selftest). **H3 replaces H1** as the "why" helper. The owner is asleep: "You are on your own now work hard good night".
- Clock note (rule 13): H2's ledger notes stamped "01:57Z" (TF20, LIDAR-1, ART-1, TF15, PO1, I3) were written at 01:47Z GitHub. H2 now stamps from `date -u` only.

## Pass 11 changes (01:42Z)
- **GridAtlas 3D button is live (NIGHT item 7: done).** gridatlas #175 and #176 were merged at 00:09/00:10Z. origin/main atlas/current.json generation 202612062355 (previous 202612061623) carries the `drone-view-handoff` cartridge.
- **The pointer is live and the fast path works.** main 4ba6e44 (IG6's pilot-live.json) went from push to deployed in 59 s (explore-code 47729649809: plan 7 s, fast 26 s, deploy 16 s). Live generation 202612070045-05bac4e; preview 202612070132-4ba6e44; chain continued. Fast applies only when every change since the last FULL build is a Drone View file (theme/pilot*, test_pilot_*, inject.py's Drone View part). A workflow change or headless/ files mean a full build of about 19 min. Deploys queue and are never cancelled (`concurrency: pages, cancel-in-progress: false`).
- I3: 4c head a3a7650 (A6 reverted for its seam red, the limit not loosened; ART-1 65d9500 merged; IG6's pointer merged); ci.sh p2 holds the lock. **train/dv5-pre 005b6a3** = 4c + A5 + TF20 7c8c3ea + PO1 + LIDAR-1 relief 3d7d9ae + TF2-2 09a173c, harness 15 files 0 failed, ci queued.
- New MERGE-ME: LIDAR-1 asks for data-grid-gb #17 (lidar/r5-towers fced128). It says the old 5-min doubling back-off is most likely what holds run 47722099392 (step 7 since 00:23:56Z).
- TF15 finding (GridAtlas, owner GA1): with the page cache off, Back from Drone View reloads GridAtlas at its start view with no card, because the place is not in GridAtlas's own address. Proposal: history.replaceState GridAtlas's deep link when the 3D link is used. GridAtlas side, so not in Drone View 5; GA1 to cut a cartridge if time allows.

## ci.lock: the bottleneck for the freeze
At 01:37Z, 15 ci.sh runs were queued or running (about 4 min each, so the tail waits about 60 min; CI_LOCK_WAIT stops a run at 3600 s): TF2-2 51 min, ART-1 45, TF1-g 32, TF8 29, GE1 28, TF4 26, TF15 ci-layers 26, ENGINE-1-D7 23, IG4 20, LIDAR-1 17, TF15 14, PF1 11, I3-ci-4c9 (holder), I3-ci-dv5b 9, TF20-4 1.
HOW: the packages already inside train/dv5-pre (TF2-2, TF20, LIDAR-1 relief, PO1, A5) are proven by I3's one dv5 run, so their own queued runs can go: TF2-2, TF20-4, LIDAR-1. Testers off the Drone View 5 path pause ci.sh until 03:00: TF4, TF8, TF15 ci-layers, IG4, PF1. Keep: I3 (4c9, dv5b), ART-1 and ENGINE-1-D7 (the facade), TF1-g (the ground), GE1 (Walk here), TF15. That leaves 8 runs, about 32 min.

## Requests waiting for the coordinator (in the order H2 suggests)
| # | file | what | proof | cost | suggestion |
|---|---|---|---|---|---|
| 1 | LIDAR-1/PUSH-ME 01:22 | pkg/LIDAR-1-UNPACK 3ccc464 (parent 05bac4e; rebase onto 4ba6e44 is trivial, one file): explore-code.yml unpacks release `lidar-tr06` into _site/lidar/; fail-safe | prove_unpack 8/8 (a mutated step fails 6/8); ci tests 27 passed | full build, about 19 min | **Push now.** It is independent of 4c and long. Done by about 02:02, so TR06 data is served before the 02:30 cut |
| 2 | I3/PUSH-4C 01:39: **PUSHED 01:46Z** | 4c a3a7650 | ci.sh p2 running 01:32Z; trial green (art1 gate 98, pylons 39, coarse 53, static+pylons 119) | full or fast (its headless/ files make it full) | Push when PUSH-4C appears. It queues behind 1, and nothing is cancelled |
| 3 | IG5/PUSH-ME 01:32 (updated) | pkg/IG5 b267599: drone-view-browser.yml only (suites with Pillow/numpy, walk suite, live Esri check, satellite sheet) | not in the deploy path | a full explore-code build too | Ride with 2 (it saves a 19 min build) or after 03:30. Do not push alone between 02:00 and 03:30 |
| 4 | GE1/MERGE-ME 01:25 (globalgrid2050) | #253 (guard, **still a draft**), then #258 (walk-fix candidate 202612070054; contains #256), then close #256 | the guard verifies 14 trees; size-guard, gate and preserve-grid-explorer green; browser run 6 A-E, G PASS; **probe H (walk=1/bearing/back) not run yet, brun ticket 104 near 02:00** | its own deploy | #253: mark ready and merge now. #258: after probe H passes |
| 5 | LIDAR-1/MERGE-ME 01:31 (data-grid-gb) | #17 lidar/r5-towers fced128: R5 tiles once per run, EA First Return DSM, ODbL footprints named, Overpass waits that give up | 29 offline tests; PR checks green | another repo; no effect on Drone View 5 | Merge when convenient. Ruling needed: R5 allows one run a day, and 47722099392 may hold until its job timeout. Cancel it and dispatch once with #17, or wait? Not on the Drone View 5 path |

## What Drone View 5 freezes at 03:00Z (NIGHT.md 00:55Z list plus the coordinator's additions)
| item | stream | owner | state at 01:30Z | request | lands by |
|---|---|---|---|---|---|
| 4c pylons with ART-1's lattice and black-frame fix | A | I3 | 4c a3a7650: A6 reverted (seam red), ART-1 65d9500 in; ci p2 running | PUSH-4C when green (row 2) | 4c preview by about 02:20 |
| ENGINE-1 facade (only if pictures are byte-identical) | A | ART-1 | pkg/ENGINE-1 1db60d3, grid-engine.mjs 0.1.2, layer hooks for TF15 (addendum 62); design section 5 now says rasters and polygons, no glTF until a GPU module exists | none yet | READY 02:15 |
| TF1 offline ground: slate, haze, "Dark navigator" view, label | A | TF1 | pkg/TF1-ground 6939d7b on 4c 6405368, test_ground 20/20, ci.sh p3 queued; told the coordinator at 01:21Z | READY for I3 | in, once ci is green |
| TF2 placement fix: lines 7-10 px off from 25 km | A | TF2 | pkg/TF2-2 09a173c (DP 40 m / 1 km / 3 km) is inside train/dv5-pre | none | in (with I3's dv5 run) |
| D7: only what is seen animates; 220 kV | A | D7 | READY, ci GREEN 00:41Z | none | in |
| Cleve Hill TR06 measured ground, on by default in its square, "survey years vary" | B | LIDAR-1 | data released (run 47726047913); relief 3d7d9ae is inside train/dv5-pre; brun ticket 105 near 02:08 | PUSH-ME (row 1) | unpack live by about 02:16; relief into 5-vr by 02:30 |
| LiDAR substation models | B | LIDAR-1 | data-grid-gb run 47722099392, step 7 "Fetch and build (rule R5 pacing)" running since 00:23:56Z (66 min) | none | **not in Drone View 5**; the morning note must not claim them |
| "Walk here" into Grid Explorer walk at the same place and heading, with a way back | C | GE1 (TF4, TF7 under it) | cosmic wt/GE1 d252cba "Walk here" row; TF15 01:24Z: GridAtlas, Drone View, Walk here, then Back restores the exact pose (headless, with GE1 d252cba and TF15's fix) | MERGE-ME (row 4) for the walk build; cosmic package to I3 | READY 02:30, if I3 takes it by 02:45 |
| TF20 "not live" on substation and line cards | owner order | TF20 | pkg/TF20 d760170 + pilot.js hunk | READY | in |
| PO1 badges, streaks, praise out of Explore Code | owner order | PO1 | pkg/PO1 f452b16 READY | none | in |
| A5 (GridAtlas arrives at the right height; the way back) + TF15 back-label f7e70f2 | owner order | I3 | re-apply on 4c in progress | none | in |
Named: homepage listing, I4 or the coordinator (Z2 has stopped); morning summary I4; TF4 under GE1.

## Deploy windows, GitHub clock (each full deploy is about 20 min; one at a time)
01:45 LIDAR unpack (full, about 19 min) | then 4c (+ IG5) as soon as green | 02:15-02:45 I3 assembles train/5-vr, ci.sh, browser gate, ART-1 sheet | **03:00 freeze** | 03:05 push Drone View 5 as a preview, check on its own link | by 03:25 pointer move | 03:41 scheduled full rebuild: must keep the pointer and seal | after about 04:00: I4 read-back, sheet, LIVE-LOG, homepage.

## Stuck or at risk
- **Z2 stopped**; Z3 (a6eaba7ffad250b36) is named in IG6's 01:35Z note. Homepage listing: I4 or Z3.
- **GE1's probe H** (walk=1/bearing/back) is queued on the one browser seat for about 02:00. If it slips past 02:30, the "Walk here" link waits for Drone View 6, or ships pointing at 202612062324 with an honest note.
- data-grid-gb run 47722099392: 66 min in fetch and build. It is not needed for Drone View 5. LIDAR-1 to say whether R5 pacing explains it.
- The browser seat is the narrowest resource from 02:00 to 03:00 (GE1 probe H, I3's 5-vr gate, ART-1's sheet). The coordinator should rule its order: I3's gate first.

## ChatGPT's independent reviews (hourly; evidence, never authority)
| note | checked against code | adopted | declined or unverified |
|---|---|---|---|
| reviews/CHATGPT-LIDAR-1-LETTER-20261207.md | s1 true (TR06 is EA Composite DTM, fetch_dtm.py:5). s2: the same five sites as the study. s3 true (a mosaic, and sources.json has no year). s4: sha256 per file, OGL credit. s5 true (pilot.js:85 is 2D canvas, no WebGL; the study planned glTF) | s1, s3 ("survey years vary"), s5 (ART-1 design section 5: rasters and polygons), s6 (versioned releases: done, release lidar-tr06), s8 as LIDAR-1's acceptance | s4 R5 rule text UNVERIFIED (repo not enabled); data-grid-gb's step says "rule R5 pacing". Nothing declined |
No new ChatGPT note since (checked 01:24Z).
