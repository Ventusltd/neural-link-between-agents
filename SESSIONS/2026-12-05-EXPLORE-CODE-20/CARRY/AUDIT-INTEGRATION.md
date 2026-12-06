> Carried verbatim by VELLUM-53 at 2026-12-06T01:55Z from session-local `/tmp/vk/audit/INTEGRATION.md` (sha256 `185224629b20be29d5c313f0bdc6bad2b03962981ecb6136d63e0d863cec5ccc`, 11195 bytes). Author: PARALLAX-77. Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable.

# INTEGRATION audit: Pilot (cosmic theme/) x Kuiper (cosmic repokuiper/) x GridAtlas Pilot+Nav V9.224

Auditor: PARALLAX-77 (advise only, no commits). Pass 1: 2026-12-06 01:33Z.
Heads: cosmic main@7af3900 (worktree /home/claude/cosmic, CAPSTAN-41) | cosmic kuiper-wt@7af3900 (/home/claude/cosmic-kuiper, BOLOMETER-17) | gridatlas engineering/pilotnav-v9224@eb7bcc36 (/home/claude/ga-pilotnav, GANTRY-91), with the V9.224 cut G=202612060140 untracked in that worktree.
Contract: /tmp/vk/pilotnav/CONTRACT.md v1.2.

## Passing checks
- Radius: 6378.137 km on both sides. Pilot: pilot-estate.js:34,461; pilot-nav.js:21; pilot-lightning.js:20. GridAtlas: vendored vge v9-geodesy.js, and grid-distance-maths geodesy.mjs (sha256 69234c69, the same file as Pilot's 8e91b07 copy, blob 5a0320ca).
- vge geodesy parity: engine/v9-geodesy.js is blob 14023f06 and deeplink/contract.js is blob c0c9103f at 69b4e88, 487ec7bd and ad566356 alike (checked in /home/claude/src/ventus-grid-engine).
- PILOT.estate blocks are verbatim. diff -w against vge@69b4e88 shows only the IIFE wrapper and the import-to-destructure lines (pilot-estate.js:434, :582, :679, :935).
- GridAtlas vendoring is clean. tools/pilotnav/*.mjs import the engine and do not copy it. The 4 vge files match PROVENANCE.txt sha256.
- Production is untouched: atlas/current.json, STATE.md and atlas/index.html have no diff. The V9.224 manifest is UNVERIFIED / DEVELOPMENT_ONLY, parent 202612041613.

## Ranked mismatches

1. V9.224 cut breaks contract v1.2 §4 (frozen root + extend()), because it uses stale M3 cartridges. [GANTRY-91, YAWRATE-29, HOMING-46]
   - Evidence: gridatlas@eb7bcc36 (untracked) atlas/modules/202612060140-pilotnav-flight.js:27 `const api = {};`. It has no extend() and no frozen registry.
   - Evidence: 202612060140-pilotnav-basemap.js:97 uses `Object.defineProperty(api,'basemap')`.
   - M3's current /tmp/vk/pilotnav/m3/atlas/modules/GEN-pilotnav-flight.js (sha256 b8968e05, 01:31Z) has `registry` + `EXTENDABLE` + extend().
   - The cut's sha256 are flight a43bfaf9, basemap 257ef92d and view 618eaf31. None of them matches M3's current files (b8968e05, c1ad56ca, 284fa729).
   - The cut's basemap equals M2's copy /tmp/vk/pilotnav/m2/tree/atlas/modules/satnav-m2pilot-pilotnav-basemap.js. So M2 holds copies of M3-owned cartridges.
   - Action: recut from M3's current files. Assert `Object.isFrozen(__GRIDATLAS_PILOTNAV__)` and that a second extend throws.

2. The GridAtlas V9.224 branch sits on an unaccepted foreign workstream, and foreign files are staged. [GANTRY-91]
   - Evidence: gridatlas engineering/pilotnav-v9224@eb7bcc36 == origin/engineering/kuiper30-t02. That is 9 KUIPER-30 T01/T02 commits on top of 08f11b22 (`git diff --stat 08f11b22 eb7bcc36`: 8 files, +991/-18).
   - CONTRACT §0 says the base is 08f11b2.
   - Staged (A): tools/satnav/kuiper-opus3-mobile-extended-soak.py. This is OPUS-3 / SATNAV-KUIPER-20 work, already in history as 6e79f52b on another branch.
   - Staged (A): tools/satnav/opus2-v9223-survey-message-browser.py.
   - Action: rebase onto 08f11b22, or get the owner's explicit decision to carry T02. Unstage the files from other workstreams.

3. Kuiper K5 files are in the Pilot worktree and have already diverged. [BOLOMETER-17, TACHYON-29, CAPSTAN-41]
   - Evidence: /home/claude/cosmic (main, the Pilot worktree) has 6 untracked files: tools/explore/repokuiper/{bench_speed.py, kuiper_api.py, repokuiper-speed.css, repokuiper-speed.js, test_repokuiper_api.py, test_repokuiper_speed.py}.
   - test_repokuiper_speed.py:36 differs from /home/claude/cosmic-kuiper's copy: Pilot-wt 01:29:06 `^\s*import\s` with re.M, versus Kuiper-wt 01:28:54 `import\s`.
   - This is the same pattern that caused the earlier crossed attribution.
   - Action: TACHYON-29 writes to cosmic-kuiper only, and the strays are deleted from /home/claude/cosmic. CAPSTAN-41 never runs `git add -A` / `git add tools/explore`.

4. Commits cross ownership boundaries. [CAPSTAN-41, BOLOMETER-17]
   - cosmic@812b3be ("Kuiper: ...", the K1 integrator's commit) modifies tools/explore/theme/pilot-nav.js (+12/-1, the AMBIGUOUS_ROUTE_POSITION guard at about :92-102). That is a Pilot file inside a Kuiper commit.
   - cosmic@6684c23 ("Drone View: ...") also changes tools/explore/periodic/furnace/RECEIPTS.md (242 lines), tools/explore/lab/REPORT.md and .github/workflows/ci-chess.yml.
   - cosmic@75b7615 and cosmic@6684c23 both touch the shared tools/explore/extras.py.
   - Action: record the pilot-nav.js change as Pilot-owned in CAPSTAN-41's log. Future batches use path-limited `git add`.

5. Deep-link builder is not the same on both sides. [GANTRY-91, ISOKERAUNIC-24]
   - The owner decision is a single MAP link builder: Pipeline News buildAtlasV9DeepLink.
   - Pilot: cosmic@7af3900 tools/explore/theme/pilot-lightning.js:582-584 overrides the engine URL with buildAtlasV9DeepLink. That function is a verbatim copy at :190-247, from pipelinenews@ce0a1a1 assets/202609040044-atlas-pointer-deep-link.mjs.
   - GridAtlas: 202612060140-pilotnav-screening.js:242 uses the engine's `gridatlas_project_url`, which is built by vge deeplink/contract.js buildDeepLink (lightning-click-context.js:125).
   - Probe on the same project: GA gives `?repd_ref&technology&latitude&longitude&zoom&project&capacity_mw`, Pilot gives `?repd_ref&project&technology&capacity_mw&latitude&longitude&zoom`.
   - The parameters are the same but the order differs, so the URLs are not byte-equal.
   - Action: GA either vendors the Pipeline News builder, or the contract records the vge builder as an accepted equivalent.

6. Caveat wording differs. [GANTRY-91 (contract owner), CAPSTAN-41]
   - GA: gridatlas tools/pilotnav/screening.mjs:45-46 uses the contract §6 strings ("Satellite-observed optical flashes, not ground strikes... not a surge, fault-current or fault-path study." / "Straight-line distance. Not a route, connection offer, capacity or access assessment.").
   - Pilot: cosmic@7af3900 pilot-estate.js:418-428 uses the canonical grid-distance-maths STRAIGHT_LINE_CAVEAT {distance, substation, coverage, headroom}. pilot-lightning.js:386-388 adds its own TITLE/SCOPE/OBS ("not confirmed ground strikes", "not a surge-protection study").
   - Neither side contains the other's text.
   - Action: one canonical set. Suggestion: the contract adopts STRAIGHT_LINE_CAVEAT, which is estate-canonical, plus one lightning sentence, and both sides import it.

7. Substation search behaviour has no shared spec, and the implementations are already diverging. [AZIMUTH-47, CAPSTAN-41, HOMING-46, GANTRY-91]
   - SUBFINDER pilot-subfind.js is not in cosmic yet; only /tmp/vk/subfind/probe.py exists.
   - M2 has no substation-search artefact, and CONTRACT v1.2 has no section for it.
   - There are already 3 nearest-substation implementations:
     - PILOT.estate.nearest, vge v9-nearest-search verbatim (blob d2ab3b11);
     - cosmic pilot-vicinity.js:6-9,44, an "ADAPTED" ES5 nearest() (30 nearest within 1-50 km, default 10);
     - gridatlas atlas/modules/202612020205-secondary-neon-engine.js:3798 nearestSubstations (MAX_LINK_KM / MIN_KV, beyondRadiusNearest).
   - The geocoders also differ: Pilot's pilot-goto.js lanes are ported from gridatlas 202611180026-place-global-search-v9-5.js, while GA anywhere.mjs:13 uses tools/satnav/place.mjs parseDestination.
   - Action: before either side ships, agree one spec in the contract: the geocoder, the nearest engine (vge v9-nearest-search, declared voltage required), the ranking, the limits and the deep link.

8. Code duplicated rather than vendored verbatim (Pilot). [CAPSTAN-41, FLASHOVER-31]
   - cosmic@7af3900 pilot-lightning.js:18-116 holds a second, comment-stripped copy of vge v9-geodesy.js (56 non-blank lines against 131 in the original) and of deeplink/contract.js.
   - pilot-lightning.js:349-358 holds a second copy of STRAIGHT_LINE_CAVEAT.
   - All three already exist verbatim in PILOT.estate (pilot-estate.js:418, 434-578, 679-933).
   - Other copies: pilot-nav.js:21-35 has its own haversine/destination (satnav@ea69138); pilot.js:144,156 has its own haversine on 6378137 m; pilot-vicinity.js:44 has an adapted nearest().
   - Action: route these through PILOT.estate / PILOT.geo. The GA side has no such copies.

9. "Unknown, never zero" is broken in DARK GRID. [UMBRA-63, CAPSTAN-41]
   - cosmic (uncommitted) tools/explore/theme/pilot-dark.js:333 has `function dist(...) { return P.dist ? P.dist(...) : 0; }`.
   - It is used at :341-342 when a candidate has no `d`/`m`. Without P.dist, a substation sorts as 0 m and is shown as "Nearest grid: ... 0 m".
   - Elsewhere this is handled correctly: Pilot pilot-lightning.js:312,785 and pilot-ticker.js:96-99; GA screening.mjs:47-52,94-100,133.
   - Action: return null and drop the candidate, or show UNKNOWN.

10. Licence headers do not match theme/LICENSE-MANIFEST.md. [CAPSTAN-41, UMBRA-63, MARQUEE-53]
    - The manifest has rows only for pilot.js, pilot-goto.js, pilot-estate.js, pilot-vicinity.js, pilot-ukpn.js and pilot-nav.js (route-follower only).
    - Origins cited in headers but missing from the manifest:
      - pilot-lightning.js: gridatlas sld-without-layout.js, uk-lightning-overlay.js and labs/lightning-grid/feed-contract.mjs; pipelinenews@ce0a1a1 atlas-pointer-deep-link.mjs; lightning@2882145 grid.py.
      - pilot-nav.js: satnav@ea69138 geodesy.
      - pilot-repd.js: gridatlas rankRepdProjects.
      - pilot-vicinity.js: gridatlas 202611180026-grid-vicinity.js.
      - pilot-dark.js:26-29: graphics-engines-open-source@79e0bd8 ground-grid.mjs VERBATIM. That repo is MIT, "Copyright (c) 2026 VENTUS LTD", and the MIT notice is absent from the file.
    - Only pilot.js, pilot-goto.js and pilot-repd.js carry a licence line. pilot-estate, lightning, vicinity, nav, ukpn, grid, modes, dark and ticker carry none.
    - GA side is consistent: every cartridge has SPDX Apache-2.0, and tools/pilotnav/vendor/globalgrid2050-9a12d0e/README.md gives CERN-OHL-S-2.0 + the Ventus grant, matching the manifest row (blob b7164628).

11. Engine pin labels differ, though the blobs are equal. [CAPSTAN-41]
    - Pilot cites vge@ad566356 for v9-geodesy.js and deeplink (pilot-estate.js:9,433; pilot-lightning.js:19,75; manifest rows 7-9). GA cites 487ec7bd (neon engine, :1) and 69b4e88 (vendor).
    - The blobs are the same, so nothing breaks, but the brief asks for one pin pair. Suggest relabelling to 69b4e88.
    - Also, /home/claude/ventusltd/ventus-grid-engine does not have 487ec7bd or ad566356. Reproduce commands only work in /home/claude/src/ventus-grid-engine.

12. Stale provenance. [GANTRY-91, FLASHOVER-31]
    - The GA manifest ported_from pins cosmic@36b7d03 for pilot-lightning.js and pilot-vicinity.js behaviour (m5-stage/ported_from.json).
    - Pilot has changed that behaviour since: 66c5910 (failed is not none), a3b0a06 (caveats), 6684c23 (engine lightning) and 7af3900 (grid-first vicinity).
    - pilot-lightning.js:7-8 still says "5 nearest ... (>= 33 kV, 40 km)", but :370 and the code use 6 nearest at the chosen minimum voltage with no cut-off.

Next pass: about 01:53Z. It re-checks items 1-3 and 7 (SUBFINDER / M2 search), which are changing live.
