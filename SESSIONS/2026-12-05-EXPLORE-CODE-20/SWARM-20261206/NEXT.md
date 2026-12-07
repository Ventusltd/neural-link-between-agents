# NEXT: VR-1, and Drone View 5 frozen by 03:00Z, published by 04:00Z (owner addendum 60)

Kept by H2 (what and how). Pass 7, 00:50Z by GitHub's clock. The machine clock equals GitHub's Date header (checked 00:45:33Z). The coordinator's stated times run about 10 minutes ahead of it, so **every deadline below is on GitHub's clock**.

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

## Which version is frozen: WHAT is in Drone View 5
- In: 4c (B14 first load, B06 ground, A6, N4/ART-1 pylons) + ENGINE-1 facade v0 (6909ce4, identity test: the same pictures as before) + D7 (only what is seen animates, 220 kV; ci.sh GREEN 00:41Z) + TF1's slate ground with haze and label (ruled) + TF20's "not live" on cards.
- Only if READY by 02:15: TF2's placement fixes (pkg/TF2-1 a7940bd, TF2-2 943fa04), and LiDAR-derived heights. LIDAR-1's rerun 47722099392 is still running, so LiDAR will probably ride as labels and data only.
- Not in: walk mode. It is developed in Grid Explorer's dated build (GE1, globalgrid2050 behind PR 253's guard) and published there. The port into Drone View is Drone View 6. Train 5's other slices (A4, N2, R1 to R5, SN1, FX1's find) stay parked, by VR-1's rule.

## Streams now
- **Release**: live 7fde555 until the 05bac4e deploy ends. drone-view-browser 47724064266 running (WebKit run 2). WebKit stays unproven until it is green.
- **A (ENGINE-1)**: ART-1 has the facade, design note 0bd6bbd and its bench. D7's engine merge is 06d7a89. TF1-2 is ground, TF2 is placement (5 sites). FX1 has its pivot order: phone budget on the engine.
- **B (LiDAR)**: data-grid-gb #16 merged; rerun 47722099392 in progress. Still not written: the interface from LiDAR height to pylon and substation height, with the label. TF20 labels.
- **C (walk)**: GE1 resumed about 00:14Z on the walk study (dated build 202612062324). TF7 is on walk navigation. TF4 conflicts on 4c (cut on train 5; IG4 noted it) and needs re-cutting or moving to GE1's build. TF20 found "ground 0.0 m" when terrain is unknown in GE1's walk mode, and has a patch ready.

## Stuck or at risk
- ci.lock: 9 runs at 00:45Z (IG5-gate 30 min, ART-1 30 min, TF4, TF8, TF20, TF2, TF15, I3 p2, IG4). Between 02:00 and 03:00 the freeze needs I3 at p1. Testers' ci.sh after 02:00: only for Drone View 5 packages.
- No one is named for the homepage listing (Z1 had it before finishing). Name Z2.
- No one is named for the plain-words morning summary (suggest I4).

## The next ten moves, in order
1. I4 reads back the 05bac4e deploy: sealed generation and pointer served, Drone View unchanged.
2. I3 hands 4c over, the coordinator pushes it as a preview, then the pointer move by 01:45.
3. Coordinator tells every VR-1 lane the 02:15Z cut-off for Drone View 5 (GitHub clock).
4. ART-1: ENGINE-1 v0 READY on 4c (identity sheet attached) by 02:00.
5. I3: train/5-vr assembled from 02:15, freeze at 03:00, trains/5.md.
6. LIDAR-1: when 47722099392 ends, a one-page interface (height in, pylon or substation out, label) for Drone View 6, plus labels for Drone View 5.
7. GE1: first dated walk build behind PR 253, published in Grid Explorer tonight (stream C ships there).
8. TF4: re-cut on 4c or move to GE1's walk build.
9. Z2: homepage listing and LIVE-LOG for Drone View 5. The publish push ends before 03:41Z.
10. I4: read back after the 03:41Z rebuild, then the morning summary.
