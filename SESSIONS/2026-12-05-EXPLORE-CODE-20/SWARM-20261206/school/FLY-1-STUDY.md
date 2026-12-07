# FLY-1: black marks in Drone View's satellite view, and smoother flight (owner addendum 77)

Lane FLY-1, 7 December 2026, machine clock (UTC). Order: orders/FLY-1.md. The owner, 10:39, verbatim: "The map is glitchy
with black marks in satellite view at times use a mjs file to study ways in which the flight in satellite drone view can be
smoother if necessary use more of the grid explorer style for flying and populating detail only when hovering".

Sources, read with `git show` only (no checkout): cosmic main 25f97a2 `tools/explore/theme/pilot.js` (line numbers below are
that file's) and `pilot-budget.js`, `pilot-horizon.js`, `pilot-dark.js`; Grid Explorer: globalgrid2050 origin/main
`energy-transition-simulator/202612070220/overlay.html` (blob 1cc0a326) and MapLibre GL JS 4.7.1, the library it loads
(overlay.html:4-5), read in the copy at /tmp/vk/build/IG5/cdn/maplibre-gl/dist/maplibre-gl-dev.js. Live numbers: IG5's and
V2-QA's run logs (IG5-LIVE and IG5-SHEET lines, /tmp/vk/build/V2-QA/logs/). The study module: school/FLY-1-work/flight-tiles.mjs.

## For the owner, in five lines
- The black marks are real and have three causes in the code, all now measured: a black band along the bottom of the screen
  when flying low (under about 80 m), black squares while turning or flying fast above about 640 m, and bare dark ground
  between the end of the imagery and the horizon (8 to 14 % of the picture at 2,500 m in the live sheet).
- The fix keeps your look and adds three things Grid Explorer's map does: the window of sharp tiles always reaches the
  bottom of the screen, a missing tile shows its nearest coarser tile instead of black, and coarse imagery reaches the horizon.
- "Detail only when hovering": while you fly fast it asks for slightly coarser tiles (about 30 % fewer requests); when you
  stop, full detail comes back in about 1 s on a good signal, 3 to 4 s on a slow one.
- Measured over 18 flights: black ground falls from 8.7 % of the ground to 0.1 %, frames with a missing-tile mark from 14 %
  to 0.7 %. Package pkg/FLY-1, two commits, ready for V2-INT; not pushed.
- Controls stay JOY-1's; the overhead lines and the dark navigator look are untouched.

## 1. The causes, in the code (25f97a2)
**What is drawn while a tile is missing.** drawSky fills the ground #020507 (pilot.js:1077); drawSat draws the stylised wire
over it whenever a fine tile was missing in the last frame (1164). Each level is drawn coarse first (1177); a tile not yet
loaded is drawn from its nearest cached ancestor up to 3 levels up, lookup only, never requested (tileAncestor 287-293,
drawLevel 1126-1127); with none, nothing is drawn there: a black mark.

**The zoom against height and speed.** zFine(agl) = 15 - round(log2(agl / 450)), z10 to z18 (310): height only. The fine
window is 3 x 3 tiles on a phone at z15 and finer, 5 x 5 at z14 and coarser (321), centred 0.6 x the distance to the point
ahead, at least 180 m (318-319). Under it: a camera-centred z13 5 x 5 cover only when the fine zoom is 15 or more and the
camera under 3 km, and a z15 3 x 3 middle ring when the fine zoom is 17 or more (tileLevels 326-331). Speed plays no part,
except that the FAST arc cruise pauses loading (imgPause, 265) and a committed flight prefetches its arrival (336-357).

**The request queue.** Every frame, fine window first, then middle, then cover, each centre-out (1173-1176), so the
fallback levels load last; at most 12 in flight, 3 until the first tile has worked (257, 267); a failed tile is asked again
after 4, 15, 60 s (177-178). **Cancellation:** every 15 frames a tile still loading that is more than one window from every
level is abandoned (tileSweep 365-375). **Cache:** 140 tiles on a phone, the 50 least recently used dropped, cover tiles
favoured (pruneTiles 376-383); no service-worker cache for imagery (sw.js serves only Terrarium and LiDAR).

**AWS terrain.** Terrarium z12, one tile at a time per location, paused above 3 km (184-199, 1391); a missing height is
unknown and the last known ground is drawn (216-224). Not a cause of black: the imagery mesh is flat above 3 km and uses the
last ground below it.

**Frame pacing.** The core draws every animation frame, also when hovering still (1435-1438; the PILOT.pace hook, 258, has no
module behind it). PF1's governor (pilot-budget.js:130-135, 542-571) times the core's frame work: quality steps down when
the 2 s window's 90th percentile is over 28 ms for 2 s, and up when it is under 14 ms with frame gaps under 22 ms for 4 s;
quality sets the canvas pixel ratio (phones start at 1.5). The imagery costs about 260 triangles a frame, each a clip and a
drawImage on the 2D canvas.

The three causes of black, each reproduced by the study and by the headless harness:
1. **The low band (z18, under about 80 m).** The fine window (3 x 3 of 90 m tiles) began up to 90 m beyond the ground at the
   screen's bottom edge, and no coarser level reaches that ground: drawLevel leaves out every mesh quad with a corner behind
   the near plane (pilot.js:1150), and under the camera a z15 or z13 quad is 181 m or 724 m across. A black band that comes
   and goes with the tile grid: present at 45 % of positions along a heading (2 m scan), in a third of the frames at 30 m/s
   and 68 m, up to 34 % of the ground; in the harness, 762 of 1,638 samples of the lower half of the screen. This matches the
   owner's recording B (addendum 19): "at 40 m he leaves the lit satellite patch within seconds and is over black ground".
2. **No coarser level above about 640 m (z14 and coarser).** Nothing is asked for beneath the 5 x 5 window, so a tile not yet
   loaded is black while turning or flying fast: at 900 m, missing-tile black in 27 % of the frames of a turn (slow tiles).
3. **The far ground (ST-2's question).** Beyond the windows the ground is bare to the horizon. At 2,500 m, tilt 35, the one
   window is z13 5 x 5 (14.5 km); at ART-1's Thorpe Marsh pose with every tile loaded, 12.3 % of the sheet's box
   (20,150)-(370,650) gets no imagery (flight-tiles.mjs --sheet; live sheet run 47740773735: 10.7 % near-black at Thorpe
   Marsh, 8 to 14 % at the four places, 0 tiles failed). ST-2's guess holds: ground outside the tile window, not failed tiles.
   pilot-horizon.js darkens the imagery's outer band (FEATHER 0.16 to 0.78 over 22 % of the lit extent, 28-29, 168-199)
   and draws the wire beyond it. The dark navigator's focus radius (pilot-dark.js:124-127) is not a cause: DARK GRID is off
   unless `#dark=` is in the address (S.on false, 116; 487-490). In flight: 3 % of the ground at 320 m, 15 % at 900 m.
4. Cold start: nothing until the first tiles answer (one latency, three probes in flight).

## 2. The study: flight-tiles.mjs
A Node module. It reads pilot.js with `git show 25f97a2:...` and runs Drone View's own imagery code in a vm sandbox, imported
by name (its report prints every line range): tileXY 171-172, tileLL 173, retryAt 178, srcOpen 179-182, tileImg 262-276,
tileAbandon 277-281, tileGeo 282, tileAncestor 287-293, tileOrder 297-305, zFine 310, tileWindow 314-323, tileLevels
326-331, pumpPrefetch 348-357, tileSweep 365-375, pruneTiles 376-383, setBasis 396-400, projV 1107-1111, drawTriV
1112-1121, drawLevel 1122-1160, drawSat 1162-1183, and their state lines. Only the browser is simulated: the clock, an
Image whose tile answers after a latency, and a canvas that records each imagery triangle; a grid of screen points (every
6 px) then says what each point of the ground shows, and at which zoom. Each strategy is a set of text patches on those same
functions (each must match exactly once), so the winner is already the shape of the change. `PILOT_JS=<file>` replays a
package's pilot.js through the same flights (the pkg column below).

**Latency and concurrency, from the live checks.** The page's own cap, 12 in flight, is the limit (HTTP/2 assumed; `--net-cap 6`
tries HTTP/1.1). Runner profile, median 0.45 s, sigma 0.35: the satellite sheet loads 34 to 43 tiles per cell with cells
3.4 to 3.7 s apart including a 1.5 s settle, so at most about 0.6 s a tile, in Chromium and WebKit alike. Slow profile,
median 1.2 s, sigma 0.6: the slowest live check (IG5-LIVE WebKit 09:49:44Z, 43 tiles, 8.0 s including boot and settle) read
as the worst case; a phone on a weak signal is in that range (an assumption, not a phone measurement).

**Flights** (heading 242 from 53.72, -1.06, the owner's screenshot pose; the core's default pitch -0.32; field of view
narrowing with speed as pilot.js:1424): hover from an empty cache at 68, 320, 900 m; straight at 10, 30, 77 and 136 m/s at
68, 320 and 900 m for 20 s after a 6 s warm hover, then a 10 s hover; turns at 30 m/s at 320 and 900 m (51.6 deg/s, the
core's top rate, both ways); a spin on the spot; the rail's climb from 68 to 900 m; and, for VEH-1, 1,000 m/s at 10 km.
77 and 136 m/s at 68 m (*) are above the law's FAST top there (34 m/s, pilot.js:1347-1352); a module's cruise can fly them.

**Measured per frame:** the share of the ground with no imagery (black), split into black inside the tiles the strategy
wants (missing-tile marks) and outside them (the far ground); the fine window's on-screen tiles drawn exactly, from a
parent, or missing; the sharp share (drawn at today's fine zoom or the screen's own resolution); requests per second;
wasted requests (abandoned, or loaded and never drawn); imagery triangles a frame (the draw cost PF1's governor sees); and
the time to full detail in the final hover.

**Strategies:** (a) today; (b) the nearest loaded parent up to 10 levels, its parents three levels up asked for first;
(c) "populating detail only when hovering": while the window moves faster than one fine tile in 4 s (speed plus the
turn's sweep), the fine tiles are not asked for, the tiles 1 to 3 levels up are, and show as the parent; (d) prefetch
3 s ahead along the heading; (e) priority by screen area, tiles with no screen area not asked for, off-screen ones cancelled;
(f) Grid Explorer's way (below); (w) the window reaches the screen's bottom edge; (n) a quad crossing the near plane is cut,
not dropped; floor: a 3 x 3 coarse floor out to the horizon; and combinations. pkg = the package's pilot.js itself.

## 3. Results
Slow profile (median 1.2 s a tile), mean over the 18 flights with movement:

| | (a) today | (w) | (b) | (c) | (d) | (e) | (f) Grid Explorer | (b)+(c)+(w) | **pkg** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| black ground, % of the ground | 8.68 | 7.31 | 8.58 | 8.64 | 8.59 | 8.91 | 10.32 | 7.23 | **0.12** |
| missing-tile black, % of the ground | 1.48 | 0.12 | 1.38 | 1.44 | 1.39 | 1.71 | 7.18 | 0.03 | **0.00** |
| frames with a missing-tile mark, % | 13.8 | 4.8 | 10.9 | 12.8 | 11.0 | 17.3 | 32.3 | 1.9 | **0.7** |
| worst frame, missing-tile black % | 9.5 | 1.5 | 8.6 | 9.3 | 8.5 | 12.4 | 37.1 | 0.7 | **0.2** |
| sharp share while moving, % | 80.3 | 80.3 | 80.6 | 70.4 | 83.0 | 79.5 | 66.6 | 70.8 | 70.9 |
| sharp share while hovering, % | 85.8 | 85.9 | 85.9 | 83.4 | 86.0 | 85.3 | 80.0 | 83.7 | 83.7 |
| requests per second | 0.99 | 1.00 | 1.01 | 0.58 | 1.09 | 1.00 | 3.03 | 0.61 | 0.68 |
| wasted requests, % | 44.3 | 45.7 | 43.6 | 45.3 | 43.6 | 29.9 | 10.4 | 46.6 | 47.7 |
| imagery triangles a frame | 262 | 251 | 263 | 262 | 263 | 260 | 568 | 253 | 275 |
| full detail after stopping, mean s | 0.51 | 0.53 | 0.41 | 1.10 | 0.24 | 0.51 | 1.29 | 0.94 | 1.03 |

Runner profile (median 0.45 s), the same 18 flights: black 8.58 % today, 0.11 % pkg; frames with a mark 10.2 % and 0.0 %;
worst frame 8.9 % and 0.0 %; sharp while moving 83.9 and 72.3 %; requests 0.99 and 0.68 a second; full detail after
stopping 0.04 and 0.24 s; triangles 264 and 275. Cold starts (hover from an empty cache, slow): black 18.1 % today, 10.6 %
pkg over the 12 s; full detail at 3.9 s today, 4.4 s pkg (it asks for more first: parents and floor).

Today against the package, slow profile (black % of the ground / frames with a missing-tile mark %):

| flight | today | pkg | | flight | today | pkg |
|---|---|---|---|---|---|---|
| fly 10 m/s at 68 m | 4.24 / 32.7 | 0 / 0 | | fly 10 at 900 | 14.39 / 0 | 0.02 / 0 |
| fly 30 at 68 | 5.01 / 33.6 | 0.01 / 1.3 | | fly 77 at 900 | 14.24 / 8.7 | 0.05 / 1.8 |
| fly 136 at 68 * | 10.43 / 66.2 | 0.02 / 1.8 | | fly 136 at 900 | 15.31 / 16.7 | 0.02 / 0 |
| fly 30 at 320 | 3.20 / 0 | 0 / 0 | | turn 30 at 900 | 15.94 / 27.0 | 0.32 / 0 |
| fly 136 at 320 | 3.55 / 0.2 | 0.01 / 0.9 | | climb 68 to 900 m | 10.45 / 0 | 0.04 / 6.7 |
| spin at 320 | 3.07 / 0 | 0 / 0 | | 1,000 m/s at 10 km | 18.61 / 18.4 | 0.83 / 0 |

Read across: (w) alone removes most marks low down; (b) removes them above 640 m and on turns; the floor removes the far
ground (the largest share of black at height); (c) trades about 10 points of sharpness in fast flight for 40 % fewer
requests and adds 0.2 s (good signal) to 3 s (slow) before full detail after stopping; (d) is the sharpest in flight but
asks for more and does nothing for black; (e) cuts waste by a third but, alone, lets more marks through (it skips tiles
just off screen that a turn brings in); (f) is worst for black and costs 2.2 times the triangles on a 2D canvas.

**Grid Explorer's way (f), as MapLibre 4.7.1 does it.** A quadtree cover of the camera's view with coarser tiles far away
(coveringTiles, maplibre-gl-dev.js:50100-50190; radius 4 tiles of the finest zoom round the camera with terrain on, 50120,
which Grid Explorer sets, overlay.html:302); the view reaches 85 % of the way to the horizon (getHorizon 50383-50385, farZ
50560-50571; beyond it the map's background, black in Grid Explorer, overlay.html:7); the nearest loaded parent up to 10
levels and loaded children up to 3 kept and drawn for a missing tile (_updateRetainedTiles 41280-41348, maxOverzooming 10,
41614); requests by distance from the centre, at most 16 in parallel (1521; 8 only while isMoving(), which Grid Explorer's
jumpTo flight does not hold, overlay.html:147); a tile that leaves the wanted set is removed and its request aborted
(41463, 36662-36665); a 300 ms cross-fade from the parent (4657, 48859), off with terrain; the map is drawn only when something
changes. Its flight (overlay.html:137-152) is jumpTo each frame at a fixed mode speed, no easing. Taken over: the parent
fallback (b), coverage out towards the horizon (floor), the cut at the near plane (a GPU does it for free). Not taken: the
full per-frame pyramid (on Drone View's 2D canvas, 568 triangles a frame against 262, and more black at slow latency
because it asks for 3 tiles a second).

## 4. Ranked recommendation
1. **(w) the window reaches the bottom of the screen.** Removes the commonest mark (the low band). Cost: none measurable
   (the window is pulled back towards the camera; far detail at z18 is a little shorter, the z15 ring covers it). In pkg.
2. **(b) nearest loaded parent, parents asked for first.** No black when tiles are slow or a turn brings new ones in above
   640 m. Cost: up to 4 extra small requests per area. In pkg.
3. **Floor to the horizon, with (n) the near-plane cut.** Removes the far dark ground (ST-2's 8 to 14 %). Cost: 9 coarse
   tiles per area (they change every 24 to 390 km), about 13 more triangles a frame. In pkg (commit 2; V2-INT can take
   commit 1 alone).
4. **(c) detail only when hovering.** The owner's words; 30 to 40 % fewer requests in flight, sharper picture where it
   matters (when stopped). Cost: about 10 points of sharpness while flying fast; full detail 0.2 to 3 s after stopping. In pkg.
5. **(e) priority by screen area and cancelling off screen.** A third less waste; worth adding later on top of the package
   (in the study's nearest combination, (b)+(c)+(w)+(e)+(n)+floor, 40.9 % waste against the package's 47.7 %), not needed
   for black.
6. **(d) prefetch along the heading.** Sharper in flight at the price of more requests; conflicts with (c)'s aim. Not now.
7. **(f) Grid Explorer's whole pipeline.** Adopt its ideas (1 to 3), not its pipeline, on a 2D canvas.

## 5. What the package does (pkg/FLY-1 on cosmic main 25f97a2, two commits, pilot.js and three new headless files)
Commit 1 (w, b, c): tileWindow's near-edge rule; tileAncestor to 10 levels; askBase; motionK (PILOT.debug().ground.motionK).
Commit 2 (n, floor): clipQuad in drawLevel; floorWindow under the levels, the last whole floor kept under a new one while it
comes. Tests: headless/test_fly1_tiles.mjs (LOW, DETAIL, HOVER) and test_fly1_far_ground.mjs (SHEET, TURN); all five
failing checks fail on 25f97a2 and pass on the package (READY.md has the lines). A shell change (shell id 8d63060c62111fa9
to 00a9ccfaacb2cbcc): SHELL-CHANGE-RECORD.md in pkgs/FLY-1/.

## 6. Advice for JOY-1 (camera smoothing in Grid Explorer's style); not built here
- Grid Explorer has no camera smoothing to copy: its stick sets the velocity each frame (jumpTo, overlay.html:139-147). What
  makes its picture feel smooth is the map (parents shown, a 300 ms fade, drawing only on change), which is FLY-1's side.
- Height changes are what disturb detail most: the rail climbs from 68 to 900 m in about 5 s (pilot.js:1407-1408), four
  zoom levels. With the package nothing goes black, but if JOY-1 wants it calmer, ease the rail on a log scale as zoomT does
  (1410-1413), so the fine zoom changes about one level a second.
- Turning at the core's 51.6 deg/s sweeps the window's centre at about 0.5 km/s at 320 m; the package already drops to coarse
  detail while turning fast. No change needed in the turn rate for tiles.
- Keep the pitch steady in fast flight: a pitch change moves every window at once.

## 7. For VEH-1: the detail rule at height (ledger note filed)
Fine zoom zFine(h) as today; while moving, the requested zoom is at most floor(log2(40,075,016.686 cos(lat) / (4 v_eff))),
never more than 3 levels under zFine; the floor zoom is floor(log2(40,075,016.686 cos(lat) x 1.5 / sqrt(2 R h))), z3 to z12.
The two meet when h = 2.5 s x v (at 53.7 N): a vehicle that climbs to about 2.5 seconds of travel above the ground (the same
2.5 s as the core's FAST floor, pilot.js:1415) loses no detail to speed. At 1,000 m/s at 10 km the package shows no
missing-tile mark (0.83 % black at the very horizon).

## 8. Verdict on NEW-0f6a13d's frame-step line (dt cap 0.05 to 0.1 s; ledger note filed)
Take it, in its own slice with V2-INT's SHELL-1c record; it is not in pkg/FLY-1 and does not need to be. It does not touch
the tile and detail rules (motionK reads the wall clock and the speed in m/s, not dt), and the two patches merge cleanly
(different lines of pilot.js). With PF1's governor it helps: the governor counts its 2 s window and its 2 s and 4 s timers
in dt (pilot-budget.js:559-563), so under 20 frames a second with the 0.05 cap they ran at half speed (10 fps: the window
was 4 s, a step down took 4 s); with 0.1 they are as written down to 10 fps. Tunnelling: no. After every step the core
clamps the camera to 15 m above the ground at its new position (pilot.js:1417); at 0.1 s a step at the stick's top speed
under 640 m (at most 160 m/s) is 16 m, under one pixel of the z12 terrain it reads (22.6 m at 53.7 N), and above 160 m/s
the core keeps 2.5 s of travel above the ground (1415), so a step is at most 4 % of the height. LiDAR's 1 m ground, pylons
and lines are drawn, not collided with. Module frame listeners use dt proportionally or as min(1, k dt) (pilot-opening,
pilot-stick, pilot-vicinity, the core's cruise): safe at 0.1.

## 9. Limits (stated, not hidden)
Flat ground in the study (relief ignored for coverage); no decode or raster time; no failed tiles (the live checks had
none); the slow profile is read from a worst case, not measured on a phone; the harness answers every tile after a fixed
latency. The picture itself (pixels, the faint wire now over the far imagery, how the coarse floor looks near the horizon)
is for a browser and the owner's eye: V2-QA's sheet on GitHub (real Esri imagery) at the same poses is the check.

not a vaccine: a study and its measurements; the package's headless tests hold the behaviour (test_fly1_tiles.mjs,
test_fly1_far_ground.mjs).
