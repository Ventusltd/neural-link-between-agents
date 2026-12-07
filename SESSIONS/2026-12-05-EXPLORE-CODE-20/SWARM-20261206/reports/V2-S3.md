V2-S3 READY (order VR-2: flood views in Drone View), machine clock 10:47Z, 7 Dec 2026. For V2-INT.
Branch pkg/V2-S3 f04b5e8 (commits 4431920, f04b5e8) on train/dv5b-pre d027a44. Local only: nothing pushed anywhere.
Both commits cherry-pick cleanly onto Drone View 6 (cosmic main 25f97a2); there TF15's panel test gives 42 checks, this test 57.
In Neural (for a reader who sees only GitHub and Neural): SW/pkgs/V2-S3/0001-*.patch and 0002-*.patch (git format-patch
  d027a44..f04b5e8: git am them on d027a44 or 25f97a2), HUNKS-pilot.html.diff and HUNKS-test_pilot_static.py.diff (git apply
  after; WP01's hot files), this file, the check school/V2-S3-FLOOD.md and its evidence/V2-S3/.

WHAT (owner addenda 63, 64, 68). Three rows in TF15's views and layers panel, all OFF by default:
  - "Radar water estimate, <capture date>, not a measured flood": data-grid-gb site-imagery's Sentinel-1 radar-dark cells
    (VV < -18 dB), drawn inside the site's 5 x 5 km box only, laid on the ground between the box's own WGS84 corners.
    The words name calm water, smooth ground, solar panel faces and radar shadow. The checked Cleve Hill picture (6 Dec 2026,
    by view id only) also says "about 9 ha of panel faces read as water". The row gives the capture hour (17:40 UTC).
  - "EA Flood Map for Planning zones, not a live flood": zones 2 and 3 clipped to the box, zone 3 over zone 2, fills only
    (the EA serves grid chunks), GeometryCollection members drawn, England only. Licence: "Open Government Licence, as named
    on the Environment Agency's data.gov.uk record 'Flood Map for Planning - Flood Zones' (read 6 Dec 2026)", with the EA's
    attribution, and only for that dataset's address; any other source reads "licence unconfirmed".
  - EA flood warnings: read by the browser from the EA real-time API only when switched on (again every 15 min while on),
    each with its own time and the read time; levels 1 to 3 are in force. Not reached: "none is shown". The build's
    "as of" snapshot is never shown as the current warnings.
  Lazy: nothing fetched until the panel opens or a view is switched on; a box's manifest and pictures only over the box
  (within about 2 km), below 25 km. SHA-256 of each picture checked where crypto.subtle exists (mismatch refused and said).
  On screen: a caption at the box's corner in two or three lines (a 54-character label does not fit 390 px in one), and the
  credit line. Data address: site-imagery/index.json at the site's root, beside lidar/ (?siteimg=<url> or 0). Until a
  workflow publishes drone-view's imagery/sites/<generation>/ there, the rows say "not published on this site".

FILES: tools/explore/theme/pilot-flood.js (new, module 'flood', owner V2-S3), tools/explore/theme/headless/test_flood_views.mjs
  (new), tools/explore/theme/pilot-layers.js (TF15's: a third group "Site views" fed by PILOT.viewSources; hidden with no
  source, so the section is unchanged without one).
HUNKS for WP01 (hot files), in /tmp/vk/build/V2-S3/HUNKS/ (git apply --check OK on d027a44 and on 25f97a2):
  - pilot.html.diff: <meta name="pilot-lazy" content="pilot-flood.js after 3000"> (no first-load bytes beyond the tag).
    It sits on the same line as every lazy meta: hand-merge with V2-S2's pilot-dated.js meta.
  - test_pilot_static.py.diff: allow-list environment.data.gov.uk. A NEW EXTERNAL HOST FOR REVIEW: the EA real-time
    flood-monitoring API, fetched only when the person switches flood warnings on.
WITH V2-S2: pkg/V2-S3 and pkg/V2-S2 45507e3 meet only in pilot-layers.js (3 both-sides-add conflicts). Resolved by keeping
  both on local branch scratch/v2-s3-with-v2-s2 8183e20 (merge commit): static 116 passed, layers_panel 40, flood 57,
  dated 47, model_labels 9 + 6 xfail.

TESTS (no browser):
  node tools/explore/theme/headless/test_flood_views.mjs -> "56 checks passed" on pkg/V2-S3; "57 checks passed" with the
    lazy meta (pkg/V2-S3-ci). Red before: on d027a44 "FAIL pilot-flood.js is in this tree"; module without the panel
    group "FAIL three flood rows in the panel"; GeometryCollection branch taken out "areas: 1 in zone 3" (FAIL).
  test_layers_panel.mjs 40 checks (as on d027a44); test_model_labels.mjs 9 passed, 6 xfail (as on d027a44);
  test_pilot_static.py with both hunks "113 passed"; without them "3 failed, 110 passed" (the module must be named in
    pilot.html, twice over, and the host allow-listed: the hunks are what makes them pass, as for A5 and TF15).
  First load 1,124,058 bytes (d027a44: 1,123,960; +98, the meta tag). Lazy code 133,527 (97,869 before).
  Smoke on the real products (drone-view PR #10, imagery/sites/202612070325-47741748570) in the headless page: Cleve Hill
    zones "areas: 175 in zone 3, 47 in zone 2" (the old drawer gave 173), radar 11 %, captions and credits as above.
CI: ci.sh (L01 974c8cf) at CI_PRIORITY=3 with I3's LINE_POINTS and PYLONS_FP, on pkg/V2-S3-ci 301578b (= f04b5e8 + the two
  hunks; NOT FOR MERGE as a branch): "ci.sh GREEN: 0 broken, 15 expected, 1 not run; no browser process seen; 252.9 s"
  and "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)"; headless:flood_views "57 checks passed". Log
  /tmp/vk/build/V2-S3/ci-2.log. (ci-1 was stopped before it ran, when the coordinator's findings changed the tree.)
  CVAA's LOWER line (unknown-never-zero 9 -> 7) is NOT a cure: the vaccines read a 4 MiB snapshot and the new files push
  pilot-highway.js:48 and pilot-inspect.js:215 out of it. Do not lower the baseline from this run.

CHECK BY EYE: Neural school/V2-S3-FLOOD.md (evidence/V2-S3/). Cleve Hill zones are in the right place: Zone 3 covers the
  marshes and the whole farm behind its sea walls, stops at the higher ground, and leaves the Swale's channel out. The radar
  water is the tidal channel (92 % of its cells) and real ponds, plus about 9 ha of panel faces: not a flooded site.
  Little Crow: one lake; the site is outside Zones 2 and 3. Placement: bilinear corners within 0.62 m of the exact transform.

PRESERVATION (rule 1): nothing removed, moved, hidden or reworded. All three rows off by default; with them off the frame is
  call for call the frame without the flood layers (tested); switched off again, the frame is as before (tested);
  TF15's layer and ground rows keep ids and order (tested). Way back: leave out the two commits and the two hunks.
NOT RUN / ONLY A PHONE CAN ACCEPT: any browser suite (no ticket used); colours and caption legibility over satellite and
  the dark navigator at 390x844; frame cost on a phone (75 textured triangles at 2.5 km in the harness); the live EA read
  against the real service.
REFUSED, NOT WORKED AROUND: the EA hosts from this shell (agent proxy 403), so the EA API's CORS is unverified: V2-QA's
  GitHub run should show a read time or "not reached". The EA's geoservices collections page to the fetch tool
  (robots_disallowed). Neither retried.
