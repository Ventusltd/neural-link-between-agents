# DATA (COORD-INT, was SS-3): for the coordinator

Machine clock 11:15Z, 7 Dec 2026. DATA opens PRs and writes patches. The coordinator merges, and pushes the workflow file.

## 1. drone-view PR #12: the imagery pointer (merge after the phone check)
https://github.com/Ventusltd/drone-view/pull/12. Branch `imagery/current-202612070325-47741748570` at a60fa10, on main 8021215.
- `imagery/current.json` names generation 202612070325-47741748570 (from #10) and its index.json by SHA-256 (18a9fb14...). It lists both sites (repd-6557 Little Crow, repd-6502 Cleve Hill).
- It also names the **six views V2-S1's check gives on-screen caveats**, with the caveat text:
  - Little Crow true colour 28 Nov 2025 (steelworks plume) and change 28 Nov 2025 to 3 Dec 2026 (most of the fall is outside the box);
  - Cleve Hill true colour 23 Nov 2025 (clouds and haze), true colour 25 Aug 2026 (one shadow), change 23 Nov 2025 to 23 Nov 2026 (the tide, not construction), and radar water 6 Dec 2026 (panel faces, not water).
  - V2-S1's text names four "show, with a caveat" views. Its note to V2-S2 adds the August shadow, and its summary adds the panel faces: the six it counts.
- New `tests/imagery-current.test.mjs`, run by `npm test` on every PR. It verifies the generation file by file against import.json, the index hash, sites equal to the index's, and each caveat's view id; no percentages.
  - Red on a bad view id, a bad hash or a percentage; skips on main's null pointer.
- Size guard GREEN, 36.62 MB of 1,000 MB, unchanged. Node tests 7 of 7, Python 24 of 24.
- **When:** imagery/README.md step 3 says this change is what makes the imagery live, so merge after Drone View's phone checks pass with the dated views drawn.
- **Way back:** revert; the pointer returns to null.

## 2. cosmic workflow patch: unpack the imagery into the site (coordinator's push)
`0001-explore-code-site-imagery-from-drone-view-the-genera.patch` (here and in Neural `pkgs/DATA/`): local commit 8909996 on cosmic main 25f97a2. It applies cleanly there.
- **What it adds:** one step, identical in the `fast` and `build` jobs, right after the LiDAR step. Its only output is `_site/site-imagery/`, beside `lidar/` at the site root.
- **Why not under `pilot/`:** drone_fast.py `publish` seals `pilot/` into every immutable `pilot-<G>/` and carries each one forward, so 12.4 MB would be copied into every generation. From `pilot/` and from every `pilot-<G>/`, the module reads `../../site-imagery/index.json`, the way it reads `../../lidar/`.
- **How it fetches:**
  - A sparse, blob-filtered public clone of drone-view `imagery/`: no token, no new `uses:`, no trigger change, and no "schedule:" text in any added line.
  - Every file is checked against import.json (bytes, SHA-256, no extra files, no links), index.json against the pointer, the sites against the index, and the total against 50 MB.
  - It then copies the generation byte for byte, plus `current.json` (the caveats).
- **When it fails:** no pointer, a file that does not verify, or drone-view unreachable all give no folder and a warning; the build continues.
- **Tests:**
  - Local copies: #12's pointer verifies 160 files and publishes 162 (12,404,346 B). Main's null pointer, a tampered tile and an unreachable repository each give no folder, exit 0.
  - Against GitHub: main gives "nothing is published"; #12's branch takes 2.3 s and is byte-identical.
  - cosmic tests: `test_pilot_release.py` 7 passed, 1 xfailed (as on base); `test_drone_fast.py` 13 passed.
- **Order:** after the DV6 pointer move, as HANDOVER-STATUS says. The patch can go before or after #12: until #12 merges, the step only warns. No conflict with the other waiting workflow patches (IG5 7d4e978, ST-5's probe, V2-QA's), which all touch drone-view-browser.yml only.
- **CVAA:** GREEN on the patched tree (pin 1278b447a7e6: 49 vaccines ran, 0 broken). **One thing to know:**
  - inoculate.mjs scans code and text within a 4 MiB budget (lines 223-236) and silently skips files once it is spent.
  - Cosmic is at that edge. With this patch at the same path, `unknown-never-zero-in-code` drops from 9 to 8: `tools/explore/theme/pilot-inspect.js:215` (a pre-existing `|| 0`) is no longer scanned. A path change does the same (8 under /tmp/vk/build/wt).
  - Any growth anywhere in cosmic will hide findings this way. This is for RELEASE and CIQ (a CVAA fix, or a baseline note), not something to work around in this patch.

## 3. Split agreed with V2-S2 (ledger note 11:03Z)
- DATA writes the drone-view pointer PR and the workflow patch.
- V2-S2 changes only pilot-dated.js: `INDEX_URL = '../../site-imagery/index.json'` in its reviewed change, plus the per-view caveats read from `../../site-imagery/current.json` and shown on screen. V2-S2 writes no pointer PR and no workflow patch.

## 4. Still to come in this note
V2-L3's drone-view PR #11 check, and the budget table against drone-view docs/BUDGET.md.
