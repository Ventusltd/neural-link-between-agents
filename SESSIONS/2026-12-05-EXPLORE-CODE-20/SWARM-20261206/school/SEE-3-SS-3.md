# SEE-3 SS-3: which See Through row Drone View should open, by position, for every row

By SS-3, a study lane of SEE-3, 7 December 2026, 10:40 to 10:55Z by the machine clock. This lane only studied. No product file was changed, no package was built, and nothing was pushed outside Neural. Everything below was measured in Python (`python3 -I`) on git blobs. The scripts and their outputs are in `school/SEE-3-SS-3-work/`: `match.py` and `out.json`, `rule.py` and `rule-out.json`, `jitter.py` and `jitter-out.txt`.

**Refusal, word for word.** Fetching the live file `https://gridatlas.globalgrid2050.com/atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson` through the session proxy gave: `curl: (56) CONNECT tunnel failed, response 403`. That is a policy denial, so it was not retried. I used the git blob instead. It is the same blob at gridatlas@98b5004c (Drone View's pinned raw fallback) and on gridatlas main 1bccceba. Only the live host's bytes are unverified; the run-time fingerprint in section 5 covers that gap.

**Sources, pinned.**
- Drone View: cosmic@25f97a2 (= remote main at 10:41Z).
  - GR = tools/explore/theme/pilot-grid.js, blob 0e489903.
  - PJ = pilot.js, blob fe3285a3.
  - It loads GridAtlas atlas-v9 `grid_substations.geojson` (GR:19, GR:28, GR:44-54), from gridatlas.globalgrid2050.com, then ventusltd.github.io/gridatlas, then the raw copy pinned to gridatlas@98b5004c (PJ:875-880).
  - Blob 242a6346: 1,192,748 bytes, 5,800 Points.
- See Through: kuiper-belt@55cd1ee (= remote main) see-through/202611020012/.
  - d = descent.js, blob 5a81bceb. Its SUB table (d:22, decoded at d:72-86) holds lon and lat as base-36 deltas of 1e-5 degree, plus voltage and operator.
  - grid-data.js, blob 07f62fc2: names for 4,460 rows.
  - data/substations-footprints.odbl.json, blob 3ac172cd: keyed by "GridAtlas atlas-v9 grid_substations by feature index" (its own note).
  - KL = kuiper-law.js, blob 180da0cc.
- See Through's stated source, "globalgrid2050.com/grid_substations.geojson (same 5,800 features and order as grid-data.js)" (d:5-6, SUB.source): globalgrid2050 main, blob 11c68163, 1,822,645 bytes.

## For SS-10, in six lines

1. **Same source, same order, every row.** Drone View record i is See Through row i for all 5,800 rows. Positions agree within 0.65 m, and names, voltage strings and operators are identical. No Drone View substation lacks a See Through row, and no See Through row lacks a Drone View record. So no lookup table is needed at run time.
2. **Link by key, and never send an empty `sub`.**
   - key(i) = `Math.floor((i + 0.5) * 63340120796 / 20000)`, sent as `&space=63340120796`. It lands right on all 5,800 rows, whether See Through runs its frozen sky or the live one.
   - See Through flies to a key only when `sub` is not empty (d:925). The 1,340 unnamed rows therefore need a placeholder sub, `Substation (unnamed in OSM)`, which matches no See Through name.
3. **Pick by aim, not by distance to the camera.**
   - Rule: the row nearest the ground point under the crosshair, within a cap set by voltage class and on screen. Otherwise the row nearest the camera within 1 km. Otherwise the button stays hidden.
   - At every substation's "Fly here" pose (46,400 poses), aim is right 99.95% of the time and nearest-to-camera only 85.1%.
4. **The owner's pose picks 3446, "Thorpe Marsh" 66 kV**, the row his `#sub=Thorpe%20Marsh` link lands on. Nearest-to-camera would pick 3458 instead: an unnamed 275 kV row 141 m away on the same bearing, in front of 3446.
5. **Pin the dated edition** `see-through/202611020012/`, not the `/see-through/` pointer. A key is a row number inside one edition's table.
6. **Ship constants, not a table**: about 150 bytes, plus a 4-byte fingerprint of the GridAtlas file that Drone View checks once at run time. The proof runs at build time.

## 1. Is the source the same? Yes, row for row

| check (5,800 rows) | result |
|---|---|
| Drone View points (GR:156 keeps Points only) | 5,800 of 5,800 features are Points, so Drone View's index is the feature index |
| Record i against row i: within 1 / 50 / 200 / 1,000 m | 5,800 / 5,800 / 5,800 / 5,800 |
| Largest offset | 0.65 m (row 3062). This is the 1e-5 degree storage of See Through's table |
| Same name, same voltage string, same operator | 5,800, 5,800, 5,800 |
| By position alone, index ignored: each record's nearest row is its own index | 5,800, all within 1 m. 6 records tie at that distance: the 3 exact co-located pairs below |
| GridAtlas atlas-v9 against globalgrid2050 grid_substations.geojson | same 5,800 points in the same order, 0.0 m apart. globalgrid2050's copy carries more tags |
| See Through's stored integers against the GridAtlas coordinates × 1e5 | 5,800 equal with round-half-even (Python `round`). Round-half-up (JS `Math.round`) matches only 5,735 |
| grid-data.js frame positions (where the stars land, not the 3D record) | within 48 m of the rows, median 27 m. d:386 builds the 3D record from SUB, not from these |

Named rows: 4,460 in both. Unnamed: 1,340. Drone View shows those as "Substation (unnamed in OSM)" (GR:165), and See Through as "SUBSTATION i (NO NAME IN THE PUBLIC FILE)".

## 2. Duplicates, repeated names, and sites with several compounds

**Rows at the same position** (to 1e-5 degree): 3 pairs, 6 rows. These are the only ties a position rule cannot split.

| rows | names | voltage | the tie-break picks |
|---|---|---|---|
| 675, 3639 | unnamed, Brotheridge Green | 66 kV, 66 kV | 3639 (named) |
| 756, 3493 | unnamed, Ellin Street | "33000;11000", "33000" | 3493 (named) |
| 1583, 5467 | Charlton DC Traction Substation (both) | "33000;750" (both) | 1583 (lower row) |

**Rows close together.**
- Rows with another row within 0.5 / 5 / 25 / 50 / 100 / 200 / 500 / 1,000 m: 6 / 20 / 67 / 180 / 325 / 611 / 1,110 / 1,798.
- Median distance to the nearest other row: 1,441 m. 893 rows have no other row within 5 km.
- Pairs within 50 m: 97. Of these, 17 share a name, 44 have one or both rows unnamed, and 61 are the same voltage class.
- The closest named pairs include Leven (884 unnamed and 4722, 1.1 m apart), Alverthorpe Rd/Road (5160 and 5785, 1.3 m), Osgodby (3531 and 5211 unnamed, 1.7 m), Wheatacre Road (2094 and 3998, 2.0 m), York University (1584 and 5750, 4.1 m; 4849 and 5750, 9.2 m) and Robin Riggs East and West (5456 and 5457, 5.1 m).

**Names that repeat** (exact match, ignoring case).
- 91 names repeat, over 213 rows. The 4,460 named rows carry 4,338 distinct names.
- The most copies of one name is 9: "______ 33 kV substation", underscores as mapped in OpenStreetMap.
- For 53 of the 91 names, every copy is within 1 km (one site with several compounds). For 28, copies are more than 10 km apart (different places).
- **Drax** is rows 1182 (400 kV, 53.73622, -0.99249) and 1368 (132 kV, 53.73249, -0.99254), 415 m apart.
- A `#sub=<name>` link lands on the right row for 4,338 rows. It lands on another row for 122, because an earlier row with the same exact name wins (d:399-425: contains-search, 200 lit, first exact else first lit). It cannot reach the 1,340 unnamed rows at all.

**Sites with several compounds** (rows linked within 300 m).
- 5,457 sites. 268 of them have more than one row, 611 rows in all: 211 sites of 2 rows, 46 of 3, 7 of 4, 1 of 5 and 3 of 6. 158 of them mix voltage classes.
- **Thorpe Marsh is five rows in three such sites:**

| row | name | voltage | from 530 | 300 m site |
|---|---|---|---|---|
| 530 | Thorpe Marsh Substation | 400 kV | 0 m | {530} |
| 3459 | (unnamed) | 400 kV | 342 m | {3446, 3458, 3459} |
| 3458 | (unnamed) | 275 kV | 431 m | same |
| 3446 | Thorpe Marsh | 66 kV | 437 m | same |
| 3138 | Thorpe Marsh 275 | 275 kV | 471 m | {3138} |

  Correction for the record: rows 3458 and 3459 are not 66 kV. They are unnamed 275 kV and 400 kV rows standing beside the 66 kV compound 3446. Trumfleet Generation (1973, 66 kV) is 1.3 km away.

## 3. The link that keeps identity (checked against d:907-946 and the search, for every row)

- **Key.** Row j's star key is floor((j + 0.5) × SPACE / 20000) (d:26, d:972-983). SPACE is 63,340,120,796 frozen (KL:40). The live wafer is 123,012,491,777 (cosmos/wafer-meta.json, blob 2053a8f6), and See Through re-cuts its sky to that when it can read the file (d:989-).
  - All 5,800 keys are distinct under both values.
  - A link written with `space=63340120796` lands on the right row under the frozen sky (5,800 of 5,800). Under the live sky it lands right through linkKey's remap (d:930-946, also 5,800 of 5,800).
  - Write the expression in exactly that order. Python and JS doubles agree.
  - Examples (space 63340120796): 3446 is key 10915086316; 3458 is 10953090388; 530 is 1680096704; 1182 is 3744984642; 1368 is 4334047765.
- **Three link forms, simulated on all 5,800 rows:**

| link | lands on the right row | wrong row | no flight |
|---|---|---|---|
| `#sub=<name>` only (the owner's link) | 4,338 | 122 | 1,340 |
| `#key&space&sub=<name>`, sub empty when unnamed | 4,460 | 0 | 1,340: readLink flies only `if (f.sub && S.linkSub >= 0)` (d:925), and GO only searches the typed text (d:419-425, d:1070) |
| `#key&space&sub=<name, else "Substation (unnamed in OSM)">` | **5,800** | 0 | 0 |

- The placeholder matches no See Through name. So if a key ever failed, the fallback search would find nothing rather than a wrong row. For named rows, the sub is the real name, shown in See Through's box.
- A fact for SS-2, with no change to See Through proposed: See Through's own arrival link for an unnamed row ends in a bare `&sub=` (d:905-906), so it would not fly on reload.
- **Pin the edition.** `/see-through/` forwards search and hash to `202611020012/` today (see-through/index.html:7 and :12, blob 3017bdeb). A later edition could renumber rows, and the same key would then name another substation. Drone View should link to `https://ventusltd.github.io/kuiper-belt/see-through/202611020012/#key=<k>&space=63340120796&sub=<name or placeholder>&view=3d`. SS-1 and SS-2 own the rest of the URL.

## 4. The rule: what "looking at or nearest to" means

Drone View's own facts:
- `#at` is lat, lon, height above ground and heading, with no pitch (PJ:981-990, PJ:1692-1697). A pose link restores the start pitch, -0.32 rad (PJ:139, PJ:1730-1732).
- The focal length is F = 0.62 × max(W, H) (PJ:1038). The horizontal half-angle on screen is therefore 20.4 degrees on a 390 × 844 portrait phone and 38.9 degrees in landscape.
- "Fly here" ends 900 / 700 / 450 m back and 320 / 240 / 160 m up, by voltage class, with the target on the crosshair (GR:474, PJ:481-498).

**Proposed rule** (steps 1 to 4 are as simulated; step 5 is a proposal):
1. **Looking at, first.**
   - Aim point: where the screen-centre ray meets the ground, AGL / tan(-pitch) ahead. Use it only when pitch is below -0.02 rad and that distance is at most 2 km.
   - Candidates: rows within a cap of the aim point. The caps by voltage class are 300 m (400 and 275 kV), 200 m (132), 150 m (66) and 100 m (33 kV and unknown voltage).
   - Each cap is at or above that class's 99th-percentile footprint radius, except 400 kV, where 300 m falls between p90 and p99. The radii were measured from See Through's 5,612 outlines, from each row's point to the farthest point of its outline: 400 kV p90 253 m / p99 366 m; 275 kV 175 / 237; 132 kV 92 / 149; 66 kV 58 / 111; 33 kV and unknown 40 / 61.
   - A candidate must also be on screen: its bearing within the half-angle.
   - **Pick the smallest raw distance to the aim point.**
2. **Else nearest:** the row nearest the camera's ground point, within 1,000 m. 1,798 of the 5,800 rows (31%) have another row within 1 km, and those are where the aim rule and the tie-breaks matter.
3. **Tie-breaks**, in order: distance in whole metres, then higher voltage class, then named before unnamed, then lower row index. This settles the three co-located pairs in section 2.
4. **Nothing qualifies: the button stays hidden.** The panel's switch row can stay, disabled, with a short reason. There is never a name-only link, and the label names the very row whose key the link carries, so the label and the landing cannot disagree.
5. Proposed, not simulated:
   - Re-evaluate at most four times a second.
   - Keep the current pick while it still qualifies, unless a challenger is at least 25 m closer. This stops 3446 and 3458 flickering at Thorpe Marsh.
   - Use the nearest-row fallback only below 1,000 m AGL.
   - Both queries already exist in GR: `endSub(lat, lon)` is the nearest row within 1 km using 0.1-degree cells (GR:492), and `nearest()` is GR:684.

**Evidence** (rule.py, jitter.py):

| test | nearest to camera | aim first (as proposed) |
|---|---|---|
| "Fly here" to each of the 5,800 rows from 8 bearings (46,400 poses) | 39,490 right (85.1%); wrong at least once for 1,841 rows | 46,376 right (99.95%). The 24 misses are rows 675, 756 and 5467 from all 8 bearings: each loses to its co-located twin (3639, 3493, 1583), as the tie-break intends |
| Aim 0-50 / 0-100 / 0-150 m off the target | - | 98.67 / 97.43 / 93.68% raw. 98.29 / 96.86 / 93.55% if distance is divided by the class cap, so raw is kept |
| Owner's pose `#at=53.57809,-1.08390,68,300` | 3458, unnamed 275 kV, 141 m, bearing 300.8 | **3446, Thorpe Marsh 66 kV**, 243 m, bearing 300.8. It is 38 m from the aim point (205 m ahead); 3458 is 64 m from it |

ST-1 wrote that 3446 is "243 m dead ahead". That is true, but 3458 stands 141 m dead ahead on the same line. Only the aim rule gives the row the owner compared.

## 5. Lookup table: design, bytes, and build time

- **At run time: none.** The index is the identity, so the cartridge computes the link from Drone View's own arrays (`SB.name`, `SB.named`, `SB.cls`): key from i, space constant, sub = name or placeholder, view=3d. The tie-breaks also use those arrays.
- **What ships: constants, about 150 bytes:**
  - edition `see-through/202611020012/`
  - `SPACE = 63340120796`
  - `NRULE = 20000`
  - `N = 5800`
  - `FP = 0x1920a6eb`: FNV-1a 32 over (Math.round(lat × 1e7), Math.round(lon × 1e7)) for the 5,800 points in file order. Each value goes in as an int32, 4 bytes little-endian, with `Math.imul`.
  - After packSubs, Drone View computes the fingerprint once (11,600 values, well under a millisecond). If the count is not 5,800 or the fingerprint differs, the button stays hidden.
  - This covers a host serving another copy (the live host was not checked here; see the refusal at the top) and the `?ga=` test override. packSubs already flags that override (GR:155, `subsRelease`).
- **Alternatives, sized:**

| table | bytes | verdict |
|---|---|---|
| full index map (Uint16 × 5,800) | 11,600 | not needed while it is the identity |
| per-row 1-byte position check | 5,800 | replaced by the 4-byte fingerprint |
| co-located tie-break list (3 pairs as Uint16) | 12 | derived at run time from Drone View's arrays instead |
| keys (11 digits × 5,800) | about 70,000 as text | replaced by the formula |

- **Build time: yes.**
  - match.py and rule.py are the proof. They read the pinned blobs: GridAtlas 242a6346, and See Through descent.js 5a81bceb and grid-data.js 07f62fc2.
  - They check: all 5,800 rows within 1 m, names equal, keys distinct and landing right under both skies, and the placeholder matching nothing. They then output the constants.
  - No data is copied into cosmic (the photon rule).
  - If either pin moves, re-run the proof before shipping. At run time the fingerprint hides the button rather than give a wrong link. SS-8 owns where this runs in CI.

## What was done, and what was not

- **Done:**
  - Read GR (packing, find, nearest, endSub, hover) and PJ (pose, focal length, flyTo, GridAtlas hosts).
  - Read descent.js decode, search, link and sky code, and kuiper-law.js SPACE.
  - Decoded all three data sources and compared all 5,800 rows by index and by position.
  - Simulated the three link forms and the two pick rules on every row.
- **Not done:**
  - No browser run: picks are simulated with flat ground and the formulas above.
  - The live GridAtlas host could not be fetched (refused, as quoted).
  - Nothing outside Neural was changed or pushed.
- **Only a person can judge:** whether the owner, at his pose, means the named 66 kV compound (3446, the aim rule's pick) or the nearer unnamed 275 kV one (3458).
