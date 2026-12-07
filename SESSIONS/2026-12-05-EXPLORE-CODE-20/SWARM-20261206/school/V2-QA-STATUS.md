V2-QA STATUS (VR-2 check lane)                                   updated 10:26Z 7 Dec (machine clock = GitHub clock)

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
         Recommendation: rule it inherited and intermittent, test not loosened; owners close the race. A second run of DV6's
         tree comes with the push of FOR-COORD's workflow patch.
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
POINTER ADVICE for DV6: conditions 1, 2 (V2-INT: guard ci.sh GREEN + cvaa GREEN on 25f97a2) and 3 hold; 4 needs the
   coordinator's ruling on the one new Chromium red (hyperjump), which V2-QA judges an old intermittent (identical message,
   FLAKY on 4c's fixed rig). V2-INT's pointer commit ptr/v2int-dv6 d507c6b carries the SHELL-1a shell-change record.
   V2-QA sees nothing in the pictures or the logs against the move once that ruling is recorded.

WORKFLOW CHANGE WAITING (FOR-COORD; patch in Neural pkgs/V2-QA/): pkg/V2-QA-sheet-on-dv6 ced8f5b on 25f97a2 = IG5's
  7d4e978 (dispatches stop cancelling each other) + sheet cells log layer states and honesty words, page errors printed,
  sites littlecrow/bickerfen, input sheet_layers. DV6's preview check has ended, so it can go now; its push run is also the
  second run of DV6's Drone View tree that settles the hyperjump question.

OTHER LANES' DISPATCHES SEEN: 47791886427 (live, live?lidar=1 at Cleve Hill: 8/8 ok, same tiles and dark share: the logs cannot
  show LiDAR ground), 47793134039, 47793676625, 47794247385 (walk webkit fails as before; live passes, sha a6ce9a7).
