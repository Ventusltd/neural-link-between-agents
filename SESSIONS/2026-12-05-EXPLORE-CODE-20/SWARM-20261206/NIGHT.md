# NIGHT: the swarm runs through the night (owner, 22:30)

Owner, verbatim: "OK set the workflow to run at max 20 agents, have 18 integration agents decide how many should be realised to build, and run all through the night and please finish the job"

## What "finished" means tonight
1. Train 4 live (frozen; landmarks out), proved by the live site.
2. Train 4b live: 132 kV and 66 kV at every height (t4/B11-whole), proved.
3. Workflow files applied one by one after 4b (addendum 34): ci.sh on GitHub, live smoke, deploy fixes, LiDAR publishing if written, CVAA inoculate pinned; browser tests on GitHub Actions (IG5); the fast Drone View deploy (IG6).
4. Train 5 live: B14 first, then everything READY (T5.md), with the badges and streaks gone everywhere (addenda 38 to 40).
5. Train 6 live: thumb controls (N6), steering compass (SN3), FX1's tap and Find fixes, D7, A6, A4, the integration lanes' first split of pilot.js.
6. STATUS.md true at every hour; a plain-words summary for the owner at the end of the night.

## Who decides
- At most 20 agents at once, all Opus.
- The integration lanes decide how many builders run: I4 (status) proposes each hour from the measures (READY not live, browser wait, integration failures); the coordinator applies it. The default is 2 builders; more only when fewer than 4 READY packages are waiting.
- Every order, record and report stays in this repository first (neural first).

## What stays the owner's, even overnight
- Merging CVAA pull requests (6 to 10, or the fold).
- Making a GridAtlas generation live (PRs 171, 172, 174 stay drafts or open).
- Anything that cannot be undone and could go either way: stop at that step, write it up in STATUS.md, carry on with everything else.
- No force pushes, no history rewrites, no secrets in this public repository.

## How the night runs
- The coordinator checks in on a schedule, reads STATUS.md and the ledger, launches the next lanes from the queues (INTEGRATE-18, SATNAV-5, CICD-18, B12, B13, takeovers), and keeps 20 busy.
- Each push: manifest in trains/, ci.sh and the gate, push, prove live, log in ops/LIVE-LOG.md.
- A lane that stops is taken over by Opus from its record.

## Addendum 46 (22:32): authority delegated; deadline 03:30 to 05:30
The owner delegated all authority: "do the job we can always roll back". The "stays the owner's" list above now belongs to the coordinator, done only after checks pass and with the way back written first. A refused action is reported, never worked around.

## Added after H1 (23:00)
7. GridAtlas live with the "Open in Drone View (3D)" button: a generation = the live 202612061623 (or the owner's preferred 202612040127 composition) + base-path + the hand-off, checked at phone size, promoted before 05:30; way back = revert. Owner: GA1.
8. Train 5 puts the fingers (N2, A4) and Find (FX1) first after B14; they matter most for the acid test.

## 00:50Z update: the night's finish list now (addenda 59 and 60)
Only VR-1 (orders/VR-1.md): the near-VR grid model over satellite (ENGINE-1), LiDAR enhancing it procedurally (data-grid-gb pipeline, LIDAR-1), and Grid Explorer walk mode developed (GE1). Testing of those three.
1. GV1 + IG6 protection on cosmic main (coordinator pushes; workflow files).
2. First pointer, pilot-live.json, pinned to 4b's sealed generation (IG6 makes it, Z2 pushes it).
3. 4c (the pylons, with ART-1's black-frame fix) as a preview, then live by pointer move.
4. FREEZE 03:00Z, PUBLISH BY 04:00Z: Drone View 5 = the proven VR-1 slice (4c + whatever of ENGINE-1 facade, ground and A5 has passed), with the pointer moved, read back live, a picture sheet, a manifest (inherited, improved, changed, removed) and the homepage listing (Z2; coordinator merges the site PR).
5. Grid Explorer walk mode: a new dated build with fixes (GE1), merged through PR 253's guard; "Walk here" link from Drone View.
6. LiDAR: pilot models built on GitHub (run 47722099392 or later), checked against imagery; towers.json.
7. Morning summary for the owner in plain words.

## 00:55Z: what Drone View 5 freezes at 03:00Z (H1 pass 6, adopted)
A (model): 4c pylons with ART-1's lattice and black-frame fix; ENGINE-1 facade if its pictures are byte-identical; TF1's offline ground if passed.
B (LiDAR): Cleve Hill's TR06 measured ground (EA 1 m DTM, already in cosmic tools/lidar and pilot-lidar.js) on by default inside that 10 km square, labelled "measured ground, Environment Agency LiDAR 1 m, survey <year>"; procedural ground elsewhere. LiDAR substation models only once a data-grid-gb build passes; the morning note must not claim them before.
C (walk): a "Walk here" link that opens Grid Explorer walk mode at the same place and heading (GE1's fixed dated build if merged by 03:00Z, else 202612062324 with an honest note), with a way back to Drone View.
Owner orders already promised: TF20's "not live" line on substation and line cards (pkg/TF20 7c8c3ea) and PO1's removal of badges, streaks and praise from Explore Code (pkg/PO1 f452b16).
Plus A5 (GridAtlas arrives at the right height, and the way back).
