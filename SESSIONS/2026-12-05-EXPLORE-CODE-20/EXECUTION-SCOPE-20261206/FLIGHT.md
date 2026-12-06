# Lane FLIGHT: execution scope (3 packages)

Written 2026-12-06 for the 40-builder round. Scope only: nothing built, no repo edits, no tests run by this writer.
Base for all diffs: integration tree `/tmp/vk/hwy/wt` (branch hwy-integration, on top of 31af584; origin/main is 3d7d81d,
so the integrator must rebase the tree onto 3d7d81d first). All paths below are under `tools/explore/theme/`.

## Goal
Make flying Drone View on a phone trustworthy:
1. A clear compass and "you are here" GPS, lifted verbatim from GridAtlas SatNav, that asks permission only on a tap, is
   honest that true device heading works on iPhone/iPad only, and says "Location unknown" otherwise.
2. A stick that does not jump on first touch, gives fine height control near the ground, and does not step FAST by accident.
3. Fly here that ends cleanly (no redundant second button, focus kept).
4. One camera owner at a time: SatNav route follow, GPS follow, Fly here, hyperjump/navigate and the arrival countdown
   hand over to each other predictably.

## Current state

Verified by reading the code in `/tmp/vk/hwy/wt` (not by running anything):
- COMPASS drop-in is folded but unpushed: `pilot-compass.js` (generated, 61 KB), `pilot-compass.css`, `compass-glue.js`,
  `pilot_compass.py`, `test_pilot_compass.py`, 12 LICENSE-MANIFEST rows. Vendored from gridatlas@c7c463a2, which is the
  head of DRAFT PR #168 (branch engineering/pilotnav-v9224), not GridAtlas main (local main is 98b5004c).
- Device heading: the vendored SatNav code accepts only `webkitCompassHeading` with `webkitCompassAccuracy` in (0, 25]
  (pilot-compass.js:376) plus a fresh GPS fix for declination. So true device heading is iPhone/iPad only. The Compass
  button's title says so (compass-glue.js:57), but the visible status text for other phones was not checked.
- Permission: `DeviceOrientationEvent.requestPermission` and `watchPosition` are called from start functions
  (pilot-compass.js:875, 946); glue wires them to buttons. "Never on load" is the lane's claim; its test passed 4/4 at
  hand-in but has NOT been re-run on the current tree (lead STATUS).
- GPS follow: flight to the fix, then `PILOT.steer(steerFollow)`; `steer:cancel` (any reason but 'ended') or a `depart`
  with source other than 'gps' drops follow (compass-glue.js:192-197).
- Stick: DEAD is already 0.18 and the hint is already shortened (round 3, 3d674be). First-touch jump is still there:
  `grab()` calls `onMove(e)` on pointerdown (pilot-stick.js:231) and disc/rail read absolute offset from their centre
  (:237-241, :249-252). FAST step-up hold is still 0.6 s (:195).
- Climb: pilot.js:895 is now `cam.z += input.lift * dt * (80 + Math.max(0, agl0) * 0.6)`. ZOOMOUT raised the factor
  from 0.4 to 0.6 on purpose so the rail can reach the new 1000 km ceiling. The FEEL suggestion `min(agl,2000)*0.3`
  would break that; see FLIGHT-2 for the reconciled shape.
- Fly here: all three FLYHERE fixes are in 31af584 (DOCKS, half-distance stand-off at pilot.js:293, flyTo ends steer at
  :288). Left over: Fly here always opens the GO TO card, which carries a second Fly here (pilot-goto.js:339); focus
  falls to body when the tap chip (pilot.js:458) is removed.
- SatNav in Drone View (`pilot-nav.js`, 506 lines): straight air legs, `PILOT.steer` pursuit, pauses on `steer:cancel`
  (:486). Its arrival emits `nav:arrive` (:324). `pilot-arrival.js` listens to `arrive`, `hyperjump:arrive`,
  `navigate:arrive` only (:161-163), so a followed SatNav route that arrives does NOT start the LiDAR countdown.
