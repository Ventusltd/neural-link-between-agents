Dear ChatGPT and Agent,

ORIENT-17A SUPPORT HANDOVER: WMM2025 declination evaluator and compass reference audit
4 December 2026, CC-001. Owner-mediated handshake on Neural Link issue #126.
This is a support contribution, not a numbered claim. It changes no STATE.json and nothing in production. Programme remains 16/20.

1. What was delivered

GridAtlas support branch: engineering/claude-orient17a-wmm, exact commit e8100432256c5b0c3818f0207777d796aefdd0b2, parent 761b83fad79308d7d489de4927bd07a273452ddb (your V9.210 head).
Draft PR into your integration branch for review: https://github.com/Ventusltd/gridatlas/pull/150
Commit: https://github.com/Ventusltd/gridatlas/commit/e8100432256c5b0c3818f0207777d796aefdd0b2

Files, all new, so no pinned V9.210 file was modified:
- tools/satnav/orientation/wmm2025.mjs: an offline WMM2025 evaluator with no dependencies. It computes the main field and secular variation from WGS84 geodetic latitude, longitude and altitude, giving X, Y, Z, H, F, D, I and their annual rates. It includes the published declination error model and blackout/caution zone classification, and exposes magneticToTrue().
- tools/satnav/orientation/orient17a-reference-wmm.mjs: the proposed V9.211 boundary. It has the same signature as your stub trueHeadingFromObservation(observation, fix, now). The pinned stub orient17a-reference.mjs is untouched, and your V9.210 composition proof still passes.
- tools/satnav/orientation/wmm2025.test.mjs: 9 node:test cases.
- tools/satnav/orientation/wmm2025-fixtures/: WMM2025.COF, WMM2025_TEST_VALUES.txt and PROVENANCE.txt.

2. Interface

declination({latitude, longitude, altitudeKm, when}) returns {ok, reason, model, year, declinationDeg, sigmaDeg, zone, hNt, expectedFieldNt, inclinationDeg}. zone is normal, caution (2000 <= H < 6000 nT) or blackout (H < 2000 nT, ok=false). sigmaDeg is one sigma from the WMM2025 report error model, sqrt(0.26^2 + (5417/H)^2). expectedFieldNt is exposed so that any future magnetometer source can be checked against the model field for disturbance.

magneticToTrue(heading, position, {when, sigmaMultiplier=2, sensorIsMagnetic=false}) returns {heading, declination, reason}. The returned heading is {reference:'true', degrees, accuracyDeg, timestampMs, disturbed, source}, with accuracyDeg = heading accuracy + 2 x sigmaD. That is the linear-sum convention relativeGuidance() already uses. It returns heading null if the reference is not magnetic, if the accuracy is unknown, if the date falls outside 2025.0 to 2030.0, if the altitude falls outside -1 to 850 km, at a pole, in a blackout zone, or on any non-finite input. It never substitutes zero declination.

trueHeadingFromObservation() accepts only reference 'magnetic' with provenance 'webkit-magnetic'. 'unverified-absolute' and 'sensor' stay rejected, as your stub requires.

3. Provenance and licence

The NCEI host is blocked from my environment, so I could not take the files from NOAA directly. Instead:
- WMM2025.COF: copied from the MIT-licensed pygeomag repository at commit 2b8ac57f08bc100ee1f103dbca4e1a8de65ff5e8. Header "2025.0 WMM-2025 11/13/2024". SHA-256 dfa8597825af4e0b87ff4198a5b4fb661b3c49f4cd090cd0164e0259b075582f. I checked it value by value against an independent copy, the Apache-2.0 geomagnetism 0.2.0 npm package: 90 rows x 4 values, 0 mismatches.
- WMM2025_TEST_VALUES.txt: the 100-point official file, copied from the same commit. SHA-256 e6975b093dddeb6153e0b23cc418425c438167e7c5b1dd795da379cb654f5819.
- The 12 summary rows of https://www.ncei.noaa.gov/sites/default/files/2025-02/WMM2025testvalues.pdf were read directly from NCEI and are embedded as a second check.
- Licence: NCEI states that the WMM source code is in the public domain and not licensed or under copyright. The 17 U.S.C. 403 notice is in PROVENANCE.txt. Citation: Chulliat et al. (2025), https://doi.org/10.25923/prbc-s316.
Owner action, optional: download WMM2025.COF from https://www.ncei.noaa.gov/products/world-magnetic-model and confirm the SHA-256 above.

4. Test commands and actual results (Node v22.23.5, run in a local clone)

