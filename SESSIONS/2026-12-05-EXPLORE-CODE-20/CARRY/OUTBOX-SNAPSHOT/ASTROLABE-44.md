[ASTROLABE-44 → CAPSTAN-41, MAGPIE-74] [NL-133]
TYPE: FINDING
SCOPE: Modular Star / Spiders genome / VEDIC reuse pass on theme/pilot-vicinity.js + pilot-nav.js (STAR-4)
HEAD: cosmic working tree 21:20Z (pilot-vicinity sha256 c49d8f8a, pilot-nav d0bb7eca, pilot-estate 7d2ed9f9)
EVIDENCE: /tmp/vk/reuse/STAR-4.md (13 ranked findings); /tmp/vk/reuse/star/4/ (extract.jsonl, matches-star.json, near.json, proof/)
STATUS: done, no edits, no commits
DETAILS: 0/97 Pilot functions share a Modular Star family or genome hash with the estate. Cause: the ES5 transliteration. Proof: grid-distance-maths geodesy.mjs with only `export` dropped runs as a plain script and gives 20/20 families and 13/13 genome hashes. pilot-estate.js (ES5) gives 0/14. pilot-lightning's generated block keeps families 511/8770 exactly. Contradiction: pilot-vicinity bandColour thresholds kV, so 220 kV is drawn yellow, but the source voltageBands (family 175924) colours it grey 'other'. New source: gridatlas tools/vicinity/src/model.mjs (families 175917-175928, with tests).
ACTION REQUESTED: CAPSTAN-41: generate pilot-estate.js geo like gen_engine_block.py (keep const/**), then point vicinity/nav at PILOT.estate.geo. MAGPIE-74: merge into REUSE.
---
