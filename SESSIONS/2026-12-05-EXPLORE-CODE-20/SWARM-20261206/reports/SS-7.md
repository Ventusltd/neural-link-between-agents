# SEE-3 SS-7: what the shift from Drone View to See Through costs on a phone (short version)

Lane SS-7 (study only, SEE-3; short version filed early under COORD-INT, owner addendum 80). 7 Dec 2026, about 11:05Z.
Subject: kuiper-belt see-through/202611020012. It is the same on origin/main 55cd1ee and on the local HEAD; it last changed in b556e48 on 2 Nov.
Evidence on the build machine: /tmp/vk/build/SS-7/ (scripts/bytes.mjs, scripts/st_time.py, out/bytes.json, out/run1.json,
out/run1.log, out/run1-stub1-3d.png). Browser runs used: 1 of the 2 granted (brun ticket 162, 79 s, exit 0, 0 page errors).

## Answer in five lines

1. **Cost.** Before anything shows, the phone downloads about **0.5 MB** (gzip): See Through's HTML, 2 CSS files and 7 scripts.
   By the time the substation stands, it has downloaded **2.3 MB of measured files**. Imagery, terrain and CARTO tiles, which
   could not be measured here, probably add another 1.5 to 4.5 MB.
2. **Time, mid-range phone on 4G, first visit (estimate).**
   - First picture (stars and "SEE THROUGH"): about 3 to 5 s.
   - 3D view (camera tipped over the ground at the substation): about 16 to 18 s.
   - Model rising: about 23 to 30 s. Whole substation standing: about 31 to 38 s.
3. **Most of that wait is See Through's own choreography, not the network.** Every deep link flies down from the stars: the
   fall takes 8 s, arrival comes at 10 s, then 1 to 2 s to enter 3D, and the rise animation takes 9.5 s. Nothing on Drone
   View's side can shorten that without changing See Through.
4. **Prefetch: recommend nothing.** Drone View is on code.globalgrid2050.com and See Through is on ventusltd.github.io. These
   are different sites (github.io is on the public suffix list). Chrome, Safari and Firefox keep a separate HTTP cache for
   each top-level site, so anything Drone View prefetched would never reach See Through. A prefetch would spend 0.5 MB (main
   files) to 2.2 MB (with data) of mobile data each time it fired, and gain nothing.
5. **WebGL in WebKit.** On GitHub's WebKit runner, MapLibre does render: GridAtlas's MapLibre 3.6.2 map rendered and
   answered clicks in WebKit 26.5. See Through's own MapLibre 4.7.1 with terrain is not proven yet. ST-5's probe package
   (pkgs/ST-5, not pushed) prints exactly that on every drone-view-browser run.

## 1. Bytes (measured from the files; KiB, 1 KiB = 1,024 bytes)

| what | when fetched | raw | gzip -6 | brotli 11 |
|---|---|---|---|---|
| index.html + vendor/maplibre-gl.css + plain.css | navigation | 67.5 | 10.4 | 8.4 |
| 7 scripts in index.html, in order: kuiper-law 8.7, grid-data 573.5, maplibre-gl 784.3, pf 12.0, model 39.1, see3d 30.8, descent 165.2 | navigation, synchronous | 1,613.7 | 489.3 (grid-data 182.1, maplibre 207.1, descent 67.7) | 396.6 |
| **main files total** | before the first picture | **1,681.2** | **499.7** | **405.0** |
| ../../cosmos/wafer-meta.json | at open, no-store, 4 s timeout | 0.3 | - | - |
| data/substations-footprints.odbl.json | at 3D entry | 1,153.1 | 366.0 | 243.0 |
| data/osm/index.json + one saved site file (9 sites saved, 2 to 61 KiB raw; **Thorpe Marsh is not saved**, so a live Overpass POST, 15 s timeout) | at 3D entry | 0.04 + site | 0.1 + 1 to 10 | - |
| GridAtlas atlas-v9 grid_400/275/132kv.geojson | at map load, as map sources (hidden) | 5,202.8 | 1,208.9 | 751.8 |
| GridAtlas atlas-v9 grid_220/66kv.geojson (all five fetched again by see3d.js lines(); 400/275/132 normally come from cache) | at 3D entry | 644.0 | 167.8 | 106.2 |
| **measured total to the model** | | **8,681** | **2,242 (2.3 MB)** | 1,506 |

- Fonts: none are fetched. See Through uses system fonts ("Segoe UI", Arial, system-ui). Map label glyphs come with CARTO's
  style.
- Not measurable here (outside hosts blocked):
  - the CARTO dark-matter style, sprite, glyphs and vector tiles, at every zoom during the fall;
  - Esri World Imagery tiles. The stubbed run asked for 30 to 32, about 0.6 MB at S1's assumed 20 kB a tile;
  - AWS terrarium DEM tiles. The run asked for 8 to 10, about 0.4 to 1.1 MB at an assumed 50 to 110 kB a tile;
  - the Overpass answer.