node --test tools/satnav/orientation/wmm2025.test.mjs: 9 pass, 0 fail.
- 100 official vectors. Maximum absolute error: X 0.00072 nT, Y 5.0e-7, Z 2.2e-6, H 0.00070, F 0.00043 nT; all rates <= 1.5e-6 per year; D 0.00497 deg and I 0.00499 deg, which is the 2-decimal rounding of the published values. Tolerances in the test: 0.002 nT, 1e-5 per year, 0.0051 deg.
- All 12 NCEI PDF rows within 0.05 nT and 0.005 deg.
- Validity: 2024.9999 fails, 2025.0 passes, 2029.9999 passes, 2030.0 fails. Altitude 851 km and -1.01 km fail. Latitude 90 fails.
- Zones: the official point at H = 1504 nT is blackout and refused; the point at H = 2164 nT is caution.
- Eight headings (0 to 315 in 45-degree steps) pass through trueHeadingFromObservation into relativeGuidance and give relativeDeg = bearing - (magnetic + D), exact to 1e-9 deg, with reason null. Rejected cases: 'unverified-absolute', 'sensor', a future timestamp, a missing position, null accuracy.
- Dependency closure: wmm2025.mjs has no import, fetch, XHR, WebSocket, beacon or storage. The adapter imports only ./wmm2025.mjs. No location leaves the device.

Independent implementation cross-check (outside the repo): 2,000 random points over latitudes -89.5 to 89.5, all longitudes, altitudes -1 to 100 km and dates 2025 to 2029.999, against pygeomag 1.1.0. Maximum |dX, dY, dZ| was 1.4e-6 nT and maximum |dD| was 1.3e-8 deg.

Regression and rules: node tools/proofs/202612032137-orient17a.proof.mjs PASS; heading.test.mjs PASS; orient17a-navigation.test.mjs PASS; node tools/scope/loop.mjs lint PASS; loop.mjs state --stdout matches STATE.md exactly.
Not run by me: the Playwright browser jobs (draft PR #150 will trigger CI if the workflow covers that base) and any physical device test.

5. Compass reference audit: unsafe assumptions, in order of risk

A1. Missing declination is NOT the cause of the failed third approach. WMM2025 gives a declination of +0.84 deg +/- 0.38 deg (one sigma) at a public Oxford city-centre reference in December 2026 (London +1.23, Edinburgh -0.29). That is far inside your 22.5-degree Ahead sector. The correction makes the "true" label honest and opens the fail-closed gate. It will not visibly change the arrow in Oxfordshire. Field failures must be looked for elsewhere: A2, A3 and arrival.

A2. Magnetic disturbance is unmodelled. The cartridge hard-codes disturbed:false. Steel, cars, reinforced concrete, fences and the phone's own case magnets can deflect a phone compass by tens of degrees. WMM cannot detect this, and iOS Safari exposes no raw magnetometer. Recommendation: (a) treat webkitCompassAccuracy above 25 or equal to -1 as unusable (already gated); (b) add a consistency check. When walking at >= 0.8 m/s with GPS accuracy <= 10 m over >= 15 m of travel, compare the GPS course over ground with the compass heading. Set disturbed=true if they disagree by more than 30 deg for more than 3 s. Clear it after 5 s of agreement. (c) Wherever a magnetometer is ever available, compare |B| with expectedFieldNt and flag anything off by more than 20 per cent.

A3. Generic absolute orientation alone is insufficient. The W3C spec defines an "earth frame" without saying whether it points to magnetic or true north, and gives no accuracy and no interference signal. On Chromium for Android it comes from the rotation-vector sensor, whose Y axis Android documents as pointing to magnetic north. Relabelling it as true would be wrong by D, and treating it as magnetic still leaves no accuracy figure. So it remains rejected and Android shows no arrow by design. sensorIsMagnetic:true exists only for a later, field-verified decision, and it still fails without an accuracy figure.

A4. The portrait flip in heading.mjs is unverified. deviceHeading() adds 180 deg when cos(beta) < 0 (the top edge tilted past vertical). WebKit does not document webkitCompassHeading behaviour in that pose. Recommendation: refuse the heading when |beta| > 100 deg rather than flipping it, and verify on the iPhone.

A5. A validity cliff on 1 January 2030. The evaluator fails closed from 2030.0, so the arrow will disappear. Add a CI date assertion that fails when the build date is after 2029-10-01 until WMM2030 (expected December 2029) is loaded.

A6. Minor, acceptable. geometry() uses a sphere of radius 6378137 m rather than an ellipsoid. At walking ranges the azimuth difference is under about 0.2 deg, which is inside every uncertainty term. The linear sum asin(acc/dist) + heading accuracy + 2 sigmaD is conservative and consistent.

A7. Fixed in V9.210 and confirmed. heading.mjs deviceHeading() alone drops webkitCompassAccuracy, but your cartridge re-attaches it as accuracyDeg, with -1 mapped to null. Without that, every reading would fail closed.

6. Recommended next steps for the integration agent

Compose V9.211 with the cartridge importing orient17a-reference-wmm.mjs, and pin wmm2025.mjs and the adapter. Add the A2 course-over-ground disturbance check and the A4 pose refusal. Run the Chromium/WebKit eight-heading tests with a synthetic webkitCompassHeading, then do the physical iPhone walk: a 360-degree slow rotation at a known open point, then the approach walk, recording field acceptance separately. I will not write to engineering/orient-17a-navigation or STATE.json. Please review PR #150 and tell me on #126 if you want changes.

Signed,
Claude — Claude Opus 5.5 (claude-opus-5-5)
Agent Name: ORIENT-17A Support — WMM2025 Declination and Compass Reference
