# SN1: what Drone View can take from SatNav to find places and steer (SATNAV-5, lanes S1 and S2)

Lane SN1, 6 December 2026. Your question (21:42): "study the satnav app and advise which code can be adopted in drone view if any to help us navigate better and more easily".

## The short answer

Most of SatNav's useful code is already in Drone View. One small but real gap was left, and I have closed it. When you pick a destination with **Route** (in SUBS, or "Route here" on a card, or from a SatNav link), Drone View worked out the route but the compass did not point at the place. The compass pointed only at places you had flown to automatically, so if you wanted to fly there yourself it showed you nothing. Now it points at your Route destination. Nothing else needs to be adopted now. Some parts should stay out on purpose (see the list near the end).

## What I studied

- The SatNav repository (Ventusltd/satnav at ea69138): the README, the scope page, the three diary entries and the one published preview (`preview/9698781…/nav/`: `app.mjs`, `compass.mjs`, `place.mjs`, plus the vendored `geodesy.mjs`).
- GridAtlas's SatNav in its preview generations, read only: the field-tested composition `satnav-road-to-field-202611281800` (waypoint map, field compass, gate walk), `tools/satnav/guidance/ordered.mjs`, the compact dock (`g203`/`g204-compact-dock.js`), and the place search cartridge `202611180026-place-global-search-v9-5.js`.
- Drone View on the candidate (train/4-pre 5d8926e): `pilot-goto.js`, `pilot-subfind.js`, `pilot-nav.js`, `pilot-hyperjump.js`, `pilot-compass.js`. Also R4's `pilot-words.js` (pkg/R4-1), T01's report and the F1 to F5 records.

## How SatNav finds a place

**SatNav itself does not search for names at all.** The standalone app takes a destination in only three ways: typed latitude and longitude, a pin tapped on the map, or a link such as `?latitude=…&longitude=…&name=…` (`place.mjs`). In the GridAtlas compositions, names come from GridAtlas's own search box, not from SatNav:
- **Postcodes** go to postcodes.io: a full postcode, then a postcode district (for example "DN6"), then place names.
- **Anything else** goes to Nominatim (OpenStreetMap) as a second lane.
- **REPD projects** are searched in the register itself. A whole-word match on the name scores highest, then a name that starts with the word, then the address. An exact postcode or REPD number goes to the top.
- **Typos.** No part of the estate tolerates spelling mistakes. Every match is "contains" or "starts with".

**Drone View already has all of this.** GO search (`pilot-goto.js`) took GridAtlas's postcodes.io and Nominatim lanes and says so in its header with the commit. It adds typed coordinates and OS grid references. SUBS (`pilot-subfind.js`) ranks substation names the same way, using the estate's own name normaliser, so "bishops stortford" finds "Bishop's Stortford". Nothing more is worth taking for search.

**What stays unsolved (T01, F1 to F5).** From the whole country nothing is named, so you have to know where your site is. SatNav cannot help with that: it has no names. Possible fixes are names drawn on the map at height, or a search that forgives typing slips on a phone (for example "Thorp Marsh"). Both are new work, not adoption. I did not build either.

## How SatNav gives directions and shows where you are

- **Direction and distance.** `compass.mjs` `guide()` gives the straight-line bearing and distance to the target. It shows no arrow when the GPS fix is older than 10 seconds or less accurate than 30 m, and none when you are already inside the GPS uncertainty. It always says "straight line, access unverified". **Already in Drone View**, copied word for word with its source recorded, inside `pilot-compass.js`. That is the magenta bug on the heading tape and the "target · bearing · distance" row.
- **Phone compass heading** (iOS heading, corrected with the world magnetic model). **Already in** `pilot-compass.js`, copied word for word.
- **Route, legs, arrival** (`ordered.mjs`, `route-follower.mjs`). You "arrive" when you are within 15 m once GPS error is counted. The distance left is the next leg plus the rest of the legs. You get an off-route warning only on legs of 1 km or less. **Already in** `pilot-nav.js`, with straight air legs, turn words ("Bear left", "Turn right") and an arrival time.
- **The screen (S2).** The SatNav screen is one dial with north at the top and an arrow, two big numbers ("STRAIGHT-LINE DISTANCE", "TRUE BEARING"), position and accuracy lines, and Start and Stop buttons. The GridAtlas dock is a 2×4 grid of buttons (SATNAV, GRID, SUBS, LAYERS). **Drone View's top strip should not copy either.** The dial would need room on screen and the dock would add buttons; both break "no new permanent buttons". Drone View already has the better form for flying: a tape in which the heading is at the top, with the target bug on it. It also has a sentence giving the distance and bearing in words. The thing to take from the SatNav screen is a habit, not code: **always say "straight line" next to a distance, and say "unknown" rather than draw an arrow you cannot trust.** Drone View already does both.

