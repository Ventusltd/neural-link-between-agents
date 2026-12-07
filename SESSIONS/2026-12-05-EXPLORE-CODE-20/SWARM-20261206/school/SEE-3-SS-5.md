# SEE-3 SS-5: the See Through switch and the near-substation button (short version, for SS-10 and STV-1)

Lane SS-5 (orders/SEE-3.md, SEE-2.md, JOY-1.md; cut short by COORD-INT.md at 10:55Z). Study only: nothing built, run or pushed.
Base: cosmic origin/main 25f97a2. All line numbers are at that commit, read with `git show 25f97a2:tools/explore/theme/<file>`.
Read: pilot-layers.js (TF15), seethrough.js and seethrough.css (PERISCOPE-64), pilot-stick.css, pilot.css, pilot-legible.css.
Also read, because they are on the owner's 09:37 screen or decide where things can go: pilot-inspect.js and .css ("Map"),
pilot-hyperjump.js (the line label), pilot-arrival.css (LiDAR pill), pilot-sheet.css, pilot-stick.js, V2-RULES.md,
test_pilot_v2_guard.py, headless/test_layers_panel.mjs, headless/test_model_labels.mjs, pkgs/JOY-1/READY.md.

## 0. Answer
1. **Switch.** One switch row in TF15's panel (GRID sheet, "Layers and ground views"). It goes in a new third group,
   "Other views", after Ground views, and uses TF15's own row and switch classes. It is momentary: on opens See Through
   in place; the phone's Back is off.
2. **Button.** A chip in the core's right HUD slot, the mirror of the "‹ Map" chip in the left slot: `‹ Map` |
   `See Through ›`. It sits under the HUD strip, about 450 px above the stick and the accelerator, and never in the
   bottom 70 % of the screen.
3. **Transient.** It is a short-lived element (`data-p-transient`), never on the first screen or at rest. Only that way
   does it keep V2 rules 2, 3 and 7: no new floating button, and no command both at rest and in a sheet.
4. **Honest label.** It is the row's main line, word for word. On the chip it is the description and the tooltip. It
   is also the note shown while See Through loads.
5. **Unchanged.** Nothing is drawn in the scene, and no line, ground or dark-look file is touched.

## 1. The owner's screen, in code (390x844 phone, safe areas off, news ticker on)
| he sees | code | where (px from the top) |
|---|---|---|
| HUD strip HDG AGL SPD | `#hud .hud-strip`, pilot.css:50-60 | 4-48 |
| "Map" | `a.p-inspect-map`, pilot-inspect.js:415-421, pilot-inspect.css | LEFT slot (`P.hud('left:inspect')`), only between an arrival somebody asked for and flying off |
| "Drax to Eggborough Line · 600 m away" | arrival row, pilot-hyperjump.js:330 | TOP slot, centred, about 52-79, takes no taps (pilot.css:120) |
| joystick | `#p-bl .p-stick-joy` 120 px (pilot-stick.css:15) | 606-726, lower left |
| arrow, FAST, brake, climb rail | `#p-stick-r`: column of 44 px circles plus a 44x120 rail (pilot-stick.css:30-47) | 586-726, lower right. JOY-1 keeps `#p-fast`'s place, size and id: no text, name "Accelerate (hold)" |
| GO VIEW SUBS GRID MORE | `#p-sheet-dock` (pilot-sheet.css:13-15) | 734-778. The stick sits 8 px above it (pilot-stick.js:199, DOCKS) |
| ticker, credit | `#p-ticker-edge` 44 px band, `#credit` 16 px | 784-844 |

Also at the top right, after each arrival where LiDAR loads: the "LiDAR in 5" pill (pilot-arrival.css:3, top
p-top+50, right 8) for about 8-12 s.

Free and safe: the RIGHT HUD slot. The core's layoutSlots (pilot.js:727-737) puts the left and right slots below the
top-slot rows, so nothing can overlap the line label. No module uses the right slot today: `git grep "hud('right"`
finds nothing.

