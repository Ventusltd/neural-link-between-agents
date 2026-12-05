> Carried verbatim by KEEPSAKE-08 at 2026-12-05T21:33Z from session-local `/tmp/vk/reuse/STAR-SUMMARY.md` (sha256 `3d83a2d8abc7a61d71d80845516d12d65e30b5c4480037d7c3eed4697f7cd261`, 11411 bytes). Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable. Screened with the NL-133 relay rules (private repository names, personal names and listed terms replaced).

# STAR-SUMMARY: Modular Star + Spiders reuse pass over Pilot (synthesis of STAR-1..5) — FULGURITE-35, 2026-12-05 ~21:25Z

Sources: STAR-1 (THEODOLITE-19: pilot.js, pilot-goto.js), STAR-2 (BOBBIN-26: pilot-modes.js, pilot-grid.js), STAR-3
(SPINDLE-37: pilot-ukpn.js, pilot-repd.js), STAR-4 (ASTROLABE-44: pilot-vicinity.js, pilot-nav.js, pilot-estate.js) and
STAR-5 (FULGURITE-35: pilot-lightning.js). All five used the estate's own extractors, run unchanged
(identity/extract.mjs + staged stars lib.mjs + genome-spider markers.mjs), against /tmp/vk/7/identity.json (46,956
functions). VEDIC came from fingerprints/extract.py and units.parquet.

What is exact and what is approximate: the family shas and spider hashes are exact. Family numbers are exact or matched
through identity.json. modular.sqlite cannot be downloaded, so "no family" only means "not in the published 28,844".
Near scores (J, s=) are each agent's own approximation. Several Pilot files were edited during the pass, so each STAR
file pins its own sha.

## Headline

Across about 500 Pilot functions in 10 files there is **almost no hash-level identity with the estate**. The one large
exception is pilot-lightning.js's GENERATED ENGINE BLOCK. It reproduces families **511 / 8767 / 8768 / 8770 / 80243 / 80246
/ 4598-4600** exactly, because gen_engine_block.py keeps the bodies byte-for-byte and only drops `export`. Every other port
was transliterated to ES5 and lost its estate identity, even where the behaviour is the same (the BNG parity is exact).
STAR-4 proved the cause: grid-distance-maths geodesy with only `export` removed reproduces 20/20 families and 13/13 genome
hashes, while the ES5 pilot-estate.js reproduces 0/14.

## Top 10 new reuse opportunities (ranked)

