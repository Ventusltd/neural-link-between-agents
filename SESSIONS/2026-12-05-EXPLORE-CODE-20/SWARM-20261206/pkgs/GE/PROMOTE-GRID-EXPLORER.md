# GE: promoting Grid Explorer 202612070939 (Glide) to latest/ and the homepage. PREPARED, NOT DONE

This is the owner's call (COORD-INT, PRESERVATION.md). This file is the prepared item for OWNER-Q (SS-6). Nothing here
is pushed, opened or merged.
Prepared by GE (SS-5) at about 11:15Z, 7 Dec, on globalgrid2050 main 0ccf568c and globalgrid2050-homepage main ae1ee75.

## Question for the owner (plain text)

"Grid Explorer 202612070939 is the walk-fix build. Its bar button reads Glide, as you asked. It passes the phone walk
check in Chrome's engine (11 of 11) and Safari's engine (10 of 11). The one Safari red is a LiDAR request to the
Environment Agency, and today's latest build gets the same red. Today latest/ and the homepage open 202612062324.
Shall latest/ and the homepage's Grid Explorer button open 202612070939 instead?"

Recommendation: yes, after you open
https://globalgrid2050.com/energy-transition-simulator/202612070939/overlay.html once on your iPhone and walk for a
minute. The way back is one revert per pull request.

## Evidence

- **Served (deploy).** globalgrid2050 Pages deployment 8344785905 for 0ccf568c: status success at 10:23:08Z, build and
  deploy jobs green (run 47798161119). The run is marked failure only because of the Pipeline News job "Agent8 V9.22
  public served-byte, browser and real MAP acceptance". That job also failed on the four deploys before it, including
  47741078433, the one that published 202612070220, which is served.
- **Not checked here.** The served bytes could not be compared from the build machine: the agent proxy refuses
  globalgrid2050.com ("curl: (56) CONNECT tunnel failed, response 403"), and the GitHub Pages API path
  ("Access to this GitHub API path is not permitted through this proxy."). The 1.2 GB Pages artifact was not pulled.
- **Walk, cosmic drone-view-browser what=walk.** The walk job serves a checkout of globalgrid2050 0ccf568 on the
  runner, not the public site:

| build | run | Chromium 390x844 | WebKit 390x844 |
|---|---|---|---|
| 202612070939 | 47806528461 (GE, 11:05Z) | 11/11 | 10/11: every walk step passes (eye 1.70 m, stick, stop, keys, back to Map); red = "no page errors", EA LiDAR WCS GetCoverage failed |
| 202612070939 | 47801283107 (V2-QA, 10:33Z) | pass | 10/11, the same EA WCS page error |
| 202612070220 | 47806023721 (GE, 11:02Z) | 10/11, eye-level tilt sampled mid-ease (zoom 17.82, loaded false), the known flake | 10/11, the same EA WCS page error |
| 202612062324 (latest today) | 47794247385, 47793676625 (V2-QA, 09:48-09:51Z) | pass | 10/11, the same EA WCS page error |

- **The #253 guard.** "Grid Explorer immutable releases" holds: all 16 protected release trees match on main 0ccf568c
  (checked locally with the guard's own logic), and 202612070939 is already in protected-releases.json. Changing
  latest/ does not touch a dated directory.

## The changes, when the owner says yes (two repos, three pull requests, GE opens them, the coordinator merges)

1. **globalgrid2050, latest/**: `energy-transition-simulator/latest/index.html`. Its three occurrences of 202612062324
   become 202612070939 (diff: latest-to-202612070939.diff, beside this file). Also append to
   `energy-transition-simulator/PRESERVATION.md`: "Promoted <date>: latest/ opens 202612070939 (previous 202612062324);
   evidence: the runs above". Way back: revert the merge.
2. **globalgrid2050-homepage**: `data/homepage.json`. In both cards, "solar-design-studio" (title Grid Explorer, about
   line 871) and "energy-transition-simulator" (about line 1028):
   - add a release:
     `{"id": "ets-202612070939", "label": "Grid Explorer - 7 December 2026, 09:39 (walk fixes; the Walk button reads Glide)", "url": "https://globalgrid2050.com/energy-transition-simulator/202612070939/overlay.html", "published_at": "2026-12-07", "status": "available", "source_ref": "https://github.com/Ventusltd/globalgrid2050/tree/0ccf568cba309c175fd329c7c377a83ffc50baef/energy-transition-simulator/202612070939"}`
   - set `operative_release_id` to "ets-202612070939".
   The earlier releases stay listed.
3. **globalgrid2050, homepage pin**, the same pattern as #255 (merge dafbee5a):
   - `catalogue/homepage-owner.json`: the new homepage commit and the SHA-256 of each listed file;
   - add `homepage_versions/homepage_v180.html`, `.md` and `-owner.json`.
   Way back: revert the merge; the pin returns to ae1ee75.

Separate, and V2-INT's: cosmic Walk here BUILD 202612070220 -> 202612070939 (pkgs/V2-G/pilot-walkhere.js.to-202612070939.patch).
