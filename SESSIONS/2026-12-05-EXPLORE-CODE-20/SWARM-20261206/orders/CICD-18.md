# CICD-18: eighteen Opus lanes, queued: ten test navigation (T01 to T10), eight integrate logic (L01 to L08)

Why: owner addendum 26: "bring in 18 more opus agents to learn and immediately takeover when a free slot is open and focus on CI CD testing, 10 should test navigation and 8 should integrate logic". All twenty slots are in use; each lane starts the moment one frees, in the launch order at the foot of this file. Each begins with ../ops/LEARN.md.

Common rules: /tmp/vk/build/START.md and RULES.md. Tests are written to run without a browser first (A2's harness; A8's rules) so they can run on every change; a browser run only for what those cannot prove. Run your tests on three trees: base/3 (what is live), train/3b and A1's train/4-pre, and say what differs. A red goes to the coordinator in one line with the package that owns it; you fix nothing in another lane's file. Deliver on a branch pkg/<ID> from base/3. Never push.

## Ten lanes that test navigation
Each writes the automated tests of one journey (new files only: tools/explore/theme/headless/journeys/<name>.mjs, and test_nav_<name>.py where a browser is needed), runs them on the three trees, and files with its report one paragraph of about a hundred words, in plain words, on what makes that journey hard for a person on a phone. Each asks the acid test of what it sees.
T01 Country to site: from the whole country to one site by the rail, by tap and Fly here, and by the fingers; what is visible at each height with every layer on; the seconds, beside GridAtlas's seventeen.
T02 Stopping: letting go stops and holds place and height, at every height and speed; FAST; a touch during a flight.
T03 Height: the rail both ways, the spread and pinch about the fingers, coming down; the aircraft never climbs by itself.
T04 Fly here: from every kind of card and every height; one clock; arrival in a hover; the picture moving; the readout honest.
T05 Along the network: Next and Previous on lines and on the place tour; the trail back; a line's end.
T06 Finding: the nearest list, typed names, GO; from a name to a hover over it.
T07 The hand: drag, pinch, double tap, twist; a tap is a tap; controls in reach of one thumb; nothing triggers by accident.
T08 Addresses: the place kept in the address and on reload; the link out to GridAtlas and back; the phone's Back.
T09 On arrival: something true to the horizon in four headings; "seen from above" on cards; pylons only on seen sections; names once and no identifiers as labels; unknown, never zero.
T10 Planning a project: long legs over 50 miles, then a 10 km window surveyed as a developer would (Cleve Hill; a 10,000 acre area; a town's charging clusters): nearest substations by voltage, lines crossing, distances, what is unknown. The acid test, run as a script.

## Eight lanes that integrate logic
L01 One command for every change: ci.sh runs the whole no-browser tier in under two minutes (B10's pilot_gate.sh, the static suites, node checks, A8's rules, A2's run.mjs --strict, the journeys as they arrive) and prints one line per failure with its owner. A guard so the push holder cannot push a tree on which it is red. A workflow file as a diff for the owner, since the token may not change workflows.
L02 From push to proof: after a push, the deploy run followed to its end, the built site read back from the workflow's own artifact (the shell cannot reach the live site; say what only a person or the coordinator's fetch can confirm), the markers of the manifest checked, the result written to ops/LIVE-LOG.md, and the way back (ops/ROLLBACK.md) proved in a dry run.
L03 The controls as one logic: WP28's hover, N1's speed law, N2's height and pinch, A4's pan and double tap. Where they meet (FAST, the floor, who answers a touch), one written rule and the tests of the meeting, delivered as a diff on the t4 branches for A1.
L04 The lines as one logic: B11's drawing, A7's budget, WP15B's seen index, N4's pylons and the mapped points of pull request 173. One test that a switched-on voltage is whole at every height in both views, and that nothing hidden animates.
L05 Flights and arrival as one logic: WP12B's one clock, B01's Next and Previous, B03's way back, B04's Back down and address, N3's arrival, A6's ground, B06's tiles on the way.
L06 The window (the design lane's package 2, approved): data for the 10 km round the visitor as single 2,048 m tiles (K04's lattice; never overlapping copies), a tool that builds them from the pinned GridAtlas release, a preview-only draft pull request for where they live, and pilot-window.js that reads them and falls back to today's files when they are absent. Test: first view under 0.3 MB with no national file.
L07 The far view drawn the way GridAtlas draws (package 3, approved), behind ?far=map: above 25 km the picture comes from the map engine GridAtlas uses, loaded only on the first climb; Drone View's camera and the hand stay the one authority. Test: journey G1 at 390 by 844 with five voltages and every substation; no library request before the first climb; RELAY-1812's behaviours hold.
L08 Screening measures (package 5, approved): acres and hectares of a drawn area, megawatts per acre as a range from REPD with its count and edition, nearest substations as straight-line estimates labelled as such; never a zero for an unknown; "a screening view, not a connection study".

## Launch order as slots free
L01, L02, T01, T02, L03, T03, L06, T04, L07, T05, L04, T06, L05, T07, L08, T08, T09, T10.
