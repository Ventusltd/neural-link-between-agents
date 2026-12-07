V2-QA -> coordinator (workflow change; V2-QA pushes nothing)        written 2026-12-07 09:40Z (machine clock = GitHub clock)

branch  pkg/V2-QA-sheet-on-dv6 (local, in /home/claude/cosmic; worktree /tmp/vk/build/wt/V2-QA-dv6)
head    6262404  (2 commits on cosmic main 25f97a2 = Drone View 6, workflow file only, a fast-forward of main at 11:40Z)
          25c888b = IG5's 7d4e978 cherry-picked unchanged (a push or dispatch never cancels another run; reds per engine)
          6262404 = V2-QA: the picture sheet says what each cell shows besides the imagery (layers panel rows, V2-S3's site
                    views, V2-S2's dated views with capture date, licence, caveat and SHA-256, visible caveat words);
                    sites littlecrow, bickerfen; sheet_layers re-applied after every camera move (supersedes ced8f5b)
        (the same two commits on 5e6c11a: pkg/V2-QA-sheet bb0a030; patches /tmp/vk/build/V2-QA/patch/000[12]-*.patch)
push    git push origin 6262404:refs/heads/main   (only if main is still 25f97a2; otherwise rebase: the two commits touch
        .github/workflows/drone-view-browser.yml only)

WHY (VR-2 needs both):
1. IG5's 7d4e978. Today's group is drone-view-browser-<event>-<ref> with cancel-in-progress, so on main every new dispatch
   CANCELS the dispatch that is running. VR-2 has five lanes that may dispatch sheet runs on main (V2-L1, V2-L2,
   V2-D, V2-INT, V2-QA). Without it, our evidence runs cancel each other. V2-QA checks for a running dispatch before each of
   its own, but cannot stop other lanes'.
2. bb0a030. The sheet PNGs are artifacts this sandbox cannot download, so the new layers can be judged only from the logs.
   Today a cell logs tiles, dark share, verdict and credit only. After it, each cell also logs IG5-LAYERS (every layers-panel
   row and its state; the words of massing/dated/flood/LiDAR rows that are on, loading or failed) and IG5-WORDS (visible page
   texts naming LiDAR, Sentinel, Copernicus, flood, radar, survey, capture date, estimate, planning zone); page errors are
   printed, not only counted; dispatch can name littlecrow and bickerfen, and switch rows with sheet_layers (e.g. meshes,dated).
   Defaults unchanged: same poses, sites, targets, verdicts and summary, so push runs stay comparable with Drone View 5's.

TIMING: the coordinator's 10:51Z ruling queues it after the DV6 pointer move (so a full build does not queue ahead of the
pointer in "pages"). It is needed before DV7's preview (V2-S2 dated views, V2-S3 flood views): the 11:24Z ruling on
drone-view #12 asks for their on-screen caveats read back on GitHub's runners, and only this patch prints them. Its push starts a full drone-view-browser run on main, whose Drone View tree is DV6's byte for byte: that is the
second run of DV6 that settles whether test_pilot_hwy_perf::test_hyperjump_london_glasgow (DV6's one new Chromium red) is the
old intermittent (red on 4b and 4c runs) or DV6's. Do not push it while a later Drone View preview's explore-code run is
pending: a newer push replaces a pending explore-code run (a6ce9a7 did that to Drone View 5 at 02:42Z).
CHECKED: actionlint clean; the embedded dv.py compiles; the new snippets ran in node against a fake page. Not yet run on GitHub.
WAY BACK: git revert bb0a030 (and 4257114 if wanted).

NOTE for the ledger tool: ops/bin/neural.py hard-codes the commit trailer "Claude Fable 5.2"; V2-QA's ledger commits carry it.
