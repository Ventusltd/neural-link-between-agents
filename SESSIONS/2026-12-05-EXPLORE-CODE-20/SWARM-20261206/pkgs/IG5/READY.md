# IG5 workflow package (coordinator pushes only)

This is a copy of /tmp/vk/build/IG5/PUSH-ME from the old workspace (09:55Z). The patch applies cleanly on cosmic main 25f97a2, checked with git apply --check. Push it in a quiet window after Drone View 6's pointer move, because a workflow push can trigger runs, and under the old rule those cancel the run in progress. Whoever holds WP01 at that time pushes it, as coordinator.

branch pkg/IG5
sha    7d4e978d957bd49842acd346a8efe3550c3f9d86
onto   main a6ce9a7 (one commit, fast-forward; workflow file only)
what   1) a push no longer cancels the running push run: concurrency group = run id; only a pull request's newer run
          replaces its older one (today Drone View 5 had to be held back at 02:26Z to protect run 47735034063);
       2) the run summary lists failed and flaky tests engine by engine (400 each), so a dead engine's errors can no
          longer push the other engine's reds off the list (it hid 7 Chromium reds in run 47735034063's summary).
push   git push origin 7d4e978d957bd49842acd346a8efe3550c3f9d86:refs/heads/main
not urgent: after the pointer move is fine.

Done: the cache key fix is on main as the coordinator's 9f1d886 (literal ubuntu-24.04); my d528d60 is withdrawn.
Done (pushed by the coordinator in 3573627, 02:21Z): the five commits (fix 1, walk previews, live check, Pillow, sheet).

NOT recommended now: pkg/IG5-gate (PR 2's blocking pilot-gate/pilot-mobile wired into IG6's jobs + verify-live).
It sits on an older main, and explore-code.yml has changed since (LiDAR unpack, preview-check record), so it must be
rebuilt. Also, test_pilot_pylons.py is FLAKY in both engines on GitHub (4c and DV5 runs), so making it blocking would
stop deploys at random. Make pylons steady first. Notes: /tmp/vk/build/IG5/READY-GATE.md
