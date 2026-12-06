# HWY QA (BEACONWATCH-52) status, paused 15:31Z on coordinator STOP (usage)

Done
- test_highway_rules.py: H0-H12. H0 = Highway on by default, satellite/street still in VIEW. H1 = dark, all layers on.
  H2 = wireframe reaches the horizon. H3 = zoom out to national. H4 = fast A->B jump, arc, step. H5 = navigate API contract.
  H6 = hand-off to GridAtlas and back. H7 = not-live label. H8 = v2 UI unchanged against baseline/.
  H9 = LiDAR 5 s countdown (uses a synthetic fixture). H10 = SatNav compass with gridatlas@sha.
  H11 = GPS asked on tap only, "location unknown" when refused. H12 = Make available offline and navigate offline.
- baseline/ = rest census at 3d674be (390x844, 1366x768), keys normalised (cat:GO..., hud:#sel).
- The sandbox proxy blocks ventusltd.github.io, CARTO, postcodes.io, ukpowernetworks and code.globalgrid2050.com,
  so live read-back is impossible. The test routes ventusltd.github.io/gridatlas/** to the local /home/claude/gridatlas checkout
  (mirror_check.py showed grid/subs/ukpn drawing). Postcode passes only if it rejects UNAVAILABLE (the honest result).
- dry/ = harness dry run on 3d674be (all fail as expected; plumbing OK).
- runs/c1/ = one run on 31af584 (Grid Highway 1/3): 2 pass (H2 wireframe to the horizon, both sizes), 19 fail, 5 skipped.
  The run did not use the mirror yet, so H1 line draws were 0 because the data was blocked.
  Findings: Highway not on by default; no window.gridatlas/navigate yet; altitude stuck at 14 km;
  no not-live label; no compass, GPS or offline yet. Not a final verdict: this is commit 1 of 3.

Next on resume
1. ./poll.sh 4800 31af584 (looks for "grid highway" commits after 1/3), then snapshot with git archive <sha> tools/explore into snap-cN.
2. Run once per commit:
   COSMIC=snap-cN QA_SHOTS=runs/cN/shots QA_OUT=runs/cN/results.json python3 -m pytest -q -p no:cacheprovider test_highway_rules.py
   Shots come out of that run: street, midair and national, 390x844 + 1366x768.
3. Write REPORT.md from runs/*/results.json + shots.
