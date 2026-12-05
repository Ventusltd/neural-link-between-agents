# GIT-PATTERNS summary (STRATUM-28, condensed by KEEPSAKE-08)

Original: session-local `/tmp/vk/reuse/GIT-PATTERNS.md`, 24,182 bytes, sha256 `74fe923df068090ce5beaa962c51ddb24285c82adb88e4781d42e0ff3899d59b`, 2026-12-05 ~21:18Z. The raw commit lists in /tmp/vk/reuse/git/ are lost when the session ends. All commits cited below are durable.

Window: 2026-04-01 to 2026-12-05 across 11 estate repos.
- globalgrid2050: 5,050 commits.
- gridatlas: 867.
- pipelinenews: 556.
- neural-link: 462.
- ventus-grid-engine, [private repo], lightning, vedic-, cvaa, satnav and grid-distance-maths make up the rest.

844 commits matched the keyword list. About 120 bodies and 45 diffs were read.

## Apply now to Pilot and Kuiper (top 12, in the original order)
1. pilot-lightning `nearestLine` searches at most 2 rings, so it can overstate distance. This is the same defect class as grid-distance-maths@df4da10. Use PILOT.estate SpatialIndex.nearest.
2. The lightning collector stopped on 2026-11-01 (lightning@2882145), but `data/status.json` still says freshness "ok". Never show status.freshness. Show the actual end date instead.
3. Four copies of distanceKm remain. Delegate them to PILOT.estate, or add one parity test that covers all four. Partly done in cosmic a3b0a06.
4. One camera authority. There are 32 camera writes across the modules. Apply the GridAtlas rules from gridatlas@a80b760 and ORIENT-10.
5. Reject stale async results with epoch tokens: goto search, the UKPN viewport and the vicinity card.
6. Fetch UKPN only at zoom 14 and above, and evict its data when the layer is switched off.
7. Never return null for "too far". Keep these states apart: not loaded, failed, none found, beyond the radius. This is the owner's "unknown, never zero" rule.
8. Deep links follow their contracts:
   - REPD: `atlas/?repd_ref=`.
   - Vicinity: `?journey=vicinity&...&radius_km=1..50`.
   - Sentinels: Beacon Fen 13599 and East Pye 17494.
9. Kuiper hash grammars differ:
   - See Through uses `#sub`, `#key` and `#repo`.
   - repokuiper-nav uses `#file=` and `#folder=`.
   - Accept aliases, or publish one grammar.
10. Kuiper layout should use the golden spiral from grid-distance-maths placement, so that existing stars never move when new ones arrive.
11. On iOS, a hidden tab gets no requestAnimationFrame. Re-run any deep-link arrival when the tab becomes visible.
12. Mine the abandoned Energy Transition Simulator (28 Sep). It has walk, drone and map modes, OSTN15 and find-and-go.

## Recurring bug classes to guard with tests
- Nearest search overstates distance.
- Two Earth radii in one build.
- Volts and kV guessed from magnitude (750 V shown as 750 kV).
- Unknown shown as zero.
- Stale async results landing.
- Camera writers fighting each other.
- Confusion between km and m.
- Deep links landing somewhere inert.
- iOS hidden-tab arrival.
- CSV commas and placeholder coordinates.
- New folder missing from the deploy allow-list. This happened 8 times (for example globalgrid2050@0b3369d066).
- CRLF bytes differing from the hashed bytes.
- A collector reporting "ok" while frozen.

## Conventions the owner keeps returning to (section F of the original)
- Additive, immutable and stamped. Every version gets its own URL, and a restore point is made before every change. For example, gridatlas@4b3fd52 and globalgrid2050@5988e467cf. There are 25 restore-point commits since April.
- Pin runtime data to a commit and a digest, never a branch (gridatlas@4a17fa3). pilot-lightning still read `main` at 36b7d03.
- Verify every new folder live after each deploy, because the allow-list misses new folders.
- Pin text to LF and hash the bytes as served (grid-distance-maths@30d2f81).
- Licence decisions are explicit and say what they exclude (grid-distance-maths@30aa4e0, ventus-grid-engine@fe4eba6):
  - UKPN: CC BY 4.0.
  - EA LiDAR: OGL v3.0.
  - See Through: CERN-OHL-S v2.
  - Never derive data from Esri or CARTO imagery.
