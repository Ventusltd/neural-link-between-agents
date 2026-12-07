# Guard kit for cosmic pushes (copied 7 Dec about 09:50Z from the old workspace)

These files make the pre-push guard work in a fresh workspace:
- pre-push: the hook. It refuses unless COSMIC_PUSH_HOLDER matches the holder in PUSH.lock, refuses force pushes and deletions, and refuses when ci.sh is red on the sha being pushed.
- ci.sh, ci_lib.py, ci_cvaa.sh, ci_baseline.txt, ci_cvaa_baseline.tsv: copied from cosmic's local branch pkg/L01 974c8cf, which was never pushed. They belong at tools/explore/theme/.
No secrets are in any of them. The word "token" in them means the push token or a run id made at run time.

Install:
1. Clone Ventusltd/cosmic. Then:
   mkdir -p /tmp/vk/build/wt/L01/tools/explore/theme /tmp/vk/build/locks
   Copy the five ci files into that folder. The hook's fallback is that path; set COSMIC_CI_SH to use another. ci.sh finds ci_lib.py and ci_cvaa.sh beside itself.
2. cp pre-push <cosmic>/.git/hooks/pre-push && chmod +x it.
3. echo "WP01 <who> <since>" > /tmp/vk/build/PUSH.lock (or set PUSH_LOCK). Only the holder named in SW/ops/PUSH-HOLDER.md pushes.
4. Clone Ventusltd/cvaa to /home/claude/src/cvaa (or set CI_CVAA_REPO). The pin is CI_CVAA_SHA, default 1278b447a7e65dff5a7dd3e4018a71a2cd4fe2e7 in ci_cvaa.sh. It changes only when CVAA PR 12's re-cut merges and the pin is updated on purpose.
5. You need node, git, and python3 with pytest (pip install --break-system-packages pytest).
6. Export LINE_POINTS and PYLONS_FP as HANDOVER.md section 5 says.
7. Before trusting it, run `bash ci.sh <a cosmic worktree of main>` once. ci_baseline.txt lists the inherited failures it allows.

Never push with --no-verify, and never weaken a check to get green.
