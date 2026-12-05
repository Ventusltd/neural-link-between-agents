# STITCH summary (SPLICE-73, integration specialist 2; condensed by KEEPSAKE-08)

Original: session-local `/tmp/vk/pilot200/STITCH.md`, 18,670 bytes, sha256 `845e763a55062e801fd88b57a6babc3ba8db894e0bfbccedfb91ed83ff8fe35a`.
- Generated about 21:10Z against cosmic 36b7d03.
- It is advice only. CAPSTAN-41 is the sole cosmic committer.
- Evidence builds were kept in /tmp/vk/pilot200/stitch/ and are lost when the session ends.

## MUST before ship, and status at 21:30Z

| id | Item | Status |
|---|---|---|
| M1 | pilot.html must carry literal module tags in contract order, so that build.py sees 16 more edges (271 vs 255) and the modules stop being "unreached". inject.py should cache-bust the tags, not append them | PARTIAL: cosmic pilot.html has a literal pilot-goto.js tag; the full check is still to be done |
| M2 | pilot-vicinity header: GridAtlas is Apache-2.0 (not MIT), pin gridatlas@f944f8d, and "transliterated to ES5", not "verbatim". nearest() is ADAPTED: it keeps points with no voltage when minimumKv is 0 | DONE in a3b0a06 (header now says Apache-2.0 with a pin) |
| M3 | The pilot.js reuse from globalgrid2050 is CERN-OHL-S-2.0, not MIT. Owner decision needed | DECIDED by the owner at 21:06 Europe/London: an additional Apache-2.0 grant "to the extent it holds the rights", recorded in theme/LICENSE-MANIFEST.md. That file was UNTRACKED in cosmic at 21:30Z |
| M4 | pilot.js names HOSTS.md, which exists only in /tmp. Point to test_pilot_static.py ALLOWED_HOSTS instead | check |
| M5-M7 | goto, ukpn and nav headers: full commit and licence; nav synopsis was false | DONE in a3b0a06 ("Headers (SPLICE-73 M2-M7)") |
| M8 | TELEPRINT: four statements the code does not support | OPEN. The teleprint is still untracked and pinned to the stale head 36b7d03 |

## NICE after ship
- N1: hub card, title and llms line describe the old Pilot.
- N2: one radius for the whole thread. Done with PILOT.estate.
- N3: dead fallbacks.
- N4: tile maths written three times.
- N5: header first sentences.
- N6: build.py rules.
- N7: CHANGELOG has no entry for the module loader.
- N8: provenance tidy-ups.
- N9: verify/vaccines.py V4 hosts cannot see the Pilot hosts.

## CVAA note from the original
- The cvaa registry has no per-file header vaccine.
- cosmic has no `.cvaa` opt-in, and its workflow does not run the registry.
- The rules that apply are:
  - record-paths-not-prose: provenance written as literal repo@commit paths.
  - The Explore Code verifier (V1 keys; V2 no religious terms, which found 0 hits in 19 Pilot files; V4 hosts).
  - A generation stamp taken from `date -u`.

Several STITCH lines are superseded by STAR-SUMMARY.md: the radius, the tileXY "identical" claim, 11 BNG functions rather than 5, and the lattice coming via [private repo].
