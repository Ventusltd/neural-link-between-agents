# Honesty and tone (kept by TF20; context helper, addendum 49). Updated 7 December 02:5xZ by the machine clock (TF20 handed back at about 03:00Z).

The owner's rules: unknown is never shown as zero; "illustrative public data, not live" and "not a connection study"; estimated
geometry is labelled; a neutral, government-level tone with no badges, streaks, points, praise or anything built to pull a
person back (addenda 38 to 40; chess-like considered play is fine); nothing he has is removed without his say-so.
Since owner addendum 59 (orders/VR-1.md, 00:17) this lane checks labels in the model: measured, LiDAR-derived and procedural
must be clear on every pylon, substation, ground and walk view, and unknown is never zero. Trees: train/4c-pre, ENGINE-1's
previews, and GE1's walk build.

## Measured tonight (TF20's sweep, 00:15 to 00:25Z)
Headless harness (A2), 390x844, the page's own scripts with the real atlas-v9 files from the GridAtlas clone. The sweep read every
panel, the cards a tap opens, canvas labels and aria/title text at Thorpe Marsh, Cleve Hill and Abham (2,500, 500, 233, 100 and
40 m), plus the whole-country view. Script: /tmp/vk/build/TF20/probe/sweep.mjs; texts and results sit beside it.
Trees: live 7fde555, train/4c-pre 52c91b4, train/5-pre 42d85f6.
- No 0 standing in for unknown in any text, and no NaN, undefined or null. Unknowns read "voltage not stated", "operator not
  mapped", "not recorded", "unknown (terrain not loaded)", "MW not stated" (train 5).
- No reward, praise or pull-back wording in Drone View's pilot*.js (PO1's patterns from test_no_reward_wording.py).
  Explore Code's play.js and play.css (badges, streak, code of the day, hunt, praise toasts), and one dead pilot.css rule, are
  still in all three trees. PO1 f452b16 removes them; it is not merged anywhere yet.
- "not live": the whole-country substation card (pilot-zoomout.js), the Offline panel and the highway, hyperjump and graph
  readouts say it. **The substation and line cards at every lower height (pilot-grid.js) did not.** Nor do the REPD, UKPN,
  find-by-name, Nearest and the core's OSM cards. pilot.html and pilot.js carry no "not live" or "illustrative" line of their own.
- "not a connection study": only in the highway, hyperjump, graph and zoom-out notes; none appeared at rest or on a site card.
  Nearby wording: "Not connection, route or capacity assessment" (Vicinity) and "not a connection offer" (find).
- Pylons in 4c and 5: every text that names pylons says "estimated positions" and that shape and sag are drawn by voltage
  class, not surveyed (06ccdf2). Substation columns: "column height = voltage class, not capacity or load".

## Fixed or offered by TF20
- pkg/TF20 7c8c3ea, on train/5-pre: the substation and line card's source line ends "Illustrative public-data model; not live."
  (pilot-grid.js srcLine). Test: headless/test_card_not_live.mjs. It fails before; after, 17 checks pass and 1 is xfail.
  Hunk for WP01: /tmp/vk/build/TF20/HUNKS/pilot.js.diff, which puts the same line once on any data card that lacks it
  (18 of 18 with it, HEADLESS_STRICT=1). ci.sh: see /tmp/vk/build/TF20/READY when it is written.
- Grid Explorer walk (GE1's build energy-transition-simulator/202612062324, mod/walk-fps.js): unknown terrain read
  "ground 0.0 m (open terrain tiles, an estimate)", and the eye was set 1.7 m above sea level. Patch and test for GE1's next
  dated build: /tmp/vk/build/TF20/ge1/walk-fps.js.diff and test_walk_unknown_ground.cjs (fails on the published file, 8 of 8
  pass with the patch). The published build is not edited (rule 3).

- pkg/TF20 d760170 (same branch as 7c8c3ea): Go to's "Where am I" said "230 m above ground" with the ground unknown (it
  took the unknown ground as 0). Now "about 230 m above sea level; ground height unknown (terrain not loaded here)", as the
  core readout does. Test: headless/test_ground_unknown_words.mjs, fails before, 7 pass after.
