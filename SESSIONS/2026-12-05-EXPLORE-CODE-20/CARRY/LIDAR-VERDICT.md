> Carried verbatim by KEEPSAKE-08 at 2026-12-05T21:33Z from session-local `/tmp/vk/lidar/VERDICT.md` (sha256 `14c469fb291affb32dcab26b7c86fedc6df376e7af99386acf5e60ee944339e1`, 10727 bytes). Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable. Screened with the NL-133 relay rules (private repository names, personal names and listed terms replaced).

# VERDICT: LiDAR for GridAtlas / Drone View (Pilot)
PLUMBLINE-58, 5 Dec 2026. This pulls together REPORT-1 to REPORT-4 and my own check of "Site Walk". UNVERIFIED marks anything nobody could check.

## The short answer
**Go, but only in a small, cheap form.** Nationwide LiDAR is possible as streamed height tiles. It is not possible as point clouds, and not on GitHub Pages. Start with one 10×10 km square around Faversham and Cleve Hill, built into tiles small enough for a weak 4G signal. Pilot already has a free step that needs no new data at all.

## 1. Why the attempt was heavy and failed
- **The wrong source.** Every attempt pulled raw 1 m heights from the Environment Agency's WCS service, at 4 MB per km² of uncompressed 32-bit numbers. That service is not built for map tiles. It refused requests after about 10 in 3 minutes, so the code limited itself to 1 request every 40 seconds and 16 a day. A live fly-over could never work. (REPORT-1, ventus-grid-engine@ad56635 docs/site-tile.md:14-18, 50-53)
- **Copies instead of compression.** One 4.19 km² site grew to 71 MB with its derived layers. It was frozen 14 times in 22 hours, 978 MB in all, close to Pages' 1 GB limit.
- **Too many engines.** About four engines were built in 48 hours by roughly 20 overnight agents and never merged.
- **No tile pyramid.** Nobody built a compressed, multi-zoom tile set. The 3D terrain that does work (Pilot, See Through) uses ready-made AWS Terrain Tiles.
- **The renderer throws detail away.** Pilot reads heights at zoom 12, one sample every 23.5 m, and on a phone it draws a terrain point only every ~188 m. Perfect 1 m LiDAR would look the same as what it shows now. (REPORT-3, cosmic@66c5910 pilot.js:26,112,589-600)

## 2. Is it feasible, by data type? (England ≈ 130,000 km² = 1,300 squares of 10×10 km)
| Data | Per 10×10 km | England | Verdict |
|---|---|---|---|
| Point cloud (LAZ/COPC), 4 pts/m² | 1.2–1.6 GB | 1.6–2.1 TB | No nationally. Possible for one 1 km² at a time |
| Raw 1 m float32 | 400 MB | 521 GB | No |
| COG DTM (LERC / DEFLATE) | ~80 / ~300 MB | ~104 GB (LERC) | Yes, streamed. Already free on Source Cooperative |
| Height tiles to z16 (~1.5 m) | ~90–95 MB | ~120 GB | Yes, on object storage. Pages holds only ~10 squares |
| 5 m decimated mesh | 10–20 MB | 13–26 GB | Yes (estimate) |
Sources: REPORT-2 and REPORT-3. Pages limits: 1 GB site, 100 GB a month (docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits). Cloudflare R2: 10 GB free, then $0.015 per GB-month, no download fees (developers.cloudflare.com/r2/pricing/). All of England as height tiles would cost about **$1.70 a month** on R2.

## 3. Your patch-size questions
**25×25 m patches, live: No.** 625 heights is only 2.5 KB, but:
- A cloud COG cannot hand you 2.5 KB. Each request returns a whole internal block of the file, likely 256–512 px (UNVERIFIED).
- A 25 m patch is far smaller than the ~188 m gap between Pilot's terrain points, so you would not see it.
- The number of requests is too high. Requests per second = speed ÷ 25 m: walking 1.4 m/s is one every 18 s, a car at 30 m/s is 1.2 a second, a drone at 100 m/s is 4 a second. Bad-4G delay alone (0.3–0.6 s, assumed) means a patch arrives after you have passed it.

