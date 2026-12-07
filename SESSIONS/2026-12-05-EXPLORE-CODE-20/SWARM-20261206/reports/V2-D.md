# V2-D: the dark navigator draws no straight line between unrelated sections (owner addendum 68, item 5)

The owner, 09:28 on 7 December 2026, verbatim: "Don't connected unrelated paths". This package is D7's gap fix only. Everything else in his look stays as it is, colours included.

## Base and patches

- Base: cosmic `d027a44` (train/dv5b-pre). Cosmic main `25f97a2` is `d027a44` plus the one-visible-Pylons-row commit, and `git merge-tree 25f97a2 29edc9e` is clean.
- Apply with `git am` in a worktree of the base:
  - `0001-Drone-View-dark-navigator-no-straight-line-joins-unr.patch` (commit `5140523`), sha256 `afb9a3fcd57c50680db627245b0d9e3312262c2ac1c0df43301701a6826bfbde`.
  - `0002-Drone-View-dark-look-guard-IG4-s-test-and-the-owner-.patch` (commit `29edc9e`, the head), sha256 `ec71f15e105088f965c90353dc83c9b9bdd91e3b52e2ca9b2c26624799065f64`.
- Checked: on `d027a44`'s tree the two patches rebuild the head's five files byte for byte.
- In the old workspace this is branch `pkg/V2-D` in `/tmp/vk/build/wt/V2-D`. Not pushed to cosmic.

## What it does

1. **The gap fix** (`5140523`, +17 / -7 lines in two served files).
   - `pilot-dark.js` sends the segments of its focus as separate pairs of points, one list per voltage. Each line now says `segs: true`.
   - `pilot-darkfx.js` drew each list as one polyline, which joined a segment to the next one with a straight line wherever the two did not touch. Now a segment that does not start where the last one ended is never joined to it:
     - the core and glow strokes lift the pen there;
     - no decorative dot is drawn on the gap (the dots on the segments keep their places);
     - the pulse is not lit across the gap.
   - Not taken from pkg/D7: the 66 kV purple (66 kV keeps its orange, `[255,171,46]`), the 220 kV class, the still/flow split and D7's other items.
2. **IG4's look guard, with its reference re-recorded once** (`29edc9e`). IG4's guard and reference were only on `pkg/IG4-cvaa 0dccee9` and no train carried them, so cosmic had no guard of the owner's dark look. This commit brings them in:
   - `headless/test_dark_view_look.mjs` is byte for byte IG4's (blob `7081285e5fd2467308da53fe85a19910cee72e74`).
   - `preserve/dark-view-look.json` is IG4's record (measured on live `05bac4e`), re-recorded for this one ruling. Only `poses.*.layers.darkfx` was re-measured, on `5140523`, and in it only line segment counts changed. Every colour, call, other layer and label is as the owner approved under addendum 61. `recut_look.mjs` refuses otherwise.
   - Its `owner` field and a `rulings` entry name owner addendum 68, item 5, verbatim, with the commit and theme tree it was measured on.
   - darkfx segments, before and after:

     | pose | 400 kV | 275 kV | 132 kV | 66 kV |
     |---|---|---|---|---|
     | start | 141 → 133 | 35 → 30 | 79 → 65 | 11 → 4 |
     | thorpe-294 | 37 → 28 | 21 → 14 | 13 → 10 | 148 → 127 |
     | abham-233 | 43 → 38 | 0 → 0 | 43 → 32 | 0 → 0 |

   - If `pkg/IG4-cvaa` lands later: its test file is the same; keep this `preserve/dark-view-look.json`.

## Tests (no browser)

- **`headless/test_dark_no_join.mjs`** (new, 12 checks).
  - The rule comes from the GridAtlas files' own vertex pairs, not from the code.
  - Where it looks:
    - the page's start (the owner's screenshot pose) and Thorpe Marsh at 233 m, tilt 12, at darkfx qualities 0 to 2;
    - the pulse at Thorpe Marsh;
    - DARK GRID with motion over City Road (the dots).
  - On `d027a44`: FAIL, 37 joining lines. At the start pose, quality 2, 30 of 266 edges are joins: 66 kV 6 of 11, 132 kV 12, 275 kV 5, 400 kV 7. The test's matcher gives way where many lines meet at one point, so it undercounts; the exact replay below counts 34 at the same pose.
  - On the head: 12 passed.
  - Each part was proven needed on a copy without it:
    - no `segs` flag: 30 joins;
    - no pulse guard: 14 of 162 pulse edges join;
    - no dot guard: 8 of 16 dots sit on joining lines.
