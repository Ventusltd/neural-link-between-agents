# SAT-1 study: construction and site-condition views from newer satellite pictures

SAT-1, 7 December 2026, about 01:45Z (machine clock). Owner addenda 63 and 64; orders/SAT-1.md. GRIDATLAS-WAY.md applies.

## 1. Earlier work: it exists, and the problem was cloud
Method: bare clones of every branch and pull-request head of gridatlas (246 heads, 165 PR heads), globalgrid2050 (302, 246), neural-link-between-agents (73, 62), data-grid-gb (19, 16), ventus-grid-engine (9, 4), lightning (22, 21) and pipelinenews (19, 3); one pickaxe pass over all history, plus commit-message and path searches, 01:33-01:37Z. Code search on default branches had missed it.
- **gridatlas `test/dated-imagery-202609110959`** (b47c48ec, c203d950, e7f9425a; runs 34587056128, 34587284779, 34587861762, green, 11 September 2026): Actions jobs searched Microsoft Planetary Computer for Sentinel-2 L2A over Little Crow, cropped true colour and the scene classification, read Esri World Imagery source dates via `identify`, and cropped Sentinel-1 radar (RTC VV/VH, orbit 81, 16 August and 9 September). Artifacts no longer listed.
- **gridatlas `test/satellite-survey-202609111007`** (f4b926a8, 99f14dfd, f1418572; run 34607304357): "Grid → Satellite survey", newest scene against newest at 35 % scene cloud or less, A/B view, a Little Crow and Bradenstoke scan. The run shows the problem: on 11 September the newest Little Crow scenes had 83.7 % and 99.8 % scene cloud; the newest clear one was 13 August. Its README says scene cloud is not cloud at the project.
- **globalgrid2050 main, solar-design-studio site-world** (53a161c9, 7731836d; 26-27 September): Sentinel-2 composites for a 2,048 m box, judged by cloud inside the box from the classification layer (cloud classes 3, 8, 9, 10; no data 0, 1; clear at 1 % or less); true colour B04, B03, B02 over 0-0.25 reflectance, gamma 1/1.6. Its fetch script was never committed.
- **lightning main** (2882145): EUMETSAT flashes through eumdac, with the owner's keys as that repository's secrets; reusable retry, Retry-After and token patterns.
- Nothing in data-grid-gb, ventus-grid-engine or pipelinenews; in neural-link only tonight's orders.

## 2. The pieces the owner named
- **Top 2000 REPD ids**: Pipeline News V9.56 (202611191418) has `prospecting/priority.csv`, a 1,000-row research ranking of 7,775 REPD Q3 2026 identities, and Solar-1000. "Top 2000" is their union without repeats, topped up by capacity if short (count to be measured). Partitions carry REPD easting and northing.
- **Pilots**: Little Crow, REPD 6557 (150 MW, awaiting construction, E 491554 N 409765) with sibling 7175; Cleve Hill, REPD 6502 (373 MW, operational July 2025, E 603057 N 163995) with 7856.
- **GridAtlas deep link** (ventus-grid-engine docs/deeplink-contract.md): `<atlas>/?repd_ref=&project=&technology=&capacity_mw=&latitude=&longitude=&zoom=`; `repd_ref` is the identity, the rest advisory; host gridatlas.globalgrid2050.com.
- **"Fires the engine in straight lines"**: on arrival GridAtlas's `runDeepLink()` measures the nearest substations and draws straight links: a straight-line estimate, not a route.
- **Names**: the homepage audit (globalgrid2050 scripts/gridbot_root_homepage_directory_audit.py:407) refuses "cleve hill", "little crow" and "mallard pass" on the root homepage. Products key sites by REPD id.
- **The REPD point is not the site**: Little Crow's lies about 2.6 km west of September's survey box, so a box centred on it cuts off the eastern half. Rule: centre the box on the extent of the development's REPD points (and a boundary, if supplied) when that fits in 5 km; otherwise the primary point, said so.

## 3. What each source can and cannot show
- **Sentinel-2 L2A** (Earth Search on AWS open data; Planetary Computer fallback): free, 10 m, about every 5 days; chosen by cloud inside the box, not scene cloud. Rows, compounds and tracks show as patterns, not panels. December sun is low.
- **Esri Wayback**: versions with local changes via `tilemap`; capture dates from each release's metadata. Release date is not capture date. No Esri bytes are stored (its terms): view addresses and dates only.
- **Sentinel-1 radar** (Planetary Computer RTC, anonymous token): sees through cloud; standing water is dark, but so are smooth tarmac and some panel faces, so a water mask is an estimate.
- **Environment Agency**: flood zones are planning context, not an event. Warnings and river levels are live only in the browser, each with its time; a pipeline copy says "as of".
- **EUMETSAT** geostationary pictures are kilometre-scale and cannot show construction; its cloud masks would need the owner's keys in data-grid-gb. Sentinel-2's own classification does the job without them.
- **EA LiDAR** is the measured base (LIDAR-1), resurveyed years apart.
- **Tasking** (Maxar, Planet, Airbus) is paid and needs the owner's account. We never buy or task.

## 4. Plan
- data-grid-gb `site-imagery/`, branch `sat/site-imagery-pilot`, draft pull request; manual workflow only, contents: read, no pushes, hash-pinned dependencies, offline fixture tests.
- Per site: the box; newest scene with 10 % box cloud or less; a clear scene about a year earlier; true-colour tiles z11-z14; an NDVI change picture; radar; Wayback versions; flood zones and an "as of" warnings and levels snapshot; a manifest whose `views` match ENGINE-1 catalogue entries (`id`, `title`, `state`, `how`, plus date, source, licence). "Newer than the basemap" only when the Sentinel-2 capture is later than the newest Esri capture in the box; unknown means never claimed.
- Network: every imagery and EA host refused this shell (CONNECT 403, one try each, 01:40Z), so fetching runs in Actions.

not a vaccine: a survey; its rules become tests in the pipeline.
