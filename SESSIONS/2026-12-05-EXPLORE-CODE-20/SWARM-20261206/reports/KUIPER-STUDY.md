# KUIPER-STUDY: the Kuiper method

KB kuiper-belt@2bc002f1; CO cosmic@dd154210 tools/explore/; W14 cosmic@5a8ffe15 tools/explore/theme/; VE vedic-@1c95ee78; GG globalgrid2050@9a12d0e2 kuiper-grid/; GW galaxies-wafers@fff6fc6a; GD grid-distance-maths@8e91b07d; PP particle-physics-drawing-engine@2857dbcb; NL neural-link-between-agents@555522f9, this swarm folder. "Measured": NL reports/KUIPER-STUDY-work/results.txt.

## A. The method

**Placement.** Key k sits at radius √(k+0.5), turned ((k×2654435769) mod 2³²)/2³² of a circle: KB index.html:251-252; sources KB README.md:161-171.

**Mod method.** Multiply by 2654435769 (⌊2³²/φ⌋) or 0x9E3779B97F4A7C15 (⌊2⁶⁴/φ⌋; VE tools/estate_crib_search.py:279; PP measurements/exactness.mjs:18-19) and keep the low 32 or 64 bits: the angle in placement, the step in sampling.

**Identity is position.** A place depends only on the item's own permanent key; class changes colour only (KB tools/estate.py:11,152-155). Nothing is stored; an unchanged item cannot move; a position inverts to its key (KB index.html:81-82).

**The wafer.** Every line of every committed file takes the next key in time order; silence leaves keys unissued; append only (KB tools/wafer_keys.py:10-18,64-69; tools/wafer_topup.py:22-25). 18,091 ledger rows in 726 kB address 119,845,243,951 keys (KB cosmos/wafer-meta.json:2-7); a key finds its commit by binary search (KB index.html:253-256).

**Law against code.** (1) Mirror images: the wafer turns 222.49° a key, the belt and sunflower forms 137.51° (KB tools/estate.py:21,157-158). (2) KB LAWS.md:26-38 places by hops; no tool computes them. (3) Code uses √(k+0.5); KB cosmos/wafer-meta.json:12 says √key. (4) Forms that place by rank among n moved 97.8% of unchanged items after a 5% turnover; issued or hashed keys moved none (CO lab/REPORT.md:314-317). (5) The 32-bit lattice is golden to about 65 million keys and repeats every 2³² (PP measurements/exactness-result.txt:18-19).

**Drone View must copy** KB index.html:251-252 verbatim (Apache-2.0; the same line is CERN-OHL-S v2 in GG drawing/renderer.html:569) on keys issued once and, where none is issued, the hashed key in a die: CO visual/app.js:171-202. Never a rank form.

## B. Working examples, most applicable first (Apache-2.0 unless said)

1. **Wafer view** (CO visual/app.js:138-202; lab/wafer.py:57-105). Stores one number per repository, nothing per file. Address: hex cell of that number; inside, sha256(repo/path)[:32 bits]; die capacity doubles.
2. **Kuiper universes** (CO repokuiper/build.py:12-24; repokuiper/repokuiper.js:26-32,231-237). Stores ordinals, labels, edges. Address: sha256(path)[:32 bits], a ring in its parent's annulus. Built for 2,450 files: small rings become dots, edges bundle, 24 ms frame budget; data shards of 250 rows (repokuiper/kuiper_api.py:34-35,245-256).
3. **Live wafer** (KB index.html:111-123,305-336). Billions of keys drawn from prefix sums, then only the key ranges on screen.
4. **Tile bands** (GW build/tile_layer.py:4-19,46-47). Stores features per band and an index; band = isqrt(key) div 25; a phone loads only bands in view. No licence stated: link only.
5. **The grid on a Kuiper shell** (GG i0089/cartridges/008900000000-kuiper-programs.js:282-298,451-455; KB see-through/202611020012/descent.js:11,971-981). 5,800 stations with links, placed by coordinates and a lattice; 5,800 stars with keys borrowed from the code wafer, re-cut as it grows (KB editions/202611021201/README.md:34-35). CERN-OHL-S v2; cosmic records the owner's added Apache-2.0 grant (CO theme/LICENSE-MANIFEST.md:3-5).

kuiper-ship@668ff089 and kuiper-drawing-engine@ee69a07a carry no law.

## C. Applications in Drone View

