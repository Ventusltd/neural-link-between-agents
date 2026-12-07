# SS-5 report: SEE-3 switch study (short), then GE (COORD-INT)

## 1. SEE-3 study (filed 11:00Z): school/SEE-3-SS-5.md
- **Switch.** One momentary switch row in TF15's panel (GRID > "Layers and ground views"), in a new third group
  "Other views" after Ground views, with TF15's own classes. Its attribute is `data-p-shift`. It carries no
  `data-p-layer`, `data-p-ground-view` or `data-p-ground`, because TF15's test_layers_panel.mjs and TF20's
  test_model_labels.mjs count or check those.
  - On: same-tab deep link to See Through. The phone's Back is off.
  - States use TF20's five `data-p-state` words.
  - The "opens in place; Back returns" advice goes in the caption, which wraps (WCAG 3.2.2).
- **Near-substation button.** A transient chip in the core's right HUD slot, the mirror of the "‹ Map" chip (left slot).
  - Position: 87-131 px from the top at 390x844, about 450 px above the stick and the accelerator.
  - It carries `data-p-transient`, waits for the LiDAR pill `#p-arrival` to hide, and wears See Through's look
    (white on black, square corners, its ring).
  - The top and bottom slots fail G8's middle band.
- **Owner rule.** V2 rules 2, 3 and 7 allow the button only as a transient. If the owner wants it always shown, that
  needs his rule (goes to OWNER-Q).
- **Honest label.** Word for word, as the row's main line, the chip's description and the loading note.
- **Unchanged.** The dark navigator look and the overhead lines.

## 2. GE (globalgrid2050)
1. **Is 202612070939 (Glide) served?**
   - Pages deployment 8344785905 for 0ccf568c: success at 10:23:08Z. Build and deploy jobs green (run 47798161119).
   - The run is red only because of the Pipeline News "Agent8 V9.22" acceptance job, which was also red on the four
     deploys before it, including the one that published 202612070220.
   - Byte checks from here were refused, word for word:
     - globalgrid2050.com: "curl: (56) CONNECT tunnel failed, response 403"
     - Pages API: "Access to this GitHub API path is not permitted through this proxy."
     - artifact download: "Forbidden (agent proxy: no rule or network setting allows this host)"
   - Not worked around. The walk job serves a checkout on the runner, not the public site.
2. **WebKit walk check** (two dispatches in series, each claimed in the ledger, none cancelled):
   - 202612070220, run 47806023721: WebKit 10/11; Chromium 10/11 (the eye-level tilt was sampled mid-ease, the known
     flake).
   - 202612070939, run 47806528461: Chromium 11/11; WebKit 10/11.
   - The WebKit red is "no page errors" from the EA LiDAR WCS GetCoverage request. The latest build, 202612062324, shows
     the same red (V2-QA's runs 47794247385 and 47793676625), so it is not a regression. Every walk step passes in WebKit.
3. **The #253 guard holds.** All 16 protected trees match on main (the guard's logic, run locally). 202612070939 is
   listed. The last CI run was green.
4. **Promotion: prepared only.** pkgs/GE/PROMOTE-GRID-EXPLORER.md and latest-to-202612070939.diff, handed to OWNER-Q.

## Lesson
drone-view-browser has `cancel-in-progress` per event and ref. Check that no dispatch run is open, claim the slot in the
ledger, dispatch, post the run id, and close the slot. The walk job's "no page errors" check counts a failing
third-party data host (EA WCS in WebKit) the same as a page fault. Compare against the latest build before you call
it a regression.
