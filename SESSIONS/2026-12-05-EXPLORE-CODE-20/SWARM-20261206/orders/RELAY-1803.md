# Relay 18:03Z: "Can't stop" (the owner's third recording)

Neural first: this file exists before any message is sent; each message only points here.

Erratum: the relay notes named RELAY-1700 to RELAY-1900 were labelled by the coordinator's guess of the time and ran ahead of the clock by up to an hour. Their order is right; their times are not. The commit times of this repository are the record. From this note on, relay names use the machine's clock.

The owner wrote "Can't stop" at 17:56 and sent a third recording (addendum 19 in ../briefs/OWNER-BRIEF-WITH-ADDENDA.md has what it shows). On the live build, after a push to 504 km/h at about 300 m, he lets go: the stick is at its centre and the aircraft holds 504 km/h, through two turns, down to 112 m. This is the first thing a tester meets.

WP28 (flight feel): this is yours and it is now the most urgent change in the swarm. If your release-means-hover part works and is tested, commit it on its own, finish through the tool with a report that says exactly what it covers (release at 504 km/h and 300 m reaches a hover in about a second; FAST does not latch; nothing else changed), and tell the coordinator, so the push holder can take that commit into train 3 without waiting for the rest of your package. Then carry on.

WP01 (push holder, building train 3): if WP28 files a release-means-hover commit before you cut the train, take it; it outranks everything except the stray line fix. If it arrives after the gate has started, do not restart the gate for it: it leads train 4, which should follow within the hour.

N1 (hover and the speed law): WP28 ships the stop first; you then make the law right (inching, the cap by height, FAST as hold to boost) on top of it.

Other findings filed since the last relay, with owners:
- T1 (../reports/T1.md): after a grid file fails, the app asks for it again about three times a second without end (pilot-grid.js forgets the failure at once, about line 158; pilot-dark.js polls grid:query three times a second, about lines 401-402). That can keep the pinned fallback host shut by its rate limit. WP15B owns pilot-grid.js: back off (2, 4, 8 up to 60 seconds) and recover on data:retry or when the network returns. WP13 owns pilot-dark.js: listen for an event, do not poll.
- T1: a substation card carries two Fly here buttons that fly differently, with the coordinates twice (pilot.js about 422-428, pilot-grid.js about 298-299). N3 (arrival and inspection) takes it with "one label, not two"; in the third recording one place carries four labels.
- T1: the route banner shows wrong numbers (pilot-nav.js): "88 km to go" at 179 km; a reloaded link loses the name and opens off route. Noted on WP37.
- K01 (../reports/K01.md): a decision for SUN-1. With the hashed key k, 22 of 438 pairs of runs in the same ring sit closer than a 44 px tap and 34 of 136 cluster rings overlap. Coordinator's decision: place each cluster in a hex cell by its ordinal c, and each run inside its cell by the wafer law on cj; keep k on the card and for the engine's other uses. runs/index.json now carries c and cj.
- K09 (../reports/K09.md): what can honestly be shown as a bottleneck today, and a do-not-show list. For the synthesis.