**1×1 km blocks: right idea, too big a download on a weak signal.**
- One block is 0.8 MB (LERC) to 3 MB (DEFLATE). At 0.5 Mbps (62.5 KB/s) that is 13–48 s, and a 3×3 ring (7.2 MB) takes about 2 minutes.
- Memory is fine: 9 km² × 4 MB = 36 MB decoded.
- Drawing is not. Full detail within 75 m, then 2 m to 250 m, then 5 m to 1 km comes to ~180,000 points. That is fine for WebGL but impossible in Canvas 2D, where Pilot draws about 800–1,150 triangles (REPORT-3).

**The chosen grid: one Web-Mercator z16 tile per block.** The figure of 0.5–1 Mbps for bad 4G is an assumption; I found no source to cite.
- Each block is about 382 m square at Faversham (611.5 m × cos 51.3° = 382 m) and holds 256×256 heights at about 1.5 m spacing.
- It lines up 1:1 with the satellite tiles, so there are no seams.
- Size: about 50–100 KB as lossless Terrarium PNG or WebP (UNVERIFIED; measure it on the first square). That is 0.8–1.6 s at 0.5 Mbps.
- The 3×3 ring is 450–900 KB, so 7–14 s from cold on bad 4G and 4–7 s at 1 Mbps.
- **Keeping up:** each block you move needs one new row of 3 blocks, 150–300 KB per 382 m, which is 0.4–0.8 KB per metre. At 62.5 KB/s that allows 78–156 m/s in theory. Halve it for delay and you get **about 40–80 m/s (140–290 km/h) at full detail on bad 4G**.
- **Automatic levels, so it never stalls:** if the download queue falls behind, or you climb above about 300 m, it drops to z15 (~3 m, a quarter of the bytes, about 4× the speed), then z14 (~6 m, about 16×), then the existing free AWS zoom 12. It never waits for detail.
- **Prefetch and offline:** fetch the next 2 blocks along your heading first, keep at most about 120 tiles (~30 MB decoded), and keep downloaded tiles in a service-worker cache. Safari may clear that cache for sites not added to the home screen (UNVERIFIED).

**Free sources**
- The AWS terrain tiles are free, built from "2 m over most of the UK" for z10–15 (github.com/tilezen/joerd/blob/master/docs/data-sources.md). They are already used in the browser.
- Source Cooperative ea-dem COGs are free. Browser CORS is **UNVERIFIED**: this sandbox's proxy blocked the test. Pull request #93 on data.source.coop adds a header browsers need to read range replies, and whether it has been merged is unknown (github.com/source-cooperative/data.source.coop/pull/93).
- Those COGs are on the British National Grid with LERC compression. A phone would need a decoder library and reprojection, so building our own z16 tiles is simpler.
- The EA WCS is unusable live (1 request per 40 s).
- **Staying free:** step 0 and the first square cost nothing on Pages (~95 MB). R2's free 10 GB covers roughly 100 squares (UNVERIFIED).

**No seams:** build the tiles on the same z/x/y grid as the Esri satellite imagery. Reproject with OSTN15. Resample heights before encoding them as colours. In Pilot, sample heights bilinearly, take each tile corner's height from the finest tile loaded, and fade LiDAR into AWS over 1–2 tiles where LiDAR is missing.

## 4. The recommended "genius" architecture
It is not a new format. It is **a tile pyramid built by GitHub Actions and draped by the renderer you already have.**
- **Step 0 (free, no data work):** have Pilot read AWS heights at z14–15 near the ground instead of z12, so one sample every ~3 m instead of 23.5 m.
- **Step 1:** an Actions job per 10 km square turns EA 1 m DTM into Terrarium z13–16 tiles as one PMTiles file, on Pages for the first square and R2 after that. Pilot asks for LiDAR first and falls back to AWS.
- **Show 1 m detail without more triangles:** work out a hillshade from each height tile and multiply-blend it onto the satellite imagery.
- **Full 1 m relief at distance-based detail** needs a WebGL renderer later. Leave Cesium, 3D Tiles and live point clouds out for now.

