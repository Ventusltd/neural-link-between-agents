# WP15B report: tower markers where the source says overhead line; PILOT.seen; cables drawn; grid-file backoff

Branch pkg/WP15 in /tmp/vk/build/wt/WP15, rebased cleanly onto base/2 (1b975ca). Not pushed. Commits on base/2: f4f9ff3, f55b395 (WP15), 28bd7e2, 40be476, d805f31 (WP15B).
Order: orders/WP15B.md including Addendum 17; RELAY-1735, 1745, 1805, 1822/1824, 1900, 1803 (T1).

## What is built
- SEEN-INDEX (pilot_lines3d_place.py, generated block inside pilot-lines3d.js, about 6 KB of base64 bitsets, no geometry).
  It is built from the OpenStreetMap tags in GridAtlas v7 (Ventusltd/globalgrid2050@bec6cdd, repd_grid_atlasv7/data) against the
  atlas-v9 release (Ventusltd/gridatlas@98b5004c). `--check` passes, and `--report` writes the counts below (seen-report.json).
  - Section rule: 'seen' means power=line with no underground, underwater, subsea or tunnel location and no tunnel tag, or power=cable
    with an above-ground location tag (overground, overhead, surface or bridge) and no tunnel tag. Every other release section is 'hidden'.
    Tower markers go only on power=line sections that are 'seen' AND whose release vertex i equals source node i (within 1e-5 degrees,
    i.e. rounding). A vertex is a line point, not a mapped tower (See Through study: 10.4% of release vertices differ).
    The v7 files carry no power=tower or pole points, so the markers sit at the line's mapped points.
  - Substation rule (v9 feature i is v7 feature i; checked as identical coordinates and voltage on all 5,800):
    - 'seen' if tagged location=outdoor;
    - 'hidden' if tagged location=indoor or underground, layer < 0, or building=* other than "no";
    - otherwise 'seen' if at least one 'seen' power=line section ends within 300 m (at the substation nearest that end);
    - 'hidden' if only cables end there;
    - else 'not recorded'.
- PILOT.seen(asset) returns 'seen', 'hidden' or 'not recorded'. It accepts:
  - a packed line code;
  - {type:'section', kind, feature, n, release, props} or {type:'section', code};
  - {type:'substation', index} or {type:'substation', props};
  - {type:'substation', lat, lon}, which uses the packed substation within 100 m.
  It is defined in pilot-lines3d.js and is also on PILOT.lines3d.seen. Substation cards carry a "Seen from above: ..." line.
- Tower markers: drawn only where towerOK (overhead, 'seen', on source nodes), at the mapped points, with no infill and none at coarse level of detail.
  - They follow the GRID switches, since the lines draw only when switched on.
  - They follow WP14's budget: none when caps.towers is false or during a jump, and a phone cap of 80.
  - They stand up over 1.2 s when they come into view. They do not animate under reduced motion.
  - Nothing that is not 'seen' ever animates.
- For N4 (pilot-pylons.js): PILOT.lines3d.seenPoints(kind, box) returns [{id, kind, kv, name, seen:'seen', pts: Float32Array lat,lon...}] for the
  marker-eligible sections of a voltage switched on in GRID. PILOT.lines3d.markers(false) turns my minimal markers off once N4 draws towers.
- Cables: every cable section still draws its route in its voltage colour. The release test asserts all 2,639 cable features are packed
  (414 / 1,445 / 365 / 415) and that the counts match the index.
- The places layer in pilot.js defers to the grid module wherever that module holds GridAtlas's complete file for a voltage (or the substations),
  so the partial tour-place extract is drawn only where the full data is not loaded.
- pilot-grid.js backoff (T1): a failed file waits 2, 4, 8 up to 60 s before the next automatic attempt. data:retry, the panel Retry and the
  window 'online' event ask at once.
- Wording (RELAY-1805, rule H18): "Towers: assumed at mapped vertices, infill and shape estimated." is replaced by "Tower markers only at the
  mapped points of sections tagged as overhead lines; none assumed."
- Card wording: "Overhead line (as tagged in OpenStreetMap). Tower markers at the line's mapped points." / "Overhead or underground: not
  recorded." / "Underground or subsea cable (as tagged in OpenStreetMap). Drawn as its route; nothing is animated." The v7 source is named with
  "© OpenStreetMap contributors (ODbL)".
- WP13's palette hunks for pilot-grid.js and pilot-lines3d.js are applied (GridAtlas colours; 66 kV is magenta).

