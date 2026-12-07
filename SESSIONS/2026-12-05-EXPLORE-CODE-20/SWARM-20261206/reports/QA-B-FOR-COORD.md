QA-B -> coordinator (DRAFT rulings for the pointer rule; QA-B pushes nothing, dispatches nothing without V2-QA's agreement)
machine clock = GitHub run clock; newest at the bottom

## 11:02Z: DRAFT pointer ruling for Drone View 6 (generation 202612070947-25f97a2, cosmic 25f97a2), every red named

QA-B's own check, made independently of V2-QA and V2-INT. I ran IG5's /tmp/vk/build/IG5/bin/dvb_diff.py on both GitHub runs of DV6's tree against the DV5 baseline 47737099757 (9f1d886). Outputs: /tmp/vk/build/QA-B/diff/dv6-push-vs-dv5.txt and dv6-run2-vs-dv5.txt. The counts agree with V2-QA's STATUS (10:40Z) and V2-INT's FOR-COORD (10:33Z).

- Push run 47793019457 vs DV5: Chromium 21 inherited, 1 NEW, 3 gone. WebKit 35 inherited, 3 NEW, 5 gone.
- Second run 47798345840 (dispatch, what=both) vs DV5: Chromium 21 inherited, 0 new Drone View reds, 3 gone. WebKit 35 inherited, 1 NEW, 5 gone.

Text to paste into ops/LIVE-LOG.md, if you rule this way (the ruling is yours):

  RULING (coordinator, <time>Z): Drone View 6 pointer, 202612070947-25f97a2. Condition 4 holds with these reds named.
  1. Chromium test_pilot_hwy_perf.py::test_hyperjump_london_glasgow: an INHERITED INTERMITTENT, not Drone View 6's.
     - In push run 47793019457 it failed in the suite and again alone: "gated loads started during the jump: [.../ukpn-secondary/ukpn-secondary-site-transformers.zip]".
     - It PASSED in 47798345840 on the same tree.
     - The identical message was FLAKY on 4c's fixed-rig run 47735034063. It was red on 4b (05bac4e) and on 4c's old-rig run 47731214873, and green in both DV5 runs.
     - Cause: pilot-ukpn.js's Worker fetch is outside the budget's window.fetch gate (gateOpen polls every 250 ms), so a load released just before the jump can start just after it. Drone View 6 does not touch pilot-ukpn.js or the gate's rules.
     - The test is NOT loosened. Owners close the race: W04 (pilot-ukpn.js's module owner; its gate wiring is WP14's PERF hunk, pilot-ukpn.js:154) with the Grid Highway PERF lane (test_pilot_hwy_perf.py).
  2. WebKit, known timing flippers (V2-QA's noise floor: the DV5 tree run twice, 47740773735 vs 47737099757):
     - test_pilot_browser::test_vicinity_query_contract_states
     - test_pilot_legibility::test_labels_declutter_avoid_chrome_and_cap_on_phone
     - test_pilot_lines3d::test_live_frame_beacons_and_off_switch[390-844]
     All three are red on 5e6c11a's DV5 run. In 47798345840 the first two were FLAKY and only the third was red.
  3. Grid Explorer, not Drone View: walk chromium-mobile "Walk: button on, camera tilted to eye level" in 47798345840, on walk build 202612062324. It passed in the push run. V2-G and GE should watch it. Grid Explorer's known WebKit walk red (EA LiDAR request blocked by access control) is unchanged.
  4. Inherited from live (Drone View 5) and unchanged:
     - Chromium (21): gridnav_parity x6, highway_rules h13[390x844], pilot_back subs_result_fly_there, pilot_browser vicinity_query_contract_states, pilot_dark toggle_by_button[390-844], pilot_hud AA x2, pilot_hwy_perf x3 (cruise_all_layers_lod3, star_pose_cruise, whole_network_view), pilot_legibility x4, pilot_v2_guard g8[390x844], pilot_view no_lidar_in_flight.
     - WebKit (35): the same Drone View reds, minus vicinity. Plus "no page errors", pilot_darkfx budget_phone_cpu_throttled, pilot_fuse_page lands_by_a_gridatlas_form_link, pilot_hwy_perf hyperjump (CDP only), pilot_inspect x4, pilot_lidar slow_4g_ring, pilot_lines3d tower_rise, pilot_offline offline_round_trip, pilot_stick x3, pilot_wide_kinds frame_work. Most of these are "CDP session is only available in Chromium", and offline_round_trip is "WebKit encountered an internal error".
  Gone (now passing): the lazy-module contract (contract_surface, module_smoke[ground], [walkhere]) in both engines, and WebKit lines3d one_clean_route and phone_cost_and_tower_cap.
  The other conditions are as V2-INT's LIVE-LOG 10:03Z section records them: 1 (preview check passed in both engines), 2 (ci.sh and cvaa GREEN on 25f97a2) and 3 (the satellite sheet is 12/12 in both engines, the published generation included). The pointer commit is ptr/v2int-dv6 d507c6b, with SHELL-1a's shell-change record. V2-INT pushes.

QA-B adds one thing to V2-QA's check. The WebKit list against 9f1d886 alone shows the three flippers as "NEW". Against 5e6c11a's run they are inherited, so with both DV5 runs as bases, WebKit has no new red of its own. Neither agent found a discrepancy in the other's numbers.

## Queue (QA-B), 11:02Z
- No later preview is pushed. V2-INT's order after DV6's pointer: V2-G d952c3c, JOY-1 3de9f7f, V2-D 75b3be7 (FLAG: dark navigator joins), then V2-S3 with V2-S2.
- V2-QA's live baselines for them are done: nav 47804348883 and hwy 47804971201.
- For each push, QA-B will read that push's own drone-view-browser run with gh api, diff it against DV5 and against the matching baseline with dvb_diff.py, and draft the ruling here. Dispatches go one at a time, agreed with V2-QA in ledger notes, and no run is ever cancelled.
