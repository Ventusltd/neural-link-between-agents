V2-QA STATUS (VR-2 check lane)                                   updated 11:13Z 7 Dec (machine clock = GitHub clock)

LIVE: Drone View 5, generation 202612070246-a6ce9a7. Read from GitHub's runners at 10:03-10:07Z (sheet run 47796191236,
  target live = https://code.globalgrid2050.com/explore-code/pilot/): build.json sha a6ce9a7; 12/12 cells ok per engine.
BASELINE for red diffs: DV5 push run 47737099757 (9f1d886). Tool: /tmp/vk/build/V2-QA/bin/dvq_diff.py (IG5's dvb_diff.py,
  walk/live checks keyed by suite, known WebKit timing flippers marked).
NOISE FLOOR (identical DV5 tree run twice, 47740773735 vs 47737099757): Chromium 0 new / 0 gone; WebKit 4 "new" / 1 gone,
  all timing flippers (vicinity, legibility declutter, lines3d beacons, live picture-not-black).

=== PREVIEW: Drone View 6 = cosmic 25f97a2 (I5's d027a44 + V2-INT's Pylons-row ruling), pushed 09:44:19Z by V2-INT
Generation 202612070947-25f97a2. Link: https://code.globalgrid2050.com/explore-code/pilot-202612070947-25f97a2/
1. Build and preview check: explore-code 47793019478 success; "drone_preview: 202612070947-25f97a2 chromium_mobile: pass",
   "webkit: pass"; manifest SHA-256 bc46845ecbfd598bdc59818399110063c401ab63588179210e9aa5a00b3dc8b3; check record e8e05461...
   The shell id changed (DV5 863dadc67001c95d -> DV6 8d63060c62111fa9, SHELL-1a's pilot.js): with SHELL-1c in, the pointer
   move needs a "shell change" record with a ruling.
2. SATELLITE SHEET: GREEN in both engines.
   - Published generation, run 47796191236 (dispatched by V2-QA 10:03Z, what=sheet, targets dv6=gen:202612070947-25f97a2 and
     live): Chromium 12/12 cells ok, 207 Esri tiles, 0 failed, 0 page errors; WebKit 12/12, 207 tiles, 0 failed, 0 page errors.
     Every credit begins "Imagery: Esri, Maxar, Earthstar Geographics"; none says "Imagery offline"; darkest cell 0.137
     (l275 2.5 km; black is over 0.97). build.json sha 25f97a2. DV6 and live give the same tiles and dark share cell by cell
     (within 0.002): the same satellite picture.
   - Push run 47793019457, sheet:this (25f97a2 built on the runner): 12/12 ok, 207 tiles, 0 page errors, both engines.
3. RED DIFF vs DV5 (push run 47793019457 vs 47737099757):
   Chromium: RED, 1 NEW. 21 inherited, 3 gone (the lazy-module contract reds, fixed by 6509bf7).
     NEW test_pilot_hwy_perf::test_hyperjump_london_glasgow: "gated loads started during the jump:
         [.../ukpn-secondary/ukpn-secondary-site-transformers.zip]" (failed twice in this run, not flaky). Owners: Grid Highway
         PERF lane (test_pilot_hwy_perf.py) with W04 (pilot-ukpn.js). Assessment: an OLD INTERMITTENT, not DV6's: on 4c's
         fixed-rig run 47735034063 the same test failed with the IDENTICAL message (the same ukpn zip) and then passed alone
         (FLAKY); it was also red on 4b's run 47724064266 and 4c's old-rig 47731214873; green in both DV5 runs. DV6 does not
         touch pilot-ukpn.js or the budget's allow()/jump rules (PF1 changes endFrame only). Mechanism (pilot-ukpn.js
         gateOpen): the UKPN load polls the budget gate every 250 ms and its Worker's fetch is outside the window.fetch gate,
         so a load released just before the jump can start its request just after the jump begins: a race, not a regression.
         CONFIRMED INTERMITTENT: in a second full run of the identical DV6 tree (dispatch 47798345840, what=both, 10:15Z, on
         main 25f97a2) it PASSED. Recommendation: rule it inherited and intermittent, test not loosened; owners close the race.
   Second run 47798345840 vs DV5 47737099757: Chromium 21 inherited, 0 new Drone View reds, 3 gone; WebKit 35 inherited,
     1 new = known flipper (lines3d beacons), 5 gone. Its sheet:preview (gen:preview = 202612070947-25f97a2): 12/12 ok in
     both engines (207 and 198 Esri tiles), 0 page errors.
   Grid Explorer (not Drone View), seen in 47798345840: walk chromium-mobile FAILED once, "Walk: button on, camera tilted to
     eye level" (zoom 17.88 < 18, loaded false) on walk build 202612062324 (latest unchanged; globalgrid2050 at 0ccf568,
     Merge #261 Grid Explorer 202612070939 Glide). It passed 11/11 at 09:48Z and 09:51Z: probably a load-timing flake;
     for V2-G and GE1 to watch. walk webkit keeps its known red (EA LiDAR request blocked by access control).
   WebKit: no new red of DV6's own. 34 inherited (+ walk webkit's known Grid Explorer red), 3 NEW = known timing flippers
     (vicinity_query_contract_states, legibility declutter, lines3d live-frame beacons), 5 gone (3 lazy-module; lines3d
     one_clean_route and phone_cost_and_tower_cap).
   New suites test_pilot_isolation.py and test_pilot_shell_boot.py (SHELL-1a/b): 2/2 passed in both engines.
   Inherited reds, unchanged: gridnav_parity x6, h13, back, dark toggle, hud x2, hwy_perf x3 (cruise, whole network,
     star-pose), legibility x4, v2_guard g8, view no-lidar-in-flight, browser vicinity (Chromium); WebKit adds 13
     Chromium-only-API tests, fuse_page tap, offline reload, lines3d tower_rise.
