# NEXT: VR-1, and Drone View 5 frozen by 03:00Z, published by 04:00Z (owner addendum 60)

Kept by H2 (what and how). Pass 9, 01:12Z by GitHub's clock. The machine clock equals GitHub's Date header (checked 00:45:33Z). The coordinator's stated times run about 10 minutes ahead of it, so **every deadline below is on GitHub's clock**.

## Pass 9 delta (01:12Z GitHub)
- **First sealed generation live**: explore-code 47724064287 on 05bac4e succeeded at 01:01Z. Z2 read pilot-generations.json at 01:06Z: one generation, 202612070045-05bac4e, digest 3c1b20c7..., no pointer file yet, no preview. Drone View content is unchanged (4b).
- **TR06 data exists now**: lidar-tr06 run 47726047913 succeeded at 01:05Z, and release `lidar-tr06` holds index.json (25 kB), tiles 19.0 MB, pmtiles, probe.json and sources.json. Left for Drone View 5: the unpack step in explore-code.yml (to the coordinator, a workflow change), the default-on gate, and the label "survey years vary". LIDAR-1 is on it.
- data-grid-gb rerun 47722099392: still in "Fetch and build (rule R5 pacing...)" 49 min after it started. Flag at 60 min.
- GE1 is active (no ledger notes for 54 min): cosmic wt/GE1 d252cba (01:11Z) "Walk here" sheet row; globalgrid2050 walk-fix build 202612070054 being written in wt/GE1-walk.
- TF1: pkg/TF1-ground bcc5a11 on 4c (test_ground 20/20), ci.sh p3 queued. TF20: GE1 walk patch (0 m counts as unknown until the DEM loads).
- 4c preview push: not yet (main still 05bac4e). I3's 4c head 62f03fb with GV1's integrity on lazy modules. Next: hand-over.

## Addendum 60: the deadline, worked backwards
Owner (00:35): "publish a designed frozen version in max 3-4 hours".
Coordinator: freeze 03:00Z; publish by 04:00Z as Drone View 5 (pointer move, read back, picture sheet, manifest, homepage listing).

