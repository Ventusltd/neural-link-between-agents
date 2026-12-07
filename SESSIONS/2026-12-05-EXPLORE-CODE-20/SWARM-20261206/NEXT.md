# NEXT: VR-1 only (owner addendum 59), kept by H2 (what and how)

Pass 6, about 00:45Z coordinator time (the machine clock reads 00:34Z), 7 December. Streams: A the near-VR grid model
(ENGINE-1), B LiDAR into the procedural model, C walk mode, and release. Evidence: branch heads, the ledger, locks, gh.

## Release (Z2 holds 4c; the coordinator pushes)
- Live: cosmic main 7fde555 = train 4b + IG5's workflow (explore-code 47719928107 success).
- 4c (the pylons): train/4c-pre b10e4fa (00:23Z), verified at 390x844 by TF1 and TF3. **On hold** (Z2): GV1's protection 05bac4e (on IG6 554d304) goes first. Then 4c ships as a preview generation, and going live is a pointer move. IG6b is on hold and not needed.
- 03:41Z cron: main holds only proven trains, and I4 reads live back after 04:00Z.
- WebKit: unproven. IG5 run 1 (47719928023): Chromium 24/12, WebKit 19/16. The WebKit-only reds are listed by IG5.

## A: the near-VR model (ENGINE-1, lead ART-1)
| lane | job | state (evidence) |
|---|---|---|
| ART-1 | engine lead | pkg/ENGINE-1 6909ce4 (00:32Z), pkg/ART-1 1a87786; bench run 00:09Z; ledger silent about 60 min; **no preview with a picture sheet yet**; S4 lesson missing |
| D7 | animation | READY; joined ENGINE-1, input at school/ENGINE-1-D7-input.md |
| TF1 | ground | names parked READY; the offline-ground hunk conflicts with A6's ink threshold: **ruling needed**; asked ART-1 for ground ownership |
| FX1 | phone performance | **not pivoted**: last note 63 min ago is the tap/find work (pkg/FX1 52bf0ca) |
| TF2 | placement accuracy | pivoted 00:35Z: 5 sites at 10 km windows on 4c and ENGINE-1 previews (pkg/TF2-1 = ART-1's head) |

## B: LiDAR
| LIDAR-1 | READY | data-grid-gb run 47721102547 reads "success" but built 0 of 3 English sites (Overpass 502, EA catalogue 404). Fix: data-grid-gb PR #16 (WCS DSM/DTM fallback, retries). **Next: merge #16 and rerun.** Not yet defined: the interface from LiDAR heights to ENGINE-1's pylons and substations |
| TF20 | labels: measured, LiDAR-derived, procedural | pkg/TF20 7c8c3ea; ci.sh running; no ledger note yet |

## C: walk mode (lead GE1)
| GE1 | lead | ledger status `done`, last note "new task: GE-WALK-STUDY" of energy-transition-simulator/202612062324: **confirm GE1 is running**; the build goes through PR 253's guard |
| TF4 | walk controls | still measuring Drone View stopping (T02 48 passed on 4 trees): **pivot to walk** |
| TF7 | walk navigation | compass work filed; switched 00:45Z |
| TF15 | round trip | GridAtlas 202612062355 card 3D: lands on live (230 m up, 800 m back, zoom ignored) and on 5-pre (A5 crosshair within 2 m) |
| TF8 | visual regression | pkg/TF8 3d59052; neural.py finish blocked (report file refused by its harness): coordinator to file its report |

## Stuck
- **ci.lock is jammed with off-scope runs.** At 00:33Z the holder was N6 (thumb controls: off VR-1). Also waiting: T10-r3 (55 min), IG4's watcher round on train/5-pre (41 min; off VR-1), D7, IG5-gate, ART-1, TF1, TF4, TF8, TF20. Do: stop the off-scope runs (N6, T10, IG4's 5-pre watch) and point IG4's watcher at ENGINE-1 and 4c.
- FX1 and TF4 have not pivoted. GE1's record says done.
- The ground ruling (TF1 vs A6's ink threshold) belongs to ART-1 or the coordinator.

## The next ten moves, in order
1. Coordinator: clear ci.lock of off-scope runs; IG4's watcher retargets to ENGINE-1 and 4c.
2. Push GV1 05bac4e, pin pilot-live.json, then 4c as a preview generation, then the pointer move. I4 reads back.
3. ART-1: the first ENGINE-1 preview (the facade, nothing changed visibly) with a picture sheet (TF8's 20 poses), through GV1's preview path.
4. LIDAR-1: data-grid-gb #16 merged and run again; then a one-page interface: LiDAR height in, pylon height or substation massing out, with the label.
5. GE1: confirm it is running; the walk study is filed, then the first dated Grid Explorer build behind PR 253's guard.
6. FX1: pivot to the phone budget for ENGINE-1 (frame time, memory, bytes at 390x844), measured on ART-1's preview.
7. TF4: pivot to walk controls on GE1's dated build.
8. ART-1 rules on ground ownership (TF1's offline ground vs A6).
9. TF20: labels in the engine (measured, LiDAR-derived, procedural); unknown is never zero.
10. IG5: WebKit runs on the engine and walk previews; the WebKit-only reds go to the owning A or C lane.

## Lanes off VR-1: stop after the current step and file READY or notes
N6, T06, T10, TF3, PO1, SN-, B08/D2 re-cut, and train 5's other slices. Nothing is thrown away.
