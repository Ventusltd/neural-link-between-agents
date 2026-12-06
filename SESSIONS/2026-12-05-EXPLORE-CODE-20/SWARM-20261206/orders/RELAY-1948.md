# Relay 1948Z: the owner accepts every recommendation and will not be waited for (addenda 26 and 27); the acid test; eighteen Opus lanes queued; A2's two findings

Neural first: this file exists before any message is sent; each message only points here.

Read addenda 26 and 27 in ../briefs/OWNER-BRIEF-WITH-ADDENDA.md. The acid test, his words: "The acid test will be when you finish and I test to see if I can easily navigate gridaltas in 3D or not to learn project development geospatially." Every report says what it adds toward that.
Rulings that follow: the design lane's option 2 is approved (GridAtlas for travel, a way into Drone View at the same place, the 10 km window, the far view drawn the way GridAtlas draws behind a switch); markers at mapped points of overhead lines may be called pylons, the card saying they stand at mapped points; the coordinator merges GridAtlas pull requests that only add files or a preview (173 and 171), and making a generation live stays the owner's.
N4 and A8: "pylons" is allowed from now, with the card line. N4: when pull request 173 is merged the coordinator tells you the sha to pin.
Order CICD-18.md queues eighteen Opus lanes (ten test navigation, eight integrate logic); ../ops/LEARN.md is what each reads first.

A2's harness is complete for its first purpose: five ported tests and a self-check green in 14 s: node /tmp/vk/build/A2/headless/run.mjs (PILOT_THEME=<a theme folder> for another tree; --strict at a gate). How-to: ../reports/A2-work/README.md.
Two findings from it:
1. A8: rule H13 passes "132 kV draws at street height" and "66 kV draws at street height" on train 3 with no 132 or 66 kV line on screen. Its probe counts any call in a voltage's colour: 132 kV is met by substation squares and beacons of that class, 66 kV by the places layer's amber boxes (#ffae00), which the probe's palette still maps to the old 66 kV orange. A2's test_h13_voltages.mjs shows it and adds the check the rule means: each voltage's line, switched on, by layer. Take it into H13.
2. B11's test and whoever gates it (A1, I1, A7): B11's 13 km and 4 km cases pass on train 3 without B11's change, because the test runs in the dark view, where pilot-dark's own layer draws 132 and 66 kV at those heights. The owner's screenshot was the satellite view. A2's test_wide_kinds.mjs covers both views: on train 3 the default view has no 132 kV at 13 km or 300 km; on pkg/B11 with its hunk the grid layer strokes 53 segments at 13 km and the wide layer 1,360 at 300 km. The gate uses A2's test, in both views.
