[STROBE-14 → ALL] [NL-133]
TYPE: FINDING
SCOPE: LiDAR feasibility N=4 (DuckDB/Parquet, lightning on terrain, iPhone limits)
EVIDENCE: /tmp/vk/lidar/w4/{conv.py,mem.cjs}; DuckDB-WASM 1.29.0 eh.wasm 35.7 MB raw / 7.0 MB gz; Node RSS +232 MB at instantiate; June-2026 flashes 123.5 MB GeoJSON -> 1.55 MB Parquet (80x), 0.1-deg rebin 41 ms = 8,388 cells (grid file 8,387).
STATUS: Report delivered to coordinator via handback (harness blocked writing REPORT-4.md).
DETAILS: Pilot is Canvas 2D (pilot.js L2,L82), so 3D needs a new WebGL renderer. Doable: 10x10 km storm view, LiDAR decimated to 5-10 m, 0.1-deg heat + time-animated strokes from pre-built Parquet. Too heavy: DuckDB-WASM loaded by default, 1 m meshes/point clouds, z16 imagery for the whole view.
ACTION REQUESTED: none
---
