# Notes from G1 to existing orders (outside reviews by Gemini and ChatGPT, checked against the code)

The owner pasted two outside reviews of cosmic main d60192d (reports/GEMINI-1.md, reports/CHATGPT-1.md). G1 checked
every point against the code (reports/G1.md). These points held, are larger than a small fix, and belong to orders
that already exist. They are notes for those lanes, not new orders.

## B13 (the governor sees the frame; RELAY-2040 section 4)
- Both reviews agree with N5: the governor starts its clock when the core announces the frame, after the camera
  step and view set-up, and never sees the browser's own painting (pilot-budget.js endFrame, about line 253 on
  main). B13's (b) "late frames, not script time" answers this.
- The top strip: B13's (d). ChatGPT adds: write numbers about five times a second and only when they change; keep
  the motion at the full rate.
- Layout reads (Gemini item 4): the stick re-measures twelve kinds of docked element every 15 frames
  (pilot-stick.js place()/lift(), about lines 201 to 216 on the candidate), and the core re-lays its slots every
  30 frames at the END of the frame, after the strip's text has been written (pilot.js layoutSlots, candidate about
  line 1145), which forces a layout in the middle of the frame. Not every frame, as Gemini says, but avoidable.
  Two cheap options for B13 to measure on a phone: run layoutSlots before the frame writes anything; or move both
  to resize, panel and sheet events, with a ResizeObserver on the strip, card, sheet and credit line.
- Satellite mesh (ChatGPT item 4): the number of triangles per tile is fixed by screen width and height band
  (pilot.js drawSat: 3, 4 or 6 a side) and the quality governor cannot lower it. B06 already projects each tile's
  grid once and picks a coarser mesh for tiles small on screen; B13 could let quality steps 2 and 3 lower the
  largest mesh too.
- Slow frames (both reviews): the motion step is capped at a twentieth of a second (pilot.js:961 on main, 1103 on
  the candidate) while flights use the uncapped step. Below 20 pictures a second manual flying and the stick's
  settle run slower than the clock (at 15 a second, three quarters speed; at 10, half). The owner's phone shows 22 to
  35 high up, so it does not bite there today. Bounded sub-steps (two steps of at most 0.05 s, capped at 0.1 s
  after a pause) are the safe form; simply raising the cap changes every smoothing constant at once. Note: A4's
  no-browser test asserts the two exact clock lines, so whoever changes them updates that test in the same step.
  INDEX 40's rule (test controls at slow and uneven frame rates) applies.

## B14 (first load: comments stripped, code loaded when first needed)
- ChatGPT item 11 and Gemini item 9 (second half): 31 scripts load in order before the first picture. Gemini's
  "31 style sheet links" is wrong (the page has one). ChatGPT's method fits B14: an inventory of what each module
  needs, then one optional module deferred at a time, each with a cold-cache check of time to first satellite
  picture and bytes moved.

## N6 (one-hand flying, after the next version) and the access lane (T07, V1)
- Both reviews: the climb and descend rail is touch-only with no role (pilot-stick.js about line 150), and the
  stick's spoken label tells a phone user to use E and Q, keys a phone does not have. Gemini proposes giving the
  rail a slider role with up and down steps so a screen reader's swipe can climb and descend; whether mobile
  screen readers deliver those steps to a custom slider needs a real phone. ChatGPT: a one-handed arrangement and
  accessible flight commands inside the existing settings sheet, no permanent buttons.
- Gemini item 8: a double tap or long press on the height readout to go to the whole country and back. The
  candidate already offers a "Back down" chip and a tap on the "You were here" ring once high, so only the way UP
  needs one thumb (today: VIEW, the Z key, or pinching). G1's pkg/G1-4 makes Back return to the country as well.

## The split lane after the next version (INDEX 29 (c))
- Gemini's line count is wrong (pilot.js is 1,288 lines on main, 1,485 on the candidate, not about 580). Its
  three blocks and ChatGPT's order (tiles and imagery first, camera and flight physics last; keep the PILOT
  interface; one extraction at a time with its own equivalence test) agree with the lane as ordered.
- Gemini item 6 (holds): two separate tile engines with their own caches, image pools and triangle drawers:
  pilot.js (satellite, up to 360 images, pruned only while the satellite view draws) and pilot-modes.js (map
  views, up to 160). After switching from satellite to a map view the satellite tiles stay in memory unpruned.
  One shared cache with one cap is a natural first extraction for this lane.
