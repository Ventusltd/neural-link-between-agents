# SEE-3 SS-4: the way back (Drone View to See Through, then Back)

Lane SS-4, study only (orders/SEE-3.md, orders/SEE-2.md). Base: cosmic origin/main 25f97a2. Written 7 Dec, about 11:05Z.
I wrote no code into any tree. The candidate fixes below were tried only in a scratch copy (/tmp/vk/ss4/fixtree), and their diffs are in the work folder as advice.
Browser runs used: 2 of 2 (brun.sh tickets 159 and 160, both exit 0).

## The answer in short

- **When the browser keeps the page in its back-forward cache (bfcache): yes.** Measured in Chromium: place, heading, height, pitch, view, every switch, the open sheet and the position history all came back exactly. The one thing that will be wrong is STV-1's own switch, which will still read "on" (fix 7).
- **When the page is not kept** (it was evicted or was not eligible), Drone View reloads from its `#at` address. Phones do this often, and iOS drops cached pages to save memory.
  - Comes back: the place exactly, the height exactly, the heading to the whole degree, the VIEW radio choice, and the stored switches (GRID voltages, Pylons, Flow).
  - Lost: pitch, a ground chosen from TF15's rows (Slate, Dark navigator), the REPD and LiDAR switches (from reading the code), the open sheet, and the position history.
  - The visitor's next Back press then does nothing (a dead press), and the address bar shows an older pose.
- **On the reload path, movement in the last second before the tap is also lost.** Drone View writes the pose again on pagehide, but in Chromium the history entry that Back returns to keeps the address from before that write (scenario B).

## What was measured

The test page was Drone View built with inject.py from 25f97a2, served on 127.0.0.1 with `?offline=1`. A stand-in See Through page was served on `localhost` (a second site, the way github.io is to code.globalgrid2050.com). The stand-in tidies its own address with `replaceState` and adds no history entry. External hosts were blocked with `--host-resolver-rules`, and the viewport was 390x844, mobile, touch. The browser was Chromium 158.0.8127.88, headless. Each scenario opened Drone View from an `#at` link at Grain, set a pose, followed a same-tab link to the stand-in, waited 1.5 s, pressed Back, read the state, and then pressed Back again.

| Scenario | bfcache | Place / heading / height | Pitch (rad) | Ground view | Position history | Next Back press |
|---|---|---|---|---|---|---|
| Run 1 S1: main, flown, GRID sheet open, switches flipped | off | 0 m / 0° / 0 m | -0.95 → **-0.32** | Slate → **navigator** | 2 → **0** | **dead**: address became the older `#at=51.46000,0.73000,300,40`, camera stayed |
| Run 1 S2: same | on | 0 / 0 / 0 | -0.95 → -0.95 | kept | 2 → 2 | closed the sheet (B03 design) |
| Run 2 A: main, flown, sheet closed (the button path) | off | 0 / 0 / 0 | **lost** | – | 2 → **0** | **dead**; the third press left |
| Run 2 B: main, fresh arrival, turned and tilted only, tapped within 250 ms | off | 0 m / **125°** / 0 m | **lost** | – | 1 → 0 | left Drone View (no pilot-back entry existed) |
| Run 2 C: candidate fixes, as S1 | off | 0 / 0 / 0 | -0.95 → **-0.942** | `#view=slate` kept | 2 → **2** | flew back toward the start (B03 design); the third press left |
| Run 2 D: candidate fixes, as S1 | on | 0 / 0 / 0 | kept | kept | kept | closed the sheet |

How scenario B lost the heading: at pagehide, Drone View's own address read `#at=51.44470,0.70900,178,200` (recorded by a later pagehide listener). After Back, the restored entry was still `…,178,75`, the pose from before the turn. In A and in run 1 the last move was a flight, and a flight's arrival writes the pose at once (pilot.js:472). That is why those runs did not show the lag.

Back to ready, measured locally: 0.17 to 0.33 s from bfcache, 0.57 to 1.2 s on a reload.