## 5. DuckDB and Parquet
They are excellent for **tables** and wrong for **heights**. One month of lightning went from 123.5 MB of GeoJSON to 1.55 MB of Parquet (80× smaller), with queries taking 15–41 ms. But DuckDB-wasm is a 7 MB gzip download and needed ~232 MB of memory to start (measured in Node). Run DuckDB in Actions, publish small Parquet or JSON files, and keep it opt-in on the phone. Parquet is useful for the tile catalogue (one row per square). (REPORT-4)

## 6. EUMETSAT immersion
Yes, carefully:
- Show monthly 0.1° flash counts as a heat layer on the ground.
- When zoomed in to about 10 km, add time-animated strokes for flashes in view (kilobytes).
- Keep the current captions ("not confirmed ground strikes", "risk screening") and add "proximity, not exposure".
- A 0.1° cell (~7×11 km) is far coarser than LiDAR, so any apparent link between flashes and hilltops is visual, not evidence. (REPORT-4)

## 7. Mobile limits
On an iPhone the limit is memory, not speed: roughly 1 GB per tab and a limited total for canvases (UNVERIFIED for current iOS).
- **Safe:** a z16 3×3 ring is 2.3 MB of heights, with a 30 MB cap.
- **Not safe:** a 1 m mesh of a whole 10 km square (400 MB), point clouds, DuckDB on by default, or 100 MB storm-day GeoJSON files.
- Test on your actual iPhone first.

## 8. "Site Walk"
There is no code or repo called "Site Walk" in the estate (zero hits). The GitHub repo list was blocked in this session. The likely match is the **"Site World" viewer**:
- **Where:** graphics-engines-open-source@79e0bd8 web/versions/202609262227-site-world. It has orbit, first-person, free-flight and "walk cable" views on EA 1 m LiDAR.
- **Tech:** raw WebGL wireframe, no library.
- **Tiles:** 256 m tiles of 16-bit heights, 132,130 B each, which is 2.02 MB per km² and 211 MB per 10×10 km. It loads only tiles within 350 m and keeps at most 48 (layers/terrain.mjs:7-20).
- **Sibling:** the MapLibre walk mode in energy-transition-simulator@a6b5ae6.
- **Maturity:** a working prototype for one 4.19 km² site, frozen since September.
- **Fit:** good as a "walk here" mode that Pilot hands off to, on a different grid (BNG) and renderer, using the place contract (contracts/place.v1.md). The same Actions job can produce its tiles. Do not merge the two engines.
- If "Site Walk" is separate desktop software, I need its location, its file formats and whether it exports glTF.

## 9. First proof of concept: Faversham / Cleve Hill, OS square TR06 (E 600–610 km, N 160–170 km; approximate)
- **Build:** one Actions run turns EA DTM tiles into Terrarium z13–16 PMTiles. That is about 950 tiles, roughly **48–95 MB**, which fits Pages for free. Optionally also build Site World tiles (≤211 MB raw, to go on a release or R2).
- **Pilot changes:** read at z14–15 by default, sample heights bilinearly, look for LiDAR first, add the automatic detail levels and prefetch, and add the hillshade blend.
- **Test:** check one 382 m block (~50–100 KB, under 2 s on bad 4G) first, then the whole square.
- **Effort:** about 1 week: 1–2 days for the job, 2–3 for Pilot, 1 for iPhone testing (estimate).
- **Pass criteria:** 30 fps on your iPhone, no seams, no stall at 0.5 Mbps (simulated), and a measured MB per km².

## Recommendation
**GO** on step 0 now and the one-square proof of concept next, with a clear stop: if the iPhone can't hold 30 fps or tiles come out over 150 KB, stay on the free AWS tiles plus the hillshade. **NO-GO** on nationwide point clouds, live WCS streaming, 25 m patches, DuckDB on by default, or any of it hosted on GitHub Pages beyond one or two squares.
