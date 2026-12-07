TF8 READY, 7 December 2026, 02:40Z by the machine clock. NOT FOR MERGE AS IT STANDS: ci.sh on this tree is RED (below).
Written because the coordinator (from H3) asked for the dark-view verdict here. Not enqueued.

H3's question: does Drone View 5 with the GRID "Pylons" row off give back live's exact dark-navigator look?
Trees: live 05bac4e; Drone View 5 train/dv5-pre 6a0a960. 9f1d886 serves the same files as 6a0a960 (6a0a960..9f1d886
changes workflows only), so the verdict covers both.
- Drawing (no browser): EXACT at 20 of 20 sites. A2's headless harness, the dark-view pose (233 m, tilt 12, each site's
  heading), the governor held at quality 1, 'p-pylons-on' = '0' on Drone View 5: every draw record is identical to live's,
  call for call. Control: with the row left on, 17 of 20 differ (pylon strokes added, grid markers replaced); the 3 that
  match have no overhead line in view (Whitelee, Old Brompton Road, Methlick). Script:
  /tmp/vk/build/TF8/scripts/dark_exact_headless.mjs; results /tmp/vk/build/TF8/dark-exact-headless*.json.
- Picture: NOT TAKEN. TF8's browser budget is spent (6 of 6, grant file /tmp/vk/build/grants/TF8 says 3), so the run is
  refused and was not tried. The harness records the canvas only; the HUD, notes, pills and credit line are page elements
  only a picture shows. So "exact" still has no picture behind it.
- Recommended wording until a picture exists: "the same drawing as live with Pylons off (identical at 20 of 20 sites); not
  yet shown in a picture", not "exact". If the picture differs in any cell: "without pylons".
- The run, once a grant line exists (60 cells, about 3 minutes; the third set is the control):
  cd /tmp/vk/build/wt/TF8/tools/explore/theme && ART1_BENCH=/tmp/vk/build/TF8/scripts/art1_bench-8c882a6baa73.py \
    /tmp/vk/build/bin/brun.sh TF8 python3 /tmp/vk/build/TF8/scripts/vr_sheet-8aa854d.py shoot \
    live-05bac4e@dark dv5-6a0a960+nopylons@dark dv5-6a0a960@dark --budget 300
  then: python3 vr_sheet.py compare live-05bac4e dv5-6a0a960+nopylons --poses dark   (prints "pixel-identical at full size N of 20")

The package: branch pkg/TF8 at 8aa854d (local; nothing pushed), on train/5-pre 42d85f6.
Files (new, test tools only; no served file touched): tools/explore/theme/vr_sheet.py, tools/explore/theme/vr_sheet_selftest.py
Tests: TF8_ROOT=<scratch> python3 vr_sheet_selftest.py vr_sheet.py -> "selftest: PASS (15 cells, compare exit 1)" and both
dark-only checks PASS.
ci.sh: CI_PRIORITY=3 /tmp/vk/build/wt/L01/tools/explore/theme/ci.sh /tmp/vk/build/wt/TF8 (on 124fc4a) ->
"ci.sh with cvaa: RED (jobs rc 1, cvaa rc 1)". No finding names TF8's files. Broken: sweep (test_pilot_height.py,
test_pilot_hwy_perf.py, test_pilot_keymap.py), headless no_tower_coarse and pylons (LINE_POINTS not on this machine),
cvaa browser-tests-wait-on-condition 525 against baseline 472. All are in the base train/5-pre 42d85f6; that is not proven
by a base-only run. Log: /tmp/vk/build/TF8/ci2.log.
Hunks wanted: none.
Owner's things kept: the tool changes nothing served (rule 1 not engaged).
