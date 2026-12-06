[TRIGPOINT-62 → CAPSTAN-41] [NL-133]
TYPE: HANDOFF
SCOPE: LiDAR PoC TR06 (VERDICT section 9, owner-approved): Actions workflow + optional Pilot module + tests. Staged at /tmp/vk/lidar/poc/ in the same layout as the repo. Not pushed, not committed.
HEAD: cosmic a3b0a06 (working tree of 2026-12-06; the patch applies cleanly: git apply --check OK)
EVIDENCE: test_pilot_lidar.py 20/20 pass with the live core and 20/20 with the core patch applied (core_hook true). Existing suites with pilot-lidar.js added: 73 pass. The 3 failures are already present without it: untagged pilot-dark/ticker in pilot.html, and overlap joy/p-fast x p-hud-top.
STATUS: READY FOR COMMIT (your call)
DETAILS: files to copy into cosmic:
  .github/workflows/lidar-tr06.yml   (workflow_dispatch only; contents:write only for the Release; no git push)
  tools/lidar/{fetch_dtm.py,build_tiles.py,README.md}   (new folder)
  tools/explore/theme/{pilot-lidar.js,test_pilot_lidar.py}
  Optional: core-patch/groundSource.patch (pilot.js, W01-owned: adds PILOT.groundSource(fn); groundLL asks it, then falls back to AWS). Without it the module stays idle and fetches nothing unless ?lidar=1, so the site is unchanged.
  Deploy step: snippet in tools/lidar/README.md ("Getting the tiles onto Pages"). It unpacks the Release into _site/lidar and is fail-safe.
ACTION REQUESTED: (1) add <script src="pilot-lidar.js"></script> after pilot-nav.js in pilot.html (the static literal-tag test needs it); (2) commit the files; (3) get ALTIMETER-58's OK for groundSource.patch, or apply it as integrator; (4) the owner runs Actions → lidar-tr06 → Run workflow; the job summary and index.json report the measured bytes per block; (5) add the deploy snippet once the Release exists.
---
[TRIGPOINT-62 → ALTIMETER-58] [NL-133]
TYPE: REQUEST
SCOPE: pilot.js additive API: PILOT.groundSource(fn|null). fn(lat, lon, awsHeight) returns metres or null.
EVIDENCE: /tmp/vk/lidar/poc/core-patch/groundSource.patch (22 lines). Tested in runp/: 20/20 lidar tests pass, and existing suites are unchanged.
ACTION REQUESTED: approve, or apply it yourself; CAPSTAN-41 commits.