- Follow height is clamped to 120-3000 m (pilot-nav.js:299), whatever height the user started from.
- There is no `test_pilot_nav.py`; SatNav has no dedicated test file in the theme folder.

Assumed, not verified:
- Behaviour on a real iPhone (permission sheet, heading accuracy, Safari background/foreground). No device test exists.
- Android Chrome shows a sensible "unavailable" message rather than a dead Compass button.
- Nav follow and GPS follow cannot both believe they hold `PILOT.steer` (each tracks its own `steering` flag; `PILOT.steer(fn)`
  silently replaces the other without a `steer:cancel`, pilot.js:932).
- Live page matches any of this: no live readback has been done since 31af584.

## Work packages

### FLIGHT-1: Compass and GPS, honest on every phone
- Files owned: `compass-glue.js`, `pilot-compass.css`, `pilot_compass.py`, generated `pilot-compass.js`,
  `test_pilot_compass.py`, the 12 compass rows of `LICENSE-MANIFEST.md` (rows only; the file's single owner is the integrator).
- Inputs: `/tmp/vk/hwy/COMPASS/` (READY, shots), hwy BRIEF addendum 1 (compass + GPS), GridAtlas clone at c7c463a2 (read only).
- Steps:
  1. Run `pilot_compass.py --check`; confirm the vendored blobs still equal c7c463a2. Do not hand-edit vendored code; change glue only, then regenerate.
  2. Visible status wording (glue): where `DeviceOrientationEvent` is missing or events carry no `webkitCompassHeading`,
     show "Device compass: not available on this device (iPhone and iPad only)". Tape keeps working from the camera heading.
  3. Declined/unavailable GPS shows exactly "Location unknown" (plus the SatNav notice). No coordinates, no 0,0, no last fix shown as current.
  4. Stale fix: when the SatNav quality is not usable/poor, the YOU row and the accuracy circle say unknown rather than keeping the old position.
  5. Follow mode: confirm My location -> Following GPS -> Resume follow states; Stop clears the watch (`clearWatch`) and the device listeners.
  6. Page hidden / pagehide: stop sensors, do not restart without a tap.
  7. Add a `steer:cancel {reason:'replaced'}` listener path once FLIGHT-3's core hunk lands (see dependency), so GPS follow shows "Resume follow" when SatNav takes the camera.
- Acceptance (own file only: `python3 -m pytest -q test_pilot_compass.py`):
  - Load with stubbed `navigator.geolocation` and `DeviceOrientationEvent.requestPermission`: zero calls before any tap; exactly one each after tapping My location / Compass.
  - Denied geolocation -> `#p-cmp-status` text starts "Location unknown".
  - No `webkitCompassHeading` -> status contains "not available on this device"; `PILOT.compass.deviceHeading()` is null (never 0).
  - Synthetic iOS event (heading 90, accuracy 10) plus a fresh fix -> a finite true heading.
  - Follow, then a stick input -> `PILOT.compass.following()` false and the button reads "Resume follow".
  - `pilot_compass.py --check` exits 0.
- Dependencies: FLIGHT-3 step 1 for item 7 only (ship items 1-6 without it).
- Risk: the pin is an unmerged draft PR head. If the owner changes #168 before merging, the pin goes stale; `--check` will say so. Sensors cannot be proven headless: real-device check is the owner's (below).

### FLIGHT-2: Stick feel and Fly here finish
- Files owned: `pilot-stick.js`, `pilot-stick.css`, `test_pilot_stick.py`, `test_pilot_flyhere.py`.
  `pilot.js` is NOT owned here: its single owner is the cosmic integrator. This package delivers `/tmp/vk/build/FLIGHT-2/core.diff`
  with exactly two hunks (climb line near :895; tap chip near :455-462) for the integrator to apply. `pilot-goto.js`: one
  hunk (`goto.diff`), single owner is whichever lane holds GO; hand it over, do not edit in place.
- Inputs: `/tmp/vk/ui3/FEEL/FINDINGS.md` items 2-4, `/tmp/vk/hwy/FLYHERE/FINDINGS.md` "Left for the lead", `/tmp/vk/hwy/ZOOMOUT` diff (climb factor).
- Steps:
  1. First touch (pilot-stick.js `grab`): floating origin. On pointerdown record the touch point as origin and send zero
     deflection; on move, deflection = pointer minus origin, clamped to R (disc) or T (rail). If the touch lands in the outer
     third, pull the origin back toward the centre so full travel is still reachable. Knob/thumb draw from the same offset.
     FWD/BACK buttons unchanged.
  2. FAST step-up hold 0.6 s -> 1.1 s (pilot-stick.js:195). Step-down unchanged.
  3. Climb (core.diff): keep ZOOMOUT's reach, soften only near the ground. Proposed:
     `80 + agl*0.6` becomes `(agl < 600 ? 40 + agl*0.3 : 220 + (agl-600)*0.6)` (continuous at 600 m: 220 m/s both sides;
     at 100 m agl full rail is 70 m/s instead of 140). Constants named with a comment. Do NOT cap the agl term: the rail
     must still reach 1000 km.
  4. Fly here: (a) when the flight was started by the tap chip, the GO TO card that opens does not repeat a Fly here
     button (goto.diff: hide `.p-goto-fly` when the card's point equals the active flight target); (b) after the chip is
     removed, focus goes to `#p-cat-go` (core.diff), matching the Pick on map path.
- Acceptance (own files only):
  - `test_pilot_stick.py`: pointerdown 18 px off disc centre -> `PILOT.input` yaw and thr both 0 on that frame; a further
    25 px drag gives a non-zero axis; half deflection still gives thr in the existing 0.2-0.7 window; rail the same.
  - Full forward at top of F1 for 0.8 s -> still F1; for 1.3 s -> F2.
  - Climb: at agl 100 m, full lift for 1 s raises less than 80 m; `test_pilot_zoomout.py` still passes untouched (run it once; it is the guard for step 3).
  - `test_pilot_flyhere.py`: existing 6 pass; new: after tap -> Fly here, exactly one visible "Fly here" control in the DOM during flight, and `document.activeElement.id === 'p-cat-go'`.
  - `node --check` on changed .js.
- Dependencies: integrator applies core.diff and goto.diff. No overlap with FLIGHT-1/3 files.
- Risk: floating origin changes muscle memory and the existing stick test geometry (tests press at fixed offsets from centre: re-base them on drag distance). Climb change touches a line ZOOMOUT also changed: one owner (integrator) applies both in order.

### FLIGHT-3: SatNav route inside Drone View, one camera owner
- Files owned: `pilot-nav.js`, `pilot-nav.css`, new `test_pilot_nav.py`. One `pilot.js` hunk delivered as
  `/tmp/vk/build/FLIGHT-3/core.diff` (integrator applies). `pilot-arrival.js` is owned by the ARRIVAL/view lane: deliver a
  one-line `arrival.diff`, do not edit in place.
- Inputs: pilot-nav.js header (what the route is and is not), `/tmp/vk/hwy/FLYHERE/FINDINGS.md` cause 3, hwy BRIEF addenda 1 and 4 (LiDAR only after arrival), NAVIGATE-CONTRACT.md.
- Steps:
  1. core.diff: `PILOT.steer(fn)` replacing a different live steer function emits `steer:cancel {reason:'replaced'}` before
     installing the new one (pilot.js:932). This makes SatNav follow and GPS follow pause each other visibly.
  2. Arrival: on route arrival also emit the event ARRIVAL already hears. Preferred: nav emits `navigate:arrive` with the
     same payload as `nav:arrive` (keep `nav:arrive`); and emits `navigate:start` in `start()` so a pending countdown is
     cancelled when follow begins. If the contract reserves `navigate:*` for gridatlas.navigate, use arrival.diff instead
     (add `P.on('nav:arrive', schedule)` and `nav:follow` -> suspend). Pick one, state which in READY.
  3. After `steer:cancel` with reason flyTo / hyperjump / replaced: route stays, panel shows "Paused: Resume route";
     Resume rebuilds from the camera (existing `rejoin`) and never fights the new owner. After reason 'stop' the same.
  4. Follow height: keep the user's height when it is above the 120-3000 m band's floor and below MAXALT (do not drag a
     user at 20 km down to 3 km); still climb to 120 m minimum.
  5. Reduced motion: confirm the leg-by-leg fallback path still works with flyTo ending steer (no steer in that path).
  6. Wording check on the panel and HUD: "straight-line air route, not by road; access unverified"; ETA is at the drone's
     flight speed, labelled as such; unknown distance prints "unknown", never 0.
- Acceptance (`python3 -m pytest -q test_pilot_nav.py`, new, Playwright with the existing harness pattern):
  - Build a 2-stop route, Follow, then call `PILOT.flyTo` elsewhere: `st.paused` true, panel has a Resume control, camera ends at the flyTo target (not pulled back).
  - Start GPS-style steer (`PILOT.steer(fn)`) during follow: one `steer:cancel` with reason 'replaced' is observed; nav shows paused.
  - Follow a short route to the end: `nav:arrive` fires once and the arrival countdown element appears (with ARRIVAL present); starting a new follow during the countdown cancels it.
  - Follow started at 8 km agl: agl stays within 10 percent of 8 km after 3 s.
  - Node unit checks (no browser) for `makeRoute`, `follow`, `turnCues` on a fixed 3-point route, using radius 6378.137 km.
- Dependencies: integrator (core.diff), ARRIVAL owner (arrival.diff, only if that route is chosen). FLIGHT-1 item 7 consumes step 1.
- Risk: event naming touches the navigate contract: confirm with the contract owner before emitting `navigate:*`. Pursuit at Highway heights (above 25 km, lod 4/5) is untested.

## File ownership summary
| File | Owner |
|---|---|
| compass-glue.js, pilot-compass.js/.css, pilot_compass.py, test_pilot_compass.py | FLIGHT-1 |
| pilot-stick.js/.css, test_pilot_stick.py, test_pilot_flyhere.py | FLIGHT-2 |
| pilot-nav.js/.css, test_pilot_nav.py (new) | FLIGHT-3 |
| pilot.js, LICENSE-MANIFEST.md, inject.py, pilot.html | cosmic integrator (FLIGHT delivers diffs) |
| pilot-goto.js | GO lane owner (FLIGHT-2 delivers goto.diff) |
| pilot-arrival.js | ARRIVAL/view lane owner (FLIGHT-3 delivers arrival.diff if needed) |

Builders write to `/tmp/vk/build/<package-id>/` and create READY; they do not commit or push cosmic.

## What the owner must do himself
1. Real iPhone check (cannot be automated): open Drone View in Safari, GO > You are here. Tap My location (expect the
   location prompt only now), tap Compass (expect the motion prompt only now), turn on the spot and confirm the tape
   follows; deny once and confirm "Location unknown". One Android phone: confirm the "iPhone and iPad only" line.
2. Decide on GridAtlas draft PR #168: the compass is pinned to its head (c7c463a2). Merging as is keeps the pin valid;
   changing it means a re-vendor.
3. Say whether the floating stick feels right after a two-minute flight; this is a feel judgement tests cannot make.

## Out of scope for this lane
- Device heading on Android (SatNav does not offer it; none is invented). North-up toggle (SatNav has none).
- Road or footpath routing (SatNav's regional endpoint is null); the route stays straight air legs.
- gridatlas.navigate / hyperjump internals, the Highway graph, ARRIVAL countdown logic, offline caching, landmarks.
- GridAtlas repo changes of any kind. Cosmic commits and pushes (integrators only).
- Round 3 leftovers not named in this lane's brief (DESKTOP sheet layout, GO Card button, VIEW chip state, SUBS chips, HUD jargon).
- Live verification of the deployed page.
