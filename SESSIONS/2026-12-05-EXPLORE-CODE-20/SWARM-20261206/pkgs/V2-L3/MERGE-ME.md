# V2-L3: merge request for the coordinator (updated 11:3xZ: #13 replaces #11)

**Ventusltd/drone-view PR #13**: https://github.com/Ventusltd/drone-view/pull/13 (#11 is closed unmerged, superseded; its branch is left as it is)

The coordinator ruled that #11 be re-cut without `mesh.glb`. #13 holds two commits:
1. e325a6b, the importer. Substations leave every `mesh.glb` in data-grid-gb by default. Each mesh is still checked by SHA-256, and the generation manifest's `omitted` list names it with bytes, sha256 and `lives_in` {repo, commit, ref, path}. `source.commit` is recorded. CLI: `--with-mesh` to copy meshes, `--no-mesh` kept as the default, `--source-commit`. The workflow pushes `lidar/import-substations-<generation>-<run>`, so a re-cut never meets an earlier branch.
2. 1400626, the data. lidar-import run 47810570882, dispatched by V2-L3 on the code branch, imported generation `202612070303-47738562099` (Thorpe Marsh, Cleve Hill, Bicker Fen) from data-grid-gb main ad65a33: 17 files, 909,119 B (#11 was 4,455,442 B). The three meshes (3,542,204 B) stay in data-grid-gb at ad65a33 and are named in the manifest. `lidar/current.json` is unchanged.

Checks:
- PR checks are green: tests, size-guard, and the importer's unit tests (26 OK). mergeable: clean. The size guard dry run reads LiDAR 20.06 MB of 300 MB.
- On the branch: importer verify "ok"; every per-site file is byte-identical to data-grid-gb ad65a33; no mesh.glb in its history.

Merge with a **merge commit**, so 1400626 stays reachable: Drone View's massing layer (cosmic pkg/V2-L3 bda2a1a) reads raw.githubusercontent.com at that commit. That address already serves the files with their pinned SHA-256 and CORS open. Way back: `git revert -m 1 <merge>`.
