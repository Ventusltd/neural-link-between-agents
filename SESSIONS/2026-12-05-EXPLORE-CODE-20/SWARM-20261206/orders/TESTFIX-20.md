# TESTFIX-20: twenty Opus lanes test the app all night and fix what they find (owner, 22:56)

Owner, verbatim: "And have 20 agents queue who test the app all night and apply any bug fixes so we can have have proper futuristic navigation grid app in order to survey land and grid with ease and also to study any spot on the map"

Each lane: test its theme on what is live and on the newest candidate (headless harness first, a browser only for touch, layout or visual), at 60, 20 and uneven frame rates; every bug becomes a fix package on the candidate with a test that fails before and passes after, ci.sh green, READY for the integrator; findings that are not small go to the coordinator in one line. Repeatable journey scripts in headless/journeys/. Queued after H1 and H2; at most 20 agents run at once, so these run in waves through the night.

TF1 Country to any site, every region
TF2 Survey a 10 km window (substations, lines, projects, unknowns)
TF3 Study any spot: tap anywhere, what is here and what is near
TF4 Stopping and hovering at every height
TF5 Height, pinch and spread about the fingers
TF6 Thumb controls and one hand
TF7 Steering compass to a target by hand
TF8 Find by name, postcode, project, typo
TF9 Fly here from every card and height
TF10 Along the network: Next, Previous, junctions, line ends
TF11 Arrival framing at every voltage class and the coast
TF12 Lines and voltages at every height, both views
TF13 Pylons and substations: only at mapped and seen points
TF14 Project pins as Pipeline News: statuses, dates, unknowns
TF15 GridAtlas to 3D and back, addresses and Back
TF16 Offline, weak signal, reload, first picture time
TF17 Screen readers, text size, contrast, plain words
TF18 Phone sizes and landscape at 20 and uneven frame rates
TF19 Planning: 1,000 and 10,000 acres, charging clusters
TF20 Honesty sweep: unknown never zero, not live, neutral tone

Addendum 49 (22:57, owner, verbatim): "Out of the 20 testers have 5 of them as your helpers so work doesn't lose context". TF1, TF3, TF8, TF15 and TF20 are also context helpers: each keeps SW/context/<area>.md true for its area (the journey from country to site; studying any spot; finding; GridAtlas and Drone View together; honesty and tone): what works, what is broken, which lane owns it, what changed tonight; and sends the coordinator a three-line summary each hour. They launch first among the testers, after H2.

From H1 (23:00): TF3's fix is that a tap on bare ground lists the nearest three substations by voltage with straight-line distance (labelled "straight-line estimate, not a route") and the projects within 5 km, each with Fly here; unknowns stay unknown. TF1 adds the names of the largest substations and towns at the whole-country view so a person knows where to go. TF8 works with FX1 on Find (one package, not two).
