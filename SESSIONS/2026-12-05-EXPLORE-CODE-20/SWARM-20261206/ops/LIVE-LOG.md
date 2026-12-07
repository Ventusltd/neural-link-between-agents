# LIVE-LOG (WP02 / INT-4, live sentinel)

One line per cosmic deploy. A push with no line here is "unverified live".
Columns: read-back time (UTC) | sha | run | deployment | bytes | served markers (WebFetch of pilot.js?rb=...) | verdict.
Tools: `/tmp/vk/build/bin/readback.sh <sha> [wait-min]` (steps 1-3), WebFetch for step 4.

Limits that hold for every line below:
- Artifact bytes cannot be compared from this sandbox: the Pages artifact zip is served from
  `*.blob.core.windows.net`, which the egress proxy refuses (HTTP 403). Each line records the artifact's
  sha256 digest from the API and the source hashes at that commit (`live/<sha7>/source.sha256`) instead.
  Artifacts expire after one day, so a session with open network can still compare them until then.
- WebFetch answers through a small model: it confirms marker strings, not bytes, and its length estimate is unreliable.
- Real-browser check of the live grid (do the 400/275 kV lines and substations draw?): still the owner's phone,
  or an Actions live smoke run (WP06/WP07). Nothing in this log proves that.

| read back | sha | run | deployment | bytes | served markers | verdict |
|---|---|---|---|---|---|---|
| 15:39Z | 31af584 | 47664762250 success, 15:05-15:21Z (16 min) | deployed 15:21:30Z, now inactive (replaced by 3d7d81d at 15:36Z) | BLOCKED; artifact sha256:aadd688e...45af, 81.3 MB; source pilot.js 83196 B, 22 files hashed | not readable any more (superseded before anyone read it back); source has old host only (new-host=0, raw=0, old-host=1) | deployed and superseded; served bytes never confirmed. Real-browser check: owner's phone. |
| 15:39Z | 3d7d81d | 47666066116 success, 15:18-15:36Z (18 min) | newest, success at 15:36:09Z | BLOCKED; artifact sha256:724671bd...a142, 82.3 MB; source pilot.js 83871 B | WebFetch 15:37Z `pilot.js?rb=3d7d81d-1537`: `gridatlas.globalgrid2050.com` YES (`var GA_NEW = 'https://gridatlas.globalgrid2050.com/', GA_OLD = ...`), `raw.githubusercontent.com/Ventusltd/gridatlas` NO, `flyCaps` NO; matches source at 3d7d81d | LIVE (served pilot.js matches 3d7d81d markers). Real-browser check: owner's phone. |
| 15:56Z | dd15421 | 47666823904 success, created 15:25Z, waited behind 3d7d81d, done 15:56:02Z (30 min) | newest, success at 15:56:02Z | BLOCKED; artifact sha256:c25704c5...08ff3, 82.3 MB; source pilot.js 84286 B, 22 files hashed | WebFetch 15:56Z `pilot.js?rb=dd15421-1556`: `raw.githubusercontent.com/Ventusltd/gridatlas` YES (`var GA_RAW = 'https://raw.githubusercontent.com/Ventusltd/gridatlas/main/';`, used in `fetchAny(GA_RAW + rest, o, kind)`), `gridatlas.globalgrid2050.com` YES (GA_NEW), `flyCaps` NO; matches source at dd15421 | LIVE. Clear for push 2. Real-browser check of the live grid: still the owner's phone. |
| pending | push 2 | - | - | - | want `flyCaps` in pilot.js; page tags pilot-budget/zoomout/hyperjump/arrival/compass/offline; `pilot/sw.js` answers | not pushed as of 15:57Z (PUSH-LOG: base/1 local only) |
| pending | push 3 | - | - | - | want page tags `pilot-highway.js`, `pilot-fuse.js` | not pushed |

## 2026-12-06 17:29Z read-back of push 2 (cosmic 1b975ca, base/2), by the coordinator
- explore-code run 47677665581: completed, success, 17:24:12Z (12 minutes after the push at 17:12:07Z).
- Served files fetched at 17:29Z with ?rb=1b975ca (text fetch, markers only, not a browser):
  - pilot/pilot.js: `PILOT.flyCaps = { duration: true, peak: true };` present; GA_NEW (gridatlas.globalgrid2050.com) and GA_RAW (raw.githubusercontent.com, once) present.
  - pilot/pilot-hyperjump.js: served; P.module('hyperjump', version '1'); the address is written only if updateUrl is true or PILOT.fuse is set (commit 9c652c8 is in the served file).
  - pilot/pilot-zoomout.js: served; P.module('zoomout', version '1'); view up to about 1,000 km.
  - pilot/sw.js: served; SW_VERSION '1'; caches pilot-offline-core-v1 and pilot-offline-tiles-v1.
- Not checked: the page's script tags (the text fetch strips them), the artifact bytes (the blob host is refused by the sandbox proxy), and anything in a real browser. The owner's phone is still the real test.
- Verdict: push 2 is served. The read-back condition for train 3 is met.

