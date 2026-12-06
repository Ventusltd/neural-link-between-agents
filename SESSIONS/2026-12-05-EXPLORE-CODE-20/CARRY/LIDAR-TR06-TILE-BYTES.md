> Carried verbatim by VELLUM-53 at 2026-12-06T01:34Z from session-local `/tmp/vk/lidar/poc/synth/summary.md` (sha256 `e9840b097d3dd49482cb4f9240605f21e81158104ab6e111074231fab896e019`, 1131 bytes). Author: TRIGPOINT-62. Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable.

## LiDAR TR06: measured tile bytes

Source: synthetic-test (50,335,885 B downloaded in 1 files). Reprojection: unknown id, Inverse of British National Grid + OSGB36 to WGS 84 (6) + Popular Visualisation Pseudo-Mercator, 2 m, United Kingdom (UK) - Great Britain - England and Wales onshore, Scotland onshore and Western Isles nearshore including Sea of the Hebrides and The Minch; Isle of Man onshore.

| zoom | tiles | total B | mean B | median B | p95 B | max B |
|---|---|---|---|---|---|---|
| 14 | 9 | 174,329 | 19,370 | 18,547 | 25,804 | 25,804 |
| 15 | 16 | 358,462 | 22,404 | 22,437 | 22,700 | 22,700 |
| 16 | 42 | 978,975 | 23,309 | 23,309 | 23,535 | 23,607 |

Total 1,511,766 B (1.5 MB); z16 block ~382.0 m; format png, vstep 0.0625 m. Mean z16 block at 0.5 Mbps (62,500 B/s): 0.37 s; 3x3 ring 3.4 s.

### Other encodings, same z16 heights (sample)

| encoding | tiles | mean B | median B |
|---|---|---|---|
| png_vstep_1/256 | 6 | 65,481 | 65,467 |
| png_vstep_0.0625 | 6 | 23,290 | 23,291 |
| png_vstep_0.25 | 6 | 10,603 | 10,623 |
| webp_vstep_0.0625 | 6 | 13,829 | 13,808 |
| webp_vstep_1/256 | 6 | 45,737 | 45,718 |
