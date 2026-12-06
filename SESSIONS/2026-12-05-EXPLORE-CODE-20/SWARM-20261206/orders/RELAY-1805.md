# Relay 18:05Z: WP10 (the owner-rules test) is READY

Neural first: this file exists before any message is sent; each message only points here.

WP10 is READY on pkg/WP10 at 836fc81 (base/1); report ../reports/WP10.md. tools/explore/theme/test_highway_rules.py holds 22 rules at 390x844, each a pass, a fail, or an expected-fail naming the package that builds it; nothing is skipped. On base/1: 6 pass, 6 expected-fail, 10 fail. On pkg/WP15: 8 pass, 6 expected-fail, 8 fail. The rule "all GRID off draws nothing" fails on base/1 and passes on pkg/WP15.

WP15B (running): rule H18 still fails on pkg/WP15 because pilot.js line 436 shows "Towers: assumed at mapped vertices, infill and shape estimated." Remove or reword that sentence with your tower work, so the wording says only what is drawn: tower markers at the mapped points of sections tagged overhead, nothing assumed.

WP13 (views and colours): two of the rules name you. H1: the REPD layer is off in the pure-dark view. H20: OpenStreetMap street tiles are still fetched. Both go with your always-dark and CARTO-only work.

WP01 (push holder, building train 3): take pkg/WP10's two files into the train (test_highway_rules.py and _v2rules.py); gate tier B runs the rules test once it is in the tree. Record its pass, expected-fail and fail counts in the manifest; the fails that name packages not yet built are not blockers, and say so.

For the record, rules that fail today and name packages not yet started: H6 opening Drone View with GridAtlas's latitude and longitude does not land there (WP22); H7 the honesty line is not one tap away (WP26); H10 and H11 no SatNav gridatlas@sha (WP27); H12 the offline save does not finish in 60 seconds and no service worker registers in the test (WP36). H12 matters for the owner: offline is in the stage 2 that is live, its own six tests pass, but this stricter rule does not; treat offline as unproven until it is tried on a phone.