4. LAYERS (qualitative, from logs): DV6 adds no map layer. Massing, dated views and flood views are not in it; TF15's panel
   lists "LiDAR substation massing" and "Dated views" as rows with state "not built" ("not in this release"), which is honest,
   but today's logs cannot show the panel (FOR-COORD's patch prints it). Dark navigator: unchanged in DV6 (V2-D's gap fix not
   in it). Satellite and credit unchanged from live.
ADDENDUM 75 (overhead lines protected; coordinator's 10:51Z ruling holds the pointer for the owner's answer on TF2-4):
   pictures above 2.5 km for the owner and the coordinator: run 47806996037 (V2-QA, 11:08Z), satellite sheet of live and DV6
   at 5 km tilt 35, 12 km tilt 45 and 26 km tilt 60 at the four sites: 12/12 ok per target and engine, 0 page errors, credit
   Esri. Its logs show the same tiles and dark share for live and DV6 (within 0.001): that metric cannot see thin lines, so
   the difference TF2-4 makes (lines within 15 m of their route, not up to 154 m off) can only be seen in the contact sheets:
   artifacts dv-sheet-chromium-mobile and dv-sheet-webkit of run 47806996037, files sheet-live-*.png and sheet-dv6-*.png.
POINTER ADVICE for DV6: GREEN from V2-QA's checks. Conditions 1, 2 (V2-INT: guard ci.sh GREEN + cvaa GREEN on 25f97a2)
   and 3 hold; for 4, DV6's only new red (Chromium hyperjump) is an old intermittent: identical message FLAKY on 4c's fixed
   rig, and it passed in the second run of DV6's tree. RULED 10:51Z: inherited intermittent, assigned to VEH-1, not blocking.
   V2-INT's pointer commit ptr/v2int-dv6 d507c6b carries the SHELL-1a shell-change record.

=== DARK VIEW BASELINES for V2-D's join fix (owner addendum 68 item 5), taken 10:52-10:59Z with today's workflow
The sheet can open a page URL with a query, and runs with reduced motion, so the dark views give a repeatable dark share per
cell (share of the box under grey 12): fewer drawn joins = a higher dark share where a join crossed the frame. Same 4 sites
x 3 poses as the satellite sheet; no cell black, 0 page errors, every target 12/12 in both engines.
- Dark navigator (?view=nav, "stylised grid, no imagery", the look of the owner's 00:51 picture), run 47804348883:
  live (a6ce9a7) and DV6 identical in every cell. Chromium: thorpe .484/.745/.838, abham .514/.827/.874,
  clevehill .498/.857/.890, l275 .516/.877/.876 (233/500/2500 m). WebKit within 0.002 of these.
- Grid Highway (?mode=highway), run 47804971201: live and DV6 identical in every Chromium cell: thorpe .432/.621/.720,
  abham .566/.765/.773, clevehill .542/.818/.860, l275 .566/.830/.761. WebKit the same except thorpe 2.5 km
  (live .693, DV6 .717; Chromium .720 for both): a WebKit timing difference, not DV6's.
When V2-D's preview is published, V2-QA runs the same two sheets on it: joins removed should show as higher dark shares
in some cells and nothing else changed; a cell going darker everywhere or black would mean lines lost, not joins.

WORKFLOW CHANGE WAITING (FOR-COORD; patch in Neural pkgs/V2-QA/): pkg/V2-QA-sheet-on-dv6 ced8f5b on 25f97a2 = IG5's
  7d4e978 (dispatches stop cancelling each other) + sheet cells log layer states and honesty words, page errors printed,
  sites littlecrow/bickerfen, input sheet_layers. DV6's preview check has ended, so it can go now; its push run is also the
  second run of DV6's Drone View tree that settles the hyperjump question.

OTHER LANES' DISPATCHES SEEN: 47791886427 (live, live?lidar=1 at Cleve Hill: 8/8 ok, same tiles and dark share: the logs cannot
  show LiDAR ground), 47793134039, 47793676625, 47794247385 (walk webkit fails as before; live passes, sha a6ce9a7).
