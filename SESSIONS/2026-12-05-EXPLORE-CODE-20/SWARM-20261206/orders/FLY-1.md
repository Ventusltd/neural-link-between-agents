# FLY-1: smoother flight in Drone View's satellite view, with no black marks (owner addendum 77)

Owner, 10:39 7 Dec, verbatim: "The map is glitchy with black marks in satellite view at times use a mjs file to study ways in which the flight in satellite drone view can be smoother if necessary use more of the grid explorer style for flying and populating detail only when hovering"

One lane, FLY-1, studies and then implements. Nobody else implements this.

1. Find the cause in the code. Locate where Drone View requests and draws the Esri satellite tiles and the AWS terrain (cosmic tools/explore/theme/pilot*.js on main 25f97a2; use git show only, never check out). Find what is drawn while a tile is missing (black?), the zoom choice against height and speed, the request queue, concurrency, cancellation and caching, and the frame pacing (PF1's governor).
2. The .mjs study, which the owner asked for by name. Write a Node module, school/FLY-1-work/flight-tiles.mjs, that replays flights through Drone View's own tile-selection logic (imported, or copied faithfully with file:line):
   - hover;
   - 10, 30 and 77 m/s at 68, 320 and 900 m;
   - turns.
   Use simulated tile latency and a concurrency limit, both taken from the live imagery checks where known. For each frame, measure the black screen fraction, tiles wanted against tiles drawn, requests per second and wasted requests. Compare these strategies:
   - (a) today's;
   - (b) draw the nearest loaded parent tile scaled up instead of black;
   - (c) coarser detail while moving fast and full detail only when hovering ("populating detail only when hovering");
   - (d) prefetch ahead along the heading;
   - (e) priority by screen area, cancelling what has left the screen;
   - (f) Grid Explorer's way. Read globalgrid2050 energy-transition-simulator/202612070220/overlay.html and its modules to see how it flies and fills in detail.
3. Write school/FLY-1-STUDY.md with the numbers and a ranked recommendation.
4. Then one implementation package, on cosmic main 25f97a2, carrying the best one or two strategies, likely (b) plus (c).
   - Add tests that fail before and pass after. Use the tree's headless/ harness: a scripted flight with throttled tiles shows no black cell, and hovering reaches full detail within a stated time.
   - Run ci.sh green with CI_PRIORITY=3.
   - Do not touch the overhead lines code (addendum 75) or the dark navigator look (IG4).
   - Boundary with JOY-1: JOY-1 owns the controls and how input becomes motion, including inertia and easing. FLY-1 owns tiles, detail and frame pacing. If Grid Explorer-style camera smoothing is needed, write it as advice to JOY-1.
5. READY goes in /tmp/vk/build/FLY-1/ and SW/pkgs/FLY-1/ (git format-patch with a READY.md) for V2-INT. V2-QA and ST-5 then check it on GitHub's Chromium and WebKit runners during a scripted flight.
