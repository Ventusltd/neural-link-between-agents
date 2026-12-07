# ST-4 report (SEE-1, LiDAR lane), 7 December 2026, 09:36Z to 10:20Z

## Delivered
- school/SEE-1-LIDAR.md (latest commit 4c221d5b).
- reports/ST-4-work/:
  - byrule.cjs and byrule.json: See Through's model.js f4f93e96 run by rule, osm = null, for rows 530, 1810, 1326, 3458, 3459, 3446 and 3138;
  - rows.py and rows.txt: bearings and distances from the owner's pose.

## Answer
- Newer LiDAR does not fix why Drone View's substations look worse. Gap 1 is the model (`BY_RULE = false`), and the owner's camera faces rows 3458, 3446 and 3459, which no LiDAR product covers. Row 530, the compound we modelled, is 68 degrees off the heading.
- The LiDAR we have, from the EA survey index:
  - Thorpe Marsh: NLP P_10727, 1 m, flown 22-23 Mar 2020.
  - Cleve Hill: NLP P_10799 (Nov 2016) and P_11895 (2 Dec 2019), 1 m.
  - Bicker Fen: NLP P_10758, 1 m, flown 29 Mar 2019.
- That is good enough to measure heights, footprints and positions at Thorpe Marsh and Cleve Hill. At Cleve Hill it shows a 10.5 m hall and two 15.5 m gantries where See Through draws only a fence and two busbars.
- Newer:
  - Bicker Fen needs a newer survey, because its 400 kV extension was built 2021-22. None exists, and none is planned (EA survey plan, last edited 6 Nov 2024).
  - Cleve Hill has EA coastal flights of Oct 2020, Oct 2022 and Oct 2024, not in the composite.
- Denser: only Thorpe Marsh, the 0.5 m survey of Nov 2018, about 10.8 points per m², which is older than the NLP flight.

## How it was measured
- EA survey index (OGC API Features): 17 requests through WebFetch, paced.
- EA LIDAR Survey Plan: 5 requests.
- Published pages: listed in the study's Sources.
- model.js run in Node, with no network.

## Not done
- No satellite check.
- No point cloud read.
- No run dispatched.
- Nothing committed or pushed to any code or data repository.
- Note: neural.py's own commit() pushes every write to neural-link-between-agents. That is how these files and my notes landed there.

## Refusals (verbatim)
- WebFetch, gisrest.defra.gov.uk: `{"error_type":"ROBOTS_UNREACHABLE","source":"target","message":"This site's rules for automated access (robots.txt) could not be read, so the page was not fetched. Possible causes: the site had an error or did not answer in time, or the web address does not exist."}`
  - Not worked around. The OGC API index gave the same facts.
- WebFetch, three long ArcGIS URLs: `{"error_type":"PROXY_REJECTED","source":"proxy","message":"The WebFetch proxy rejected the request (HTTP 403): url exceeds the maximum fetchable length"}`
  - The same queries went through with shorter URLs.

## Findings
1. **Survey years are unknown in every manifest because sourcecoop mode never asks the EA index** (cli.py:375-378). The index answers per site in two requests.
   - Vaccine proposal for data-grid-gb: read the FZ DSM and DTM composite extents (flown dates only) before streaming, with a test that pins the expected polygons in SEE-1-LIDAR.md section 1.
2. **`ea_survey_years()` would read the wrong collection and the wrong date.**
   - It picks the first id matching /lidar/ and /composite|dsm|national/, which is not the First Return DSM composite.
   - It takes `year`, which can differ from the flight: F0211106 reads `year` 2019 but was flown in Nov 2018.
   - Vaccine proposal: choose the collection by product, and read `sd_flown` and `ed_flown` only.
3. **A lane that builds for the owner's pose built the compound beside it.** The pose faces rows 3458, 3446 and 3459, not 530.
   - Vaccine proposal: before choosing sites for a pose, list the rows inside its view (bearing within the lens's half-width, Drone View F = 0.62 x the longer side).
4. **A 25 m margin can cost a second R5 tile.** For rows 3446 and 3458 it means 4 more requests, over the cap of 16.
   - Not a vaccine: a budget fact. A run plan counts R5 tiles by the box, not by the footprint.
