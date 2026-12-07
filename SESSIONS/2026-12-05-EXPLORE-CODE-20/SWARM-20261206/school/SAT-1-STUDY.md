# SAT-1 study: construction and site-condition views from newer satellite pictures

SAT-1, 7 December 2026, about 01:45Z by the machine clock. Owner addenda 63 and 64; orders/SAT-1.md. GRIDATLAS-WAY.md applies.

## 1. Earlier work: it exists, and the problem was cloud
How it was found: bare clones of every branch and every pull-request head of gridatlas (246 heads, 165 PR heads), globalgrid2050 (302, 246), neural-link-between-agents (73, 62), data-grid-gb (19, 16), ventus-grid-engine (9, 4), lightning (22, 21) and pipelinenews (19, 3). One pickaxe pass over all history per repository, plus commit-message and path searches, 01:33 to 01:37Z. Code search on default branches had missed all of it.
- **gridatlas, branch `test/dated-imagery-202609110959`** (b47c48ec, c203d950, e7f9425a; runs 34587056128, 34587284779 and 34587861762, all successful on 11 September 2026). GitHub Actions jobs searched Microsoft Planetary Computer's STAC for Sentinel-2 L2A over Little Crow's box. They cropped the true-colour and scene-classification bands, read Esri World Imagery source dates through `identify`, and cropped Sentinel-1 radar (RTC, VV and VH, relative orbit 81, scenes of 16 August and 9 September 2026). The artifacts are no longer listed.
- **gridatlas, branch `test/satellite-survey-202609111007`** (f4b926a8, 99f14dfd, f1418572; run 34607304357). This added "Grid → Satellite survey": newest scene against newest at 35 % scene cloud or less, A/B comparison, and a two-site scan of Little Crow and Bradenstoke. The run shows the cloud problem. On 11 September the newest Little Crow scenes had 83.7 % and 99.8 % scene cloud, and the newest clear one dated from 13 August (0.5 %). Its own README says scene cloud is not cloud at the project.
- **globalgrid2050 main, solar-design-studio site-world** (53a161c9, 7731836d; 26 and 27 September): Sentinel-2 composites and clear dates for a 2,048 m box, judged by cloud inside the box from the scene-classification layer: cloud is classes 3, 8, 9 and 10, no data is classes 0 and 1, and a scene counts as clear at 1 % box cloud or less. True colour is B04, B03 and B02 over 0 to 0.25 reflectance, gamma 1/1.6. The fetch script was never committed.
- **lightning main** (2882145): EUMETSAT lightning flashes through eumdac. The keys are the owner's, held as secrets of that repository only. The retry, Retry-After, token-refresh and capped-parallelism patterns can be reused.
- No imagery code in data-grid-gb, ventus-grid-engine or pipelinenews. In neural-link, only tonight's orders.

## 2. The pieces the owner named
- **Top 2000 REPD ids.** Pipeline News V9.56 (202611191418) carries `prospecting/priority.csv`, a 1,000-row research ranking drawn from 7,775 REPD Q3 2026 identities, and Solar-1000, a second ordered list of 1,000. "Top 2000" is their union without repeats, topped up by capacity if the union falls short. The count is to be measured. Project partitions carry the REPD easting and northing.
- **Pilots.** Little Crow is REPD 6557 (150 MW, awaiting construction; E 491554, N 409765) with sibling 7175 (90 MW). Cleve Hill is REPD 6502 (373 MW, operational from July 2025; E 603057, N 163995) with 7856.
- **GridAtlas deep link** (ventus-grid-engine docs/deeplink-contract.md): `<atlas>/?repd_ref=&project=&technology=&capacity_mw=&latitude=&longitude=&zoom=`. `repd_ref` is the identity; the other fields are advisory. The host is gridatlas.globalgrid2050.com (ENGINE-1-DESIGN).
- **"Fires the engine in straight lines".** On arrival, GridAtlas's `runDeepLink()` measures the nearest substations and draws straight links from the project: a straight-line estimate, not a route.
- **Names.** The homepage audit (globalgrid2050 scripts/gridbot_root_homepage_directory_audit.py:407) refuses "cleve hill", "little crow" and "mallard pass" on the root homepage. Products key sites by REPD id and keep those names off the homepage.
- **The REPD point is not the site.** Little Crow's REPD point lies about 2.6 km west of September's survey box. A 5 km box centred on it would cut off the eastern half. Rule: centre the box on the extent of the development's REPD points (plus a boundary, if one is supplied) whenever that extent fits inside 5 km. Otherwise use the primary point, and say so.

## 3. What each source can and cannot show
- **Sentinel-2 L2A** (Element 84 Earth Search on AWS open data; Planetary Computer as the fallback): free, 10 m pixels, a pass about every 5 days. Scenes are chosen by cloud inside the box, not scene cloud. Rows, compounds and tracks show as patterns, not panels. In December the sun is low.
- **Esri Wayback**: the versions with local changes are found through `tilemap`, and capture dates come from each release's metadata service. A release date is not a capture date. Esri's bytes are never stored (Esri's terms); only view addresses and dates are.
- **Sentinel-1 radar** (Planetary Computer RTC, anonymous token): it sees through cloud, and standing water shows dark. Smooth tarmac and some panel faces are also dark, so a water mask is an estimate.
- **Environment Agency flood zones**: planning context, not an event. **Flood warnings and river levels** are live only in the browser, each with its own time. A pipeline copy says "as of", never live.
- **EUMETSAT** geostationary pictures are kilometre-scale and cannot show construction. Its cloud masks could pick clear days, but only with the owner's keys in data-grid-gb. Sentinel-2's own classification layer does the job without them.
- **EA LiDAR** is the measured base (LIDAR-1), resurveyed years apart.
- **Tasking** (Maxar, Planet, Airbus) is paid and needs the owner's account. We never buy or task.

## 4. Plan
- data-grid-gb `site-imagery/`, branch `sat/site-imagery-pilot`, draft PR. The workflow is manual only, with contents: read, pushes nothing, hash-pinned dependencies and offline tests on a fixture.
- Per site: the box; the newest scene with 10 % or less box cloud; an earlier clear scene about a year before; true-colour tiles at z11 to z14; an NDVI change picture; a radar view; the Wayback versions; flood zones and an "as of" snapshot of warnings and levels; a manifest whose `views` match ENGINE-1 catalogue entries (`id`, `title`, `state`, `how`, plus date, source and licence). "Newer than the basemap" is set only when the Sentinel-2 capture date is later than the newest Esri capture date in the box. An unknown basemap date means it is never claimed.
- Network: this shell was refused by every imagery and EA host (CONNECT 403, one try each, 01:40Z), so everything is fetched in Actions.

not a vaccine: a survey; the rules it sets become tests in the pipeline.
