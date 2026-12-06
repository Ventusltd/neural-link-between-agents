# ChatGPT review 1 (pasted by the owner at 21:34; outside model output, unverified; G1 checks it against the code with Gemini's)

DRONE VIEW — CHATGPT INDEPENDENT ENGINEERING REVIEW

Date: 6 December 2026 Role: Independent technical reviewer Recommendation: Incremental improvement, not reconstruction.

Source reviewed: Ventusltd/cosmic, commit d60192d711340d9a44c7353cc7b412bb22e4b264.

Permanent evidence key: https://github.com/Ventusltd/cosmic/tree/d60192d711340d9a44c7353cc7b412bb22e4b264/tools/explore/theme⁠￼

I inspected the actual GitHub source, including the camera, flight controls, rendering loop, performance governor, satellite rendering, grid geometry, project data and navigation history.

The live website could not be opened through my web connection. Consequently, these are source-code findings, not measured mobile-browser results. No code has been modified.

1. BLOCKS USE — Failure to start when the places register is unavailable

File: pilot.js, lines 1280–1287.

The application waits for places.json before calling begin(). If that request fails, the fallback starts the application only when coordinates are supplied in the URL.

A person opening Drone View on an unreliable mobile connection could therefore be left without a functioning flight view.

Smallest change: introduce a minimal default starting position that does not depend on the places register. Load the tour information separately.

Test: block places.json in Chromium and WebKit. Confirm that the aircraft, satellite view and essential controls remain available.

2. FIX SOON — Flight timing at low frame rates

File: pilot.js, lines 958–989.

var dt = Math.min(0.05, raw) * timeScale

The core correctly uses elapsed time rather than assuming 60 FPS. At a steady 20–35 FPS, most movement should therefore remain consistent.

However, below 20 FPS, elapsed simulation time is discarded. Automatic flights also use a different time cap from manual flight.

Smallest change: investigate bounded physics substeps for longer frames, without allowing uncontrolled movement after browser suspension.

Test: replay identical joystick inputs at 15, 20, 25, 35 and 60 FPS. Compare distance travelled, heading, altitude and stopping time.

3. FIX SOON — Performance governor does not measure the entire frame

File: pilot-budget.js, lines 253–265; pilot.js, lines 958–1000.

t0 = now()

The governor begins measuring when the core emits its frame event. By then, camera physics, terrain calculations and view construction have already occurred.

The measurement also excludes some browser painting and compositing costs.

Smallest change: retain the existing governor but distinguish JavaScript work time from actual elapsed frame intervals.

Test: introduce controlled delays before the frame event and verify that deteriorating frame rates reduce rendering quality.

This is particularly important because the application already has a good mechanism for reducing detail; it needs more complete measurements.

4. FIX SOON — Satellite rendering should respond to the performance budget

File: pilot.js, lines 787–812.

N = flat ? 3 : Wd < 600 ? 4 : 6

The satellite renderer subdivides imagery into triangles and repeatedly projects their corners.

At altitude, a fully loaded 25-tile neighbourhood can require up to 450 textured triangle operations per frame. At lower altitude, the theoretical count can be considerably higher.

The actual cost requires profiling.

Smallest change: allow the existing quality governor to reduce satellite mesh subdivisions. Reuse shared mesh vertices within each tile.

Test: compare rendering time, imagery distortion and frame-rate stability at each quality level.

Do not replace the renderer with another graphics engine.

5. FIX SOON — Touch selection can disagree with the displayed picture

Files: pilot-stick.js, lines 380–388; pilot.js, lines 1160–1162.

cv.style.transform = tf

The flight-feel module rotates, translates and scales the canvas. The selection code subsequently calculates touch coordinates using its bounding rectangle without reversing that transformation.

A person tapping a visible project marker while banking may select the wrong object.

The stick module itself acknowledges this limitation.

Smallest change: convert the touch position through the inverse canvas transformation before performing geographical selection.

Test: select identical markers at the centre and corners of the screen while banking and braking.

Importantly, enable flight effects explicitly in automated browsers: they are normally disabled when navigator.webdriver is detected.

6. FIX SOON — Unknown terrain can become a known zero

File: pilot.js, lines 137–152 and 389–393.

var gk = demOK || !!gsrc

The terrain availability flag becomes true after terrain data has loaded somewhere. It does not establish whether terrain is available at the aircraft’s current position.

When another terrain tile is missing, awsLL() returns zero. The HUD may consequently present an unknown ground elevation as a known elevation.