## 2. The rules that decide placement
- **V2 rules.** V2-RULES.md 1-3, 7 and 8, and test_pilot_v2_guard.py G1, G2, G7 and G8 (gate tier B):
  - the middle band (x 15-85 %, y 20-70 %) stays empty;
  - at rest only the five zones show, and there is no new floating button;
  - no command is both in a sheet and at rest;
  - extras are allowed only through TRANSIENT, which includes `[data-p-transient]` ("must not show at rest");
  - G8 jumps to Elstree and a neighbour, then 600 ms after arrival checks the exception list and the middle band.
- **What that means for the chip.** It is `data-p-transient`, absent at the default view, and its box ends above 20 % of
  the height (169 px at 844).
  - Right slot: 87-131 px after a jump. Pass.
  - Top slot: no. A 44 px row there pushes "‹ Map" down to 131-175 px, into the band, and G8 fails.
  - Bottom slot (above the stick): no. It is inside the band and 6 px above the disc.
- **TF15's and TF20's tests.** In headless/test_layers_panel.mjs (lines 49, 70-71 and 109), the `data-p-layer` and
  `data-p-ground-view` rows inside `[data-p-layers]` must match the engine's ids exactly, and other sections must not
  change. test_model_labels.mjs:115 checks the words of every `[data-p-ground]` element. So the new row carries none of
  those three attributes, and it lives inside TF15's section (the KEPT check skips that section), not in a new section.
- **The stick's lift.** pilot-stick.js:199 DOCKS: anything matching `[data-p-dock]`, `#card`, `[data-p-zone="br"]` and
  the others in that list lifts the stick. The chip and the row carry none of these.

## 3. The switch row
**Where.** Inside TF15's `section[data-p-layers]`, appended after the Ground views group, never inside TF15's two
groups. TF15's render() rewrites only those two groups by innerHTML (pilot-layers.js:287-288), so an appended group
survives. Append it again on the `panel` event if TF15 has rebuilt its section. The row comes with the lazily loaded
cartridge, as Walk here does (pilot-need.js "after 3000").

```html
<p class="p-sheet-dim" id="p-st-cap">Other views: another app opens in place of Drone View, at the substation named; Back returns you here.</p>
<div role="group" aria-label="Other views" data-p-st-group>
  <button type="button" class="p-sheet-row p-sheet-sw" role="switch" aria-checked="false" data-p-shift="seethrough"
          data-p-state="off" aria-describedby="p-st-cap"
          aria-label="See Through: procedural model, sizes estimated by voltage class, not a survey, off · Thorpe Marsh 400 kV · 1.2 km">
    <span class="p-sheet-row-t">See Through: procedural model, sizes estimated by voltage class, not a survey
      <small>off · Thorpe Marsh 400 kV · 1.2 km</small></span>
    <i class="p-sheet-sw-k" aria-hidden="true"></i>
  </button>
  <span class="p-sheet-sr" aria-live="polite"></span>
</div>
```

**Attributes.** The row does not carry:
- `data-p-view`: pilot-view.js dispatches on it;
- `data-p-layer` or `data-p-ground-view`: TF15's click handler would call set(), and its test counts those rows;
- `data-p-ground`: TF20's word check reads it.

It carries its own `data-p-shift`, and it keeps `data-p-state` with TF20's five words.

**The small line and the caption.** The `<small>` line is a single line with an ellipsis (pilot-sheet.css:72), so it
holds only state · name · distance. The advice "opens in place; Back returns you" goes in the caption, which wraps and
is the row's description. A switch that changes context must say so beforehand (WCAG 3.2.2).

| state | data-p-state | aria-checked | aria-disabled | small line |
|---|---|---|---|---|
| list not here yet | loading | false | true | loading · the See Through substation list |
| list failed | failed | false | no (a tap retries) | could not load · the See Through substation list |
| a match within 25 km of what you look at | off | false | no | off · Thorpe Marsh 400 kV · 1.2 km |
| no match within 25 km | off | false | true | off · no See Through substation within 25 km |
| tapped, leaving | loading | true | no | on · opening Thorpe Marsh 400 kV… |
| offline at the tap | failed | false | no | could not open · offline: See Through needs the internet for its map, imagery and terrain |