## Counts (release atlas-v9 against v7 tags)
| kV | sections | seen | hidden | not recorded | sections with markers | marker points | seen lines off their source nodes (no markers) | lines tagged underground | cables tagged above ground |
|---|---|---|---|---|---|---|---|---|---|
| 66 | 1171 | 755 | 416 | 0 | 206 | 3859 | 549 | 2 | 0 |
| 132 | 6227 | 4772 | 1455 | 0 | 1412 | 18841 | 3357 | 13 | 3 |
| 275 | 2935 | 2571 | 364 | 0 | 646 | 6807 | 1924 | 0 | 1 |
| 400 | 4106 | 3749 | 357 | 0 | 1312 | 17831 | 2378 | 1 | 59 |

Substations (5,800): 1,591 seen, 853 hidden, 3,356 not recorded. Many distribution substations have no 66 kV+ line in the release and no tag, so they come out "not recorded".

## The ten best-known substations that come out hidden or not recorded (for the owner to check on the satellite)
1. City Road Substation, 400 kV, hidden: only cables arrive (4). 51.53041, -0.09585
2. New Cross Substation, 400 kV, hidden: only cables arrive (2). 51.48377, -0.05906
3. Highbury Substation, 400 kV, hidden: only cables arrive (3). 51.56150, -0.11350
4. Kensal Green Substation, 400 kV, hidden: only cables arrive (3). 51.52623, -0.22416
5. New Cross Substation, 275 kV, hidden: only cables arrive (7). 51.48474, -0.05850
6. Leicester Square Substation, 132 kV, hidden: tagged indoor, underground or building. 51.51037, -0.13011
7. Shorts Gardens Substation, 132 kV, hidden: tagged. 51.51531, -0.12361
8. Duke Street Substation, 132 kV, hidden: tagged. 51.51314, -0.15153
9. Limeburner Lane Substation, 132 kV, hidden: tagged. 51.51484, -0.10309
10. Moreton Street Substation, 132 kV, hidden: tagged. 51.49009, -0.13486
Note: offshore platforms (man_made=offshore_platform) follow the rule strictly, so they come out hidden when only subsea cables arrive. The owner may want them treated as seen.

## For other builders
WP20 (arrival), WP32 (landmarks), WP12 (jump), N4 (pylons) and whoever lifts See Through's model: PILOT.seen exists. Ask it before
animating anything (towers standing up, a substation rising); anything not 'seen' gets a still marker. N4 reads
PILOT.lines3d.seenPoints(kind, box) and calls PILOT.lines3d.markers(false) when it takes over.

## Not done / open
- B11's hunk for pilot-grid.js (voltages per height from caps(v)) has not arrived. WP19's level-of-detail hunk has not arrived either.
- The places layer (pilot.js) still uses pilot.js's own KV colours when it draws (only where the grid data is not loaded). The palette change there is WP13 or WP01's to make.

## Tests
- Command: `/tmp/vk/build/bin/brun.sh WP15 python3 -m pytest -q tools/explore/theme/test_pilot_lines3d.py`. Result: 17 passed. Run in the background with a long timeout.
- What the tests cover:
  - a cable draws its whole route and zero towers;
  - a tagged line of 5 segments draws exactly its 6 points;
  - the central London tunnels draw zero towers (release data);
  - all GRID off over London gives zero strokes;
  - reduced motion gives no rise, and normal motion gives a rise that stops;
  - PILOT.seen cases, including City Road and Leicester Square as 'hidden';
  - the release counts equal SEEN-INDEX;
  - seenPoints('400') returns 1312 sections;
  - a failed file backs off, and data:retry and 'online' ask again;
  - the wording test (no tower claimed that is not mapped).
- The auditor's T2 repro, test_repro_places_ignores_grid_toggles.py: passed (places ink 2700 -> 0).
- `pilot_lines3d_place.py --check`: passes for both PLACE-INDEX and SEEN-INDEX.
- Screenshots are in /tmp/vk/build/WP15/shots/. My markers are deliberately minimal (a 1 px pale tick with a cap) and barely visible in
  lines3d-release-390x844.png; the test confirms they are drawn. N4 replaces them.
- pilot.js hunk for WP01/WP09: /tmp/vk/build/WP15/HUNKS/pilot.js.diff (against base/2). It touches the header lines 13 and 16-18, :93, buildPlace :248-261,
  flyToPlace :345-348, nearest() (old :389 removed), the place context sentence :436, and gridHas/gridOn/drawPlaces :733-751.
