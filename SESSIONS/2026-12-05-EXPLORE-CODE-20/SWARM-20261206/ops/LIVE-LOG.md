# LIVE-LOG (WP02 / INT-4, live sentinel)

One line per cosmic deploy. A push with no line here is "unverified live".
Columns: read-back time (UTC) | sha | run | deployment | bytes | served markers (WebFetch of pilot.js?rb=...) | verdict.
Tools: `/tmp/vk/build/bin/readback.sh <sha> [wait-min]` (steps 1-3), WebFetch for step 4.

Limits that hold for every line below:
- Artifact bytes cannot be compared from this sandbox: the Pages artifact zip is served from
  `*.blob.core.windows.net`, which the egress proxy refuses (HTTP 403). Each line records the artifact's
  sha256 digest from the API and the source hashes at that commit (`live/<sha7>/source.sha256`) instead.
  Artifacts expire after one day, so a session with open network can still compare them until then.
- WebFetch answers through a small model: it confirms marker strings, not bytes, and its length estimate is unreliable.
- Real-browser check of the live grid (do the 400/275 kV lines and substations draw?): still the owner's phone,
  or an Actions live smoke run (WP06/WP07). Nothing in this log proves that.

| read back | sha | run | deployment | bytes | served markers | verdict |
|---|---|---|---|---|---|---|
| 15:39Z | 31af584 | 47664762250 success, 15:05-15:21Z (16 min) | deployed 15:21:30Z, now inactive (replaced by 3d7d81d at 15:36Z) | BLOCKED; artifact sha256:aadd688e...45af, 81.3 MB; source pilot.js 83196 B, 22 files hashed | not readable any more (superseded before anyone read it back); source has old host only (new-host=0, raw=0, old-host=1) | deployed and superseded; served bytes never confirmed. Real-browser check: owner's phone. |
| 15:39Z | 3d7d81d | 47666066116 success, 15:18-15:36Z (18 min) | newest, success at 15:36:09Z | BLOCKED; artifact sha256:724671bd...a142, 82.3 MB; source pilot.js 83871 B | WebFetch 15:37Z `pilot.js?rb=3d7d81d-1537`: `gridatlas.globalgrid2050.com` YES (`var GA_NEW = 'https://gridatlas.globalgrid2050.com/', GA_OLD = ...`), `raw.githubusercontent.com/Ventusltd/gridatlas` NO, `flyCaps` NO; matches source at 3d7d81d | LIVE (served pilot.js matches 3d7d81d markers). Real-browser check: owner's phone. |
| 15:56Z | dd15421 | 47666823904 success, created 15:25Z, waited behind 3d7d81d, done 15:56:02Z (30 min) | newest, success at 15:56:02Z | BLOCKED; artifact sha256:c25704c5...08ff3, 82.3 MB; source pilot.js 84286 B, 22 files hashed | WebFetch 15:56Z `pilot.js?rb=dd15421-1556`: `raw.githubusercontent.com/Ventusltd/gridatlas` YES (`var GA_RAW = 'https://raw.githubusercontent.com/Ventusltd/gridatlas/main/';`, used in `fetchAny(GA_RAW + rest, o, kind)`), `gridatlas.globalgrid2050.com` YES (GA_NEW), `flyCaps` NO; matches source at dd15421 | LIVE. Clear for push 2. Real-browser check of the live grid: still the owner's phone. |
| pending | push 2 | - | - | - | want `flyCaps` in pilot.js; page tags pilot-budget/zoomout/hyperjump/arrival/compass/offline; `pilot/sw.js` answers | not pushed as of 15:57Z (PUSH-LOG: base/1 local only) |
| pending | push 3 | - | - | - | want page tags `pilot-highway.js`, `pilot-fuse.js` | not pushed |

## 2026-12-06 17:29Z read-back of push 2 (cosmic 1b975ca, base/2), by the coordinator
- explore-code run 47677665581: completed, success, 17:24:12Z (12 minutes after the push at 17:12:07Z).
- Served files fetched at 17:29Z with ?rb=1b975ca (text fetch, markers only, not a browser):
  - pilot/pilot.js: `PILOT.flyCaps = { duration: true, peak: true };` present; GA_NEW (gridatlas.globalgrid2050.com) and GA_RAW (raw.githubusercontent.com, once) present.
  - pilot/pilot-hyperjump.js: served; P.module('hyperjump', version '1'); the address is written only if updateUrl is true or PILOT.fuse is set (commit 9c652c8 is in the served file).
  - pilot/pilot-zoomout.js: served; P.module('zoomout', version '1'); view up to about 1,000 km.
  - pilot/sw.js: served; SW_VERSION '1'; caches pilot-offline-core-v1 and pilot-offline-tiles-v1.
- Not checked: the page's script tags (the text fetch strips them), the artifact bytes (the blob host is refused by the sandbox proxy), and anything in a real browser. The owner's phone is still the real test.
- Verdict: push 2 is served. The read-back condition for train 3 is met.

## 19:48Z read-back of train 3 (cosmic main 0be4eeb, tag base/3, pushed 19:26:32Z)
- Deploy: explore-code run 47691465605 completed, success, at 19:43:59Z (17 minutes after the push).
- Served https://code.globalgrid2050.com/explore-code/pilot/pilot-view.js?rb=0be4eeb: a JavaScript file whose first line names WP13 and addenda 6, 7 and 8, with the three views Satellite, Grid Highway and Map. Present only from train 3.
- Served pilot.js?rb=0be4eeb: the raw fallback is pinned to gridatlas 98b5004c5eda9f2ed915fb6fca4b9bbcaa426ca5; no tile.openstreetmap.org address; PILOT.dprCap is read in the resize.
- Served pilot-modes.js?rb=0be4eeb: the Map source is https://basemaps.cartocdn.com/dark_all/{z}/{x}/{y}.png, Light is light_all on the same host; no OpenStreetMap tile address, only the credit link.
- Known and shipped as recorded in the manifest: the place card still says "Towers: assumed at mapped vertices, infill and shape estimated." (rule H18; replaced by WP15B's hunk in train 4).
- Read by the coordinator through its page fetch tool; the page's tags for pilot-highway.js and pilot-back.js were not read separately (script tags do not come through that tool); pilot-view.js is the marker that the train's page is the one served.
Verdict: train 3 is live.