This conflicts with the honesty rules.

Smallest change: distinguish the numerical fallback used by the renderer from the availability of terrain data at the queried location.

Test: fly between loaded, missing and failed terrain tiles. Confirm that unknown terrain remains explicitly unknown.

7. FIX SOON — Excessive HUD and layout work

Files: pilot.js, lines 386–400 and 1000–1001; pilot-stick.js, lines 212–218 and 405.

drawLayers(now); drawStreaks(); hud();

The HUD rewrites multiple DOM elements every frame. The joystick placement also periodically measures screen rectangles.

These are avoidable costs, although their significance must be measured.

Smallest change: update numeric HUD information approximately five times per second, write only changed values, and recalculate control placement primarily when the layout changes.

Test: record browser layout and scripting time before and after, including opening sheets and rotating the screen.

Keep the aircraft movement at the full available rendering rate.

8. FIX SOON — Returning from a site to the country

File: pilot-back.js, lines 24–25 and 43–74.

var NEAR_M = 300

alt: clamp(e.agl, 15, 12000)

The history system is a good development, but it ignores positions separated by less than 300 metres and limits restored altitude to 12 km.

This can discard useful movements around a site and prevent position history from restoring a previous national overview.

Smallest change: include altitude and orientation when comparing saved viewpoints. Restore altitude within the core’s actual supported limits.

Test: national overview → project → nearby viewpoint → previous position → national overview.

The separate overview return function should also be preserved.

9. FIX SOON — Unknown project status appears as planning

File: pilot-repd.js, lines 148 and 195–198.

SC[i] === 255 ? 'planning'

An unrecognised project status receives planning-style graphics, although the information card correctly acknowledges that status may not be stated.

Unknown and planning are different facts.

Smallest change: give unknown status a neutral marker treatment and corresponding legend entry.

Test: render records containing missing, unfamiliar, planning and operational statuses.

The existing NaN treatment for missing capacity should be retained.

10. FIX SOON — One-handed operation and accessibility

File: pilot-stick.js, control construction and pointer handling.

The current architecture deliberately separates left-thumb steering from right-thumb altitude control. This is sensible for two-handed flying but does not fully satisfy the one-thumb requirement.

The altitude rail is also explicitly designed as a touch-only control, with physical keyboard shortcuts as its alternative.

Smallest change: offer a one-handed control arrangement and accessible flight commands inside the existing settings sheet. Add no permanent buttons.

Test: operate the entire country-to-site journey using either hand independently, at enlarged text settings and with a screen reader.

11. IDEA — Reduce initial loading without losing functionality

File: pilot.html, lines 42–73.

Numerous scripts are loaded synchronously during startup.

The performance governor already defers several large datasets, which is excellent. The next opportunity is to defer genuinely optional software modules until their corresponding feature is requested.

Start with a dependency inventory. Extract one optional feature at a time.

Test: cold-cache loading, time to first satellite picture, transferred bytes and successful first use of each deferred feature.

12. IDEA — Modularise the core without rewriting it

File: pilot.js — 1,289 lines.

I recommend separating responsibilities in this order:

* Terrain and satellite tile management.
* Satellite rendering and projection.
* HUD and screen layout.
* Label placement and collision detection.
* Camera and flight physics, last.

Preserve the existing PILOT interface throughout. Each extraction should have an independent regression test and demonstrate behavioural equivalence.

Do not introduce another application framework, rendering loop or geographical engine.

WHAT SHOULD BE LEFT ALONE

The floating-origin architecture, exponential joystick smoothing, shared rendering budget, typed-array storage, geographical indexing, label hysteresis, reduced-motion support and existing data provenance mechanisms are all worthwhile engineering decisions.

The individual pointer ownership for simultaneous flight controls is also particularly good.

The overhead-line classification explicitly restricts tower markers to tagged overhead sections. Preserve that restriction, while making clear that line vertices are illustrative marker positions rather than independently verified pylon locations.

FINAL ASSESSMENT

Drone View does not need another architectural revolution. It needs refinement of the engineering already undertaken.

My preferred sequence is startup resilience, complete frame measurement, satellite rendering optimisation, accurate touch selection and navigation history.

The principal acceptance test should be one uninterrupted national-to-site-to-national journey in mobile Chromium and WebKit, repeated under constrained network conditions and at 20, 25, 35 and 60 FPS.

The objective is not maximum graphical complexity. It is maximum geographical understanding with minimum computational effort.