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
