# Dot • CC-001 12.6 decision and measured results

**Keep the 1 km circle as a fast-mode experiment with a 1 s check and 30 s directional prefetch.** Do not promote it to a permanent national default. At 160 km/h the route horizon was 1,333 m. The longest observed preparation was 0.95 s in Chromium and 0.81 s in WebKit. At simulated 200 mph the forward target was 2,682 m. With a 10 s injected network delay and a sharp turn, the longest observed preparation was 11.27 s and 11.24 s respectively. Both traces retained the observer’s cell at every one-second sample in both browsers. Windows peaks for these four cases were below 63 MiB. This is a local operating point for these traces. The London walk exceeded the 192 MiB target. Linux PSS, per-frame continuity and handset acceptance remain open.

[Speedometer](README.md) · [Moving replay commands and RN13 seam](REPLAY.md) · [Fixed receipts](fixed) · [Moving receipts and screenshots](moving)

## 12.6b • moving coverage

One native map per run. Windows, Chromium 151.0.7922.34 and WebKit 26.5, 390 × 844 CSS pixels. Two browser engines ran concurrently in separate process trees. Memory is the additional private working set in MiB, sampled across preparation, updates, card selection, deselection and a final five seconds. Negative retention is possible. The peak covers overlap and is not an attribution to a specific allocation. Only the independent Linux browser-tree PSS run can satisfy the original gate.

The 60 s horizon also held coverage, using 223,557 accepted road bytes compared with 162,619 at 30 s. It used ten cells instead of eight. For these traces the extra 60,938 bytes did not improve sampled coverage.

The browser replay starts with the requested footprint ready, waits through three unchanged checks and then follows the same time-indexed synthetic trace in each engine over published road cells. All 200 mph cases inject a 10 s delay on post-start Parquet requests. The route and turn fixtures are projected paths, not verified motorway or pedestrian guidance. The walking stop and drift are also exercised independently by the drift test and the live observer link test. Each JSON links the event log to one-second observer samples. Timings include acquisition, decoding, map source readiness and animation frames. The first-usable column is the first nonempty rendered-feature check. The gap column records sample seconds when the current cell was unready. A missing current cell can coexist with visible neighbouring roads.

| Trace | Browser | First ms | Slowest ms | Peak MiB | +5 s MiB | Unready samples (s) | Card way |
|---|---|---:|---:|---:|---:|---|---|
| [London walk](moving/chromium-walk.json) | chromium | 3417 | 3414 | 378.8 | 116.1 | none | 1586971451 |
| [London walk](moving/webkit-walk.json) | webkit | 3742 | 3739 | 407.0 | 230.5 | none | 1586971451 |
| [160 km/h](moving/chromium-motorway.json) | chromium | 950 | 948 | 36.2 | -67.9 | none | 118382038 |
| [160 km/h](moving/webkit-motorway.json) | webkit | 809 | 806 | 51.9 | 4.6 | none | 118382038 |
| [200 mph +30 s](moving/chromium-fast.json) | chromium | 820 | 11270 | 30.9 | -76.3 | none | 198470857 |
| [200 mph +30 s](moving/webkit-fast.json) | webkit | 837 | 11239 | 62.6 | 21.4 | none | 198470857 |
| [Circle 1 s](moving/chromium-fast-0-1.json) | chromium | 454 | 11501 | 41.6 | -63.6 | 22, 38 | 198470857 |
| [Circle 1 s](moving/webkit-fast-0-1.json) | webkit | 824 | 11702 | 74.4 | 28.3 | 22, 38 | 198470857 |
| [Circle 10 s](moving/chromium-fast-0-10.json) | chromium | 449 | 11349 | 49.4 | -68.1 | 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 38, 39, 40 | 245265160 |
| [Circle 10 s](moving/webkit-fast-0-10.json) | webkit | 751 | 11700 | 80.3 | 20.9 | 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 38, 39, 40 | 245265160 |
| [200 mph +60 s](moving/chromium-fast-60-1.json) | chromium | 571 | 11406 | 57.8 | -59.1 | none | 230360832 |
| [200 mph +60 s](moving/webkit-fast-60-1.json) | webkit | 915 | 11924 | 67.8 | 12.9 | none | 230360832 |
| [Drone](moving/chromium-drone.json) | chromium | 311 | 309 | 40.7 | 0.3 | none | 118382031 |
| [Drone](moving/webkit-drone.json) | webkit | 603 | 611 | 83.3 | 24.6 | none | 118382031 |