1. **Generate one shared estate block, the way gen_engine_block.py does, and make every Pilot module call it.** Do this
   instead of writing more ES5 copies. Replace the three geodesy copies (pilot-vicinity.js:26-50, pilot-nav.js:23-52 and
   CAPSTAN-41's pilot-estate.js) and pilot.js dist/dest/bearing 141-157 with `PILOT.estate.geo`. Generate that from
   vge@ad56635 engine/v9-geodesy.js (families 511/8769/8770/8767/8768) plus grid-distance-maths@8e91b07 src/geodesy.mjs
   (families 32752-32771, including distanceToSegmentKm 32759). pilot-lightning's block already contains the vge half.
   This turns Pilot geodesy from "unique / V-disagree" into copy-estate and genome D-agree, and it restores the 1-ULP
   parity pin (West Burton to Cottam = 7.050150827184836 km). [STAR-4 #1-4, STAR-1 #4, STAR-5 #4-6] HIGH.
2. **pilot-grid.js:67-78 voltages() should take on family 8768 voltagesKv semantics.** That means trusting `kv`,
   dedupe+sort, and the audited 750 V DC traction case. Keep Pilot's own kvText, which is more correct than family 150832.
   Family 8768 is already shipped byte-exact in pilot-lightning, so expose it through item 1. Avoid variant family 32910
   (it mixes units). [STAR-2 #1-2] HIGH.
3. **Pick ONE deep-link builder for every Pilot MAP button.** pilot-lightning carries two. One is vge buildDeepLink
   (family 80246, VEDIC #86), which is **never called**. The other is Pipeline News buildAtlasV9DeepLink (family 4600), which
   is the live one and has a different parameter set. Choose 4600 for parity with Pipeline News, or 80246 because it is
   the canonical engine contract (engine-graph marks it "canonical/green"). Then pilot-repd and pilot-goto import the same
   one. [STAR-5 #7-9] HIGH.
4. **Re-cite pilot-vicinity to gridatlas@f944f8d tools/vicinity/src/model.mjs (families 175917-175928, Apache-2.0)**
   instead of the built module (MIT), and mirror tools/vicinity/model.test.mjs. Then fix bandColour to exact-match
   voltageBands (family 175924): today 220 kV renders as 132 kV yellow, where GridAtlas shows grey "other". Also mirror the
   exploreVicinity tie-break (km, then name, then id) and the "mapped voltage is a source tag" sentence (families
   175925/175926). [STAR-4 #5-8] HIGH.
5. **pilot-repd ranking parity with GridAtlas rankRepdProjects (family 70345).** Pilot sorts score, then MW, then name,
   with limit 30. GridAtlas sorts score, then name, then repd_ref, with limit 20. Adopt GridAtlas's order, and state MW
   explicitly if it is added. Also write norm's combining-mark class as `/[̀-ͯ]/g` so that it can converge on
   family 70341. Cite families 70341-70345 in the header and add a top-10 fixture test. [STAR-3 #3-5] HIGH / MED-HIGH.
6. **pilot-nav: generate place.mjs and import the route follower.** Generate a block from gridatlas@f944f8d
   tools/satnav/place.mjs, with `export` dropped only (families 177818-177820, VEDIC #64/#65), and import
   tools/satnav/line/route-follower.mjs createRouteFollower unchanged with PILOT.estate.geo injected. Pilot dropped the
   AMBIGUOUS_ROUTE_POSITION guard and the 20k-coordinate cap. [STAR-4 #10-11] MED-HIGH.
7. **pilot-ukpn: cite family 179801/179802 (normalize/unpack), not one path.** The family has 3 byte-identical graph
   copies and stars `f179801_normalize`. Reword line 3: GridAtlas's live load() now reads a pinned Parquet
   (data-grid-gb@1fd3185) through DuckDB and keeps the ZIP only as an oracle. Add a node parity test (site ids, closure
   counts, identical throw messages). [STAR-3 #1-2] HIGH.
8. **Hoist the duplicated helpers into one Pilot core (P.fmtD / P.fmtN / P.compass).** They are spider-hash exact:
   fmtD grid=repd (d258c7495ff3e4b3), and ukpn fmtN = lightning fmt (22e7a82f814705e9). There is also a third, differing
   fmtD in ukpn, and compass() appears 5 times (vicinity, nav, repd, ukpn without normalisation, lightning 16-point).
   [STAR-2 #6, STAR-3 #7, STAR-4 #13] HIGH.
9. **pilot-grid nearest() should use the 0.1° cell index it already builds**, with a ring search mirroring
   grid-distance-maths SpatialIndex.nearest (family 32769), which is the same advice SEARCH-2 #2 gave W07/W08.
   pilot-modes evict() is a 4th LRU copy (families 146829/144611/146029). Keep it, but cite them. [STAR-2 #3-4] MED.
10. **Provenance hygiene so that the identity tools can verify Pilot's claims.**
    - pilot-lightning PROV spider keys for nearestSubstations (claims 9905f521 = family 173087; ships a9ab6ab4) and
      gaQualifySubstations (claims 628bf333 = family 65117; ships ec2e4623) do not match. The cause is the generator's
      `VentusGridCompute.distanceKm -> distanceKm` rename and loop extraction. Use a one-line shim to stay verbatim, or
      label the rows "derived".
    - rowLocation/capacityOf/solarProject cite vge@69b4e88, which is not in the clone, so they cannot be verified.
    - Re-point the buildAtlasV9DeepLink citation from a release folder to pipelinenews@ce0a1a1
      tools/intelligence/cartridges/map-corpus-contract/assets/{GEN}-atlas-pointer-deep-link.mjs:52-95 and fill the null
      GS keys (67eecf3704377f30 / 6300bda8da55711b / 800d5316434bf693).
    - pilot-goto header: list all 11 BNG functions = site-world bng.mjs:45-212, families 144670-144680, and keep
      parity.mjs as a node test.
    - pilot.js lattice: add "via [private repo]@2b2d48d see-through/202610050356/model.js:150-167". The CERN-OHL-S licence
      flag stands.
    [STAR-5 #1-3,8; STAR-1 #1-3] HIGH.

## Contradictions with earlier advice (SEARCH-1..4, STITCH, module headers)

- **SEARCH-3 #1** ("BNG only ~0.6 similar, copy term for term") is wrong. Over 621 points, wgs84ToBng differs by at most
  1.2e-10 m, and 10-figure grid refs differ in 0 cases. Keep the port. [STAR-1 #1]
- **SEARCH-4 #8** ("reuse the one buildDeepLink pilot-lightning carries") has two problems: that function is unused, and a
  second builder (family 4600) is live. Decide first (top-10 #3). [STAR-5 #7]
- **SEARCH-4 #19** (VOLTAGE as a tag only) should become: replace the pilot-grid parsing with family 8768. [STAR-2 #1]
- **SEARCH-4 #21** (vge tile functions for pilot-modes) has no hash or structural support. [STAR-2 #8]
- **SEARCH-4 #10 / STITCH N2 / STITCH:103** (the 6,371,008.8 m radius) are out of date. pilot.js and pilot-lightning now use
  6378.137 km. pilot.js still uses the 2R·asin form instead of the engine's atan2. [STAR-1 #4, STAR-5 #10]
- **SEARCH-4 #4** (cellOf round-before-floor) has been applied in pilot-lightning. The 0.1° boundary test is still open.
  [STAR-5 #11]
- **STITCH:117** (tileXY "identical") is not hash-identical, because the statement order differs. tileLL is identical.
  [STAR-2 #5]
- **STITCH:159** (norm "STRUCT-equal") holds in VEDIC, but the Modular Star family differs (literal combining chars).
  [STAR-3 #5]
- **STITCH M5** lists 5 BNG functions. There are 11. **STITCH M3**: the lattice text came via [private repo] See Through.
  **STITCH M6** cites one ukpn path, but the family has 3 copies and GridAtlas no longer uses the ZIP. [STAR-1 #2-3, STAR-3 #1-2]
- **pilot-estate.js header method (ES5 transliteration)** defeats family identity (0/14). The CONTRACT's "no ES modules"
  rule does not require ES5. [STAR-4 #1]
- **pilot-vicinity.js:91-93** says it uses "VOLTAGE_BANDS", but it applies thresholds where the source uses exact match.
  The header also cites the built module (MIT) where the source is Apache-2.0. [STAR-4 #5-6]
- **pilot-lightning PROV** spider keys do not match the shipped bytes for 2 rows. [STAR-5 #1-2]
- **pilot-ukpn.js:3** ("the same pinned archive GridAtlas uses") is out of date. [STAR-3 #1]
- Method gap for the Spiders owner: the genome-spider earth-radius marker matches km literals only, so it misses
  metre-form radii (12742000, 6378137). [STAR-3 #10, STAR-1 #5]

## VEDIC words new Pilot code should carry (dictionary vedic-@1c95ee7 / data/dictionary.json)

| word | # | estate function (family) | Pilot place |
|---|---|---|---|
| MEASURE | 1 | geodesy:distanceKm (511) | estate.geo, lightning, vicinity, nav, pilot.js dist |
| REPRESENT | 2 | geodesy:representativePoint (8767) | lightning, grid, vicinity |
| VOLTAGE | 3 | geodesy:voltagesKv (8768) | lightning, grid voltages(), vicinity |
| DESTINATION | 4 | geodesy:destinationPoint (8769) | estate.geo, vicinity circle, pilot.js dest |
| BEARING | 5 | geodesy:initialBearingDeg (8770) | estate.geo, ukpn brg (remove fallback), pilot.js bearing |
| QUERY / SCORE | 46 / 47 | gridatlas-search buildWhere / buildScore | repd search/score. This is related by job only: repd's own twins are repd-address-flyto families 70341-70345, which have no word yet |
| UK GEOCODE | 48 | gridatlas-search queryUkGazetteer | goto postcode/address lanes |
| READ / BUILD DESTINATION LINK | 64 / 65 | satnav parseDestination / buildDestination (177819/177820) | nav |
| BUILD / PARSE PROJECT MAP LINK | 86 / 87 | vge deeplink buildDeepLink / parseDeepLink (80246) | the one chosen MAP builder (repd, goto, lightning) |
| REGISTER LIGHTNING MAP LAYER | 93 | gridatlas addPublicLightningLayer | lightning mm/LM/gd PROV |
| PLAN PROJECT MAP ARRIVAL | 104 | gridatlas deepLinkPlan | goto deep-link arrival |
| MEASURE TO SEGMENT | 105 | grid-distance-maths distanceToSegmentKm (32759) | nav, lightning segDist |

Fingerprint candidates that are not dictionary words yet: NUMBER (cluster 99a598703f13, numberInRange family 4598).
Also the VEDIC clusters for the ukpn normalize/unpack (e76abf05ccf8 / ce8174c39966) and vicinity model (175917-175928)
families.

Per-module detail: /tmp/vk/reuse/STAR-1.md … STAR-5.md. Raw outputs: /tmp/vk/reuse/star/<N>/. No code edits, no commits.

FULGURITE-35
