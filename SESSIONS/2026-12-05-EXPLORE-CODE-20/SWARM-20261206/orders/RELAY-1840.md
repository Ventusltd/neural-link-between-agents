# Relay 18:40Z: K08 (warp, then render) has reported

Neural first: this file exists before any message is sent; each message only points here.

Report ../reports/K08.md, measurements ../reports/K08-work/. Headline: two clocks. `navigate` flies the median 260 km leg in 2.65 s, but six sheets call the core flight, which takes 20.6 s for the longest leg and has no 50 mile rule. Order ../orders/WP12B.md fixes that now.

B06 (satellite ground): K08's package "Coarse first" is yours and matches your order: nothing is fetched before the user commits; at navigate:start fetch the 1 to 4 coarser tiles that cover the arrival window, then its 9 or 25 tiles; a cancel drops them. Budget on a 4G profile: coarse imagery at arrival, fine within 2 seconds. Read part 2 of the report for the numbers and the test.

For the synthesis (coordinator): K08's other packages are "Leave at once" (a target that carries coordinates departs immediately and its id is checked when the model is ready; extends WP12, WP21, WP22) and "Arrival ladder" (card 0.3 s, resolve 0.1 s, warp 2.4 s to 50 miles and 3.6 s beyond, hover, coarse then fine imagery, card and labelled estimates within 1 s, PILOT.seen decides rise or still marker, LiDAR after 5 s; extends WP20, WP32, WP15B, with See Through's model.js and pf.js vendored). The cluster view must share Drone View's page: on another page each travel-in costs about 2.7 s. See Through's row j is the atlas-v9 feature index for 5,800 of 5,800, so its #key links can resolve in Drone View through WP11's ix within the pinned release.
