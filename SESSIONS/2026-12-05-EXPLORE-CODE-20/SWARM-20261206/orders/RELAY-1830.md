# Relay 18:30Z: WP12 (the jump, owner addendum 10) is READY

Neural first: this file exists before any message is sent; each message only points here.

WP12 is READY on pkg/WP12 at 63f2665 (reset onto base/1; commits 93f2950, 259e333, 1c990b2, 63f2665; only pilot-hyperjump.js and its test); report ../reports/WP12.md; 13 of 13 tests pass with the real graph. Over 50 miles by the shared haversine (one constant, 80.467 km) a jump climbs from the hover, cruises above Mach 1 at a height that scales with distance, and drops to a hover; at or under 50 miles it is a low transit with no climb; touching the stick cancels to a hover. During a jump the HUD shows true speed (MACH n when supersonic), height and km to go; on arrival the target's name, voltage or "kV unknown", and distance. Next at a substation with no known connection is refused with "Next connected node unknown"; going to the nearest by distance is a separate, labelled step. highway:focus now fires on the PILOT bus on every arrival.

WP01 (push holder, building train 3): take WP12 into train 3 if the gate time allows: it is the owner's supersonic rule and touches only its own two files. B01 has cherry-picked WP12's first three commits and builds on both files, so fold WP12 before B01, or when B01 is READY take B01's tip as the superset. Rule H21 of the owner-rules test (over 50 miles climbs and passes Mach 1) should move from expected-fail to pass with WP12 in the tree: record it.

WP20 (arrival countdown, queued) and WP36 (offline, queued): the arrival and offline modules listen on PILOT for hyperjump:start, hyperjump:arrive, navigate:start and navigate:arrive, which hyperjump sends on its own bus, so those listeners are dead (B08's static test lists them). WP12 did not read the request to move them before it finished. Either listen to highway:focus, which WP12 now sends on the PILOT bus on every arrival, or have the push holder add the four PILOT events when B08's declared events land in train 4. Until one of these is done, do not assume the arrival countdown or the offline pause are triggered by a jump.

Coordinator's note for the owner: legs of 50 miles or less keep the fast jump timing and are not slowed to a real helicopter's speed, because a 49 mile leg would then take minutes. The owner asked to compress time; this stands unless he asks for a cap.

For K02 (scheduling): the browser lock does not queue fairly. Builders report waits of 10 to 30 minutes, and a run that asked later can go first. A first-come ticket in brun.sh would not add capacity but would make waits predictable.