On the bfcache-on runs, Chromium's `Page.backForwardCacheNotUsed` reported nothing, so the page was eligible. With Playwright's default flag the reasons were `BackForwardCacheDisabled`, `BackForwardCacheDisabledByCommandLine` and `BrowsingInstanceNotSwapped`.

**WebKit was not run.** Playwright's refusal, word for word: `BrowserType.launch: Executable doesn't exist at /opt/pw-browsers/webkit-2359/pw_run.sh`, followed by its box: "Looks like Playwright was just installed or updated. Please run the following command to download new browsers: playwright install". External downloads are blocked here, so nothing about iOS below was measured.

## Code facts (25f97a2)

- **Pose writer:** pilot.js:981-1008. The format is `#at=lat,lon,height,heading`: 5 decimals, whole metres above ground clamped to 40 m and up, whole degrees, and **no pitch**. It is written with `replaceState`:
  - on every arrival (472),
  - after 1 s without movement (poseFrame; its "still" key covers x, y, z and yaw, not pitch),
  - and on `visibilitychange` hidden and on `pagehide` (1006-1007). In Chromium these last two come too late for Back.
  - `PILOT.pose.write()` forces a write.
- **Pose reader:** pilot.js:1688-1743. With 4 fields the camera is put back hovering, at pitch -0.32 (the default) or -1.2 above 30 km.
- **No `pageshow` handler anywhere.** On a bfcache restore the frame loop restarts through `visibilitychange` (pilot.js:1436-1440), which worked in S2 and D.
- **Nothing that blocks bfcache was found:** no `unload` or `beforeunload`, IndexedDB, WebSocket, BroadcastChannel or opener.
  - The service worker registers only on opt-in (`?sw=1` or `p-offline-sw`; pilot-offline.js:39-40).
  - pilot-ukpn.js:172 starts a dedicated Worker only once the UKPN layer loads, and never ends it. This was not exercised offline.
  - Fetches still running at the tap (tiles, GridAtlas data) can make a page ineligible in some browsers ([web.dev bfcache](https://web.dev/articles/bfcache)).
  - Whether the host sends `Cache-Control: no-store` was not checked, because external sites are blocked.
- **pilot-back.js (B03):** once the visitor has touched the page and has something to step back from (a flight or an open sheet), it pushes one entry, `{pilotBack:1}` (129). The module starts with `pushed = false` and never reads `history.state`.
  - After a reload, the entry is still on the stack, but the module ignores it ("not ours: let the page go", 145). The next Back is a same-document step that nothing handles.
  - Inferred, not measured: "‹ Explore Code" then also lands on that dead entry. pilot.js:1662 calls `history.back()` when a referrer exists.
- **Which switches survive a reload:**
  - Stored: VIEW (`pilot.view` in localStorage plus `#view=`), `p-grid-on`, `p-pylons-on`, `p-darkfx-on` (Flow), `p-lines3d-on`, `pilot.mode`, `pilot.relief` and `p-repd-filter` (the filter only).
  - Memory only: TF1's runtime ground switches `PILOT.imagery()` and `PILOT.groundStyle()` (pilot.js:1050-1060), which TF15's Slate and Dark navigator rows call (pilot-layers.js:174-178). Also REPD on/off, the LiDAR ground (pilot-lidar.js stores nothing), the open sheet, the HUD details and the position history.
- **Walk here (GE1):** this is the estate's existing same-tab shift with a way back. pilot-walkhere.js:36-44 builds its own 4-field pose and drops `#view` from the return link. Pitch is lost there too.

## What is lost on Back, and the smallest fix for each (advice for STV-1, through SS-10)

1. **Movement in the last second, or continuous flight.** This affects every reload return, and Chromium shows it (B). The fix is in STV-1's own file: in the tap handler, call `PILOT.pose.write()` and then `location.assign(url)` in the same tick. It goes through the same writePose path as the arrival write, which held in A. Do not count on pagehide. This is untested on iOS, but writing first avoids the question.
2. **Pitch** (reload path). Add pitch as a 5th `#at` field in whole degrees, clamped -83 to 17. Old 4-field links keep working.
   - The change: write it in poseStr, add pitch to poseFrame's still key, read `a[4]` in atParam, and use it in begin(). That is about 4 lines in pilot.js.
   - pilot.js is a hot file, so this needs a WP01 hunk.
   - Change test_pilot_pose.py:220 (`assert len(parts) == 4`) to accept 5.
   - Optional: the same field in pilot-walkhere.js.
   - Tested: C restored -0.942 for -0.95. Diff: work/fix-pilot.js.diff.
3. **Ground chosen from TF15's rows** (reload path). Make the rows choose through the VIEW control, which already remembers the choice: Slate becomes `P.view.set('slate')`, Dark navigator becomes `P.view.set('nav')`, and groundToday counts view `nav` as the navigator being on.
   - This is 3 lines in pilot-layers.js (TF15's file).
   - Tested for Slate: C kept `#view=slate`. The navigator line was not exercised, because offline already starts on navigator.
   - Diff: work/fix-pilot-layers.js.diff.
4. **Position history, and the dead Back press** (reload path, after any flight or with a sheet open). In pilot-back.js, adopt our own entry at start (`history.state.pilotBack` sets `pushed = true`), and keep `hist` in sessionStorage. B03 already says "in this tab only", which matches sessionStorage. This is 3 lines.
   - Tested: C kept the history at 2 → 2. The next press flew back one step (B03's designed step), and the press after that left Drone View.
   - Diff: work/fix-pilot-back.js.diff.
5. **REPD on, LiDAR ground on** (reload path; from code). REPD showed "failed" before and "off" after, but only because it cannot load offline. Store REPD's on/off the way Pylons does (`p-repd-on`) in pilot-repd.js. LiDAR loads only after arrival and is heavy, so it can stay as it is, but say so.
6. **The open GRID sheet** (reload path). It comes back closed. This is acceptable. Do **not** close the sheet in the tap handler just before navigating: pilot-back's `release()` can call `history.back()` on a 0 ms timer, and that would race the navigation (from code).
7. **STV-1's own switch** (bfcache path). It will come back "on". Set the row to off just before navigating, and also on `pageshow` when `persisted` is true.
8. **Navigation kind.** Use a same-tab `location.assign` or a plain `<a href>`. Never `location.replace`, which drops Drone View from history, and never `target=_blank`, after which Back cannot return.
9. **Minor, no fix advised.** Height below 40 m returns at 40 m, and the heading is rounded to the whole degree.

There are two ways to deliver these. A, preferred: fixes 2 to 5 in their owners' files. They also mend reloads and shared links. B: STV-1 snapshots the pose with pitch, the ground and the switches into sessionStorage before leaving, and applies the snapshot after a `back_forward` load. That keeps everything in STV-1's slice, but it needs code that runs early, which conflicts with the rule that the cartridge loads lazily and never on first load.

## For STV-1's CI (with SS-8)

- Playwright starts Chromium with `--disable-back-forward-cache`, so a plain `go_back` test covers only the reload path. That is the harder path, and it is good to keep.
- For the bfcache path, use `ignore_default_args=['--disable-back-forward-cache']` and `go_back(wait_until='commit')`. A bfcache restore fires no load event.
- Make the last change before the tap a direct turn or tilt (`PILOT.cam.yaw` / `.pitch`). A `flyTo` would hide the lag, because its arrival writes the pose.
- Assert:
  - place within 2 m, heading within 1°, height within 1 m, and pitch within 1° (after fix 2);
  - the view word, and the TF15 catalogue states;
  - the position history length;
  - that the next Back either acts or leaves, and is never dead.
- WebKit is not installed on this machine (see the refusal above). A WebKit leg needs a machine that has it.

## Work folder (school/SEE-3-SS-4-work/)

back_probe.py (run 1), back_probe2.py (run 2), run1.json, run2.json, fix-pilot.js.diff, fix-pilot-back.js.diff and fix-pilot-layers.js.diff. The diffs are advice and were tested only in the scratch copy.
