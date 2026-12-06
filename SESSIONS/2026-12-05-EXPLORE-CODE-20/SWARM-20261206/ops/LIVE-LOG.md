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
