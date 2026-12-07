# Context: from the whole country to any site (kept by TF1; updated 01:32Z, 7 December)

One page. STATUS.md wins on facts. Headless numbers are page seconds from A2's harness, not a phone's.

## What works
- Find, then Fly there, reaches every site the testers chose in 3 to 5 s on train/5-pre: Beauly, Heysham, Pembroke, Indian Queens, Drakelow, Thorpe Marsh and Cleve Hill (F1 to F5, T01).
- T01's journey on train/5-pre 8b07bbf: "96 checks passed, 9 xfail" (TF1, 23:20Z).
- train/4c-pre 9e4791e: 132 and 66 kV are drawn at every height. Pylons load late and appear at 2.4 km and below, never at 6 km or higher, at Thorpe Marsh, Abham and Cleve Hill. This holds headless (0 problems) and in Chromium 390x844 with touch (TF1 23:43Z, /tmp/vk/build/TF1/out/verify-4c-9e4791e.md).
- In Chromium, a real touch tap at the whole country opens a card. A two-finger spread lowered the camera from 676 km to 52 km.
- Names at the whole country and the regional heights are on branch pkg/TF1-1 b48320d, not yet in a train: main towns and the largest substations; unknown names left out; a tap on a name opens its card. The phone cap is 3 names at the whole country and 4 at regional heights (HWY-PERF budget).

## What is broken (owner of the fix)
- In this sandbox the satellite tiles do not load (no tunnel to Esri), so Chromium shows the offline stylised grid, 81 to 91% black. On a phone with signal this is unproved. WebKit is not installed. (Coordinator and Z1 decide.)
- The fingers: a drag at the whole country turns the head instead of moving the map; the hand way still fails on train/5-pre (F1 leg 3: ends 609 km up, 289 km off). Owners: A4 and N2.
- A flight by name climbs by itself: F1 Find leg 2 rises from 316 m to 5.3 km. Arrivals can be 145 m up with the site off screen (Thorpe), or 1.8 km off with Cleve Hill off screen. Owners: WP12B and N3 (arrival).
- Go to has no network here: postcodes.io is unavailable, and it ends at the whole country. Not testable headless.
- Stick legs end 23 to 247 km short on train/5-pre within the test's time (F1 at 60 frames). Owner: N1 (speed law).
- At 20 frames, after a tap, the height rises by itself on the Cleve Hill leg, 13 small rises (316 to 345 m). Owner: unassigned; filed to the coordinator.
- Names are capped at 3 on a phone at the whole country. More names would need the HWY-PERF budget rule (test_pilot_hwy_perf.py: "<= 3 country-wide") changed, which is a ruling for the coordinator.

## What changed tonight
- 23:20 to 23:29Z: journeys run on train/5-pre: T01, F1, F2 and F3 at 60 frames; F1 and F2 at 20. The live tree and the uneven frame rate were not run: the order to divert to 4c came at 23:33Z.
- 23:30Z: the server restarted. TF1 resumed.
- 23:34Z: names package b48320d committed. Its ci.sh is queued at priority 3.
- 23:43Z: 4c-pre verified, headless and in Chromium.
- 23:50Z: lesson GA-S12 committed (school/GA-S12.md, f5cdfeb).

- 00:20Z on (VR-1): names parked as READY (pkg/TF1-1 0c052c0). TF1 moved to the ENGINE-1 ground under ART-1. First proposal: /tmp/vk/build/TF1/HUNKS/pilot.js-offline-ground.diff, a slate-to-haze ground instead of black. It conflicts with A6's ink threshold in test_pilot_horizon.py, which needs a ruling.

- 00:35 to 01:30Z, the ground (VR-1). A slate ground meant to replace the grid was built, then withdrawn when the owner said at 00:51, "Especially I love the dark view navigator mode". It is parked on pkg/TF1-ground-parked. Following his 00:53 message ("add them as additional layers and additional views"), the work is now pkg/TF1-ground 6939d7b on train/4c-pre 6405368. The stylised grid stays the default and is pinned by a test. VIEW gains "Dark navigator" (imagery off, the same look with a network) and "Slate ground" (procedural, horizon haze, land and sea from 10 km up). headless/test_ground.mjs passes 20 checks. H1's imagery stop is fixed on 4c and 5 by B06; live main still has it, and test_imagery_retry.mjs shows it. ci.sh and the picture sheet are queued (about 02:20Z).

## Lanes on this journey
TF1 (this page; names; verification), FX1 (Find and tap), A4 and N2 (the fingers), N3 and WP12B (arrival), I3 (train 5 and 4c), Z1 (release).