- The page sees 8.5 MiB of uncompressed text, which is what a phone parses.
- Hosting since 6 Dec 02:18Z: GridAtlas has CNAME gridatlas.globalgrid2050.com. See Through's frozen line-file URLs
  (https://ventusltd.github.io/gridatlas/...) therefore take a 301 to the new domain. GridAtlas's own base-path test says the
  301 carries access-control-allow-origin: \* (tools/custom-domain/base-path-browser.py:5-9). On a phone that costs one
  extra round trip and one new connection, about 0.5 s on 4G. It was not seen live here.
- For scale, S1 counted Drone View's own cold arrival at 1.17 MB gzip, before imagery.

## 2. Measured in headless Chromium (build machine; 390x844 at 3x, touch; software WebGL)

Setup:
- Link: `#sub=Thorpe%20Marsh&view=3d`, served from a local copy.
- Launch flags: `--use-gl=angle --use-angle=swiftshader`. The page reported WebGL2 with "ANGLE (Mesa, Vulkan ...
  llvmpipe)", so this machine's Chromium draws with lavapipe. Either way it is software WebGL.
- Local files arrived with no network delay.
- Outside hosts were answered by stand-ins: an empty dark style for CARTO, grey tiles for Esri, flat 0 m tiles for terrain,
  and the real GridAtlas files from the local clone. Overpass was refused.

Milestones are in ms from navigation:

| milestone | stub, CPU 1x | stub, CPU 4x (mid-range phone main thread) | all outside hosts blocked |
|---|---|---|---|
| first contentful paint (stars, "SEE THROUGH") | 932 | 1,796 | 904 |
| link read, flight starts ("DOWN TO THE SUBSTATION") | 1,473 | 3,080 | 1,423 |
| MapLibre ready | 1,673 | 4,331 | never (style refused) |
| satellite view ("THE REAL GROUND, FROM ABOVE") | 9,464 | 10,619 | 9,210 |
| **3D view entered (camera tips)** | **11,693** | **14,181** | **never: caption "MAP LOADING" from 11,277** |
| model built (166 groups, 17,873 segments; 72 / 174 ms to build) | 15,467 | 21,832 | - |
| arrival animation done (orbit) | not reached in window | 30,104 | - |
| frame interval p50 / p90, flight (2D canvas + map) | 17 / 333 | 333 / 1,183 | 17 / 33 |
| frame interval p50 / p90, 3D (software WebGL at 3x) | 417 / 617 | 850 / 1,517 | - |
| page errors | 0 | 0 | 0 |

- The link lands on "Thorpe Marsh", the 66 kV site, as ST-5 found. Chips read "66 KV · BY RULE · BAYS 9 TOWERS 68 · FENCE
  MAPPED".
- The model built with osm "none", because Overpass was refused. On a phone it waits for the live Overpass answer.
- **Blocked case: one host gates the whole 3D view.** With basemaps.cartocdn.com refused, MapLibre never fires `load`.
  `enter3d` then says "MAP LOADING", and the auto-3D tries once more and stops (descent.js:551, :567, :899). The 3D view
  never opens, although it draws from Esri and AWS rather than CARTO.
- Frame times are software WebGL. They are no measure of a phone GPU (ST-5 says the same).

## 3. Phone estimate (first visit; 150 ms RTT; 10 Mbit/s typical 4G and 1.6 Mbit/s weak 4G, the same two rates as S1; gzip, HTTP/2, a new connection because the navigation is cross-site)

