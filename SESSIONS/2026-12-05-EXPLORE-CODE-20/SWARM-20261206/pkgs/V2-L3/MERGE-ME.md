# V2-L3: merge request for the coordinator

**Ventusltd/drone-view PR #11**: https://github.com/Ventusltd/drone-view/pull/11

- Branch: `lidar/import-substations-202612070303-47738562099` at 41a1c89. drone-view's own lidar-import pushed it in run 47791680377, dispatched by V2-L3 at 09:36:23Z with `product=substations`, `generation=202612070303-47738562099` and `ref=main`, as order VR-2 allows.
- Data only: the LiDAR substation generation `202612070303-47738562099` (Thorpe Marsh, Cleve Hill, Bicker Fen), 21 files, 4,455,442 bytes, in `lidar/substations/202612070303-47738562099/`. `lidar/current.json` is unchanged.
- Checked by V2-L3: every data file and the three site manifests are byte-identical to data-grid-gb `main` ad65a33 (`diff -r`, `cmp`). The importer's own `verify` reads "ok".
- Merge with a merge commit. Way back: `git revert -m 1 <merge>`.
- Drone View's massing layer (cosmic pkg/V2-L3) reads these files at `raw.githubusercontent.com/Ventusltd/drone-view/main/lidar/substations/202612070303-47738562099/`, so it finds them only after this merge. Every file is checked against its SHA-256. Every site holds until V2-L2 passes it.
