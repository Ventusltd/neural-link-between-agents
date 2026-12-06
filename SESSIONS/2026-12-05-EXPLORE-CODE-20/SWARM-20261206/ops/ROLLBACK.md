# ROLLBACK (WP02 / INT-4). Rehearsed 15:50Z on a scratch branch, never pushed.

## Rule that is never broken
**Never delete `sw.js` in a rollback once push 2 is live.** A deleted worker file leaves already installed workers
serving their old caches. To withdraw offline, ship the self-removing worker `/tmp/vk/build/live/sw-withdrawn.js` as
`tools/explore/theme/sw.js` and keep `('sw.js', 'pilot/sw.js')` in `inject.py` `PILOT_FILES`. That worker deletes only
`pilot-offline-*` caches, answers no fetches, unregisters itself and reloads its open pages.
A plain `git revert` of the stage 2 commit `1c84d43` **does delete sw.js** (it was added there), so it must always be followed by
the keep-sw commit `/tmp/vk/build/live/rollback-keep-sw.patch`.

## When
Any of these: the page does not boot; the bottom row GO | VIEW | SUBS | GRID | MORE is missing; the grid layers fail; the previous
push's markers are gone; an owner report. INT-1 (WP01) or INT-4 (WP02) may roll back without asking, then tell the coordinator.

## How (push holder only; no force-push, ever)
```
cd /tmp/vk/hwy/wt && git fetch origin && git status --short        # clean tree first
git revert --no-edit <sha> [<sha> ...]                             # newest first; one commit per package or train
# if the reverted range adds sw.js (push 2 = 1c84d43, plus 5167a01 for the default view):
git am /tmp/vk/build/live/rollback-keep-sw.patch                     # or copy sw-withdrawn.js + the inject.py line by hand
nice python3 -m pytest -q tools/explore/theme/test_pilot_static.py  # must be green
git merge-base --is-ancestor origin/main HEAD && git push origin hwy-integration:main
```
Then: add a PUSH-LOG line, re-tag `base/<n>` on the reverted tip so builders rebase, and run
`/tmp/vk/build/bin/readback.sh <revert-sha> 35` plus a WebFetch of the markers. A rollback skips the 20-minute spacing
but still takes one deploy (12 to 31 minutes; dd15421 took 30 because it queued behind 3d7d81d). There is no faster switch.
If a run is still in progress, the revert queues behind it.

## Rehearsal (15:48-15:52Z)
- Worktree `/tmp/vk/build/live/drill`, branch `scratch/wp02-rollback-drill`, from `5167a01` (stage 2 `1c84d43` + addendum 4 default).
- `git revert --no-edit 5167a01 1c84d43` gave `de62f8a`, `0544685`, with no conflicts. The tree then equals `dd15421` (`git diff --stat dd15421 HEAD` was empty) and sw.js was gone.
- Keep-sw commit `286f351` (sw-withdrawn.js + inject.py line): `node --check` ok, `test_pilot_static.py` **71 passed**.
- Not pushed. The local pre-push hook (WP08) would refuse it anyway without the holder token.

## Not proven
- That the withdrawn worker really unregisters in a phone browser (not run in a browser here).
- Any live effect: this sandbox cannot load the live site. The real-browser check is still the owner's phone.
