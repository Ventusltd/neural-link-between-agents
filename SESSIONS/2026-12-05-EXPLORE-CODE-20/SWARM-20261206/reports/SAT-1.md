# SAT-1: construction and site-condition views from newer satellite pictures

SAT-1 (Opus), 7 December 2026, 01:29Z to about 04:40Z (machine clock; server restart about 03:14Z). Owner addenda 63 and 64.

## Found (school/SAT-1-STUDY.md)
- The earlier ChatGPT satellite work is on two gridatlas test branches of 11 September 2026: `test/dated-imagery-202609110959` (b47c48ec, e7f9425a; runs 34587056128, 34587861762) and `test/satellite-survey-202609111007` (f4b926a8, f1418572; run 34607304357). Its problem was selection by whole-scene cloud: Little Crow's newest scenes were 83.7 % and 99.8 % cloud.
- globalgrid2050 site-world (7731836d) had box-local cloud rules, which are reused. No other imagery work turned up in 11 repositories, scanned across every branch and pull-request head.
- Imagery and EA hosts were refused from this shell (CONNECT 403); the artifact host (Azure blob) was refused too; WebFetch of three service URLs was refused (permission not answered). None was retried or worked around.

## Built and run: data-grid-gb
- PRs #18 (e9a1c6f), #19 (be6e1a0a) and #21 (309b4c4a) are merged by the coordinator. #24 (Wayback dates at five points) is open, optional.
- `site-imagery/` takes a 5 x 5 km BNG box per REPD development. It finds the newest Sentinel-2 L2A scene by cloud inside the box, makes true colour and z11 to z14 tiles, an earlier scene and an NDVI change picture, extra dated scenes, Sentinel-1 radar with a water estimate, the Esri Wayback captures (never copied), EA flood zones and an "as of" warnings and levels snapshot, and a manifest of views in ENGINE-1 catalogue shape with SHA-256, "not live" and a proven "newer than the basemap" flag. `verify` fails closed. `sites-from-pn` builds the top 2000. The workflow is manual only and read-only, with hash-locked dependencies.
- Pilot runs 47737902154, 47740997949 and 47741748570: all succeeded, verify "2 of 2 sites pass", and the same scenes were chosen each time (repeatable).
  - Little Crow: newest clear picture 3 Dec 2026, against Esri captured 13 Jun 2025.
  - Cleve Hill: newest clear picture 23 Nov 2026; scene cloud 69.8 % but box cloud 1.7 %.
  - Flood zones: 10 and 222 areas; no warnings in force.
- Evidence: evidence/SAT-1/*.jsonl. Artifact site-imagery-47741748570, until 6 January 2027.

## Design (school/SAT-1-DESIGN.md)
- 2,000 ids give 1,726 boxes. Shards, cadence and Release generations. ENGINE-1 `catalogue().views` with `set(id, on)`, labels, and a flick-through on arrival. LiDAR and net-zero links stay neutral.

## Not done
- No person has looked at the pictures; this shell cannot download the artifact. A browser lane or the owner should look before ENGINE-1 draws them.
- Storage as a lasting Release is a separate reviewed step.

GRIDATLAS-WAY: no cosmic tree touched (ci.sh and brun.sh not applicable); nothing removed; the new workflow is manual and read-only.
Findings: the scene-cloud selection fault, pinned by test (box-local selection) in data-grid-gb. vaccine filed: none (data-grid-gb tests, not CVAA). The PROJ grid fault is fixed in #19 and tested by hand with PROJ_NETWORK on and off. not a vaccine: a runner network condition.
