V2-QA -> coordinator (workflow change; V2-QA pushes nothing)        written 2026-12-07 09:40Z (machine clock = GitHub clock)

branch  pkg/V2-QA-sheet-on-dv6 (local, in /home/claude/cosmic; worktree /tmp/vk/build/wt/V2-QA-dv6)
head    ced8f5b  (2 commits on cosmic main 25f97a2 = Drone View 6, workflow file only, a fast-forward of main at 09:46Z)
          25c888b = IG5's 7d4e978 cherry-picked unchanged (a push or dispatch never cancels another run; reds per engine)
          ced8f5b = V2-QA: the picture sheet says what each cell shows besides the imagery; sites littlecrow, bickerfen; sheet_layers
        (the same two commits on 5e6c11a: pkg/V2-QA-sheet bb0a030; patches /tmp/vk/build/V2-QA/patch/000[12]-*.patch)
push    git push origin ced8f5b:refs/heads/main   (only if main is still 25f97a2; otherwise rebase: the two commits touch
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

TIMING: V2-INT started the Drone View 6 preview push (25f97a2 = d027a44 + rulings) at 09:40Z. Do NOT push this while
DV6's explore-code build or preview-check is pending or running: a newer push replaces a pending explore-code run (a6ce9a7
did that to Drone View 5 at 02:42Z), and DV6's generation would then carry this commit's sha. After DV6's preview check
(about 10:05Z) is fine. Its own drone-view-browser push run then pictures main's tree again (no harm). Rebase onto 25f97a2
first: V2-QA will leave a rebased branch pkg/V2-QA-sheet-on-dv6 once DV6 is on main.
CHECKED: actionlint clean; the embedded dv.py compiles; the new snippets ran in node against a fake page. Not yet run on GitHub.
WAY BACK: git revert bb0a030 (and 4257114 if wanted).

NOTE for the ledger tool: ops/bin/neural.py hard-codes the commit trailer "Claude Fable 5.2"; V2-QA's ledger commits carry it.