- **IG4's guard.**
  - On the head: 15 passed.
  - With IG4's unchanged reference, the fix fails only "start: darkfx stroke:255,171,46: 4 segments, the reference 11".
  - `d027a44` against the re-cut reference fails (thorpe-294 darkfx 275 kV: 21 segments, the reference 14).
- **Look records**, `d027a44` against `5140523` at IG4's three poses: only darkfx differs (segment counts). Every other layer and every label is identical.
- **Picture check** at the owner's pose (233 m, tilt 12) at TF8's 20 sites, from A2's canvas records. The full output is in `evidence/V2-D/picture-check.txt`, the scripts in `evidence/V2-D/scripts/`.
  - TF8's own setting (default view, imagery refused) and VIEW's "Dark navigator": the draw records are exact at 20 of 20 sites. The dark effects are not drawn in those views.
  - The Grid Highway (dark effects on), at darkfx quality 1 and 2:
    - every call outside the dark effects is identical at 20 of 20 sites, path points included;
    - the darkfx calls and colours are the same;
    - pilot-darkfx.js's path algorithm, replayed on the recorded focus, reproduces the recorded paths at 20 of 20 sites;
    - every edge that is gone is a joining line: 423 at quality 1 and 483 at quality 2. Of those, 379 and 439 are lines the data does not have; the other 44 are real segments also drawn elsewhere;
    - real edges kept: 2,796 and 3,181;
    - one 132 kV edge at Bedlington now starts 1.2 px earlier, at its segment's own first point (the 1.5 px thinning restarts where the pen lifts);
    - rendered from the records, every pixel that differs lies on an edge that is gone, at 20 of 20 sites.
  - The owner's screenshot pose: 34 joining lines gone, 232 real edges kept.
  - The PNG renderings (they are not screenshots) stay on the build machine, `/tmp/vk/build/V2-D/pictures/`, because `neural.py put` takes text only.

## ci.sh

All runs used L01's `ci.sh` with `CI_PRIORITY=3`, `LINE_POINTS=/tmp/vk/build/I3/lp/data/line-points/202612061900` and `PYLONS_FP=/home/claude/src/globalgrid2050/energy-transition-simulator/202609282123/mod/substations-footprints.odbl.json`.

- **CI1 on `5140523`:** "ci.sh GREEN: 0 broken, 15 expected, 1 not run; no browser process seen; 378.2 s; tree 51405234c2d2"; "cvaa GREEN: pin 1278b447a7e6; 49 vaccines ran, 5 fired, 0 broken findings".
- **CI2 on `29edc9e`:** RED, 1 broken. `headless:pf1_phone_budget` exited 124 at the 240 s limit while my own 6-minute picture render ran beside it. It took 119.5 s in CI1 and 64 to 79 s in other lanes' runs. Everything else was green, `dark_view_look` included.
- **CI3 on `29edc9e`, the head:** "ci.sh GREEN: 0 broken, 15 expected, 1 not run; no browser process seen; 305.0 s; tree 29edc9e3624c47998a38e05c2c01030c02e7c425; started 2026-12-07T10:49:45Z; logs /tmp/vk/build/V2-D/ci3"; "cvaa GREEN: pin 1278b447a7e6; 49 vaccines ran, 5 fired, 0 broken findings"; "ci.sh with cvaa: GREEN". In it: `pf1_phone_budget` 119.8 s, `dark_no_join` 12 passed, `dark_view_look` 15 passed, `pylons` 39 checks.

## Found on the way

- In TF8's setting and in VIEW's "Dark navigator" the dark effects (darkfx, dark-grid) are not drawn. The joins were in the Grid Highway and DARK GRID (`#dark=`, key K), which is what IG4's look test measures.
- D7's "7 of 11" counts pen breaks. By the data, 6 of the 11 66 kV edges at the start were lines the data does not have; the seventh was a real segment drawn twice.
- The pulse still picks its lines by the ends of a whole voltage list. That is left as it is; ENGINE-1-D7 E9 changes it.
- IG4's guard checks density only for colours with 8 or more segments, so it cannot see the start pose's 66 kV change (4 segments). `test_dark_no_join.mjs` is the guard for joins.
