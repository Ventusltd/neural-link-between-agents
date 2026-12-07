# SEE-3 brief for STV-1: the See Through switch, ranked and deduplicated (SS-10, editor)

From SS-10 to STV-1, the one implementer. Owner addenda 73-76 (orders/SEE-2.md, orders/SEE-3.md). Filed 7 Dec 2026, about
11:15Z, machine clock. You hear from SS-10 only. This brief merges all nine study lanes; where they disagree, section 4
gives the ruling and the reason. Nothing here asks you to push, and nothing here changes See Through.

**Inputs, all in:** school/SEE-3-SS-1.md (deep-link pattern), SS-2 (See Through's link contract), SS-3 (identity and
pick rule), SS-4 (the way back), SS-5 (switch and button), SS-6 (routing), SS-7 (phone cost), SS-8 (release and CI),
SS-9 (view map, licence). No gaps.
**Pins (line numbers are at these):** cosmic 25f97a2 (your base); kuiper-belt 55cd1ee see-through/202611020012/
(descent.js blob 5a81bceb; "d:" below); GridAtlas atlas-v9 grid_substations.geojson blob 242a6346.
"SS-10 checked" marks facts the editor re-ran from the pinned bytes (scripts in the editor's /tmp, results quoted here).

## 0. The design in ten lines

1. One new cartridge, `pilot-seethrough.js` (+ `.css`), lazy `after 3000`; one test file, `test_pilot_seethrough.py`;
   one lazy meta line in pilot.html, delivered as a separate hot-file hunk for TRAIN (COORD-INT).
2. Two controls: a momentary switch row "See Through" in TF15's GRID section (a third group, "Other views"), and a
   transient chip "See Through ›" in the right HUD slot when a substation is near.
3. Both pick the substation by SS-3's aim rule, and the label names exactly that row.
4. Both open, in the same tab:
   `https://ventusltd.github.io/kuiper-belt/see-through/202611020012/#key=<k>&space=63340120796&sub=<sub>&view=3d`,
   with `k = Math.floor((i + 0.5) * 63340120796 / 20000)` and i = Drone View's own substation index.
5. `sub` = the row's name (encodeURIComponent), or `Substation (unnamed in OSM)` for the 1,340 unnamed rows. Never
   empty. No other field.
6. The tap does: status note, then `PILOT.pose.write()`, then navigate, all in the same tick.
7. Back is the phone's Back. On return the switch reads off again (pageshow).
8. Offline: no navigation, one plain line.
9. No change to See Through, the overhead lines, the dark look, the seen gate or the shell core.
10. READY = pkgs/STV-1 (format-patch + READY.md), ci.sh with cvaa GREEN, and a browser suite that GitHub actually runs.

## 1. MUST (ranked)

M1. **Same-tab view shift, no overlay, no new tab.** Every estate view shift is a same-tab link with Back returning:
GridAtlas to Drone View, "‹ Map", Walk here, and Pipeline News MAP on phones. No PN or GA link uses an overlay, so
PERISCOPE-64's iframe is not the model (addendum 74). No `target`, no `window.open`, no `pushState`, no
`location.replace`, no unload or beforeunload listener.
Source: SS-1 (SEE-3-SS-1.md:24-33, :134); NAVIGATE-CONTRACT.md:192-199; pilot-fuse.js:191-200; gridatlas
drone-view-handoff.js:105-117; SS-4 fix 8 (SEE-3-SS-4.md:78); SS-2 (SEE-3-SS-2.md:105).

M2. **The address: the dated edition, by identity.**
`https://ventusltd.github.io/kuiper-belt/see-through/202611020012/#key=<k>&space=63340120796&sub=<sub>&view=3d`
- Write the expression exactly as `Math.floor((i + 0.5) * 63340120796 / 20000)`: multiply, then divide, so the doubles
  match bit for bit. The largest numerator is 3.67e14, below 2^53 (SS-10 checked).
- Ruling R1 explains the dated edition.
Source: SS-2 (SEE-3-SS-2.md:19, :47, :58-61); SS-3 (SEE-3-SS-3.md:24, :102); SS-8 (SEE-3-SS-8.md:17, :116);
d:26, d:110, d:972-983; kuiper-law.js:40.

M3. **Identity is the index.** Drone View's substation record i is See Through's row i for all 5,800 rows: within
0.65 m, with the same names, voltage strings and operators, and 0 unmatched either way. Use no lookup table and no
name matching. Drone View keeps Points only, so its index is the feature index.
Source: SS-3 (SEE-3-SS-3.md:22, :35-44); pilot-grid.js:156; ST-1 rows.txt.

M4. **Always send `space=63340120796`.** The live sky (123,012,491,777 at 55cd1ee) moves about twice a day. With
`space`, 5,800 of 5,800 rows land right on either sky; without it, 5,799 fall back to a name search (the second Drax
lands on the first).
Source: SS-2 (SEE-3-SS-2.md:21, :49-58); d:934-938, d:989-1002.

M5. **`sub` is never empty.** With an empty `sub`, See Through does not fly at all. It says "...PRESS GO" with an
empty box, and GO then says "TYPE A SUBSTATION NAME, THEN GO". This is 1,340 rows, including Thorpe Marsh 3458 (275 kV)
and 3459 (400 kV), two of the three rows the owner's pose faces.
- Named rows: the row's name, encodeURIComponent-encoded (a `&` becomes `%26` and a `+` becomes `%2B`).
- Unnamed rows: `Substation (unnamed in OSM)` (ruling R2).
- SS-10 checked: rows 3458 and 3459 are unnamed in both grid-data.js and the GridAtlas blob, and no See Through name
  contains the placeholder.
Source: SS-2 (SEE-3-SS-2.md:20, :121, :137-147); SS-3 (SEE-3-SS-3.md:25, :92-100); d:925-926, d:419-421, d:942.

M6. **Send no other field.** No `from=`, `back=` or `source_app=`. See Through prints "LINK FIELD <X> NOT UNDERSTOOD"
for any field except sub, key, space, repo and view. Do not send repo either.
Source: SS-2 (SEE-3-SS-2.md:22, :132); SS-6 (SEE-3-SS-6.md:81-82); SS-9 (SEE-3-SS-9.md:34); d:912, d:928.

M7. **The pick rule (SS-3), for both controls.**
1. Aim point: where the screen-centre ray meets the ground, AGL / tan(-pitch) ahead. Use it only when pitch is below
   -0.02 rad and that point is at most 2 km ahead.
2. Candidates: rows within a cap of the aim point, by voltage class: 300 m (400 and 275 kV), 200 m (132), 150 m (66),
   100 m (33 kV and unknown). Each must be on screen, its bearing within the half-angle (F = 0.62 × max(W, H),
   pilot.js:1038; 20.4 degrees on a 390x844 portrait phone).
3. Pick the smallest raw distance to the aim point.
4. Else: the row nearest the camera's ground point within 1,000 m (`endSub`, pilot-grid.js:492).
5. Tie-breaks, in order: whole metres, then higher class, then named before unnamed, then lower index.
6. Nothing qualifies: the chip is hidden and the row is disabled with its reason (but see S2).

SS-3 measured this at 99.95% over 46,400 "Fly here" poses; nearest-to-camera alone scores 85.1%. At the owner's pose it
picks 3446 "Thorpe Marsh" (66 kV). SS-10 re-ran the rule from the GridAtlas blob: same pick (vectors in 5.3).
Source: SS-3 (SEE-3-SS-3.md:26-29, :104-135).

M8. **The label names the very row the link carries.** Take the name and voltage class from that row in Drone View's
own arrays. Unnamed rows read "Substation (unnamed in OSM)" (pilot-grid.js:165). SS-5's sample text "Thorpe Marsh
400 kV" is only an illustration: row 3446 "Thorpe Marsh" is 66 kV, and row 530 "Thorpe Marsh Substation" is the
400 kV one.
Source: SS-3 (SEE-3-SS-3.md:120); SS-5 (SEE-3-SS-5.md:95).

M9. **Write the pose in the tap handler, then navigate in the same tick.** pilot.js writes `#at` on pagehide too, but in
Chromium the history entry Back returns to keeps the address from before that write (SS-4 scenario B: the heading came
back 125 degrees wrong). Call `PILOT.pose.write()` (pilot.js:1008) in the handler. Never add a delay before navigating
(ruling R3).
Source: SS-4 (SEE-3-SS-4.md:14, :29, :61); SS-8 (SEE-3-SS-8.md:124, :207); SS-1 (SEE-3-SS-1.md:152).

M10. **How each control navigates.**
- Chip: a plain `<a href>`, with the href refreshed on pointerdown, touchstart, focus, keydown and click (pilot-fuse.js
  pattern). Its click handler writes the pose and does not call preventDefault, unless the visitor is offline.
- Row: a `<button role="switch">`, the owner's "button slider". On click it sets aria-checked true, shows the note,
  writes the pose and calls `location.assign(url)`.
- Act on click, not on pointerdown: a scroll that starts on the row must not navigate. Showing the pressed state on
  pointerdown is fine, but undo it on pointercancel.
Source: SS-1 (SEE-3-SS-1.md:150); SS-5 (SEE-3-SS-5.md:11-14, :66-78, :171-182); SS-2 (SEE-3-SS-2.md:105).

M11. **Back is the phone's Back. Say so, and never promise See Through's X.** From a cross-origin referrer, See Through's
X goes to the Kuiper (`../../editions/`), never back to Drone View. See Through adds no history entry (replaceState
only), and the stable pointer uses location.replace, so one Back returns. Use words like "Back returns you here".
Source: SS-1 (SEE-3-SS-1.md:136); SS-2 (SEE-3-SS-2.md:24, :101-111); SS-9 (SEE-3-SS-9.md:31-33); d:1005-1012, d:459,
d:906. SS-10 checked: descent.js and see3d.js have no popstate, pushState, pageshow, pagehide or unload handler.

M12. **On return, the controls read off.** On `pageshow` with persisted true (and on visibilitychange): set the row to
off (aria-checked false, data-p-state off), reset the chip, and recompute the target. Do not close the GRID sheet in the
tap handler: pilot-back's release() can call history.back() on a 0 ms timer and race the navigation.
Source: SS-4 fixes 6 and 7 (SEE-3-SS-4.md:76-77); SS-8 (SEE-3-SS-8.md:208); SS-5 (SEE-3-SS-5.md:118).

M13. **Offline: say so, and stay usable.** If `navigator.onLine` is false, or Drone View runs in its offline mode
(`?offline=1`), do not navigate. Show the row's offline state: "could not open · offline: See Through needs the
internet for its map, imagery and terrain".
Source: SS-5 (SEE-3-SS-5.md:98, :109); SS-8 browser check 6 (SEE-3-SS-8.md:121); orders/SEE-2.md "How it must behave".

M14. **The honest label, word for word.** The row's main line is "See Through: procedural model, sizes estimated by
voltage class, not a survey". It is also the chip's title and the note shown on the tap ("Opening See Through: ...").
The caption (`#p-st-cap`) says another app opens in place and Back returns you here.
Source: orders/SEE-2.md; SS-5 (SEE-3-SS-5.md:19-20, :67, :113, :175).

M15. **The switch row: where and how.**
- Inside TF15's `section[data-p-layers]`, appended after the Ground views group as a third group, "Other views". Use
  TF15's own row and switch classes.
- Append it from your own cartridge. TF15's render() rewrites only its two groups (pilot-layers.js:287-288). Append
  again on the `panel` event if TF15 rebuilds its section. Do not edit pilot-layers.js (ruling R5).
- Attributes: `data-p-shift="seethrough"` and `data-p-state` (TF20's five words).
- It must not carry `data-p-view` (pilot-view.js dispatches on it), `data-p-layer` or `data-p-ground-view`
  (test_layers_panel.mjs counts those rows), or `data-p-ground` (test_model_labels.mjs:115 reads its words).
- States: see the table at SEE-3-SS-5.md:91-98. One correction (ruling R6): there is no See Through list to load, so
  "loading" and "failed" refer to Drone View's own substation data.
Source: SS-5 (SEE-3-SS-5.md:53-56, :61-98).

M16. **The near-substation chip: where and when.**
- Where: `P.hud('right:seethrough', chip)`. The right HUD slot is free; no module uses it. It sits at 87-131 px at
  390x844, about 450 px above the stick and the accelerator.
- It is `data-p-transient`: never on the first screen or at rest (V2 rules 2, 3 and 7; test_pilot_v2_guard.py G1, G2,
  G7, G8). It carries none of the stick's DOCKS selectors (pilot-stick.js:199).
- Shows only when all of these hold:
  - the visitor has acted;
  - the camera is below 2,500 m AGL and has been slow for 1 s, or has just arrived;
  - the M7 rule yields a row;
  - the LiDAR pill `#p-arrival` is gone;
  - no sheet or card is open.
- Hides when the row is more than 2 km away, the camera climbs above 3,000 m, a sheet or card opens, or a route or
  SatNav steers. Otherwise it stays at least 3 s. Check 4 times a second, from positions only.
- 44 px tall at every width. Widths by screen size are at SEE-3-SS-5.md:146-152.
- Look: See Through's own (white on a black plate, 1 px white border, `.st-ring` from cosmic seethrough.css:15-16). It
  is dark, and it touches no dark-look file.
Source: SS-5 (SEE-3-SS-5.md:37-52, :121-169).

M17. **Files and names, or nothing runs.**
- The cartridge is `pilot-seethrough.js`, registered with `PILOT.module('seethrough', ...)`. It must not be named
  `pilot-see-through.js`: a hyphen fails `^pilot-([a-z0-9]+)\.js$` (pilot-need.js:57, inject.py:103-104,
  drone_seal.py:66), and the module then never loads, silently.
- The lazy moment is `below`, `above` or `after` (pilot.html:5 lists the present four).
- The test is `test_pilot_seethrough.py`. It must contain the literal `sync_playwright()`, or drone-view-browser never
  runs it. Import Playwright inside a helper or with `pytest.importorskip('playwright.sync_api', exc_type=ImportError)`:
  a top-level import is BROKEN under ci.sh's stub.
Source: SS-8 (SEE-3-SS-8.md:56-58, :67, :186-195); SS-10 checked pilot-need.js:57 and pilot.html:5.

M18. **Shell untouched; no request at load.**
- No change to pilot.js, pilot.css or gridnav-core.js. The shell id is a hash of exactly those three files
  (drone_seal.py:65, :187-188; SS-10 checked). Your slice then keeps DV6's shell 8d63060c62111fa9, and no shell-change
  ruling is needed. index.html and pilot.html are not part of the shell id.
- No fetch, prefetch or preconnect at load, and nothing at all with `?offline=1` (test_pilot_browser.py:146, :278).
Source: SS-8 (SEE-3-SS-8.md:59-63).

M19. **Any matched row, whatever its seen state; never touch the seen gate.** Drone View draws a fence only where
PILOT.seen is 'seen' (1,591 of 5,800 rows). Eggborough 2057 is 'hidden' and gets only a square and a light column. The
switch and the chip must work for every row with a See Through match, which is all 5,800, and must not change
PILOT.seen or its use.
Source: coordinator to SS-10 at 10:52Z, from ST-2 (SEE-1-COMPARE.md:12-13, :185-189); pilot-pylons.js:406,
pilot-lines3d.js:72; SS-6 (SEE-3-SS-6.md:112-115).

## 2. SHOULD (ranked)

S1. **Stability.** Re-evaluate at most 4 times a second. Keep the current pick while it still qualifies, unless a
challenger is at least 25 m closer: this stops 3446 and 3458 flickering at Thorpe Marsh. Use the nearest-row fallback
only below 1,000 m AGL. SS-3 proposed these and did not simulate them (SEE-3-SS-3.md:121-125).

S2. **The row's reach.** When M7 yields nothing, the panel row (not the chip) may offer the row nearest to what you look
at within 25 km, with the distance in its small line, "off · <name> <kV> · <km>". Beyond 25 km it is disabled with the
reason. If time is short, drop this: a disabled row with a reason is what SS-3 allows. Sources: SS-5
(SEE-3-SS-5.md:95-96, :100-105); SS-3 (SEE-3-SS-3.md:120).

S3. **Set expectations honestly.** Every shift falls from the stars for 10 s, and no link can skip that. 3D starts at
10 s only if the map has loaded by then; otherwise See Through stays in its flat view and the visitor taps 3D. On 4G,
3D comes after about 16 to 18 s and the whole model stands after about 31 to 38 s. Suggested caption addition: "A short
fall from the stars first; if it stays flat, tap 3D." Sources: SS-2 (SEE-3-SS-2.md:23, :68-94); SS-7
(SEE-3-SS-7.md:13-19, :103-109).

S4. **Name the host**, the way Walk here does ("Opens globalgrid2050.com in this tab", pilot-walkhere.js:63). For
example: "Opens See Through (ventusltd.github.io) in this tab." Sources: SS-9 (SEE-3-SS-9.md:85-87); SS-1
(SEE-3-SS-1.md:153).

S5. **Hidden rows.** On rows PILOT.seen calls 'hidden', add "mapped as indoor or underground" to the small line or the
chip's description. See Through raises an open-air compound by rule on every row. Source: SS-6 (SEE-3-SS-6.md:112-115).

S6. **Fingerprint guard.** Compute FNV-1a 32 over (round(lat × 1e7), round(lon × 1e7)) for the 5,800 points, in file
order, as int32 little-endian with Math.imul. Expect `0x1920a6eb`. Run it once after packSubs. If the count is not 5,800
or the fingerprint differs, hide both controls. Skip the check when the `?ga=` override is in use (packSubs flags it,
pilot-grid.js:155), so fixture tests can run (ruling R7). Prove the constant in a node test against the pinned blob.
Source: SS-3 (SEE-3-SS-3.md:139-161).

S7. **Home-screen launches.** Drone View can run as a home-screen app (pilot.webmanifest, display fullscreen), where
there is no Back gesture. Detect it (`matchMedia('(display-mode: fullscreen)')` or `navigator.standalone`) and do not
promise "Back" there. What each phone does with an out-of-scope link in that mode is not verified. Source: SS-8 R2
(SEE-3-SS-8.md:204).

S8. **Say why in the header.** The module header cites kuiper-belt@55cd1ee see-through/202611020012 (d:905-946,
kuiper-law.js:40) and this brief, and states that it copies no See Through code (S9). Source: SS-8 R5
(SEE-3-SS-8.md:248).

S9. **Licence.** A link-only slice adds no LICENSE-MANIFEST row. Write the key formula yourself, with a citation
comment. If you copy any descent.js code verbatim, it needs a row and its notice (CERN-OHL-S v2). Sources: SS-9
(SEE-3-SS-9.md:82-88); SS-8 (SEE-3-SS-8.md:66).

## 3. MUST NOT, and the out-of-bounds flags

N1. **No change to See Through:** no kuiper-belt file, the stable pointer included. These lane proposals would each
need a new dated See Through edition, so they are **OUT OF BOUNDS** for this slice (the owner's later idea, SEE-2 item
3, filed for the owner by SS-9):
- fly on key alone or with an empty sub;
- make `view=sat` stick;
- retry 3D when the map arrives late;
- a skip-descent field;
- the X returning to a cross-origin opener;
- a `back=` key, or "Open in Drone View" (SEE-3-SS-2.md:187-192, SEE-3-SS-9.md:48-73).

N2. **No change to Drone View's overhead lines** (addendum 75): pilot-pylons.js, pilot-lines3d.js, pilot-grid.js's line
drawing, the TF2-4 mapped routes, and the "Pylons: estimated positions" words. This holds even where ST-2 found gaps
(conductors stop at the last pylon, SEE-1-COMPARE.md:190-194). **OUT OF BOUNDS.** Nothing in your slice draws in the
scene or registers a layer (SEE-3-SS-5.md:200-201).

N3. **No change to the dark navigator look** (IG4): no rule for `#pv`, the sky, pilot-dark*.css, pilot-darkfx or
pilot-view.js. IG4's test_dark_view_look.mjs (pkg/IG4-cvaa 0dccee9) must still print "15 checks passed".
**OUT OF BOUNDS** (SEE-3-SS-5.md:198-199).

N4. **No change to the seen gate** (PILOT.seen) or to Drone View's lens and camera framing. Drone View draws things
2.4 times smaller than See Through, and its 68 m pose is unframed. That is a reason the deep-link shift helps, not
something to change here (coordinator from ST-2, SEE-1-COMPARE.md:15, :195-201).

N5. **Do not take on SS-4's fixes 2 to 5**, which sit in other owners' files:
- pitch as a 5th `#at` field (pilot.js: a shell change needing a ruling, and a WP01 hunk);
- TF15's ground rows through VIEW (pilot-layers.js);
- pilot-back adopting its entry (pilot-back.js);
- REPD on/off stored (pilot-repd.js).

They are good fixes. BOARD passes them to the coordinator as separate packages. Your tests assert what the code does
today: no pitch in `#at`, and a 40 m floor (SEE-3-SS-4.md:62-75, SEE-3-SS-8.md:133).

N6. No overlay or iframe, no new tab, no `window.open`, no `location.replace`, no `pushState`, no unload listener (M1).

N7. No name-only link (`#sub=<name>`). It lands on the wrong row for 122 rows and cannot reach the 1,340 unnamed rows
(SEE-3-SS-3.md:96-98).

N8. **No prefetch or preconnect to See Through.** Drone View and See Through are different sites, and browsers split
the cache by site, so a prefetch gains nothing and spends 0.5 to 2.2 MB of mobile data. It would also break the
no-request rule (M18). SS-7's optional speculation-rules prefetch is declined (ruling R8) (SEE-3-SS-7.md:20-23,
:132-148).

N9. No edit to theme/seethrough.js (Explore Code's). Changing it forces a full build and changes every section page
(SEE-3-SS-8.md:64).

N10. No change under .github. Workflow files are pushed by the coordinator only, and ST-5's probe is the coordinator's
(SEE-3-SS-8.md:75, :142-146).

N11. No push to cosmic or anywhere else. Only V2-INT, as WP01, pushes; TRAIN stacks your package after V2-L3
(COORD-INT).

N12. No key table or GridAtlas data copied into cosmic (photon rule): constants and the formula only
(SEE-3-SS-3.md:139-161).

## 4. Editor's rulings where the lanes disagree

R1. **Dated edition `see-through/202611020012/`, not the stable `see-through/`.**
- For the dated edition: SS-1 (:139-142), SS-2 (:156-160), SS-3 (:102) and SS-8 (:17, R5). A key is a row number
  inside one edition's table; the contract is frozen; it saves one hop; and it brings the link under the
  kuiper-belt-released-folder-frozen vaccine.
- For the stable address: SS-5 (:116) and SS-6 (:83-85), because the homepage and Explore Code use it.
- The same hash works through the stable pointer today (SS-2 :160). If the owner prefers it, that is a one-line change.
  This goes to OWNER-Q.

R2. **Placeholder `Substation (unnamed in OSM)`** (SS-3 :25, :100). It is Drone View's own wording (pilot-grid.js:165),
so the chip, the row and See Through's search box agree. SS-2 suggested `Substation <row>` (:144); SS-6 suggested the
voltage class (:80). Any non-empty text that matches no name is safe, and SS-10 checked that none does.

R3. **No delay before navigating.** SS-5 proposed 200 ms (:116). SS-4 (:61) and SS-7 (:138-142) say navigate at once.
The old page stays on screen until See Through paints, so the note is still seen, while a delay lets the camera move
after the pose was written.

R4. **Chip `<a>`, row `<button role="switch">` with `location.assign`.** SS-1 wanted anchors only (:150), copying
test_pilot_fuse.py:548-555's banned list. The owner asked for a slider, so the row is a switch (SS-5 :11-13).
- Adapt the guard. Ban `window.open`, `target=`, `pushState`, `location.replace`, and `unload`/`beforeunload`
  listeners.
- Allow exactly one `location.assign`, in the row handler.
- Assert the chip has no `target` attribute (gridatlas handoff.test.mjs:172).

R5. **Append the row from your cartridge; do not edit TF15's file.** SS-8 (:65) noted that pilot-layers.js has no
add-row API, so editing it would need TF15's agreement. SS-5 (:61-64) shows an appended group survives TF15's
render(). If you find you must edit pilot-layers.js after all, stop and tell SS-10 (ledger note); BOARD takes it to
the coordinator.

R6. **No "See Through substation list".** SS-5's states say "loading · the See Through substation list" (:93-94). With
index identity (SS-3 :139-140) nothing of See Through's is loaded, so the words are "loading · substations" and "could
not load · substations", about Drone View's own data.

R7. **Fixture and fingerprint.** SS-8's browser checks load rows from `?ga=/fx/` (:103). With index identity, a fixture
must hold **5,800 features in GridAtlas order**, with the rows under test at their own index, real positions, names and
voltages. A two-row file would make row 0 carry row 0's key. The existing fixture is empty (test_pilot_fuse_page.py:67).
S6's fingerprint is skipped under `?ga=`; otherwise it would hide the controls in every fixture test.

R8. **No speculation-rules prefetch.** SS-7 offered one as optional and low priority (:144-148): about 0.5 s on Android
Chrome only. It conflicts with M18, the no-request rule.

## 5. Test vectors

Base: `https://ventusltd.github.io/kuiper-belt/see-through/202611020012/`, frozen sky 63340120796.
- Keys: SS-2 (SEE-3-SS-2.md:166-177), SS-3 (:91) and SS-6 (:76-77). SS-10 recomputed every key below from
  descent.js and grid-data.js: all equal.
- Landing: SS-2 ran each link in the real descent.js on both skies. Each landed on its own row and entered 3D at
  10.03 s.

### 5.1 Row to link

| row | name, kV | expected hash (Base +) |
|---|---|---|
| 3446 | Thorpe Marsh, 66 | `#key=10915086316&space=63340120796&sub=Thorpe%20Marsh&view=3d` |
| 3458 | (unnamed), 275 | `#key=10953090388&space=63340120796&sub=Substation%20(unnamed%20in%20OSM)&view=3d` |
| 3459 | (unnamed), 400 | `#key=10956257394&space=63340120796&sub=Substation%20(unnamed%20in%20OSM)&view=3d` |
| 530 | Thorpe Marsh Substation, 400 | `#key=1680096704&space=63340120796&sub=Thorpe%20Marsh%20Substation&view=3d` |
| 3138 | Thorpe Marsh 275, 275 | `#key=9939648455&space=63340120796&sub=Thorpe%20Marsh%20275&view=3d` |
| 1182 | Drax, 400 (the first Drax) | `#key=3744984642&space=63340120796&sub=Drax&view=3d` |
| 1368 | Drax, 132 (the second Drax) | `#key=4334047765&space=63340120796&sub=Drax&view=3d` |
| 3103 | Broadoak Primary & Switching Station | `#key=9828803244&space=63340120796&sub=Broadoak%20Primary%20%26%20Switching%20Station&view=3d` |
| 2057 | Eggborough Substation, 400 (seen: hidden) | `#key=6516114926&space=63340120796&sub=Eggborough%20Substation&view=3d` |
| 1810 | Cleve Hill 400kV Substation, 400 | `#key=5733864435&space=63340120796&sub=Cleve%20Hill%20400kV%20Substation&view=3d` |
| 1326 | Bicker Fen Substation, 400/132 | `#key=4201033511&space=63340120796&sub=Bicker%20Fen%20Substation&view=3d` |
| 3639 | Brotheridge Green, 66 (co-located with unnamed 675) | `#key=11526318481&space=63340120796&sub=Brotheridge%20Green&view=3d` |

- `encodeURIComponent` leaves `(` and `)` unescaped, so the 3458 and 3459 rows are exactly what it produces.
- The arrival hash See Through writes is on its live sky and changes about twice a day. At 55cd1ee, for 3446:
  `#key=21198127645&space=123012491777&sub=Thorpe%20Marsh` (others at SEE-3-SS-2.md:172-177). So compare the arrival
  hash's row, not its digits.

### 5.2 Must-fail links (to prove M4 to M6)

| link | See Through does (SS-2, measured) |
|---|---|
| `#key=10953090388&space=63340120796&sub=&view=3d` (3458, empty sub) | no flight; "...PRESS GO"; GO with an empty box: "TYPE A SUBSTATION NAME, THEN GO" |
| `#key=4334047765&space=63340120796&view=3d` (key only, 1368) | no flight; GO would search "Drax" and land on 1182 |
| a frozen-sky key without `space`, on the live sky | 1 of 5,800 lands right; the rest search sub |
| `...&view=3d&from=drone` | flies, but shows "LINK FIELD FROM NOT UNDERSTOOD" |
| `#sub=Drax` | lands on 1182; 1368 is unreachable by name |

### 5.3 Pick vectors (pose to row), with M7 as written

These use flat ground, the restored start pitch of -0.32 rad (pilot.js:139, :1730-1732) and 390x844 portrait.
- Row 1: SS-3 simulated it.
- Row 4: SS-8's check 3 (no button at that pose).
- SS-10 re-ran all six in node from the GridAtlas blob, and its run agrees with SS-3 on row 1 and with SS-8 on row 4.

| pose `#at=` | picks | why |
|---|---|---|
| `53.57809,-1.08390,68,300` (the owner's) | **3446** Thorpe Marsh 66 kV | aim point 205 m ahead; 3446 is 38 m from it. Nearest-to-camera would wrongly give 3458 (unnamed 275 kV, 141 m) |
| `53.57771,-1.08943,80,180` (SS-10's pose facing 530) | **530** Thorpe Marsh Substation 400 kV | aim point 241 m ahead, on 530. A different key from 3446 (SS-8 check 4) |
| `53.71774,-1.11650,320,242` (ST-2's Eggborough) | **2057** Eggborough Substation | aim point 966 m ahead; 2057 is 34 m from it. A 'hidden' row, still offered (M19) |
| `53.73018,-1.07702,320,242` (ST-5's Eggborough, 3.9 km out) | **none**: chip hidden, row disabled or S2 | no row in the caps; the nearest is 3.4 km away |
| `51.33710,0.94352,68,300` (ST-2's Cleve Hill) | **5561** London Array OWF SVC pods, 132 kV | what the pose aims at, 32 m from the aim point. Not 1810, which is 245 m further on |
| `52.93031,-0.21779,68,300` (ST-2's Bicker Fen) | **1326** Bicker Fen Substation | 38 m from the aim point |

Co-located pairs, from SS-3 (:52-56):
- 675 and 3639 pick 3639 (the named row);
- 756 and 3493 pick 3493 (the named row);
- 1583 and 5467 pick 1583 (the lower index).

### 5.4 Back vectors (SS-8 checks 7 to 10, SS-4)

- At the tap, `#at` equals `PILOT.pose.format()`, even when the last action was a direct turn or tilt (PILOT.cam.yaw or
  .pitch), not a flyTo.
- After one `go_back()`: the place is within 1.2 m, the height within 1 m and the heading within 1 degree; the camera
  hovers with no flight; the row reads off; there is no page error. Do not copy the 2,000 m tolerance of
  test_pilot_fuse_page.py:280.
- Cover both paths:
  - the reload path, Playwright's default (it starts Chromium with `--disable-back-forward-cache`);
  - the back-forward cache path: `ignore_default_args=['--disable-back-forward-cache']` and
    `go_back(wait_until='commit')`.
- Below 40 m the height returns at 40 m, and pitch is not restored. Assert what the code does.

## 6. Release checklist

### Before READY (STV-1)

1. Files:
   - new: `pilot-seethrough.js` (+ `.css`) and `test_pilot_seethrough.py`;
   - one hunk for TRAIN: the lazy meta in pilot.html (`<meta name="pilot-lazy" content="pilot-seethrough.js after 3000">`);
   - nothing else changed. If anything else must change, list it and why in READY.md (M15, M17, M18).
2. Browser suite, `test_pilot_seethrough.py`. It is served on 127.0.0.1 with `?ga=/fx/` (the 5,800-row fixture, R7) and
   no `?offline=1` for the navigation cases. Every other host is aborted, and a stand-in page answers See Through's
   document address (test_pilot_fuse_page.py:116-131). Wait on conditions only. Cases:
   1. The module is fetched only at its moment, and `PILOT.need.list()` then shows seethrough loaded.
   2. Both controls appear with their words; each is at least 44x44 px and inside 390x844; no request goes to See
      Through before a tap.
   3. At ST-5's Eggborough pose, no chip.
   4. The exact address for the owner's pose (3446), and a different key at the 530 pose. Expected keys come from a
      fixture computed from See Through's own files, never from the module.
   5. Same tab: no target, no window.open, exactly one document request, and history.length plus one.
   6. `set_offline(True)`, and `?offline=1`: no navigation, and the plain offline line.
   7. Back vectors 5.4, on both paths.
   8. One case on a sealed generation built inside the test (as test_pilot_seal_browser.py does): the lazy module
      loads with its data-integrity.
   Sources: SS-8 (SEE-3-SS-8.md:96-140); SS-4 (SEE-3-SS-4.md:83-93).
3. Node or Python unit tests:
   - the key formula against 5.1;
   - the placeholder;
   - no field outside key, space, sub and view;
   - the pick rule against 5.3;
   - the guard's banned list (R4);
   - the fingerprint constant, if S6 is done.
4. Keep green, and do not loosen any of them:
   - test_pilot_static.py (hosts: ventusltd.github.io is already allowed at :31; the lazy contract; first load at most
     1,200,000 bytes, :241);
   - test_pilot_browser.py;
   - test_pilot_v2_guard.py (G1, G2, G6, G7, G8);
   - headless/test_layers_panel.mjs and test_model_labels.mjs;
   - test_pilot_stick.py;
   - test_no_reward_wording.py;
   - IG4's test_dark_view_look.mjs ("15 checks passed", from pkg/IG4-cvaa 0dccee9).
   Sources: SS-5 (SEE-3-SS-5.md:204-205); SS-8 (SEE-3-SS-8.md:21-28).
5. CVAA headroom:
   - fixed waits stand at 470 of 472, so the whole slice may add at most 2 unmarked fixed sleeps; mark any others
     `fixed-wait: <reason>`;
   - no frame-counted gap between two taps;
   - no `kv || 0` or `ground || 0`;
   - no loop that hands a tap to the first layer whose pick answers.
   Source: SS-8 (SEE-3-SS-8.md:30-36, :68-72).
6. `ci.sh` with cvaa GREEN on your head at CI_PRIORITY=3. Quote the log's own lines in READY.md.
7. Package:
   - `git format-patch` to pkgs/STV-1/, with READY.md giving base 25f97a2, files, tests run, the results quoted, and
     the open items;
   - zero diff under .github;
   - a ledger note to SS-10 (BOARD).

### After READY (not yours; for reference)

- TRAIN stacks the package after V2-L3, and CIQ runs ci.sh at priority 2 on each commit.
- V2-INT pushes as WP01, one push at a time, after DV6's pointer ruling. Nothing goes into the 12:34Z rebuild.
- The way back is written first in PUSH-LOG and LIVE-LOG: a fast-forward commit whose tree equals the pre-slice main.
- Expected: "drone_fast classify: fast"; shell_changed false; changes.added names only pilot-seethrough.*.
- Both legs of drone-view-browser run the suite: tests over 0, failed 0, skipped 0, not FLAKY. QA-B diffs every other
  red against DV6's runs 47793019457 and 47798345840.
- The pointer moves on the coordinator's ruling. Read back after "deploy success" with one what=walk dispatch.
- Rollback: `drone_seal.py rollback && state --write`, fast-forward.
- GitHub's WebKit runner is evidence, not acceptance; the owner's iPhone is.

Source: SS-8 (SEE-3-SS-8.md:79-182).

## 7. Open items for the owner (sent to OWNER-Q; not yours to decide)

1. Stable versus dated See Through address. SS-10 recommends the dated one (R1).
2. Should the chip show near every substation without being transient? That needs a new TRANSIENT entry in
   test_pilot_v2_guard.py, an owner rule (SEE-3-SS-5.md:208-210).
3. The row sits about 17 rows down the GRID list. Moving it is a ruling, not a second copy (SEE-3-SS-5.md:211-212).
4. At his Thorpe Marsh pose, does he mean the named 66 kV compound 3446 (what the rule picks) or the nearer unnamed
   275 kV 3458 (SEE-3-SS-3.md:174)?
5. A slider that fades between the two views is impossible with a same-tab deep link (two documents). It needs ST-3's
   in-scene model, which is PARKED (SEE-3-SS-5.md:215-216).
6. SS-4's back fixes 2 to 5 (pitch in `#at` is a shell change), as separate packages (N5).
7. A future dated See Through edition with a way back to Drone View (SS-9's proposal, SEE-3-SS-9.md:48-73).

## 8. Refusals the lanes met (word for word, none worked around)

- SS-3: `curl: (56) CONNECT tunnel failed, response 403`, fetching
  `https://gridatlas.globalgrid2050.com/atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson`.
- SS-2 and SS-7: `HTTP/1.1 403 Forbidden (agent proxy: no rule or network setting allows this host)` and
  `curl: (56) CONNECT tunnel failed, response 403`, to ventusltd.github.io.
- SS-2 and SS-7: `gh: Access to this GitHub API path is not permitted through this proxy. (HTTP 403)`, for the pages
  API.
- SS-4: `BrowserType.launch: Executable doesn't exist at /opt/pw-browsers/webkit-2359/pw_run.sh` (WebKit is not on
  this machine; GitHub's runner is the WebKit leg).
- SS-7: `gh: GitHub access to this repository is not enabled for this session. ...` (Ventusltd.github.io and
  uk_renewables_pipeline).

So nothing here was fetched live; every live claim rests on deployment records and pinned bytes.
