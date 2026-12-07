# GE1: Grid Explorer pylons back (dated overlay 202612062324)

Status: READY. Two merges are left for the coordinator: PR #255 and PR #256 (the latter goes into #253).

## What was wrong

The homepage's Grid Explorer launches the September overlay, `energy-transition-simulator/202609282123`. That overlay reads all its GridAtlas data from `ventusltd.github.io/gridatlas/...`: power lines, substations and pylons, in six files.

Since GridAtlas's CNAME went on (6 December, 02:18Z), that address answers with a redirect to `gridatlas.globalgrid2050.com`. Safari refuses that kind of redirect. The pylon module then quietly set every voltage's lines to empty, so the screen showed no lines, no pylons and no message.

I reproduced this in a headless browser at 390x844. With the old address failing as it fails in Safari, the September build loads 0 lines, draws 0 pylons and says nothing.

## What I did

1. **New dated build** `energy-transition-simulator/202612062324` (globalgrid2050 PR #254, merged as f8b040f8).
   - It is a copy of the September build, with two changes:
     - the GridAtlas data address, in its six places, is now `https://gridatlas.globalgrid2050.com/atlas/releases/202608300453-atlas-v9/data`;
     - if a line file cannot load, the pylon module now says so in a red box under the menu bar ("...could not be loaded from GridAtlas (the address could not be reached), so no pylons are drawn...", tap to close).
   - The September and October builds are untouched.
   - `latest/` opens the new build, and the versions page lists it.
   - The pylon art is September's own code.
2. **Homepage owner** (globalgrid2050-homepage PR #63, merged as b02484f8).
   - A new release, `ets-202612062324`, was added to 01 Grid Explorer and to its child Energy Transition Simulator, and promoted with `releases.py promote` and a reason. The old releases stay listed.
   - The no-JS fallback was fully regenerated. That also fixed an old GridAtlas row drift that had been failing the owner's Pages check.
   - Two tests were updated to the new pointer.
   - Validate, 30 unit tests and the homepage browser test all pass.
3. **Domain pin** (globalgrid2050 PR #255, open, checks green, not merged).
   - Restore point `homepage_v179` was taken first: snapshot, record, and the prior pin cba43d2. The restore-point check, run 47717286992, passed.
   - The importer checked all seven files against the new pin.
4. **Preservation guard** (globalgrid2050 PR #256, into #253's branch, not merged).
   - I merged main into it, so it now carries the new build, and appended the new build's tree identity (24cb7c18).
   - The guard passes with 13 identities, and no published dated folder changed.

## Evidence

- Browser check `/tmp/vk/build/GE1/test_ets_pylons.py`, run 2: 7 of 7 pass. Headless Chromium, phone size 390x844, all network routed locally.
  - The new build loads 6227, 2935 and 4106 lines (132, 275 and 400 kV).
  - It draws 11 towers at a mapped 132 kV line, each exactly equal to its GridAtlas vertex.
  - It shows the plain message when GridAtlas is unreachable.
- Not tested in WebKit. This machine has only Chromium.
- No served-byte check. The proxy blocks globalgrid2050.com, gridatlas.globalgrid2050.com and the Pages artifact host. The Pages build and deploy jobs for f8b040f succeeded (run 47716908692).
- After #255 merges, someone with access should fetch `https://www.globalgrid2050.com/homepage-shell/data/homepage.json`. Its SHA-256 should be 547eaea1...6fea, and the root should be 696d7c1e...269f13.
- Nobody has looked at it on a real phone yet.

## Order of events

PR #254 and homepage PR #63 were merged at about 23:33Z and 23:40Z, under the first order's authority to merge after checks. The coordinator's 23:45Z and 23:52Z messages came afterwards, so the build went to main before #253 rather than on top of it. #256 carries it onto #253's branch, and the guard passes there. I did not merge #255, so the homepage of the live domain still launches September.

## Way back

- Build: `git revert -m 1 f8b040f8` on globalgrid2050.
- Homepage owner: `git revert -m 1 b02484f8` on globalgrid2050-homepage.
- PR #255 is unmerged, so there is nothing to undo on the domain. After it merges: `git revert -m 1 <merge>`, which restores the cba43d2 pin, and the rebuilt root then equals `homepage_v179.html`.

## Also

Lesson S14 (GridAtlas tests/ and the WebKit probes) is in `school/GA-S14.md`.

# Part 2 (7 December 2026): Grid Explorer walk mode (order VR-1, addendum 59)

## Study
`school/GE-WALK-STUDY.md` (neural 194c727) covers:
- which files do walk, wireframe and ground;
- what works;
- twelve walk bugs with repros;
- what ENGINE-1 and LIDAR-1 can vendor verbatim, and what they cannot.

I sent short notes to ART-1 (ENGINE-1) and LIDAR-1. ART-1 then asked for a pure-module cut of pylons-real.js in a new dated build, after tonight's ship. That is not started.

## Grid Explorer: the new dated candidate (globalgrid2050 PR #258)
- **What:** `energy-transition-simulator/202612070054`, a child of 202612062324. September, October and 202612062324 are untouched, and `latest/` and the homepage are unchanged.
- **What it fixes:**
  - the stuck joystick after a cancelled touch;
  - TF4's three control fixes (it walked by itself after re-entry; eye height depended on frame rate; speed surged at the stick's rim);
  - TF20's unknown ground: "ground height unknown", never 0 m;
  - one animation loop instead of two;
  - Walk, Drone and Map now leave first person;
  - `#info` is no longer overwritten every frame;
  - two-finger pitch and double-tap zoom are off while walking, with handlers and maximum zoom restored afterwards.
- **For Drone View:** it adds `walk=1`, `bearing` and a checked `back` link, which accepts only the estate's own hosts.
- **Guard:** passes locally (14 identities); the guard CI job is green.
- **Browser run 6** (Chromium, 390x844, touch, before and after on one harness): the candidate passes A, B, C, D, E and G.
- **Browser run 7 (probe H) passed:** walk=1 arrives walking at the given place, facing the bearing exactly, eye 1.7 m. "Back to Drone View" shows with the exact address. A foreign back address is refused. No page errors.
- **After merging main:** #258 merged main after #253 landed (3c0d6868). It is clean and the guard is green.
- **TF4's later additions are in:** the eye floor of 1.2 m on a step up; the real eye height is now shown when the map cannot come down to 1.7 m. TF4's node test passes 11 of 11.
- **Open, not blocking:**
  - After a cancelled touch in first person, both builds drift slightly under software rendering: 0.06 m (served) and 0.16 m (candidate). Not explained; to recheck on a phone.
  - The floating-origin joystick that TF4 offered is not taken. It changes the feel, so it is for the owner to decide.
- **My mistake:** I swapped my test script while its brun ticket waited. TF4's browser run imported that file, so TF4 lost a run.

**Merge order** (also in `/tmp/vk/build/GE1/MERGE-ME`): #253, then #258, then close #256. #258 already contains #256.

**Way back:** `git revert -m 1` on #258's merge commit.

## Drone View: "Walk here" (cosmic pkg/GE1 d252cba, READY for I3)
- **What:** one sheet row that opens Grid Explorer's walk at the camera's place and heading. The way back returns to the `#at` pose.
- **Which build:** it points at 202612062324, with an honest note. A one-line hunk switches it to 202612070054 once #258 is served.
- **Tests:** the node test passes 6 of 6.
- **On train/5-pre 42d85f6, with the package and its hunks:** test_pilot_static plus its own test 131 passed; test_pilot_need 18 passed; owner rules (no-browser set) 20 passed and 2 xfailed.
- **Status:** enqueued for I3 at 02:04Z. ci.sh was still waiting in its lock queue.
- **Hunks:** pilot.html (lazy meta), pilot-sheet.js (optional, files the row under GO) and the BUILD switch.

## Corrections
- My first study said that leaving and entering in one go doubles the speed. Run 6 showed it doubles the work per frame, not the speed. The study is corrected.
- My first `neural.py put` used a `SESSIONS/...` destination and landed nested. It is re-filed at the proper path.
