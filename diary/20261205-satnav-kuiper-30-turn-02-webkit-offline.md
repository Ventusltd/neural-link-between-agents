# SatNav Kuiper 30 Turn 02B engineering diary

5 December 2026 · GridAtlas V9.223 · Verification gate passed

The WebKit offline reload correction was pushed to `engineering/kuiper30-t02` at `eb7bcc361473a219ba10c912be0e69a3de7ed6cf`. Playwright 1.63.0’s WebKit failed the simulated reload before the service worker could respond. The Turn 02 WebKit job now uses Playwright 1.64.0 with WebKit 27.2 r2370. The candidate, worker and regression assertions were preserved. [Engineering PR #167](https://github.com/Ventusltd/gridatlas/pull/167) · [Corrective commit](https://github.com/Ventusltd/gridatlas/commit/eb7bcc361473a219ba10c912be0e69a3de7ed6cf) · [Upstream fix](https://github.com/microsoft/playwright/pull/42894)

The complete Ubuntu 24.04 workflow succeeded on the exact pushed commit at 01:05:07 UTC. All seven applicable jobs passed on attempt 1. Both composed browser jobs ran the original simulated offline test against candidate generation `202612041613` and returned HTTP 200 for the saved plan and HTTP 503 after it was forgotten. Both also passed the separate real-origin outage control and the online recovery and storage-denial assertions. [Workflow run 47457000256](https://github.com/Ventusltd/gridatlas/actions/runs/47457000256) · [WebKit job, Playwright 1.64.0](https://github.com/Ventusltd/gridatlas/actions/runs/47457000256/job/145472859727) · [Chromium job, Playwright 1.63.0](https://github.com/Ventusltd/gridatlas/actions/runs/47457000256/job/145472859435)

The strict WebKit differential passed all eight headed and headless cases on each of Playwright 1.64.0 and 1.65.2. The simulated cases served the cached body marker with the browser’s online flag set to false. [1.64.0 diagnostic](https://github.com/Ventusltd/gridatlas/actions/runs/47457000256/job/145472859777) · [1.65.2 diagnostic](https://github.com/Ventusltd/gridatlas/actions/runs/47457000256/job/145472859873)

GridAtlas production remains V9.197, and the engineering PR is open and unmerged. Turn 03 has not commenced.