- pkg/TF20-2 (now stacked on pkg/TF20-4 f559698 on 4c a3a7650 with the card and Where am I fixes; one ci.sh run) (VR-1 lane B): headless/model_words.mjs (the words below, and checkLabel)
  and headless/test_model_labels.mjs. The product change is a hunk for WP01, /tmp/vk/build/TF20/HUNKS/pilot.js.ground-words.diff:
  the GROUND readout says which source gave the height (measured, blended at the survey's edge, terrain model, unknown), and
  PILOT.groundWords(lat, lon) gives the same words to Go to, the view in words and, later, the walk.
- pkg/TF20-3 0a3d01b, on train/4c-pre 62f03fb: REPD capacity 0.0 (GridAtlas registry 202611132345 gives 0.0 for 1,126
  of 11,329 projects whose capacity is blank) read "Capacity 0 MW" in 4c and live, and those projects vanished from 2,500 m
  up as if small. The package is D5's a211910 cherry-picked unchanged ("not stated", never 0 MW), plus R3's one condition (a
  size not stated stays drawn from height). Test: headless/test_repd_zero_not_stated.mjs; on 4c as it is: "Capacity 0 MW",
  1 of 4 farms drawn from 9 km. With the package, 9 pass; D5's test_pilot_repd_mw.py, 4 passed.
- Found: **train/5-pre 42d85f6 lacks 06ccdf2** (4c's "estimated positions" on every pylon text). test_model_labels.mjs fails
  on train 5 and passes on 4c, ART-1 and ENGINE-1. Whoever resumes train 5 merges 4c first, or 5 undoes 4c's labels.

- Browser run 1 (brun.sh ticket 84, 01:02Z; Playwright Chromium 390x844, touch, mobile; log /tmp/vk/build/TF20/runs/
  20261207T004539Z-22736.log; screenshots /tmp/vk/build/TF20/browser/out/): on pkg/TF20 a tap at Thorpe Marsh opened its card
  and "Illustrative public-data model; not live." lies inside the card on screen (y 340 to 366 of a box 56 to 412). "Where am
  I" read "about 400 m above sea level; ground height unknown (terrain not loaded here)." No page errors: 1 passed. On 4c
  b8c4618 no pylons stood within 30 s (load average 16 on the machine; the harness stands 58 within 2.5 s of the same link),
  so the credit line was not measured: 1 failed (the test rig and machine load, not the product). Run 2 waits 60 s and
  measures the line either way.

- Browser run 2 (ticket 96, 01:34Z, Chromium 390x844 touch mobile, 4c 6405368; log /tmp/vk/build/TF20/runs/
  20261207T010550Z-18200.log; screenshots in /tmp/vk/build/TF20/browser/out/):
  * REPD: Brent Cross Cricklewood (REPD ref 4744, capacity 0.0 in the registry) reads "Capacity not stated", on screen. 1 passed.
  * Pylons: in the credit line "estimated positions" sits at x 3,927 to 4,042 px of a 390 px line (white-space nowrap, overflow
    hidden, 10 px font), and no other visible text on screen says "estimated". So on a phone, apart from the 7 s note once per
    session, the credit line tapped open, or a line card, nothing a person reads says the pylon positions are estimated.
    1 failed, as a finding. Caveat: pylons did not stand in this rig (want 0; the outline file's host is aborted here, the
    harness's mirror serves it), so the test registered the label as the module's say() does; the rest of the credit line is
    the page's own.
  * The place for the word is the pylons row of the views and layers panel (TF15, addendum 62): LAYER_WORDS in
    model_words.mjs, and checkLayerRow(text, state, id) asks a model layer's row for a provenance word (pkg/TF20-4 f559698).
  WebKit: not run (this machine has Chromium only).

- pkg/TF20-4 (on 4c a3a7650; one branch, one ci.sh run): the card fix and "Where am I" (cherry-picked from pkg/TF20), the
  model-label words and checks (from pkg/TF20-2), model layer rows need a provenance word (f559698), and the owner's second
  honesty label on the grid cards: "Illustrative public-data model; not live; not a connection study." (dac6fa3). The
  core-card hunk carries the same line. Re-swept 4c a3a7650 (ART-1's towers in): no 0 for unknown, no praise, every pylon text
  says "estimated" except "Pylons are drawn below 2,500 m above the ground and when not flying fast", which says when they are
  drawn and matches what is drawn.

- GE1's candidate walk build energy-transition-simulator/202612070054 (branch ge1/ets-202612070054-walk-fixes, 1afe579b):
  unknown ground is unknown (null, and MapLibre's exact 0 while the DEM source loads); TF20's walk test gives 10 of 10 on it
  (the published 202612062324 still fails). Its known-ground words are "ground 12.3 m (open terrain tiles, an estimate)":
  honest; to match the shared words they would read "ground 12.3 m, terrain model (not LiDAR)" (a suggestion, not a fault).

- ART-1 acted on the pylon finding: 4306fdc (in 4c d84fb97) draws "Pylons: estimated positions" through the core label
  placer at the top of the nearest standing frame or lattice tower. Harness on d84fb97 at Thorpe Marsh: placed and drawn at
  233 m (box 85-284 x 523-542 px) and 120 m. At 60 m the placer gives way to the substation's names (ART-1's design), so the
  words are not drawn there. Browser run 3 (ticket 117, 4c d84fb97) could not show it: no pylons stood. All three of TF20's
  browser runs fed the grid through a ?ga= fixture, and with a fixture pilot-lines3d.js does not trust the release's "seen"
  index (and pilot-pylons.js turns its points release off), so real-data pylons stay down by design. The harness shows the
  same: ?ga= gives 0 towers, a mirror of the GridAtlas hosts 41. Lesson for any browser rig: mirror the GridAtlas hosts from
  the clone (A2's harness does), never ?ga=, when real pylons must stand. TF20's test_d now does
  (/tmp/vk/build/TF20/browser/test_tf20_labels_browser.py, ga_mirror). Not run in that form: TF20's three runs are used.
  So ART-1's on-screen words are verified in the harness only, not in a browser.

- Where TF20's work stands at 02:30Z: pkg/TF20-4 (cards "not live; not a connection study", Where am I, the model-label words
  and checks) is FOLDED into Drone View 5 (train/dv5-pre and dv5b-pre 6a0a960, merge b0c98ff). I3's ci.sh on 6a0a960 is
  GREEN (/tmp/vk/build/I3/ci-dv5e.log; TF20's tests green in it). pkg/TF20-3 (REPD) is in 4c (6405368) and so in Drone View
  5. pkg/TF20-5 b078f9b (the checks read TF15's ground rows and the not-built state) went to I5 for the next slice, with TF15's
  panel. The two pilot.js hunks still wait for WP01. pkg/TF20 (train 5) is superseded by these for 4c and Drone View 5.

## Model labels (VR-1 lane B): where each part stands
- Pylons, 4c: procedural and labelled ("estimated positions", "drawn by voltage class, not surveyed"). The label sits at the end of the
  credit line (one nowrap 10 px line): the harness puts it at character 651 of 827 at Thorpe Marsh. Whether a phone shows it
  is measured in TF20's browser run (/tmp/vk/build/TF20/browser/); a 7 s note says it once per session.
- The pylons layer's title says "mapped substation fences (shape by voltage class, not surveyed)": the fence is the mapped
  OSM outline; only its 2.4 m rail height is procedural. The title is shown nowhere the sweep reached (no pick on that
  layer), so it is a wording note for ART-1, not a fix.
- ENGINE-1 facade v0 (6909ce4): no labels of its own yet. LiDAR substation meshes are an empty slot ("not built").
- Grid Explorer walk build: the LiDAR ground already says which is which: "measured ground: EA LiDAR 1 m ... receipt <sha>";
  DSM minus DTM is "derived"; nodes lifted to the coarser DEM are drawn dotted as "estimated"; outside coverage, "no measured
  ground here" (never 0 m). The walk line calls the walker's ground "open terrain tiles, an estimate" even where measured
  ground is streamed beside it: right for the eye height, but the two words sit side by side. Worth one line for GE1.
- Drone View's LiDAR (pilot-lidar.js): "Detailed ground (1 m LiDAR survey): not published on this site" at rest.

## The words for the model (VR-1 lane B; TF20 owns them, as LIDAR-1-PROCEDURAL-SPEC.md section 5 says)
Every number or shape the model draws carries one provenance word. Plain words, lower case in running text, always with
the source or the rule in brackets. For engine lookups (towerHeight, siteMassing, ground) the label travels with the value.
| Word | Means | Written as |
|---|---|---|
| measured | read directly from a survey | "Ground 12.4 m, measured (EA LiDAR 1 m, 2019)"; year unknown: "(EA LiDAR 1 m, survey year not stated)" |
| LiDAR-derived | computed from LiDAR returns or surfaces | "Height 48 m, LiDAR-derived (EA, 2019)"; massing: "LiDAR-derived (EA, 2018-2020), metre scale, not a survey" |
| procedural | drawn by rule, not from a survey of this object | "Height 50 m, procedural (typical 400 kV)"; "sag procedural (by voltage class)"; lower bound: "procedural (LiDAR lower bound 31 m)" |
| mapped | where OpenStreetMap or the release puts it | "outline mapped (OpenStreetMap)" |
| estimated | inferred from mapped data | "position estimated (a mapped point of the line)"; "footprint estimated (300 m square, no outline mapped)" |
| terrain model | the coarse public elevation model, not LiDAR | "Ground 12 m, terrain model (not LiDAR)" |
| unknown / not stated | no source says | "Ground unknown (terrain not loaded)": never 0, never a blank that looks like a value, never an invisible object |
Ground has five states only: measured (LiDAR); "LiDAR and terrain model blended (edge of the survey)"; terrain model (not
LiDAR); "flat (no terrain here)"; unknown. A LiDAR word always carries its survey year, or says it is not stated. When any
LiDAR value is on screen, one legend line: "LiDAR on screen: Environment Agency open data (OGL v3). Measured and
LiDAR-derived values are marked; the rest is mapped or procedural." Attributions stay in the credit line; the provenance word
goes in the card or sheet beside the value, where it can be read on a phone (the credit line is one clipped line at 390 px).
Per part, now and when LiDAR lands:
- Pylon position: estimated (today "estimated positions"; keep). Pylon height and shape: procedural (today "drawn by voltage
  class, not surveyed"), or LiDAR-derived per tower when towers.json lands. Conductors and sag: procedural, always.
- Substation outline (the fence): mapped (OpenStreetMap); rail height procedural (2.4 m). Massing: procedural blocks, or
  LiDAR-derived; never mixed in one site; "LiDAR survey predates this site" where the as-built check fails.
- Substation column (beacon): "column height by voltage class (procedural), not capacity or load".
- Ground: the five states above. Today Drone View's readout gives "12 m AMSL" with no word: terrain model.
- Walk: "Eye 1.7 m above the ground; ground 12 m, <ground word>".
Check: a label is red when it has none of the words, a LiDAR word without a survey year or "not stated", or "0 m" with unknown.

## Views and layers (owner addendum 62; TF15's panel): the words and the check
Each ground view's row says what its ground is made of (VIEW_WORDS in pkg/TF20-2's headless/model_words.mjs):
- Satellite: photographs (picture date not recorded) on the terrain model (not LiDAR)
- Dark view navigator: stylised grid on procedural ground, no imagery; the offline default
- Slate ground: procedural surface with horizon haze, on the terrain model (not LiDAR)
- LiDAR ground: measured (EA LiDAR 1 m, survey year not stated) where surveyed; terrain model (not LiDAR) elsewhere, marked
- Map: flat map tiles (CARTO), no heights
Each layer row says its state in words: on, loading, off, not loaded (with its size), could not load (with Retry). It never
shows a count of 0 for a layer that is not drawn (GridAtlas's unloaded-layer-reported-as-unloaded).
Today in 4c: REPD "Not loaded yet. The register (about 1.7 MB) loads when you switch the layer on or search." (right);
"Lightning OFF" (right); UKPN "unavailable: Failed to fetch" (right). The GRID rows for voltages switched off show the file's
count and size ("132 kV lines 6,227 · 2.8 MB") without "not loaded" in words; the panel's line "Each layer loads only when
switched on" covers it, but the row could say it. The view rows ("Satellite default", "Grid Highway dark wireframe", "Map
CARTO") name no ground.
The contract TF20 asks of the panel, so test_model_labels.mjs section 5 can read it: data-p-ground="terrain-model|procedural|
measured|flat" on each [data-p-view] row; data-p-layer="<id>" with data-p-state="on|loading|off|not-loaded|failed" on each
layer row. Until then those checks are named xfails; from the first row with the attribute they are strict.

## TF15's views and layers panel (pkg/TF15-layers ab30988): checked, passes
Each ground row carries data-p-ground and TF20's words (Satellite "photographs (picture date not recorded) on the terrain model
(not LiDAR)"; Dark view navigator "stylised grid on procedural ground, no imagery; the offline default"; Grid Highway "dark
wireframe on procedural ground ..."; Map "flat map tiles (CARTO), no heights"; Slate "not in this release"; LiDAR "measured (EA
LiDAR 1 m, survey year not stated) where surveyed; ...; off · LiDAR is switched off on this page"). Layer rows say their state
("132 kV lines off · not loaded (2.8 MB)", "Pylons ... on · none in view yet", "LiDAR substation meshes not in this release"),
and pylons and substations carry the provenance words. test_model_labels.mjs on its tree: 9 passed, 6 xfail. Wording note: the
flow row "off · switched on; drawn only with the dark grid on (VIEW)" puts "off" and "switched on" side by side.

## ENGINE-1's catalogue (facade 0.1.2, pkg/ENGINE-1 43f75e2): what the panel will show
States on, off, not loaded, not built: right (GridAtlas's rule). Pylons title "Pylons at mapped points (shape by voltage class,
estimated positions)": right. The six ground titles (Satellite, Dark view navigator (stylised grid), Grid Highway, Map (CARTO
dark), Slate ground, LiDAR measured ground) name no ground, and the LiDAR one gives no survey year. "Substations" names no
provenance, and "LiDAR substation meshes" will need "LiDAR-derived (EA, <years>)" when built. Proposed: a `says` line per
ground from VIEW_WORDS, and model layer titles from LAYER_WORDS. test_model_labels.mjs section 6 checks it (pkg/TF20-4 f77401b).

## Last check, and where TF20's tools are (02:5xZ)
- Newest Drone View 5 head train/dv5b-pre 9f1d886: the sweep finds no 0 for unknown, no praise, "not live" and "not a
  connection study" present; TF20's four tests pass there (cards 23 + 1 xfail, Where am I 7, model labels 6 + 9 xfail, REPD 9).
  The only "0 m" text is "Walk here" honestly saying the walk "can read 0 m before the terrain loads".
- Tools in Neural, reports/TF20-work/: sweep.mjs (the harness sweep: every card, panel, label and attribute text at Thorpe Marsh,
  Cleve Hill, Abham and the whole country), test_tf20_labels_browser.py (Playwright 390x844; test_d mirrors the GridAtlas
  hosts), ge1/ (walk patch and test), HUNKS/ (the two pilot.js hunks for WP01).
- Findings, each with its vaccine line:
  card without "not live" -> vaccine filed: card-says-not-live (IG4, cvaa branch ig4/drone-view-vaccines, pending commit)
  walk "ground 0.0 m" with unknown terrain -> vaccine filed: terrain-unknown-never-zero (same branch); MapLibre's runtime 0 is
    held by the walk test only
  train 5 drops "estimated positions" -> vaccine filed: pylon-positions-said-estimated (same branch)
  REPD "Capacity 0 MW" -> not a vaccine: whether a 0 in the data means "not stated" is a fact about the data (IG4); the
    headless test holds it
  "Where am I" "above ground" with the ground unknown -> not a vaccine: a sentence built at run time; the headless test holds it
  pylon label off screen on phones -> not a vaccine: layout, seen only in a browser (fixed by ART-1 4306fdc)
  views and layers words -> vaccine filed: model-provenance-tag (IG4) for tags in model code; rows held by test_model_labels.mjs

## Rulings recorded
- R1's return line (coordinator, about 00:37Z): a plain resume such as "Resume at <place>" is fine. Anything that counts
  visits, mentions time since the last one, or nudges a return goes. R1's current words, row by row, and two open questions
  (the last visit's day and times; "opened N cards") are in reports/R1.md. Parked in train 5; no code changed.

## Open, with owners
- Data cards without "not live" beyond the grid's: WP01 (pilot.js hunk above).
- PO1 f452b16 (Explore Code's reward devices): waiting for an integrator; not in live, 4c or 5.
- 0 MW for unstated capacity: confirmed in 4c and live (the card; 1,126 records with 0.0 in the registry file). My first
  probe missed it because REPD labels draw only at the lowest level of detail within 4 km. pkg/TF20-3 carries the fix to 4c.
- 220 kV classed and labelled as 275 kV in the whole-country card (pilot-zoomout.js packNodes): D7.