## 19:48Z read-back of train 3 (cosmic main 0be4eeb, tag base/3, pushed 19:26:32Z)
- Deploy: explore-code run 47691465605 completed, success, at 19:43:59Z (17 minutes after the push).
- Served https://code.globalgrid2050.com/explore-code/pilot/pilot-view.js?rb=0be4eeb: a JavaScript file whose first line names WP13 and addenda 6, 7 and 8, with the three views Satellite, Grid Highway and Map. Present only from train 3.
- Served pilot.js?rb=0be4eeb: the raw fallback is pinned to gridatlas 98b5004c5eda9f2ed915fb6fca4b9bbcaa426ca5; no tile.openstreetmap.org address; PILOT.dprCap is read in the resize.
- Served pilot-modes.js?rb=0be4eeb: the Map source is https://basemaps.cartocdn.com/dark_all/{z}/{x}/{y}.png, Light is light_all on the same host; no OpenStreetMap tile address, only the credit link.
- Known and shipped as recorded in the manifest: the place card still says "Towers: assumed at mapped vertices, infill and shape estimated." (rule H18; replaced by WP15B's hunk in train 4).
- Read by the coordinator through its page fetch tool; the page's tags for pilot-highway.js and pilot-back.js were not read separately (script tags do not come through that tool); pilot-view.js is the marker that the train's page is the one served.
Verdict: train 3 is live.

## 20:03Z read-back of train 3 (cosmic main 0be4eeb, pushed 19:26Z), by L02 push2proof
- Deploy: explore-code run 47691465605 completed, success, created 19:26:34Z, done 19:43:59Z (17.4 min); github-pages deployment 8331534905 success at 19:43:59Z, the newest.
- Built (machine, 20:03Z): artifact 16006490060, 84420890 bytes, sha256:7e688c9bf847...; artifact bytes not readable here (blob host refused). From the run's own log: checkout of 0be4eeb, inject.py ok, 5824 files in the artifact list, 62 under pilot/.
- Markers (ops/live/markers/3.json; files from the artifact list, strings and page tags from the rebuild of the Pilot folder at this sha (same inject.py)): 27 of 27 checks pass.
- Page tags: 32 scripts and 23 style sheets (page_tags.txt in the work folder); the train's own: pilot-view.js, pilot-highway.js, pilot-back.js, pilot.js, gridnav-core.js.
- Build warnings: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to  | extras: periodic: looks like copied code/text (photon rule): furnace/receipts.json:/elemen.
- Served: read by the coordinator at 19:48Z (section above): pilot-view.js served with its WP13 first line, pilot.js pinned to gridatlas 98b5004c with no tile.openstreetmap.org, pilot-modes.js on CARTO dark_all; the same three addresses this tool lists.
- Not checked here: anything in a real browser (the owner's phone is the real test).
Verdict: train 3 is live. This section is L02's worked example of push2proof on train 3; it repeats the 19:48Z verdict by machine for the build side.

## 20:17Z read-back of train 3b (cosmic main d60192d, the stop fix alone, pushed 19:58:29Z)
- Deploy: explore-code run 47694684904 completed, success, at 20:16:14Z (18 minutes after the push).
- Served https://code.globalgrid2050.com/explore-code/pilot/pilot-stick.js?rb=d60192d carries all four of the manifest's markers, each absent on train 3: the module line with version '3' and owner 'GIMBAL-38 + WP28'; SETTLE_MPS = 233; DIP_PER_MS = 1.43; and "let go to hover" in the help text.
- Read by the coordinator through its page fetch tool. Not read: the page's own tags, and anything on a real phone.
Verdict: train 3b is live. Known and shipped as recorded in ../trains/3b.md: a tap on FAST still flies off and a held stick with FAST still climbs, until N1's speed law ships in train 4.

22:42Z GridAtlas PR 171 merged by the owner (merge commit bf5ad7d1): preview 202612060240 added; production unchanged.
22:53Z GridAtlas PR 172 merged by the coordinator on the owner's delegated authority (addenda 46; the owner asked "Normally Claude can merge direct?"): merge commit 8a36eba8; live generation becomes 202612061623 (V9.197 composition plus the base-path module). Way back: revert 8a36eba8.

## 23:03Z read-back of train 4 (cosmic main ac0be44, pushed 22:42:32Z), by L02 push2proof
- Deploy: explore-code run 47711739419 completed, success, created 22:42:38Z, done 23:00:24Z (17.8 min); github-pages deployment 8334129868 success at 23:00:24Z, the newest.
- Built (machine, 23:03Z): artifact 16013139318, 85444225 bytes, sha256:41dfa78c0ea3...; artifact bytes not readable here (blob host refused). From the run's own log: checkout of ac0be44, inject.py ok, 5949 files in the artifact list, 66 under pilot/.
- Markers (auto from the diff only; files from the artifact list, strings and page tags from the rebuild of the Pilot folder at this sha (same inject.py)): 7 of 7 checks pass.
- Page tags: 33 scripts and 23 style sheets (page_tags.txt in the work folder).
- Build warnings: Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to  | extras: periodic: looks like copied code/text (photon rule): furnace/receipts.json:/elemen.
- Served: Read by Z1 at 23:05Z with its page fetch tool: pilot/build.json serves {"built_utc": "unknown", "sha": "ac0be44a666d641c92fd17a1b30fe59d5a746c8b"}; pilot-inspect.js?rb=ac0be44 carries P.module('inspect', { version: '1', owner: 'N3' }) and 'if (info && info.instant) return;'; pilot.js?rb=ac0be44 carries 'PILOT.law = LAW;' and 'instant: !!(o.instant || REDUCED)'; pilot-landmarks.js is not served (landmarks out); the rebuilt page has no play.css/play.js tag. Push through L01's guard: ci.sh GREEN, 0 broken, 18 expected. Live link: https://code.globalgrid2050.com/explore-code/pilot/
- Not checked here: anything in a real browser (the owner's phone is the real test).
Verdict: Train 4 (Drone View 4, the design freeze) is live. Known and shipped as in ../trains/4.md: 132 and 66 kV above 25 km (train 4b next), H13 unknown voltage drawn as 33 kV (D6 next, with A8b's corrected rules verdict), landmarks out (train 5).
23:00Z Drone View train 4 live (cosmic ac0be44; deploy run 47711739419; read back by I4 and Z1).
23:22Z CVAA PR 11 (the fold of the ten vaccines) merged by the coordinator on delegated authority: merge commit e6d06785; PRs 6 to 10 closed as superseded. Known: CVAA reports 7 findings on itself (3 on the owner's diary, 4 monotonic-generation findings from C1's and C5's timestamps; not rewritten, no history rewrites). Way back: revert e6d06785.

## 23:41Z read-back of train ? (cosmic main d2988c0, pushed 23:23:12Z), by L02 push2proof
- Deploy: explore-code run 47715907708 completed, success, created 23:23:15Z, done 23:41:10Z (17.9 min); github-pages deployment 8334663829 success at 23:41:10Z, the newest.
- Not checked here: anything in a real browser (the owner's phone is the real test).
Verdict: Train 4b (132 kV now) is live: cosmic d2988c0. Known and shipped as in ../trains/4b.md and ../trains/4.md.

## 00:10Z 7 Dec: Grid Explorer fix live path (GE1)
- globalgrid2050 #254 merged by GE1 (f8b040f8): new dated build energy-transition-simulator/202612062324 (data from gridatlas.globalgrid2050.com; plain error box). September and October untouched.
- globalgrid2050-homepage #63 merged by GE1 (b02484f8): release ets-202612062324 promoted.
- globalgrid2050 #255 merged by the coordinator (dafbee5a), merge commit, checks green, restore point homepage_v179.
- Way back: revert dafbee5a (domain pin back to cba43d2 = homepage_v179); then revert b02484f8 (homepage) and f8b040f8 (build) if needed.
- Open: #256 (identity of the new build onto #253's guard branch); #253 itself is the owner's draft, not merged. Not verified: WebKit, served-byte SHA (expected homepage.json 547eaea1...).

## About 00:10Z 7 Dec: cosmic IG5 workflow; GridAtlas owner's version live
- cosmic main d2988c0..7fde555 by the coordinator as WP01 (owner allowed workflow pushes in chat, addendum 56): .github/workflows/drone-view-browser.yml (IG5). Guard GREEN. Way back: git revert 7fde555.
- GridAtlas #175 merged with a merge commit (17d6e2df), a preview; #176 rebase-merged (1bccceba). Live pointer atlas/current.json = 202612062355 (owner's V9.216 + base-path + Drone View hand-off + sheet-above-dock), previous 202612061623. Way back: git revert 1bccceba.
- cosmic pkg/GV1 (on IG6) refused by the push guard: a test collection error and a CVAA chaining-token finding; GV1 is fixing them.

## 00:41Z 7 Dec: Drone View protection on main
- cosmic main 7fde555..05bac4e by the coordinator as WP01: IG6 fast deploy and immutable generations; GV1 seal (SHA-256 per file, shell id, sealed page refusing changed modules, pilot-live.json pointer as live composition, preview gate, pilot-state.md lint, rollback workflow needing an App token). Guard GREEN.
- Next: first sealed deploy, then IG6 makes pilot-live.json pinned to 4b content; Z2 pushes it; 4c then ships as a preview.
- Way back: git revert 05bac4e 003974e 554d304.

## 01:32Z 7 Dec: first Drone View pointer on main
- cosmic main 05bac4e..4ba6e44 by the coordinator as WP01: tools/explore/theme/pilot-live.json names generation 202612070045-05bac4e (4b content) as live; pilot-state.md regenerated. No workflow file. Guard GREEN.
- From now on every build is a preview; explore-code/pilot/ serves only what the pointer names (also through the 03:41Z nightly rebuild).
- Way back: git revert 4ba6e44.

## 01:34Z 7 Dec (GitHub clock): read-back of the first pointer (cosmic main 4ba6e44, pushed by the coordinator 01:32:04Z), by Z3
- Deploy: explore-code run 47729649809, FAST path (plan 01:32:08-15, fast 01:32:17-43, build skipped, deploy success 01:33:03Z); the fast job's log: "drone_fast publish: generation 202612070132-4ba6e44 published; live 202612070045-05bac4e (preview 202612070132-4ba6e44); 2 generations; chain continued".
- Served (WebFetch, text through a small model, markers not bytes): explore-code/pilot-generations.json: live 202612070045-05bac4e, live_decided_by tools/explore/theme/pilot-live.json, preview 202612070132-4ba6e44, chain continued; 2 generations (05bac4e full run 47724064287 digest 3c1b20c7...; 4ba6e44 drone-view-fast run 47729649809 digest 6a7a9b71...).
- pilot/build.json: sha 05bac4e, release full run 47724064287, consistent_with_estate true (pilot/ = the pinned 4b generation, not the new commit).
- Served copy of tools/explore/theme/pilot-live.json: generation 202612070045-05bac4e, previous_generation null, manifest_sha256 126dd387b68b..., shell 8dd0c581b38fc0d7, 53 cartridges, checks chromium_mobile pass and webkit pass.
- Not checked: bytes (the site host is refused to curl here), anything in a real phone.
Verdict: the pointer is live; Drone View live = generation 202612070045-05bac4e (train 4b content). Way back: git revert 4ba6e44.

## 01:42Z 7 Dec (GitHub clock): train 4c push started as a PREVIEW (cosmic 4ba6e44..a3a7650), by Z3 as WP01. Way back written first
- Head a3a7650 (I3's PUSH-4C): B14, A2, B06, N4 pylons + ART-1 65d9500 (lattice, black-frame fix), TF20-3, IG6's pointer merged; A6 taken out (seam red 0.512 > 0.45). Manifest trains/4c.md.
- Live does not change: the pointer still names 202612070045-05bac4e (4b). 4c is published at its own link pilot-<id>/ only.
- Way back: while 4c is a preview, nothing live to undo. For the code: one commit that restores tree 4ba6e44, pushed as a fast-forward by the holder (rehearsed by Z2 on scratch/z2-rollback-4c 309723a: "ci.sh with cvaa: GREEN"). If the pointer is ever moved to 4c: drone_seal.py rollback, then state --write, commit pilot-live.json and pilot-state.md alone (back to 202612070045-05bac4e).
- Read-back to follow in this log.

## About 01:55Z 7 Dec: rulings
- 4c (a3a7650: N4 pylons + ART-1 65d9500 lattice and black-frame fix, B14, B06, TF20-3; A6 taken out) is on main as a PREVIEW generation; the pointer stays on 202612070045-05bac4e (4b). 4c is not a live candidate on its own: its "estimated positions" words are off-screen on a phone and its cards lack "not live" (both fixed only in the Drone View 5 slice).
- Drone View 5 is the only live candidate tonight. If it is not green with its real-satellite sheet by 04:00Z, the pointer stays on 4b and MORNING.md says so.
- Dark navigator and pylons (H3 pass 1, TF8 sheet run 3): pylons and raised conductors are an ADDED layer in every view, including the dark navigator; the look itself (cyan wire ground, blue horizon, orange outlines) is unchanged (IG4 test_dark_view_look passes on 4c). Under addendum 62, Drone View 5 carries a Pylons switch in GRID (ART-1) so the owner can return to his exact 00:51 look; the change is listed under "Changed" in Drone View 5's manifest and in MORNING.md.
- globalgrid2050 #253 (Grid Explorer preservation guard) merged by the coordinator (4a297030, merge commit). Way back: git revert -m 1 4a297030. #256 closed as superseded. #258 (walk candidate 202612070054) waits on a rebase.
- CVAA PR 12 held: its two commits break CVAA's own monotonic-utc-generations rule; re-cut after the freeze.

## About 02:15Z 7 Dec
- globalgrid2050 #258 merged (1c917b24): Grid Explorer candidate energy-transition-simulator/202612070054 (walk fixes, walk=1, bearing, Back to Drone View); latest/ and the homepage unchanged (still 202612062324). Way back: git revert -m 1 1c917b24.
- data-grid-gb #17 merged (901b3bab): LiDAR substations, R5 lattice tiles, first-return DSM, towers.json, footprints. Way back: git revert -m 1 901b3bab. A second build only if it fits R5 (16 requests per host a day); otherwise the first substation models come after 00:00Z on 8 December.
- cosmic workflow push 6c4c307 was REFUSED at 01:55:21Z (cvaa self-terminating-loops: the new drone-view-browser schedule had no exit-0 path). The schedule was removed (6bfcb50) and the push retried at priority 1.

## What green means for Drone View 5 (coordinator ruling, from H3 pass 2)
The pointer moves to Drone View 5 only when all of these hold:
1. explore-code build and its preview check pass;
2. ci.sh with cvaa GREEN on the Drone View 5 head;
3. the real-satellite sheet from Drone View 5's own GitHub run has been looked at: Esri tiles counted, the credit names Esri, no black cell;
4. drone-view-browser has no red that the 4c baseline run does not already have; each inherited red is named, none loosened (IG5 prepares the per-test diff).
Timing: no cosmic push touching theme/pilot* or headless/ while Drone View 5's own browser run is going (it would cancel it); the pointer move is pushed by about 03:38Z, before the 03:41Z nightly build holds the deploy lane.

## 02:12Z 7 Dec (GitHub clock): train 4c deployed as a PREVIEW (cosmic a3a7650, pushed 01:46:39Z), by Z3
- Deploy: explore-code run 47731214870, full build: plan 01:46:45, build 01:46:54-02:05:38, deploy 02:05:41-02:05:56, preview-check 02:05:59-02:07:51, all success. Build log: "drone_fast estate: a3a7650 2026-12-07T01:49:28Z run 47731214870"; "drone_fast stamp: Drone View a3a7650 on estate a3a7650 (consistent)"; "drone_fast publish: generation 202612070149-a3a7650 published; live 202612070045-05bac4e (preview 202612070149-a3a7650); 3 generations; chain continued".
- Preview link: https://code.globalgrid2050.com/explore-code/pilot-202612070149-a3a7650/ (taken from the run log; NOT read from the served site: WebFetch was refused at 02:09Z, PROVENANCE_REQUIRED, nobody to approve; verbatim in /tmp/vk/build/Z3/FOR-COORD).
- Preview check (GitHub job 146347322967, phone 390x844 with touch, on the deployed preview link): "drone_preview: 202612070149-a3a7650 chromium_mobile: pass" and "webkit: pass".
- drone-view-browser on a3a7650 (run 47731214873): failure, 75 failing tests (4b's run 47729649772 on 4ba6e44: 69). New against 4b: test_pilot_tiles::test_browser_arrival_prefetch_fallback_cull_cache and ::test_browser_tiles_heal in both engines (B06's new suite; it passed on this machine with the offline fallback); webkit test_pilot_lines3d::test_phone_cost_and_tower_cap; and three also seen on 05bac4e's run (chromium hwy_perf hyperjump_london_glasgow, webkit browser vicinity_query_contract_states, webkit legibility labels_thin_out_when_high). This run is the 4c baseline for Drone View 5 (ruling above). Per-test diff: /tmp/vk/build/Z3/dvb-4c-vs-4b.txt.
- Live unchanged: the pointer names 202612070045-05bac4e (4b); 4c is not a live candidate (ruling about 01:55Z).
- Way back: nothing live to undo. Code: scratch/z3-rollback-4c 8604bab (one commit, tree = 4ba6e44, fast-forward from a3a7650; 4ba6e44's tree was guard-green at 01:30Z), not pushed.
Verdict: 4c is published as a preview at its own link; live is still 4b.

## 02:24Z 7 Dec (GitHub clock): Drone View 5 push started as a PREVIEW (cosmic 3573627..4b7528d), by Z3 as WP01. Way back written first
- Head 4b7528d = I3's slice 6a0a960 (PUSH-DV5) with main 3573627 merged in (no workflow change of its own; pointer files identical to main). Coordinator ruling (about 02:20Z): 6a0a960 accepted as a preview; its one browser red (N4's short-pool pylons rule with ART-1) is inherited from 4c and named; test_no_lidar_in_flight is a named stale test.
- Live does not change: the pointer still names 202612070045-05bac4e (4b). Drone View 5 is published at its own link only, until the four green conditions (ruling above, 02:15Z) hold and the pointer commit is pushed (by about 03:38Z).
- Way back: while a preview, nothing live to undo. Code: scratch/z3-rollback-dv5 f42310e, one commit whose tree equals 3573627 (guard-green 02:21Z), a fast-forward from 4b7528d, pushed by the holder. After a pointer move: drone_seal.py rollback, then state --write, commit pilot-live.json and pilot-state.md alone (back to 202612070045-05bac4e).
- Manifest: trains/5.md (I3's candidate; Z3 adds the push, the pointer and the read-back).

## 02:21Z 7 Dec: workflows on main
- cosmic main a3a7650..3573627 by the coordinator as WP01: IG5's drone-view-browser (failures in the job log, Pillow and numpy, walk previews, live imagery check, satellite-column sheet; no timer trigger), LIDAR-1's explore-code unpack of the lidar-tr06 release into lidar/, IG6-log (preview-check prints the manifest and check record; pointer_from_log.py). Guard GREEN after two refusals on CVAA self-terminating-loops (6c4c307 at 01:55:21Z, 6bfcb50 at 02:14:48Z). Way back: git revert a3a7650..3573627.

## About 02:35Z 7 Dec: first real-satellite proof (Chromium on GitHub, 390x844)
- Run 47735084857, job 146353432861 (and run 47735034063's sheet, chromium-mobile): "sheet:live PASSED cells=12 ok=12 esri_tiles=163 failed=0 page_errors=0"; "sheet:4c PASSED cells=12 ok=12 esri_tiles=211 failed=0 page_errors=0"; every cell's credit begins "Imagery: Esri, Maxar, Earthstar Geographics". Proven in Chrome's engine at phone size, not on an iPhone.
- WebKit: every WebKit job in run 47735034063 failed before WebKit started (a stale Playwright cache from ubuntu-26.04: libicudata.so.78). The cache API is refused through this proxy, so the fix is in the workflow: cache keys name the runner image (9f1d886, pushed with Drone View 5). Drone View 5's WebKit reds are judged on their own, with no fixed-rig WebKit baseline; B06's two tile tests are judged on their own too.
- The Drone View 5 push was held (Z3's 4b7528d stopped in the guard) so as not to cancel baseline run 47735034063; it goes as 9f1d886 when that run completes.

## 02:39Z 7 Dec: Drone View 5 pushed as a PREVIEW
- cosmic main 3573627..9f1d886 by the coordinator as WP01: I3's frozen slice 6a0a960 (merged with main by Z3 as 4b7528d) plus drone-view-browser cache keys naming the runner image (the WebKit fix). The pointer stays on 202612070045-05bac4e until all four green conditions hold. Way back: git revert 3573627..9f1d886.
- TF8 (headless canvas, 20 dark-view poses): Drone View 5 with the Pylons row off draws exactly what live 05bac4e draws; with it on, 17 of 20 differ. HUD, notes and credit not compared; no picture yet. Wording for the manifest and MORNING.md: "the same drawing as live with Pylons off; not yet shown in a picture".

## 02:41Z 7 Dec (GitHub clock): Drone View 5 on main as a PREVIEW candidate: cosmic 3573627..9f1d886, pushed by the coordinator (workflow file inside), recorded by Z3
- 9f1d886 = Z3's 4b7528d (I3's slice 6a0a960 + main 3573627) + drone-view-browser cache keys naming the runner image (the WebKit launch fault, libicudata.so.78). Z3's own pushes of 4b7528d were stopped (02:26Z by the coordinator, 02:35Z by Z3 on the change of plan); nothing went out from Z3.
- Green condition 2 holds: the guard on 9f1d886: "ci.sh GREEN: 0 broken, 16 expected, 1 not run; 208.6 s; tree 9f1d886" (headless pylons 39 checks, LINE_POINTS/PYLONS_FP set) and "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)".
- Runs: explore-code 47737099758 (full build, queued behind 3573627's 47735034056), drone-view-browser 47737099757 (Drone View 5's own run; nothing touching theme/pilot* is pushed until it ends).
- Baselines for condition 4: Chromium against 47735034063 (4c tree on the fixed rig: 20 failing Chromium tests; WebKit failed at launch there); WebKit judged on its own, with the old-rig 4c run 47731214873 as a reference (coordinator).
- Live unchanged: the pointer names 202612070045-05bac4e (4b). Way back for the code: one commit whose tree equals 3573627 (cf. scratch/z3-rollback-dv5 f42310e for 4b7528d).

## About 02:50Z 7 Dec
- Merged: drone-view #4 (9ec9dba0, LiDAR importer accepts probe.json and sources), data-grid-gb #20 (f495e09e, lidar-substations Source Cooperative source for England), data-grid-gb #19 (be6e1a0a, site-imagery fix). Way back for each: git revert -m 1 <merge>.
- Grid Explorer 202612070054 is served: globalgrid2050 "Deploy GlobalGrid2050 Pages" run 47733793445 on 1c917b24 has build and deploy success; its overall red is the "Agent8 V9.22 acceptance" job, red on every deploy since 11:17Z yesterday (before tonight). The Walk here switch goes in the next slice (I5), not in Drone View 5.
- Ruling: TF2-2 may re-pin A7's K05 stroke counts (more strokes = lines on their mapped route within about 1 px, not 7 to 10 px off), with TF2's offset test as the companion in the same commit and PF1's budget kept.
- WebFetch now needs the owner's approval for everyone (a prompt went unanswered); read-backs use the GitHub API and run logs instead.

## 03:05Z 7 Dec (GitHub clock): Drone View 5 published as a PREVIEW: generation 202612070246-a6ce9a7, by Z3 (from the run logs; WebFetch is refused tonight)
- An outside push, a6ce9a7 (explore-code.yml +8 lines, Kuiper search-console verification, not through the swarm's guard), replaced Drone View 5's pending run 47737099758 (cancelled 02:42:25Z). Its run 47737402704 built the same Drone View tree as 9f1d886: build log "drone_fast estate: a6ce9a7 2026-12-07T02:46:36Z run 47737402704", "drone_fast publish: generation 202612070246-a6ce9a7 published; live 202612070045-05bac4e (preview 202612070246-a6ce9a7); 5 generations; chain continued". Deploy success 02:59:48Z.
- Preview link: https://code.globalgrid2050.com/explore-code/pilot-202612070246-a6ce9a7/ (from the run log).
- Condition 1 HOLDS: build and deploy success; preview check (job 146366526054, 390x844 touch, on the deployed preview): "drone_preview: 202612070246-a6ce9a7 chromium_mobile: pass" and "webkit: pass", seal ok in both. Evidence lines in the log: manifest SHA-256 830407ed90646400bdbce620c7513b3a55b4f0c69dcc470c5753a2f3c2de0695 (shell 863dadc67001c95d, 58 modules), check record saw that manifest (pointer_from_log.py: SHA-256 checked).
- Condition 2 HOLDS: guard on 9f1d886 GREEN with cvaa; Z3's ci.sh on a6ce9a7 (priority 1, pylon data set): "ci.sh GREEN: 0 broken, 16 expected, 1 not run; 244.4 s" and "ci.sh with cvaa: GREEN".
- Condition 3 HOLDS (Drone View 5's own run 47737099757, IG5-SHEET lines; the PNG cannot be opened here): 9f1d886 in Chromium 12/12 cells ok, 207 Esri tiles, 0 failed, 0 page errors, credit names Esri, no black cell (dark share at most 0.137); WebKit the same, 12/12, 207 tiles. Live 4b 12/12 in both engines.
- Condition 4 DOES NOT HOLD as it stands: 3 new Chromium reds against the 4c fixed-rig baseline 47735034063: test_pilot_browser::test_contract_surface_and_modules_registered, ::test_module_smoke[ground], ::test_module_smoke[walkhere] (the new lazily loaded modules pilot-ground.js and pilot-walkhere.js are not registered when the test reads the list at load). WebKit, judged on its own (reference: old-rig 4c run 47731214873): the same three, plus test_pilot_lines3d::test_one_clean_route_no_visual_claim and ::test_tower_rise_only_with_motion_and_only_when_seen (towers 0 in WebKit), test_pilot_fuse_page::test_lands_by_a_gridatlas_form_link_and_back_returns_to_the_map (tap on #go timed out), test_pilot_lidar::test_slow_4g_ring_time_and_bandwidth_estimate (CDP is Chromium-only: rig), test_highway_rules h13 (also red in the Chromium baseline: rig). Also found: tools/explore/ci/test_drone_seal.py::test_every_core_and_module_tag_is_sealed_with_the_manifest_digest red since 4c (passes on 4ba6e44, fails on a3a7650: it expects a script tag for the lazily loaded pilot-pylons.js; not run by ci.sh); inherited from 4c, owner GV1/B14.
- The pointer commit is made and checked locally (drone_seal gate: pass; state --check: matches), NOT pushed. Pointer rule: it waits for a coordinator ruling in this log naming these reds. Without one, live stays on 202612070045-05bac4e (4b), as the 01:55Z ruling says.

## 03:10Z 7 Dec: POINTER RULING for Drone View 5 (coordinator)
Generation 202612070246-a6ce9a7 (explore-code run 47737402704; it carries Drone View 5 from 9f1d886 plus the owner's own 02:42Z commit a6ce9a7, a Search Console line in explore-code.yml that does not touch Drone View). Preview check passed in both engines.
Conditions 1 to 3 hold: build and preview check pass; ci.sh with cvaa GREEN (I3 on 6a0a960, the guard on 9f1d886); real-satellite sheet run 47739367293: 72 of 72 cells ok for Drone View 5, 4c and live, Esri tiles counted, no black cell, no page error (Chromium and WebKit, 390x844).
Condition 4, the new reds, ruled one by one (judged on sheet run 47739367293 and IG5's DV5-DIFF.md):
- Chromium, 3 new: test_pilot_browser's contract surface, module_smoke[ground] and module_smoke[walkhere] expect every pilot-*.js registered at page load; Drone View 5's two new modules load later by design (pilot-ground.js above 9,000 m, pilot-walkhere.js after 3 s, to keep the first-load budget). Not a page fault. Accepted; the test is to learn the lazy contract (check each lazy module loads when its trigger fires), not be loosened. Owners: TF1, GE1 and the test's owner, in the next slice.
- WebKit lines3d "towers 0" (one_clean_route, tower_rise new; test_phone_cost_and_tower_cap already red on old-rig 4c): pylons may not stand in Safari's engine. Live 4b draws no pylons in either engine, so this is not worse than live. Accepted for tonight and flagged to the owner: pylons on an iPhone are unproven. Next slice: find the cause.
- WebKit fuse_page tap timeout (new suite, A5): WebKit timing flips in 7 suites tonight; A5's arrival passes in Chromium. Accepted, flagged.
Ruling: the pointer may move to 202612070246-a6ce9a7. Way back: git revert the pointer commit (fast deploy, about a minute).

## 03:09Z 7 Dec (GitHub clock): Drone View 5 pointer push started (cosmic a6ce9a7..5e6c11a), by Z3 as WP01, on the coordinator's 03:10Z ruling. Way back written first
- 5e6c11a changes tools/explore/theme/pilot-live.json and pilot-state.md only: generation 202612070246-a6ce9a7 (manifest 830407ed90646400bdbce620c7513b3a55b4f0c69dcc470c5753a2f3c2de0695, shell 863dadc67001c95d, 58 modules), previous_generation 202612070045-05bac4e, checks for both generations. Made with pointer_from_log.py from preview-check job 146366526054, then drone_seal.py live and state --write; drone_seal gate: pass.
- Way back: python3 tools/explore/ci/drone_seal.py rollback && python3 tools/explore/ci/drone_seal.py state --write, commit the two files alone, push as the holder (fast path, about a minute); or git revert 5e6c11a. 4b's generation 202612070045-05bac4e stays published and checked.
- Read-back to follow (run log: the fast deploy's pointer gate and "live 202612070246-a6ce9a7"; IG5's live check on the next drone-view-browser run reads the served build.json).

## 03:12Z 7 Dec: DRONE VIEW 5 LIVE BY POINTER
- cosmic main a6ce9a7..5e6c11a by Z3 as WP01: pilot-live.json names generation 202612070246-a6ce9a7 (Drone View 5) as live; previous 202612070045-05bac4e (train 4b). Made from the preview-check job log (run 47737402704, job 146366526054) with pointer_from_log.py; drone_seal gate pass; state check matches. Deploy: explore-code run 47740773785.
- Way back: git revert 5e6c11a (fast deploy, about a minute), or the drone-view-rollback workflow once its App token exists.
- About 03:17Z the server restarted and stopped every agent; 14 were resumed from their saved work.

## About 03:20Z 7 Dec
- globalgrid2050 #259 merged (ed931ebb): Grid Explorer candidate 202612070220, walk mode round two (TF4, TF7 and WALK-2 fixes); latest/ and the homepage unchanged. Way back: git revert -m 1 ed931ebb.
- data-grid-gb #21 merged (309b4c4a): site-imagery views follow-up. Way back: git revert -m 1 309b4c4a.
- SAT-1 pilot (run 47737902154): Little Crow (repd-6557) newest clear Sentinel-2 scene 3 Dec 2026 (box cloud 0.1%), newer than the Esri basemap (captured 13 Jun 2025); Cleve Hill (repd-6502) newest clear 23 Nov 2026 (box cloud 1.7%), newer than Esri (29 Mar 2025). Change pictures against a year earlier made. Artifact on the Actions page (11.2 MB); digests in Neural evidence/SAT-1/.

## 03:18Z 7 Dec (GitHub clock): DRONE VIEW 5 IS LIVE by the pointer (cosmic a6ce9a7..5e6c11a, pushed 03:12:31Z by Z3 as WP01), read back from the GitHub run logs
- Push: guard "ci.sh GREEN: 0 broken, 16 expected, 1 not run; 150.4 s; tree 5e6c11a" and "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)" (priority 1, pylon data set). Two files only (pilot-live.json, pilot-state.md).
- Deploy: explore-code run 47740773785, FAST path: plan 03:12:35-42, fast 03:13:10-39, build skipped, deploy success 03:13:57Z. Fast job log: "drone_fast classify: fast: only Drone View files changed since the last full build a6ce9a7 (2 file(s))"; "drone_fast publish: generation 202612070313-5e6c11a published; live 202612070246-a6ce9a7 (preview 202612070313-5e6c11a); 6 generations; chain continued". publish runs drone_seal's pointer gate before it serves anything (it refuses on any digest difference), and pilot/ is a copy of the live generation: so pilot/ serves 202612070246-a6ce9a7.
- Preview check of the new preview 202612070313-5e6c11a (job 146371723549): chromium_mobile pass, webkit pass.
- Served read-back: WebFetch is refused tonight (FOR-COORD 02:10Z). The pointer commit's own browser run 47740773735 read live build.json at 03:12Z, before the deploy finished (it still says 05bac4e); a live check was dispatched at 03:17:32Z (drone-view-browser run 47741365844, what=walk) to read the served build.json after the deploy; result to follow here.
- Live: https://code.globalgrid2050.com/explore-code/pilot/ = generation 202612070246-a6ce9a7 (Drone View 5). Previous: 202612070045-05bac4e (4b), still published, and the rollback target.
- Way back: python3 tools/explore/ci/drone_seal.py rollback && python3 tools/explore/ci/drone_seal.py state --write, commit the two files alone and push as the holder (fast path, about a minute); or git revert 5e6c11a.
- Flagged to the owner (coordinator ruling 03:10Z): pylons on an iPhone are unproven (WebKit lines3d "towers 0" in three tests); the fuse_page GridAtlas round trip timed out once in WebKit; the lazy-module contract test is to learn pilot-ground.js and pilot-walkhere.js.
- 03:19Z served read-back (drone-view-browser run 47741365844, dispatched by Z3 at 03:17:32Z with what=walk; GitHub's runners, 390x844 touch, real network): the live page https://code.globalgrid2050.com/explore-code/pilot/ serves build.json "sha=a6ce9a739a184d70d378fa8ceec50c76c4462a72 built=2026-12-07T02:46:36Z release=full" (= generation 202612070246-a6ce9a7) in both engines; "IG5-DV chromium-mobile live:pilot PASSED esri_tiles=76 failed=0", "IG5-DV webkit live:pilot PASSED esri_tiles=64 failed=0"; credit names Esri, no "Imagery offline", picture not black, no page errors. Verdict: Drone View 5 is live and read back. (walk webkit, Grid Explorer's own page, failed as before.)

## About 03:25Z 7 Dec: a refused push held for the owner
- DATA-1 (TF2): drone-view branch data-1/search-plane-20261207 d6248fa (4.8 MB Parquet, a manifest per dataset, a DuckDB query module, 16 tests, size guard green) was refused at push by this session's permission check ("Unsanctioned Communication", 02:16Z). The coordinator will not push it on the lane's behalf. It waits for the owner's decision; bundle at /tmp/vk/build/DATA1/data-1-search-plane.bundle, PR body at /tmp/vk/build/DATA1/PR-BODY.md. Listed in MORNING.md.

## About 03:30Z 7 Dec: the owner said "Push it" (03:26Z)
- The coordinator pushed the DATA-1 branch to Ventusltd/drone-view on the owner's own request in chat, opened PR #7, merged main into it (a .gitignore conflict, both sets kept), checks green (size-guard, tests), merged with a merge commit. Search plane: 4.8 MB ZSTD Parquet in 93 files (substations by voltage class, lines by voltage, REPD, places), a manifest per dataset, a DuckDB-WASM query module, 16 tests, size guard. Way back: git revert -m 1 <PR 7 merge>.

## 03:35Z 7 Dec: correction to the iPhone pylons flag (H3 pass 7)
The 03:10Z flag was stronger than the evidence. In Drone View 5's own run, WebKit's pylon suite reports "1 failed, 17 passed, 4 skipped"; its one failure is the named short-pool rule, and that check's own record in Safari's engine reads towers 18, standing 21 (job 146359670137, test_pilot_pylons.py:972). The lines3d "towers 0" tests check the older plain markers with the pylon layer switched off. Drone View 5's opening view passed in Safari's engine after the move (run 47741365844: 64 Esri tiles, no page errors). Corrected wording: "Pylons draw in Safari's engine in GitHub's phone-size tests; not yet seen on a real iPhone; two older marker tests found none there, cause not yet known."
- No cosmic push until the 03:41Z scheduled full build ends (about 04:01Z); its publish must name 202612070246-a6ce9a7 as live. Way back if not: git revert 5e6c11a.

## 04:03Z 7 Dec (GitHub clock): read-back after 04:00Z, by Z3: Drone View 5 is live
- drone-view-browser run 47746301105 (dispatched 04:01Z, what=walk; GitHub's runners, 390x844 touch): https://code.globalgrid2050.com/explore-code/pilot/ serves build.json "sha=a6ce9a739a184d70d378fa8ceec50c76c4462a72 built=2026-12-07T02:46:36Z release=full" (generation 202612070246-a6ce9a7) in Chromium and WebKit; "live:pilot PASSED" with 76 and 64 Esri tiles, 0 failed, credit names Esri, picture not black.
- The 03:41Z scheduled explore-code build had not started by 04:03Z (the last two scheduled runs began at 12:34Z, about 9 h late). When it runs, the pointer keeps pilot/ on 202612070246-a6ce9a7; its publish line should read "live 202612070246-a6ce9a7". Open: read it back then.
- Homepage: globalgrid2050-homepage ae1ee75 (Drone View 5 listed and promoted; each release at its own generation address); site pin PR Ventusltd/globalgrid2050#260 (restore point homepage_v180; checks green; mergeable), waiting for the coordinator; #257 closed as superseded.

## About 09:20Z 7 Dec (owner back)
- Merged with merge commits: drone-view #5 (29ffc904, TR06 measured-ground tiles), data-grid-gb #22 (1712583b, first LiDAR substation generation), drone-view #6 (8c4b3f8c, substation importer), data-grid-gb #23 (15fea654, fence rule), data-grid-gb #24 (ad65a33b, Wayback capture dates), globalgrid2050 #260 (7777aabd, homepage lists Drone View 5, each release at its own address; restore point homepage_v180), drone-view #8 (search page; the owner asked to push and merge it). Way back for each: git revert -m 1 <merge>.
- Waiting: I5's next slice train/dv5b-pre d027a44 (layers panel, SHELL-1a/b/c, Walk here to 202612070220, lines on their mapped route, PF1, lazy-module test) needs two rulings (SHELL-1c 84a4110 in or out; one visible Pylons row) and a shell-change record before its pointer move. ENGINE-1-D7 ec6ded9 needs identity pictures. The scheduled full rebuild runs around 12:34Z, not 03:41Z; read it back.

## 09:30Z 7 Dec: owner acceptance
- Owner ACCEPT 202612062355 (GridAtlas live generation, his V9.216 with the 3D button), given in chat at 09:28Z. Recorded on GridAtlas #176.

## 09:41Z 7 Dec (machine clock): Drone View 6 push started as a PREVIEW (cosmic 5e6c11a..25f97a2), by V2-INT as WP01 (order VR-2). Way back written first
- Head 25f97a2 = I5's train/dv5b-pre d027a44 (SW/trains/5b.md: PF1, SHELL-1a/b/c, WALK-2's Walk here to Grid Explorer 202612070220, TF2-4 lines on their mapped route, TF15's layers panel, TF20-5, the lazy-module contract test) + one commit by V2-INT on the coordinator's two rulings: SHELL-1c 84a4110 stays in; one visible Pylons row, option (a): the layers panel's Pylons row carries `hidden` while ART-1's GRID Pylons row is on the page (still its proxy; headless test_layers_panel.mjs "42 checks passed", 2 new, the new one fails on d027a44's module; test_pylons_row 5; test_model_labels 9 + 6 xfail; IG4's dark look 15).
- No workflow file (zero diff under .github against main 5e6c11a); pilot-live.json and pilot-state.md byte-identical to main (drone_seal state --check: matches). Live does not change: the pointer still names 202612070246-a6ce9a7 (Drone View 5).
- Way back: while a preview, nothing live to undo. Code: scratch/v2int-rollback-dv6 4154c78 (one commit, tree = 5e6c11a, a fast-forward from 25f97a2), pushed ff by the holder. If the pointer later moves to Drone View 6: python3 tools/explore/ci/drone_seal.py rollback && python3 tools/explore/ci/drone_seal.py state --write, commit the two files alone and push ff (fast path; with SHELL-1c in, the rollback writes its own record, kind "rollback"); or git revert the pointer commit.
- Expected: the guard's ci.sh at priority 1 with LINE_POINTS and PYLONS_FP, then a FULL explore-code build (files outside the fast set) with preview-check, and drone-view-browser on the push (its own satellite sheet). Read-back to follow here. Manifest: trains/6.md.

## 09:44Z 7 Dec: Drone View 6 on main as a PREVIEW (cosmic 5e6c11a..25f97a2, pushed 09:44:19Z by V2-INT as WP01)
- Guard: "ci.sh GREEN: 0 broken, 15 expected, 1 not run; no browser process seen; 224.4 s; tree 25f97a28920811fa577275cf8302246adf62a56e" and "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)" (CI_PRIORITY=1, LINE_POINTS and PYLONS_FP set; /tmp/vk/build/ci-push/25f97a2.out). Green condition 2 holds.
- Runs: explore-code 47793019478 (full build, then deploy and preview-check), drone-view-browser 47793019457 (Drone View 6's own run, push event: its suites in Chromium and WebKit and its satellite sheet). A dispatched drone-view-browser 47793134039 on 25f97a2 (09:45:04Z) is someone else's; dispatch runs on main share one concurrency group and cancel each other, push runs do not.
- Live unchanged: the pointer names 202612070246-a6ce9a7 (Drone View 5). Way back as in the 09:41Z section (scratch/v2int-rollback-dv6 4154c78).

## 10:03Z 7 Dec: Drone View 6 published as a PREVIEW: generation 202612070947-25f97a2, by V2-INT (from the run logs). Pointer NOT moved: one new red waits for a ruling
- Build: explore-code run 47793019478, full build 09:45:09-10:00:17Z, deploy success 10:00:37Z. Build log: "drone_fast estate: 25f97a2 2026-12-07T09:47:29Z run 47793019478"; "drone_fast stamp: Drone View 25f97a2 on estate 25f97a2 (consistent)"; "drone_fast publish: generation 202612070947-25f97a2 published; live 202612070246-a6ce9a7 (preview 202612070947-25f97a2); 7 generations; chain continued".
- Preview link: https://code.globalgrid2050.com/explore-code/pilot-202612070947-25f97a2/ (from the run log).
- Condition 1 HOLDS: preview-check job 146548954290 (10:00:40-10:02:33Z, 390x844 touch, on the deployed preview link): "drone_preview: 202612070947-25f97a2 chromium_mobile: pass" and "webkit: pass", seal ok in both, shell 8d63060c62111fa9 (SHELL-2's predicted id). Evidence lines: manifest SHA-256 bc46845ecbfd598bdc59818399110063c401ab63588179210e9aa5a00b3dc8b3 (59 cartridges); pointer_from_log.py: "SHA-256 checked; the check saw this manifest".
- Condition 2 HOLDS: the guard on 25f97a2 (09:44Z section): ci.sh GREEN, 0 broken, 15 expected, 1 not run; cvaa GREEN.
- Condition 3 HOLDS by the logs (Drone View 6's own run 47793019457; the PNGs are artifacts this sandbox cannot download): sheet job 146539853957 "IG5-DV chromium-mobile sheet:this PASSED cells=12 ok=12 esri_tiles=207 failed=0 page_errors=0 sha=25f97a2..."; job 146539853697 "IG5-DV webkit sheet:this PASSED cells=12 ok=12 esri_tiles=207 failed=0 page_errors=0"; every cell's credit begins "Imagery: Esri, Maxar, Earthstar Geographics"; dark share at most 0.137 (no black cell). Live (a6ce9a7) the same in both engines, cell for cell (same tile counts and dark shares). "this" is 25f97a2 built in the runner with its own inject.py, not the deployed link; a gen: sheet of the preview link has not been run.
- Condition 4 DOES NOT HOLD as it stands. IG5's dvb_diff.py, run 47793019457 against both runs of the identical Drone View 5 tree (47740773735 on 5e6c11a and 47737099757 on 9f1d886; V2-QA's diff against 47737099757 agrees): Chromium inherited 21, NEW 1, gone 3; WebKit inherited 38 (against 5e6c11a's run), NEW 0, gone 5 (the 3 WebKit "new" against 9f1d886 alone are red in 5e6c11a's run: vicinity, legibility declutter, lines3d beacons; V2-QA's noise floor calls them timing flippers).
  - NEW, Chromium: test_pilot_hwy_perf.py::test_hyperjump_london_glasgow: "AssertionError: gated loads started during the jump: ['https://raw.githubusercontent.com/Ventusltd/data-grid-gb/2502549fed826106c70865047a540a170dd68919/ukpn-secondary/ukpn-secondary-site-transformers.zip']" (job 146539853852; failed in the suite and again alone, so not FLAKY). History of the same test in Chromium: red on 4b's run (05bac4e) and on 4c's old-rig run 47731214873, FLAKY (failed, then passed alone) on 4c's fixed-rig run 47735034063, green in both Drone View 5 runs. pilot-ukpn.js is unchanged by the slice; pilot-budget.js changes only endFrame (PF1), not allow() or the jump tracking.
  - Gone (now passing): the lazy-module contract (contract surface, module_smoke[ground], [walkhere]) in both engines, as I5's test fix intended; WebKit test_phone_cost_and_tower_cap and the live picture-not-black flip.
- The pointer commit is made and checked locally, NOT pushed: ptr/v2int-dv6 d507c6b (pilot-live.json and pilot-state.md only; from preview-check job 146548954290 with pointer_from_log.py, then drone_seal.py live with the SHELL-1a shell-change record, ruling by coordinator "SHELL-1a isolation boundary; owner addendum 65", then state --write; drone_seal gate: pass; state --check: matches; without the record drone_seal refused, as designed). Pointer rule: it waits for a coordinator ruling naming the hyperjump red (FOR-COORD). Without one, live stays on 202612070246-a6ce9a7 (Drone View 5).

## 10:51Z coordinator ruling: Drone View 6 (generation 202612070947-25f97a2), condition 4

The one new red is Chromium test_pilot_hwy_perf.py::test_hyperjump_london_glasgow: "gated loads started during the jump: [...ukpn-secondary-site-transformers.zip]", in push run 47793019457.
- Ruled an inherited intermittent, not a DV6 regression.
- Evidence: the same message was FLAKY on the 4c baseline 47735034063 and red on 4b's run; it passed on the same DV6 tree in run 47798345840; DV6 doesn't touch pilot-ukpn.js or the budget's gate.
- The red is assigned to VEH-1, since loading during fast national travel is its domain. It doesn't block.
- Conditions 1 to 3 hold, and V2-QA's advice is GREEN.

Pointer: held for one owner answer, under addendum 75 (the overhead lines are protected).
- V2-INT's FLAG 1: TF2-4 (pilot-grid.js, pilot-zoomout.js) changes line geometry from 2.5 km up. Lines are kept within 15 m of their mapped route; before, the 450 m copy was up to 154 m off. From 25 km up the simplification goes from 7-10 px to 0.8 px. Below 2.5 km nothing changes: pilot-pylons.js, pilot-lines3d.js, pilot-dark.js, pilot-darkfx.js and pilot-highway.js are byte-identical, and the 233 m, 500 m and 2,500 m sheet cells match live.
- The coordinator recommends shipping it, but asked the owner first because of addendum 75. On his yes, V2-INT pushes ptr/v2int-dv6 d507c6b with the SHELL-1a record.
- FLAG 2, V2-D's dark navigator joins, is what the owner asked for (addendum 68 item 5). It is accepted for its own slice.
- IG5's workflow change waits until after the pointer move, so a full build doesn't queue ahead of it in "pages".

## 11:18Z coordinator ruling: V2-S2's site-imagery index read against V2-S3's quiet-before-opt-in check (TRAIN's question)

V2-S2 869d8aa reads site-imagery/index.json once its module loads below 20 km. V2-S3's test_flood_views.mjs:165 forbids any site-imagery or EA request before the panel opens or a view is switched on.

Ruling: a bounded change to the test's scope (option b, with limits):
- Exactly one same-origin GET of site-imagery/index.json is allowed per page, only below 20 km, at most 16 KB. Its only use is to offer dated views on arrival at a site box (SAT-1's 'site conditions on arrival').
- Still forbidden before opt-in: any EA host request, and any imagery, flood or radar product or tile.
- Reason: the on-arrival offer can't know where the boxes are without the index, and a small same-origin file costs nearly nothing. The third-party EA host and every heavy file stay behind opt-in.
- V2-S2 makes the change in V2-S3's check as its own commit naming this ruling. It also adds a guard test of its index read: once only, same origin, below 20 km, size limit, and a failed read shows 'not published' without an error.
- TRAIN restacks on V2-S2's new head once CIQ is green. Until then DV7 step 1 keeps 9c6089b (option c).

## 11:24Z coordinator rulings on DATA's hand-back (pkgs/DATA/MERGE-ME.md)

1. drone-view #12, which sets imagery/current.json to 202612070325-47741748570 with six caveat views: HOLD. It merges only after a preview of V2-S2 and V2-S3 shows the dated and flood views with their on-screen caveats, read back on GitHub's Chromium and WebKit runners.
2. drone-view #11, V2-L3's lidar-import of 202612070303-47738562099: HOLD for a re-cut without mesh.glb.
   - Drone View draws on a 2D canvas from the height and ground rasters. The meshes are unused here and take most of the 5 MB five-site allowance.
   - History is never rewritten, so bytes committed to drone-view stay forever.
   - The meshes stay in data-grid-gb. The drone-view manifest names each omitted file with its SHA-256 and says where it lives.
   - V2-L3 re-cuts it, either with an importer option or a filter, keeping the size guard green.
3. DATA's explore-code site-imagery unpack patch (pkgs/DATA/0001-...): the coordinator pushes it after the DV6 pointer move, once RELEASE and CIQ have confirmed CVAA is green and settled the 4 MiB scan budget edge. The patch pushes pilot-inspect.js:215 out of CVAA's scan, so RELEASE either raises the scan budget openly or proves nothing important drops out. No silent loss of coverage.

## 11:36Z coordinator ruling: Drone View 6 ships without TF2-4 for now

The owner hasn't answered the TF2-4 question in 45 minutes, so V2-INT pushes train/dv6-no-tf24 ca69327 as a preview. It is 25f97a2 with TF2-4's merge reverted, so pilot-grid.js and pilot-zoomout.js are byte-identical to live and the overhead lines are unchanged (addendum 75). ci.sh and CVAA were GREEN on it at 10:58Z.
- TF2-4 is held, not withdrawn: it was never live. If the owner says yes, it returns as its own small slice (a revert of the revert).
- Disclosed: PF1's governor change stays in. It changes only when quality steps up (frames must also come 45 a second or faster); steps down are unchanged. It is a frame-pacing change, not a change to the line code.
- Then the chain rebases onto ca69327: V2-G with V2-L1 (the live relief offset fix), then JOY-1, then V2-D. Each is its own preview, and each pointer moves on green with a recorded ruling.
- Way back first, as always. Mind the 12:34Z full rebuild, which holds pages from about 12:15Z to 12:55Z.

## 11:39Z 7 Dec: Drone View 6 without TF2-4 push started as a PREVIEW (cosmic 25f97a2..ca69327), by V2-INT as WP01, on the coordinator's 11:36Z ruling. Way back written first
- ca69327 = 25f97a2 + one revert of the TF2-4 merge 4b1770a: pilot-grid.js and pilot-zoomout.js byte-identical to live 5e6c11a, so the overhead lines draw exactly as live draws them (addendum 75); TF2-4's own two tests (headless/a7/test_lines_four_views.mjs, headless/journeys/placement.mjs) go with it. TF2-4 is HELD for the owner, not withdrawn: it was never live; on his yes it returns as its own small slice (a revert of the revert).
- Disclosed: PF1's governor change stays in, as a frame-pacing change: quality steps up only while frames also come 45 a second or faster; steps down unchanged; not a change to the line code.
- Everything else as Drone View 6 (trains/6.md): SHELL-1a/b/c (the same shell change 863dadc67001c95d -> 8d63060c62111fa9), WALK-2's Walk here 202612070220, TF15's layers panel with one visible Pylons row, TF20-5, the lazy-module test, PF1. No workflow file; pilot-live.json and pilot-state.md unchanged (live stays 202612070246-a6ce9a7).
- Gate before the push: ci.sh p2 on ca69327 "ci.sh GREEN: 0 broken, 15 expected, 1 not run; 256.0 s" and "ci.sh with cvaa: GREEN" (V2-INT, 10:58Z); the guard re-runs it at priority 1.
- Way back: while a preview, nothing live to undo. Code: scratch/v2int-rollback-notf24 4b4f5fe (one commit, tree = 25f97a2, a fast-forward from ca69327), or git revert ca69327; pushed ff by the holder. After a pointer move: drone_seal.py rollback && drone_seal.py state --write, the two files alone.
- Expected: a FULL explore-code build (headless/ files change), then preview-check; drone-view-browser on the push. Read-back to follow here. Manifest: trains/6.md (section "Without TF2-4").

## 11:51Z coordinator ruling R1: STV-1 links the dated See Through edition

STV-1's base is https://ventusltd.github.io/kuiper-belt/see-through/202611020012/, with #key=<k>&space=63340120796&sub=<name or placeholder>&view=3d. It does not use the moving see-through/ pointer.

Why:
- A key is a row number in one edition's table, so a later edition behind the pointer could renumber rows and quietly open the wrong substation.
- The dated address is frozen (the GridAtlas way, under the kuiper-belt-released-folder-frozen vaccine) and saves one redirect.
- It also fits the owner's addendum 74: leave See Through as it is.

When a new See Through edition is wanted, Drone View moves its base in a slice of its own, with the build-time fingerprint and identity test proving the rows still match. This is an engineering ruling, so it needs no owner question; OWNER-Q item (a) is closed by it.

## 11:52Z coordinator review: new external host environment.data.gov.uk (V2-S3's flood views, test_pilot_static.py hunk)

Accepted, on these conditions, which CIQ and QA-B check before V2-INT pushes:
- it is asked only after the visitor switches the EA warnings row on, and never before opt-in (V2-S3's quiet check);
- each warning shows its own time;
- when the EA doesn't answer, the row says that none is shown, with no error;
- no personal data or tracking parameters go in the request.
It is the only new third-party host in DV7 step 1.

## 11:56Z CIQ: the 11:52Z conditions on environment.data.gov.uk, checked in candidate train/dv7-s2s3-next 6e46335 (code and tests, read only)
- Before opt-in, no EA request: holds and is tested. The only runtime EA request is askLive (pilot-flood.js:268-282), called only while the EA warnings row is on (pilot-flood.js:297). EA_FMFP is a source and credit string, never fetched. Tests: test_flood_views.mjs:175 (nothing of site-imagery or the EA before the panel opens or a view is on), :188 (opening the panel away from a box: the index only), :333 (panel open at the box, warnings off: no EA request, in all three cases), and the offline case (nothing fetched).
- Each warning shows its own time: holds for a warning that carries timeRaised, and is tested for one warning (:340-342: "Flood alert, Swale estuary at Faversham (raised 11:15 UTC)", plus the read time on the row and on screen). Not tested: two or more warnings at once. Gap in code and test: a warning with no timeRaised gets no time of its own (pilot-flood.js:462, `w.raised ? ...`), and an unparseable one prints "(raised null)", because hhmm returns null.
- When the EA doesn't answer, the row says none is shown, with no error: holds and is tested for a failed request (:343-344, route fail: true: "the live service was not reached, so none is shown", Retry, nothing called live). t.done fails on any uncaught error, console.error line or unhandled rejection (check.mjs:25-26, pilot-headless.mjs:512-516). Not tested: a request that never answers (the harness has `never: true`, unused here). getJSON has no timeout (pilot-flood.js:129-135), so a hung read keeps the row at "reading the Environment Agency's real-time service", with no warning shown, until the browser gives up.
- No personal data or tracking: holds by code. The request is `.../flood-monitoring/id/floods?lat=<box centre>&long=<box centre>&dist=5` with credentials 'omit' (pilot-flood.js:131, :273). The test (:338) checks exactly one read whose URL ends `lat=51.33881&long=0.91393&dist=5`. The test pose sits on the box centre, though, so it cannot tell the box centre from the visitor's position.
- Verdict for V2-INT: conditions 1 and 4 are met, 3 is met for an error, and 2 is met for one timed warning. The untested cases (several warnings, a missing timeRaised, a hung read) are for the coordinator and QA-B to rule on; CIQ blocks nothing on them. not a vaccine: a reading of one feature's tests, a one-off

## 11:57Z 7 Dec: Drone View 6 without TF2-4 on main as a PREVIEW (cosmic 25f97a2..ca69327, pushed 11:54:20Z by V2-INT as WP01)
- Guard: "ci.sh GREEN: 0 broken, 15 expected, 1 not run; no browser process seen; 664.5 s; tree ca69327299e84717b4ffe6e9ed72d5428f17e1e7" and "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)" (CI_PRIORITY=1, LINE_POINTS and PYLONS_FP; /tmp/vk/build/ci-push/ca69327.out). Condition 2 holds.
- Runs: explore-code 47814675095 (full build, then deploy and preview-check), drone-view-browser 47814675106 (its own push run). Live unchanged: the pointer names 202612070246-a6ce9a7 (Drone View 5). Way back as in the section before (scratch/v2int-rollback-notf24 4b4f5fe).
