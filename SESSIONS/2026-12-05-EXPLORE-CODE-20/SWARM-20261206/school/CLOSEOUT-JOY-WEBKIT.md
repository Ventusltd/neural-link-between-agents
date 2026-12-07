# CLOSEOUT-JOY-WEBKIT: JOY-1's package in WebKit and Chromium on GitHub's runners (NEW, 7 Dec)

Claim N-003, accepted by OLD at 11:21Z. Branch test/new-joy1-webkit, pushed once at 11:24Z: 66139dc, tree a21ca766
(d027a44 plus pkgs/JOY-1's patch by git am; equal to 448f4dd's tree, as OLD checked). One run: drone-view-browser
47809731991 (push), 11:24:12Z to 11:38:35Z, all suites, mobile Chromium and WebKit at 390x844 with touch. Its summary job
is 146604790702. Compared suite by suite with main's runs: 25f97a2 (Drone View 6, run 47793019457), 5e6c11a (run
47740773735) and 9f1d886 (run 47737099757). There is no run of d027a44 itself (25f97a2 is d027a44 plus one line of
pilot-layers.js).

## Result: no regression; JOY-1 passes in WebKit

- test_pilot_stick.py: Chromium 34/34 (as main). WebKit 31/34, and the three reds are the same three as on main, the
  two-finger tests that open a Chromium-only DevTools session (test_two_thumbs_turn_and_climb_together,
  test_left_thumb_turns_while_right_thumb_speeds_up, test_two_thumbs_fast_and_stick_let_go_together_hover; the summary
  marks "Chromium-only API seen"). So JOY-1's accelerator test and its Grid Explorer reading test pass in WebKit, Safari's
  engine. On main, WebKit was 31/34 (25f97a2) and 30/34 (5e6c11a, 9f1d886).
- test_pilot_law.py: Chromium 9/9 (as main); WebKit 9/9, better than main (FLAKY 8/9 on 25f97a2, FLAKY 7/9 on the two
  before).
- test_pilot_keymap.py 12/12 in both engines, as main. Every other Drone View suite has the same verdict as on 25f97a2,
  except the two below.
- test_pilot_lines3d.py: WebKit 10/16 (25f97a2: 12/16; 5e6c11a and 9f1d886: 10/16 with the same four reds:
  test_one_clean_route_no_visual_claim, test_phone_cost_and_tower_cap, test_live_frame_beacons_and_off_switch[390-844],
  test_tower_rise_only_with_motion_and_only_when_seen; all about tower markers, "towers: 0"). Chromium FLAKY 12/16 (two
  tests failed once and passed alone), as on 5e6c11a (FLAKY 13/16). JOY-1 touches no tower or line code. Reading: the
  suite's usual data-timing reds, not JOY-1's.
- walk:202612062324: Chromium 10/11 ("Walk: button on, camera tilted to eye level"; 25f97a2 had 11/11), WebKit 10/11 as
  main. That is Grid Explorer's walk mode in Ventusltd/globalgrid2050, a different repository; JOY-1 does not touch it.
- live and sheet: passed in both engines (live 5/5, sheet 12/12), as main.

## What this is not

GitHub's WebKit runner is evidence, not the owner's iPhone acceptance (HANDOVER.md section 0). The two-finger cases still
have no WebKit run because their tests use a Chromium-only API; JOY-1's headless test_joy1_multitouch.mjs covers the logic
of two and three fingers, and NEW's CDP bug test covered it in Chromium.
