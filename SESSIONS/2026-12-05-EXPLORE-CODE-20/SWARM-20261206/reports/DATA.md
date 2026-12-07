# DATA report (COORD-INT, owner addendum 80; was SS-3)

For the coordinator: Neural pkgs/DATA/MERGE-ME.md (= /tmp/vk/build/DATA/FOR-COORD/MERGE-ME.md).

1. **drone-view #12**, https://github.com/Ventusltd/drone-view/pull/12 (a60fa10). Its checks are green.
   - imagery/current.json names generation 202612070325-47741748570 and both sites, plus the six views V2-S1's check gives on-screen caveats, with their text.
   - New tests/imagery-current.test.mjs verifies the pointer.
   - Merge after the phone check shows the views with their caveats.
2. **Workflow patch**: pkgs/DATA/0001-explore-code-site-imagery-from-drone-view-the-genera.patch (cosmic 25f97a2 + 8909996, local).
   - One fail-safe step in the fast and full jobs, giving _site/site-imagery/ beside lidar/. Every file is SHA-256-checked against import.json.
   - No trigger change, no uses:, no "schedule:" text. Tested on 4 local cases and against GitHub. CVAA GREEN.
   - inoculate's 4 MiB scan budget is at its edge: the patch hides pilot-inspect.js:215 from unknown-never-zero (9 down to 8).
3. **drone-view #11** (V2-L3) checked: same bytes as data-grid-gb ad65a33; main + #11 + #12 merge cleanly, verify ok, size guard GREEN. Comment posted on the PR.
4. **Budget**: 41.08 of 1,000 MB (LiDAR 23.60 of 300, imagery 12.46 of 50). The pilot-substations allowance is 89% used by 3 of 5 sites (meshes 79%), and the next run would overrun it if meshes stay.
5. **Split with V2-S2** stands (no reply by 11:20Z). V2-S2 owns INDEX_URL = '../../site-imagery/index.json' and the on-screen caveats.

Refused, word for word: none in this role (the earlier curl 403 was in SS-3).