| step | 10 Mbit/s | 1.6 Mbit/s |
|---|---|---|
| DNS, TCP, TLS 1.3 and HTML (4 RTT) | 0.6 s | 0.6 s |
| main files, 500 KiB (slow start, then bandwidth) | +0.9 s | +2.7 s |
| CPU to first paint (measured at 4x) | +1.8 s | +1.8 s |
| **first picture** | **about 3.3 s** (up to 1 s less where download and parse overlap) | **about 5.1 s** |
| link read: wafer-meta RTT and CPU (measured) | +1.4 s | +1.4 s |
| flight and entry to 3D (measured at 4x: 11.1 s; needs CARTO's style and first tiles within the 10 s of the flight) | +11.1 s | +11.1 s |
| **3D view** | **about 15.8 s** | **about 17.6 s** |
| model: build CPU 7.7 s at 4x, plus footprints, 220 and 66 kV (534 KiB) and the live Overpass answer (1 to 15 s) | about 23 to 26 s | about 26 to 30 s (400/275/132, 1.2 MiB, take about 6 s of the flight at this rate, competing with tiles) |
| whole substation standing (rise 9.5 s on See Through's clock) | about 31 to 34 s | about 34 to 38 s |

- About 21 s of this is the fixed choreography: the 10 s flight, 1 to 2 s to enter 3D, and the 9.5 s rise.
- Network and CPU add about 4 to 7 s before the flight starts, and again before the model.
- 4x on this loaded 2-core VM is probably harsher than a real mid-range phone, so read these as upper-middle figures.
- A second visit soon after needs no main files or footprints from the network, if they are still in See Through's own
  cache. GitHub Pages usually sends max-age=600; the headers were not seen here. That leaves tiles and Overpass.
- Risk on a weak link: the 3D view opens by itself only if MapLibre is ready by the end of the flight, which allows one
  retry. If CARTO is slow, the visitor lands in the flat view and must tap 3D. Not a vaccine: network timing, browser only.

## 4. WebGL for MapLibre in WebKit

- **GitHub's WebKit runner: yes for GridAtlas's MapLibre 3.6.2.**
  - Source: Ventusltd/gridatlas run 46750337533, job 143076128446, regional-interface-browser (webkit), WebKit 26.5
    (Playwright webkit v2336), ubuntu-24.04, 1 Dec 23:34Z.
  - Line printed: "UKPN browser PASS ... rendered:true".
  - What that proves: the test waits for `queryRenderedFeatures({layers:['l-ukpn_secondary']}).length>0`, then taps a
    rendered feature and checks the detail card (tools/proofs/regional-interface.browser.mjs:197-232).
  - Other GridAtlas atlas jobs in WebKit 27.2 also pass, for example "Composed acquisition checkpoint PASS 202612041613
    webkit 390 844" (run 47457000256).
- **See Through's MapLibre 4.7.1, with terrain, sky and a custom GL_LINES layer: not proven in WebKit.**
  - ST-5's package adds `ST5-GL <engine> ... webgl= webgl2= renderer=` and `ST5-PROBE webkit seethrough ... model=`.
  - The `seethrough` target opens See Through's own `#sub=<name>&view=3d` link on every push.
  - The first drone-view-browser run after the coordinator pushes it answers this. ST-5's note says WebKit cannot run on the
    build machine.
  - SS-7 dispatched nothing. A dispatch on main cancels the one running (concurrency group, ST-5's 09:39Z note).
- **Real iPhones** have WebGL2 in Safari since iOS 15. Memory at 3x with terrain is the iPhone risk, and it is also SS-4's
  back-forward-cache question. Not tested.

## 5. Recommendation for STV-1 (through SS-10)

- **Do not prefetch See Through's files from Drone View.**
  - Cost: about 0.5 MB gzip per trigger for the main files; 2.2 MB with footprints and line files.
  - Gain: none in any current browser, because the cache is split by top-level site (Drone View globalgrid2050.com, See
    Through ventusltd.github.io).
  - Even a working prefetch could save only the 1.5 to 3.3 s of download in a shift of about 16 to 18 s.
  - Not a vaccine: browser cache policy, a judgement.
- **Make the tap feel instant inside Drone View instead:**
  - flip the switch or button on pointerdown;
  - show one status line ("Opening See Through: procedural model, sizes estimated by voltage class, not a survey");
  - write the #at pose with replaceState;
  - then `location.assign` the identity link at once, holding nothing back.
  See Through's stars appear in about 3 to 5 s, and its flight is the designed transition from there.
- **Optional, Chromium only, tiny:** a speculation-rules prefetch of the exact See Through document when the button
  appears or on pointerdown.
  - Cost: about 1 KB plus one TLS handshake.
  - Gain: about 0.5 s of connection setup on Android Chrome. It fetches no subresources, and Safari ignores it.
  - Low priority.
- **Offline message:** if Drone View checks reachability before the shift, check CARTO's style host as well as
  ventusltd.github.io, because a refused CARTO stops See Through's 3D (section 2). Not a vaccine: needs a browser and a
  network.

## Refusals met (word for word)

- curl to https://ventusltd.github.io/kuiper-belt/see-through/202611020012/vendor/maplibre-gl.js (live headers):
  `HTTP/1.1 403 Forbidden (agent proxy: no rule or network setting allows this host)`. Not retried.
- gh api repos/Ventusltd/{kuiper-belt,gridatlas,cosmic,Ventusltd.github.io}/pages:
  `gh: Access to this GitHub API path is not permitted through this proxy. (HTTP 403)`.
- gh api repos/Ventusltd/Ventusltd.github.io and repos/Ventusltd/uk_renewables_pipeline: `gh: GitHub access to this
  repository is not enabled for this session. ...`. Not pursued. The hosts were read instead from deployment statuses:
  - kuiper-belt https://ventusltd.github.io/kuiper-belt/ (08:29:40Z today);
  - cosmic https://code.globalgrid2050.com/;
  - gridatlas http://gridatlas.globalgrid2050.com/;
  - globalgrid2050 https://globalgrid2050.com/.

## Not done in this short version

- The second granted browser run is unused, kept for a See Through WebKit check if the coordinator wants one locally. It
  cannot run here, so the run is better left to GitHub.
- No real phone was used.
- Live tile sizes are not measured, because the outside hosts are blocked.
