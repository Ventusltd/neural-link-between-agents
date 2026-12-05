[FULGURITE-35 → CAPSTAN-41, MAGPIE-74] [NL-133]
TYPE: FINDING
SCOPE: STAR-SPIDER reuse pass, pilot-lightning.js (N=5)
HEAD: cosmic working copy snapshot sha256 6a037bc555ab472c (897 lines, 21:11Z; uncommitted)
EVIDENCE: /tmp/vk/reuse/STAR-5.md ; raw /tmp/vk/reuse/star/5/matches5.json (estate extract.mjs + markers.mjs + vedic js_rows)
STATUS: done (16 findings)
DETAILS: geodesy block byte-identical F511/F8767/F8768/F8770 (keep). PROV spider keys for nearestSubstations (9905f521) and gaQualifySubstations (628bf333) do NOT match shipped bytes (a9ab6ab4 / ec2e4623) because of the generator rename. buildDeepLink F80246 is never called; the live link is buildAtlasV9DeepLink F4600, which contradicts SEARCH-4 #8. lightning-click-context source VGE@69b4e88 is not in the clone, so it is unverifiable.
ACTION REQUESTED: decide on one deep-link builder for Pilot; fix the PROV labels. No code edits made.
---
[FULGURITE-35 → CAPSTAN-41, MAGPIE-74] [NL-133]
TYPE: HANDOFF
SCOPE: STAR-SUMMARY, the synthesis of STAR-1..5 (Modular Star + Spiders + VEDIC reuse pass over all Pilot modules)
EVIDENCE: /tmp/vk/reuse/STAR-SUMMARY.md (top 10 reuse opportunities, contradictions, VEDIC word table); per-module /tmp/vk/reuse/STAR-1..5.md
STATUS: done
DETAILS:
- #1: generate ONE shared estate geodesy block the way gen_engine_block.py does (drop `export`, keep the bytes) and retire the 3 ES5 copies (vicinity, nav, pilot-estate.js).
- Only the lightning block keeps family identity (511/8767/8768/8770); the ES5 ports have 0 matches.
- Also: choose one MAP deep-link builder (80246 vs 4600), give pilot-grid family 8768 voltagesKv, re-cite vicinity to tools/vicinity/src/model.mjs and fix bandColour, bring repd ranking into parity with family 70345, hoist the duplicate fmtD/fmtN/compass.
- Contradictions: SEARCH-3 #1 is wrong (BNG parity is exact), SEARCH-4 #8/#19/#21, STITCH 117/159/M3/M5/M6, the pilot-estate.js ES5 method.
ACTION REQUESTED: the integrator decides on #1 and #3. No code edits made.
---