**Which substation.** "What you look at" is the ground point under the crosshair, computed the way pilot-inspect.js
beginOrbit does. When the view is level or looking up, it is the camera's own ground point.
- The substation is the See Through row matched by position (SS-3).
- No match means no target. Nothing is guessed (PERISCOPE-64's rule).
- The name and voltage class are given as See Through holds them.
- The distance is measured from that ground point.

**A tap.**
1. If the row is aria-disabled, nothing happens; the small line already says why.
2. If `navigator.onLine` is false, the row shows the offline state and nothing navigates.
3. Otherwise:
   - aria-checked becomes true, so the knob moves right (the sheet's own switch look, no new animation);
   - the live region says "Opening Thorpe Marsh 400 kV in See Through";
   - `PILOT.note('Opening See Through: procedural model, sizes estimated by voltage class, not a survey', 5000)`
     shows. It stays readable while the old page waits for the new one;
   - the pose is written into `#at` with replaceState (SS-4);
   - after 200 ms, `location.assign(<deep link by identity>)` runs (SS-2: `.../see-through/#key=..&space=..&sub=..&view=3d`).
     Same tab, no overlay (addendum 74), as "‹ Map" and Walk here already do.
4. Back (pageshow persisted, or a reload with `#at`): the row reads off again, recomputed, and the sheet is as it was
   left. The phone's Back is "off": See Through itself is unchanged and has no switch.

## 4. The near-substation chip
**When it shows** (all of these):
- **The visitor has acted.** Either an arrival they asked for (PILOT.inspect's `inspect:state` turns on; the opening
  never triggers it, pilot-inspect.js:224-225), or any stick, accelerator, key or touch input since the page opened. It
  never shows on the untouched first screen; the opening circles Thorpe Marsh at 650 m (pilot-opening.js:2-4).
- **Low and slow.** The camera is below 2,500 m above the ground (the height under which pylons are drawn) and has been
  under 12 m/s for 1 s (the inspection cap's top speed), or it has just arrived.
- **A match is near.** A See Through substation matched by position is the inspection target, or lies within 1.5 km of
  the crosshair's ground point.
- **The LiDAR pill is gone.** `#p-arrival` must be hidden: it sits in the same place for about 8-12 s after an arrival,
  and Skip ends it sooner.
- **Nothing is open over it.** No sheet and no place card is open.

**It goes when:**
- the substation is more than 2 km away, or the camera climbs above 3,000 m (the gap from the show limits stops flicker);
- a sheet or the card opens;
- a route or SatNav steers the camera.

Otherwise it stays at least 3 s. It is checked 4 times a second from positions only, with no fetch.

**Where.** `P.hud('right:seethrough', chip)`. The core puts it under the strip, beside "‹ Map" when that is up, and
below the line label when there is one. Its slot row gets `margin-top: 4px`, so it is 8 px clear of the strip or the
label. On phones the right slot is 86 px in from the right and at most 100vw-230 px wide (pilot.css:126): 160 px at
390 px, 145 at 375, 90 at 320.

**Size and content.** 44 px tall at every width (V2 rule 6):
- 380 px wide or more: See Through's ring, then "See Through ›" (12 px bold), then a second line with the substation's
  name and voltage class (10 px, ellipsis): "Thorpe Marsh 400 kV". About 141 px.
- 360 to 379 px: the same without the ring. About 124 px.
- under 360 px: "See Through" only, with letter-spacing 0 and 5 px side padding. 89 px in the 90 px slot.
- The name line is left out when the line label above already names the same substation (the owner's "the name is
  drawn twice", pilot-inspect.js item 5).

**Clear of the stick, the accelerator and the bottom bar.** At 390x844 the chip is at 87-131 px.
- The right cluster starts at 586 px, the accelerator at 634, the disc at 606, and the GO..MORE row at 734.
- No thumb working the stick or the rail comes near it.
- It carries no DOCKS selector, so the stick never moves for it.
- On phones the core already hides `.p-hud-right` while a sheet is open (pilot-sheet.css:41). The cartridge adds the
  same rule for desktop, and for while `#card` is open.
- Landscape: keep it right-aligned and no wider than 15 % of the width, which keeps it out of the middle band.

**Look.** See Through's own look (seethrough.css:5-16), in Drone View's type scale:
- white text on a black plate, `rgba(0,0,0,.78)`, the same weight as "‹ Map";
- a 1 px solid `#fff` border and square corners;
- the `.st-ring` copied verbatim (cosmic@25f97a2 seethrough.css:15-16);
- `font: 700 12px/1.15 var(--ga-mono)`, letter-spacing .04em, underline on hover (offset 6 px).

The estate already does this: the ticker keeps Pipeline News's red. Two places to go, two looks: "‹ Map" in GridAtlas
sky blue, "See Through ›" in See Through's white on black. It is dark, with no light surface.

```html
<a class="p-st-go" href="(deep link)" data-p-st-go
   data-p-transient="after you act, while a See Through substation is within 1.5 km below 2,500 m; goes past 2 km, above 3,000 m, or when a sheet or card opens"
   aria-label="See Through: open Thorpe Marsh 400 kV substation in the See Through app, in place of Drone View; Back returns here"
   aria-describedby="p-st-honest" title="See Through: procedural model, sizes estimated by voltage class, not a survey">
  <span class="st-ring" aria-hidden="true"></span><span>See Through<span aria-hidden="true"> ›</span><small>Thorpe Marsh 400 kV</small></span></a>
<span id="p-st-honest" class="p-sheet-sr">procedural model, sizes estimated by voltage class, not a survey</span>
```

The chip is a link, like "‹ Map". A same-tab navigation is honestly a link, and a long press on iOS offers a new tab.
A tap does steps 2 and 3 of the row: the offline check, the note, `#at`, then the deep link. On pageshow the chip's
text and state reset.

## 5. Accessible names
| control | role | name (starts with the visible words, WCAG 2.5.3) | description |
|---|---|---|---|
| row | switch | "See Through: procedural model, sizes estimated by voltage class, not a survey, " followed by the small line | the caption `#p-st-cap` (opens in place; Back returns you here) |
| chip | link | "See Through: open <name> <kV> substation in the See Through app, in place of Drone View; Back returns here" | the honest label |

- Neither name contains "next" or "previous" (G8's STEP_NAME), and neither starts with "back" or "fast" (FLIGHT_NAME).
- The live region announces "opening" and "offline". Nothing announces the chip appearing: it would talk over the
  flight.
- No new key: the keymap test pins the labels.
- Under reduced motion nothing moves.
- Focus uses the global two-tone ring (pilot-legible.css:33).

## 6. Unchanged
- **Dark navigator look** (IG4, test_dark_view_look.mjs): no rule for `#pv`, the sky, pilot-dark*.css, pilot-darkfx or
  pilot-view.js. Both new controls are dark.
- **Overhead lines** (addendum 75): nothing drawn in the scene and no layer registered. pilot-grid.js, pilot-lines3d.js
  and pilot-pylons.js are untouched, and the row never switches a line or a ground.
- **Everything else:** TF15's rows, words and order; GRID's rows; the VIEW radio; "‹ Map"; JOY-1's accelerator; the
  five zones at rest; See Through itself.
- **Keep green:** test_pilot_v2_guard.py (G1, G2, G6, G7, G8), headless/test_layers_panel.mjs, test_model_labels.mjs,
  test_pilot_stick.py, IG4's dark-look test, test_no_reward_wording.py.

## 7. For SS-10 (ranked)
1. **Owner rule.** The near-substation button keeps V2 rules 2, 3 and 7 only as a transient. If the owner wants it
   always shown near substations, test_pilot_v2_guard.py TRANSIENT needs a new entry. That is an owner rule, not
   STV-1's call. Goes to OWNER-Q.
2. **Hard to find.** The row sits low in a long GRID list, about 17 rows into TF15's section. If the owner can't find
   his "button slider", the fix is a ruling to move it, not a second copy (rule 7).
3. **Seen, not this slice.** After an arrival, the LiDAR pill (pilot-arrival.css:3) and the top line label already share
   the band under the strip. Both are z-index 6.
4. **No fading slider.** A slider that fades between the two views cannot work with a same-tab deep link (two
   documents). It needs ST-3's in-scene model, which is PARKED.
5. **Not recommended.** If the owner wants a slider literally on screen, the chip could carry the sheet's switch after
   its words (role switch). It is wider (it does not fit at 375 px with the name), and switch is a less honest role for
   a navigation.
