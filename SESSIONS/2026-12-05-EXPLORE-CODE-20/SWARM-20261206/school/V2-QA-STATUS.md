V2-QA STATUS (VR-2 check lane)                                   updated 09:56Z 7 Dec (machine clock = GitHub clock)

LIVE: Drone View 5, generation 202612070246-a6ce9a7 (pointer on cosmic main; read by DV6's own live check at 09:45Z:
  build.json sha a6ce9a7 built 02:46:36Z, 76 Esri tiles, credit names Esri, no page errors, Chromium).
BASELINE for red diffs: DV5 push run 47737099757 (9f1d886): Chromium 24 reds, WebKit 39 reds (walk/live checks apart).
NOISE FLOOR (identical DV5 tree run twice: 47740773735 vs 47737099757): Chromium 0 new / 0 gone; WebKit 4 "new" / 1 gone,
  all timing flippers (vicinity, legibility declutter, lines3d beacons, live picture-not-black). bin/dvq_diff.py marks them.

PREVIEWS (newest first)
- Drone View 6 = cosmic 25f97a2 (I5's d027a44 + V2-INT's Pylons-row ruling commit), pushed 09:44:19Z by V2-INT.
  explore-code 47793019478: full build running (generation id not yet published).
  drone-view-browser push run 47793019457: running. Verdict: PENDING.

OTHER RUNS SEEN (dispatches by other lanes; not V2-QA's)
- 47791886427 (09:37Z, sheet): live and live?lidar=1 at Cleve Hill: 8/8 cells ok per engine, 77 Esri tiles, 0 page errors.
  ?lidar=1 gives the same tile counts and dark shares (within 0.006): the logs cannot show whether LiDAR ground drew.
- 47793134039 (09:45Z) success; 47793676625 (09:48Z) failure; 47794247385 (09:51Z) failure: not yet read.

WORKFLOW CHANGE WAITING (FOR-COORD 09:40Z; patch also in Neural pkgs/V2-QA/)
- pkg/V2-QA-sheet-on-dv6 ced8f5b on 25f97a2 = IG5's 7d4e978 (dispatches stop cancelling each other) + per-cell layer
  states and honesty words in the sheet log (IG5-LAYERS, IG5-WORDS), page errors printed, sites littlecrow/bickerfen,
  input sheet_layers. Without it, item 3 (qualitative review of new layers) has only tile counts and the credit line.
  Not to be pushed before DV6's preview check ends.

POINTER ADVICE: none yet (no candidate checked).