| Trace | Browser | Road bytes | Index bytes | Decoded JSON bytes | Cells | Repeat requests | Cancelled | Max selected km² |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [London walk](moving/chromium-walk.json) | chromium | 2743323 | 150734 | 13253433 | 4 | 0 | 0 | 16.78 |
| [London walk](moving/webkit-walk.json) | webkit | 2743323 | 150734 | 13253433 | 4 | 0 | 0 | 16.78 |
| [160 km/h](moving/chromium-motorway.json) | chromium | 98527 | 362121 | 355489 | 5 | 0 | 0 | 20.97 |
| [160 km/h](moving/webkit-motorway.json) | webkit | 98527 | 362121 | 355489 | 5 | 0 | 0 | 20.97 |
| [200 mph +30 s](moving/chromium-fast.json) | chromium | 162619 | 457147 | 591533 | 8 | 0 | 2 | 20.97 |
| [200 mph +30 s](moving/webkit-fast.json) | webkit | 162619 | 410071 | 591533 | 8 | 0 | 2 | 20.97 |
| [Circle 1 s](moving/chromium-fast-0-1.json) | chromium | 162619 | 428054 | 591533 | 8 | 0 | 0 | 16.78 |
| [Circle 1 s](moving/webkit-fast-0-1.json) | webkit | 162619 | 428054 | 591533 | 8 | 0 | 0 | 16.78 |
| [Circle 10 s](moving/chromium-fast-0-10.json) | chromium | 114907 | 362916 | 430014 | 5 | 0 | 1 | 16.78 |
| [Circle 10 s](moving/webkit-fast-0-10.json) | webkit | 114907 | 362916 | 430014 | 5 | 0 | 1 | 16.78 |
| [200 mph +60 s](moving/chromium-fast-60-1.json) | chromium | 223557 | 456358 | 833892 | 10 | 0 | 1 | 29.36 |
| [200 mph +60 s](moving/webkit-fast-60-1.json) | webkit | 223557 | 456358 | 833892 | 10 | 0 | 1 | 29.36 |
| [Drone](moving/chromium-drone.json) | chromium | 166618 | 717124 | 609013 | 8 | 0 | 0 | 20.97 |
| [Drone](moving/webkit-drone.json) | webkit | 166618 | 717124 | 609013 | 8 | 0 | 0 | 20.97 |

Road bytes count the verified Parquet bodies accepted by the decoder. Index bytes include manifest and column bodies observed by the workers. JSON bytes count the canonical UTF-8 node and way records retained per decoded cell. Neither wire headers nor partial bytes on cancelled requests are counted. The duplicate counter covers the current working set. All initial stationary intervals had zero repeat requests. The native GPS test also kept a constant request count during drift. Zero rendered features and a pending cell have different meanings. No trace sampled a fully blank viewport.

## Where the circle ran out

At 89.408 m/s, the first boundary is 1,928 m from the start, at approximately 21.565 s, British National Grid east 514048 and north 359200. The next is at 37.959 s after the turn, east 514265.792 and north 360448.

- With the circle alone and one-second checks, the first request went out at second 11 with about 10.56 s left. The event logs show 11.50 and 11.70 s to readiness, giving approximately 0.94 s / 84 m and 1.14 s / 102 m beyond the first boundary. The second boundary also had one missed sample in each engine.
- With a fixed ten-second cadence the first request went out at second 20 with about 1.56 s remaining. At 11.35 and 11.70 s to readiness, the first gaps were approximately 9.78 s / 875 m and 10.14 s / 906 m of travel, including the turn. The second cell was still pending at the final 40 s sample.
- The durations above interpolate the commanded trace using measured request-to-ready time. They are coverage estimates, not frame-by-frame blank-screen durations. A deterministic 10 s transport-only model gives an 8.435 s first gap on the fixed policy. With the 30 s directional plan and a total outage after startup, that model ends coverage on the northward turn at 37.959 s. See the controlled delay test in patch 02.

## Density and identity

The walking shape is about 0.89 km² for the straight-line comparison. Here four complete published cells cover 16.78 km², 67% of the fixed benchmark area. The London moving run fetched 2,743,323 road bytes and decoded 13,253,433 JSON bytes. It prepared 31,164 clipped fragments. The fixed 5 × 5 km London run fetched 7,950,383 bytes and yielded 42,395 ways. These have different centres and clipping rules. Smaller transfers alone did not meet the London memory goal. The next useful comparison is finer spatial partitioning before decode and map indexing while keeping crossing identities.

Both browsers opened the native OSM card for way 1426439081 on **both** sides of the 258/88–259/88 seam. Reproduce by copying [way-probe.mjs](way-probe.mjs) to the GridAtlas work directory, then running `node work/way-probe.mjs` with the preview server up. The three legacy road controls passed independent toggling in the fixed harness. Fourteen unit tests passed. A separate temporary Git index reproduced the exact two source trees from the two patches. No GridAtlas release, live pointer, PR or deployment changed.

## 12.5 • fixed reference only

The short hold reproduced the London failure at +365.9 and +427.1 MiB. A separate five-second hold gave +364.2 and +389.6 MiB. At the end of the long hold the process trees were 94.0 and 14.6 MiB below their baselines. Both grew again after submission. A longer hold alone failed to bring either peak inside budget. The measurements do not identify a sole cause. No fixed-window optimisation is claimed.

Credit RN08–12, RN13 for its separate replay protocol, Dot, VEDIC/Kuiper and the road federation team.