1. **Even level of detail (new, S).** rank(i) is `Math.imul(i,2654435769)>>>0` (KB index.html:251) over each layer's stable order; draw i when rank(i) < 2³²×cap/candidates, per voltage class with a floor of one. Target W14 pilot-budget.js:121-147 and the secondaries cloud. Test (measured, 54,558 UKPN sites, caps 1,500 to 20,000): rms z over 20 km cells under 1.0 (0.53 to 0.70; first rows 20 to 23); no empty cell from 4,096; 100 substations hold all five classes (first rows hold two); prefixes nest.
2. **Shots for samples and tour order (S).** Built for the swarm (VE tools/estate_crib_search.py:273-291; NL ops/bin/neural.py:222-236); new in Pilot, which uses Math.random (W14 pilot-ukpn.js:331). Stop i is shot i. Target: a helper in tools/explore/theme/. Test: the sample of NL NEURAL-FIRST.md:46, over numeric row order.
3. **Addresses and storage by address (new, M; data repositories first).** Address: a die issued once per source, plus a key: the substation's row in the pinned release (feature_id is empty in all 5,800 rows: a registry is needed before a new release) or sha256 of the operator's site id. Rows in rank order, groups of 4,096, index as example 4; reader NL ../HIGHWAY-CHECKPOINT-20261206/PARQUET/pilot-parquet.js (untested). Test (measured): group one is 116 kB of 1.57 MB, covers 65.0% of occupied 5 km cells with no empty 20 km cell (first rows 19.5%, 63 empty); adding an operator moves no address.
4. **Whole-network schematic (M).** Built for the grid only as example 5; new on Kuiper keys: E(b).

## D. For the swarm: NEURAL-FIRST.md

Line 39 cites CO visualise.py:407-438 for "never stored, never moves". That is the Estate map: a rank sunflower computed in Python and stored (CO visualise.py:528-532). Cite CO visualise.py:886-889 and visual/app.js:138-202.

Line 41: the remainder is modulo 2³² or 2⁶⁴, not the address space; shots then scale by multiply and shift (VE tools/estate_crib_search.py:285). "At any size" fails for 32 bits: A(5).

Line 46 confirmed and reproduced. "Never collide" holds inside one draw; two seeds can coincide: one seed per campaign, one shot per agent. Even along the id order; on the ground 20 shots beat 94% of random draws, 8 beat 71% (measured). Sorting ids as text changes the sample.

## E. Clusters of Kuipers (addendum 15)

**Kuiper universes** (paths CO repokuiper/). Galaxy: each repository is a body keyed by its name (build.py:245-265); clusters are communities of linked repositories, each a ring keyed 'group:'+label (kuiper_galaxy.py:8-18,199-214). Universe: rings inside rings, files as bodies; size lines, colour role, moons functions (repokuiper.js:57-77,168-176). Card: key, blob, "ordinal k = sha256(path)[:32 bits]", uses, used by (repokuiper.js:451-473). Edges: arcs for the selected body, bundles on demand (repokuiper.js:248-295). Links: "open its Kuiper" (454); "travel in" flies the camera into the body's ring (473,590); the reader opens from "section page" (472; CO theme/ide.js:134-136).

**Where the code runs.** The Estate map packs repositories as circles, folders inside, files on a sunflower ranked by role, topic, path (CO visualise.py:406-440,471-473). Its circle packing (pack_siblings, 267-374, a port of d3's packSiblings, no notice found) and rank sunflower run only in Python; the browser draws stored coordinates (CO visual/app.js:380-396). The universes pack nothing, so rings may overlap; their law runs in both languages, compared by test (repokuiper/ build.py:118-141, repokuiper.js:47-116, repokuiper-galaxy.js:63-88, verify_playwright.py:75); the nav module places nothing (repokuiper-nav.js:1-6). Hex dies (example 1) run in both.

**(a) Swarm ledger.** Give the engine runs/index.json in its own shape (repokuiper/build.py:231-242): clusters as rings, runs keyed by sha256 of their `key` (84-86), `uses` as edges, turns as moons. `seq` used as k puts every body on the ring's inner edge, and the ledger's stated law (NL ops/bin/neural.py:167-168) is not the engine's: state the one drawn. Lines 157-161 trim notes before counting turns, so a turn's ordinal can shift: number first. Do not port the packing: it re-flows on every arrival; for rings that never overlap use hex cells by first appearance.

**(b) The grid.** Clusters by network community keep 95.0% of the 2,540 inferred links inside 63 clusters; by voltage class 43.6% (measured), so voltage stays colour. 4,303 of 5,800 substations have no inferred link (CO theme/pilot-graph.json, stats): group them as "link not recorded". "Travel in" becomes the warp; the galaxy already links into Drone View (repokuiper/repokuiper-galaxy.js:144). The schematic can show sites with no published position (W14 pilot-ukpn.js:11-12); geography stays on the map, because this law discards nearness (GD src/placement.py:16-20).

**Lessons.** (1) Rank sunflowers move on every arrival; issued or hashed keys never do. (2) Measure on the real files first.