## What I built

**`pilot-aim.js` (1,000 bytes, branch pkg/SN1, commits 07e38fc and 01d38ba).** When SatNav builds a route, its destination becomes the compass's target. After **SUBS → Route** (or "Route here", or opening a SatNav link):
- the magenta bug on the heading tape points at the place;
- the compass row gives the true bearing and the straight-line distance.

So you can fly there by hand. It never steers, adds no button, and loads no data. A later automatic flight still sets its own target, as before. This is what S4's steering pointer needs for "a name found" without flying: it reads the same `PILOT.compass.target()`.

**How it was checked, with no browser.** A new test, `headless/test_aim.mjs`, runs on A2's test bench (the page's own code in node). It starts near Sheffield, 33 km from Thorpe Marsh, and uses Route to Thorpe Marsh. Results:
- the drone does not move;
- the compass target is Thorpe Marsh, to the north-east, about 33 km away;
- holding D to turn by hand keeps the target;
- a later flight takes over;
- a SatNav-style link opens with the target already set.

9 of 9 checks pass. On the candidate without the new file, the four target checks fail, which proves the gap was real. A2's own six test files still pass with the new file added. The no-browser check of the whole tree (ci.sh) is green: 0 broken, 18 expected (other packages not yet merged). That run had the one line for the page file applied (`/tmp/vk/build/SN1/HUNKS/pilot.html.diff`). The page file belongs to WP01, so that line goes in as a hunk; without it, two order tests fail. It has not been seen on a phone. **To check it on your iPhone:** SUBS, type a substation, tap Route, close the panel, and turn. The magenta mark on the heading tape should stay over the place.

## Adopt, do not adopt, and the photon rule

| SatNav piece | Verdict | Why |
|---|---|---|
| `compass.mjs` guide, heading, magnetic model | Already adopted, word for word with blob ids (`pilot-compass.js`) | This is the right way to take code. Keep it. |
| `geodesy.mjs` (distance, bearing) | Already adopted (bound to `PILOT.geo`) | One Earth radius across the whole estate. |
| `place.mjs` link format (`?latitude=&longitude=&name=`) | Already in `pilot-nav.js`, but **retyped** ("ported") | It breaks the photon rule ("never copy and edit"). When `pilot-nav.js` is next opened, replace it with a word-for-word copy, as `pilot-compass.js` does. |
| `route-follower.mjs` (off-route, progress) | Already in `pilot-nav.js`, **"adapted"** | Same rule break. It works and its tests pass, so this is cleanup, not urgent. |
| GridAtlas postcode and place search lanes | Already adopted (`pilot-goto.js`), linked to the live services, nothing bundled | Done right. |
| `ordered.mjs` arrival (15 m plus GPS error) | Do not adopt | It is a walker's rule for GPS. The drone knows its position exactly. `pilot-nav.js` has its own arrival. |
| REPD register search (DuckDB, 35 MB engine) | Do not adopt | Far too heavy for the 1.2 MB first-load limit. Drone View's REPD layer covers projects. |
| Field survey, gate walk, layout import, offline plan, wake lock | Do not adopt | These are for walking a real site. They have nothing to do with flying a 3D view. |
| The GridAtlas dock and SatNav dial | Do not adopt | They would add buttons or panels. Drone View's tape and sentence do the same job. |
| The ground handoff ("walk there with SatNav") | Not yet | It would be valuable: Drone View picks the site and SatNav walks you to it. But the field-tested SatNav does not accept a destination in its link, and the standalone preview could not be checked without the web. Revisit once SatNav publishes a page that takes `?latitude=&longitude=`. Drone View already writes that link (`PILOT.nav.link()`). |

**A side finding.** The outside review in SatNav's diary claimed that `nav/app.mjs` has syntax errors. They are not real. All three preview modules pass `node --check`. not a vaccine: a one-off check of an outside claim.

The finding that `pilot-nav.js` retyped SatNav code: not a vaccine: whether a header's "ported" or "adapted" means the code was edited is a judgement; a data check could only flag the words.

## Toward your acid test

"Can I easily navigate GridAtlas in 3D": after this change, a place you look up by name stays marked on the compass while you fly to it yourself. That is the first half of a steering compass, and S4's pointer builds on it.