| by (GitHub clock) | what | who |
|---|---|---|
| 01:00 | GV1 + IG6 deploy (explore-code 47724064287 on 05bac4e) ends; read back the first sealed generation and the pointer | I4, coordinator |
| 01:20 | 4c pushed as a preview generation (train/4c-pre 62f03fb holds main 05bac4e, ci.sh p2 running) | I3 hands over, coordinator pushes |
| 01:45 | 4c preview checked at 390x844 (TF1/TF3 did it on the branch), then the pointer moves to 4c = live | Z2, I4 |
| 02:15 | **cut-off for Drone View 5 packages: READY and ci.sh green.** Anything later waits for Drone View 6 | lanes, I3 |
| 02:15-02:45 | I3 assembles train/5-vr on 4c: pkg/ENGINE-1 (4 commits over 4c-pre), ENGINE-1-D7, TF1-2 ground, TF20 labels, TF2 placement fixes. ci.sh, browser gate, ART-1's matched-pose sheet: no cell worse than 4c | I3, ART-1, TF8 |
| 03:00 | **FREEZE**: trains/5.md manifest written; nothing else enters | I3, coordinator |
| 03:00-03:15 | push Drone View 5 as a preview generation; phone-size check on its own link (rule 8) | coordinator, TF15 |
| by 03:25 | pointer move to Drone View 5 (fast path), so its deploy ends **before the 03:41Z scheduled rebuild** | coordinator |
| 03:41-04:00 | the scheduled full rebuild runs. It must keep the pointer on Drone View 5 and its sealed bytes. Read back after it ends, with the picture sheet, LIVE-LOG and the homepage listing | I4, Z2 |
Way back at every step: pointer to the previous generation (GV1's rollback workflow); a revert as the second line.

## What Drone View 5 freezes at 03:00Z (NIGHT.md 00:55Z list, H1 pass 6, with the coordinator's additions at about 00:58Z)
| item | stream | owner | state now (00:59Z) | lands by |
|---|---|---|---|---|
| 4c pylons with ART-1's lattice and black-frame fix | A | I3, ART-1, coordinator | train/4c-pre 62f03fb holds main 05bac4e; preview push after the 05bac4e deploy | 4c live 01:45 |
| ENGINE-1 facade, only if its pictures are byte-identical | A | ART-1 | pkg/ENGINE-1 1db60d3 (grid-engine.mjs 0.1.2, TF15's layer hooks, addendum 62); identity test on v0 | READY 02:15 |
| TF1's offline ground (slate, haze, label), if passed | A | TF1 | pkg/TF1-2 on ART-1; rulings given | READY 02:15 |
| D7: only what is seen animates; 220 kV | A | D7 | READY, ci.sh GREEN at 00:41Z | in |
| Cleve Hill TR06 measured ground, on by default inside that 10 km square, labelled | B | LIDAR-1 | **code only, no data**: lidar-tr06 has 0 runs, cosmic has 0 releases, explore-code.yml unpacks no lidar/ (LIDAR-1 00:48Z; gh api 00:50Z). Needs a workflow run, a release, an unpack step and the default-on gate change. Label: see the review section | READY 02:30, if I3 takes it by 02:45 |
| LiDAR substation models | B | LIDAR-1 | only after a data-grid-gb build passes (rerun 47722099392 in progress). The morning note must not claim them before | not in Drone View 5 |
| "Walk here" link into Grid Explorer walk mode, same place and heading, with a way back | C | GE1 (TF7, TF4 under GE1) | GE1's fixed dated build if merged by 03:00, else 202612062324 with an honest note | READY 02:30, if I3 takes it by 02:45 |
| TF20: "not live" line on substation and line cards | owner order | TF20 | pkg/TF20 d760170 + pilot.js hunk | READY 02:15 |
| PO1: badges, streaks and praise out of Explore Code; chess untouched | owner order | PO1 | pkg/PO1 f452b16, READY | in |
| A5: GridAtlas arrives at the right height, and the way back | owner order | (A5, READY) | READY; was in-head on train/5-pre, **not on 4c**: I3 re-applies it on train/5-vr | in |
Named: homepage listing Z2; morning summary I4; TF4 works under GE1 on the walk build, not on 4c.

## ChatGPT's independent reviews (hourly; evidence, never authority)
| note | checked against code | adopted | declined or unverified |
|---|---|---|---|
| reviews/CHATGPT-LIDAR-1-LETTER-20261207.md | s1 DTM vs equipment: true. cosmic TR06 is EA LIDAR Composite DTM 1 m (tools/lidar/fetch_dtm.py:5). s2 five sites: the same five as school/LIDAR-1-STUDY.md item 6. s3 survey year: the composite is a mosaic of surveys and sources.json has no year. s4 receipts: sources.json has sha256 per file (fetch_dtm.py:12), and the credit is OGL v3 (pilot-lidar.js). s5 canvas: true. pilot.js:85 is getContext('2d'), with no WebGL in any pilot*.js, while the study plans a glTF mesh per site | s1: TR06 is labelled as ground, never as structures. s3: the label says the survey years (EA survey index) or "survey years vary (EA composite)", never an invented single year. s5: the engine takes rasters and height polygons, and glTF is an extra (sent to LIDAR-1 by ledger note edfe6cd, and to ART-1). s6: products and manifests in data-grid-gb as versioned releases, not 7-day artifacts (matches GRIDATLAS-WAY rule 3). s8: adopted as LIDAR-1's acceptance test | s4 "Grid Engine site-tile limits (R5)": the rule text is UNVERIFIED (ventus-grid-engine is not enabled for this session), but data-grid-gb run 47722099392 names the step "Fetch and build (rule R5 pacing...)", so the pipeline says it follows R5. Nothing declined. The letter carries no authority to deploy, merge or weaken a test. (H2's note to LIDAR-1 is stamped 01:05Z on the coordinator's clock; it was 00:58Z GitHub) |

## Streams now
- **Release**: live 7fde555 until the 05bac4e deploy ends. drone-view-browser 47724064266 running (WebKit run 2). WebKit stays unproven until it is green.
- **A (ENGINE-1)**: ART-1 has the facade, design note 0bd6bbd and its bench. D7's engine merge is 06d7a89. TF1-2 is ground, TF2 is placement (5 sites). FX1 has its pivot order: phone budget on the engine.
- **B (LiDAR)**: data-grid-gb #16 merged; rerun 47722099392 in progress. Still not written: the interface from LiDAR height to pylon and substation height, with the label. TF20 labels.
- **C (walk)**: GE1 resumed about 00:14Z on the walk study (dated build 202612062324). TF7 is on walk navigation. TF4 works under GE1 on the walk build. TF20 found "ground 0.0 m" when terrain is unknown in GE1's walk mode, and has a patch ready.

## Stuck or at risk
- ci.lock: 9 runs at 00:45Z (IG5-gate 30 min, ART-1 30 min, TF4, TF8, TF20, TF2, TF15, I3 p2, IG4). Between 02:00 and 03:00 the freeze needs I3 at p1. Testers' ci.sh after 02:00: only for Drone View 5 packages.
- **TR06 ground is the tightest item**: four steps (workflow run, release, unpack step, default-on gate) and a label, all by 02:30. If the lidar-tr06 run has not started by 01:30, it will miss Drone View 5.

## The next ten moves, in order
1. I4 reads back the 05bac4e deploy: sealed generation and pointer served, Drone View unchanged.
2. I3 hands 4c over, the coordinator pushes it as a preview, then the pointer move by 01:45.
3. Coordinator tells every VR-1 lane the 02:15Z cut-off for Drone View 5 (GitHub clock).
4. ART-1: ENGINE-1 v0 READY on 4c (identity sheet attached) by 02:00.
5. I3: train/5-vr assembled from 02:15, freeze at 03:00, trains/5.md.
6. LIDAR-1: when 47722099392 ends, a one-page interface (height in, pylon or substation out, label) for Drone View 6, plus labels for Drone View 5.
7. GE1: first dated walk build behind PR 253, published in Grid Explorer tonight (stream C ships there).
8. LIDAR-1: start the lidar-tr06 run for TR06 now (GitHub Actions has the network the sandbox lacks), then the release and the unpack step for Drone View 5.
9. Z2: homepage listing and LIVE-LOG for Drone View 5. The publish push ends before 03:41Z.
10. I4: read back after the 03:41Z rebuild, then the morning summary.
