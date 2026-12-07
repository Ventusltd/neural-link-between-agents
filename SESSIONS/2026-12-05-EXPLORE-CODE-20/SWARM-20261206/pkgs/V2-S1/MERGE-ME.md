# V2-S1: merge request for the coordinator

Merge in this order, each with a merge commit. Way back for either: `git revert -m 1 <merge>`. Nothing is live: `imagery/current.json` names nothing.

**1. Ventusltd/drone-view PR #9**: https://github.com/Ventusltd/drone-view/pull/9
- Branch `imagery/site-imagery-import` at 404b741. Code only, plus one workflow change.
- Adds:
  - `tools/site_imagery_import.py`: imports a data-grid-gb site-imagery artifact. It verifies data-grid-gb's rules, the Copernicus line with the right year, capture dates against the scene ids and titles, tiles inside the box, no Esri bytes, and budgets. It writes `import.json` with the SHA-256 of every file.
  - `tests/test_site_imagery_import.py`: 13 offline tests.
  - `.github/workflows/site-imagery-import.yml`: tests on push and pull request. When dispatched it reads a successful site-imagery run, downloads its artifact, checks the zip against GitHub's digest, imports, verifies, runs the size guard and pushes a branch. Never main; no secret.
  - `imagery/README.md` and `imagery/current.json` (nothing live).
  - A new budget line: **Site imagery 50 MB, taken from headroom (150 to 100 MB)**, in `docs/BUDGET.md`, `tools/size-areas.json` and `tests/size-guard.test.mjs`. The total stays 1,000 MB.
- Size: about 50 kB, in the code line (0.20 of 50 MB). Site imagery line 0.00 of 50 MB.
- Checked: green on GitHub.
  - checks run 47792666944 (size-guard, tests).
  - site-imagery-import tests, runs 47792605428 (push) and 47792666955 (pull request).
  - Locally: Python 24 of 24 OK, size-guard tests 4 of 4, size guard GREEN.

**2. Ventusltd/drone-view PR #10**: https://github.com/Ventusltd/drone-view/pull/10
- Branch `imagery/import-sites-47741748570` at 30acc52. Data only. It carries #9's commit until #9 is merged.
- Adds `imagery/sites/202612070325-47741748570/`: Little Crow repd-6557 (74 files, 6,088,730 B) and Cleve Hill repd-6502 (84 files, 6,300,340 B).
  - Contents: newest and year-earlier Sentinel-2 true colour with z11-z14 tiles, 2 extra dated scenes, the NDVI change picture, Sentinel-1 radar and water estimate, EA flood zones and flood snapshot, data-grid-gb's manifests, and `import.json`.
  - Source: data-grid-gb run 47741748570 (main 309b4c4a), artifact 16025414730. Made by site-imagery-import run 47792766762, dispatched by V2-S1 with `gh api` on #9's branch.
- Size: 12,452,327 B in 161 files. **Site imagery line 12.46 of 50 MB**; repository 36.61 of 1,000 MB.
- Checked:
  - The zip's SHA-256 equals the artifact digest (cd4e2413...1c1).
  - Importer `verify` gives "ok" on the runner and locally.
  - PR checks green: checks run 47792969178 (size-guard, tests) and site-imagery-import tests run 47792969030.
  - By-eye check of every picture: done, see `school/V2-S1-SATELLITE-CHECK.md`. No hold: every view can be shown, 6 with caveats. 3 small data faults are listed for data-grid-gb.
 MERGED: Ventusltd/drone-view #9 merged at 2026-12-07T10:05:13Z as 52fbae78, and #10 at 2026-12-07T10:05:39Z as 80212153 (GitHub merged_at). Not live yet: imagery/current.json names nothing until DATA's drone-view #12 is merged. Recorded by HANDOVER (COORD-INT) on the coordinator's instruction, 11:20Z.
