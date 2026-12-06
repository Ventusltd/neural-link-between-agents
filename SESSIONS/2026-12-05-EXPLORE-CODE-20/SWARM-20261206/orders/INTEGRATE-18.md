# INTEGRATE-18: industrialise integration (owner, 22:19)

Owner, verbatim: "Drop to 2 build agents for a while and 18 integration agents and reverse ChatGPT criticism industrialise integration, clue use spiders repos and spiders genome and explore code and kuiper method in combination"

Reading: the owner overrules ChatGPT's "build less concurrently, eight agents". Keep many agents, but turn them from building to integrating, and make integration an industrial process built from the estate's own instruments:
- Spiders, genome-spider (Ventusltd/spiders species/genome-spider: walks repositories and emits a genome of nodes, evidenced edges and markers: duplication, drift, dead code, re-doing, uncomposed) and the federated build plan (codex/build-plan: planned increments with owner, module, prerequisites, gates, rollback; a plan child cartridge validated by genome.yml).
- Explore Code (per-file statements, build_graph.json, llms.txt).
- Kuiper (Vogel placement plus the modular method for storing coordinates; SUN-1's swarm drawing in tools/explore/swarm).

Build agents: two at a time (N6 thumb controls and SN3 steering compass continue; others finish what they hold and are not refilled with builders).

Integration lanes (Opus), launched as slots free, in this order:
IG1 Package genome: run genome-spider over every READY package branch against the candidate; nodes = packages and the files and functions they touch; evidenced edges = shared lines, prerequisites, test dependencies; markers = conflict (two packages, one hunk), drift (cut on an old base), re-doing (two lanes, one fix), uncomposed (READY in no train). Output a plan child in codex/build-plan's format for train 5 and after. Re-run on every candidate move.
IG2 Integration plan as a federated build plan: each READY package becomes a planned increment (owner, module, prerequisites, evidence, acceptance gates, rollback) in the build-plan format; validated for cycles; the order the integrator follows.
IG3 Kuiper integration board: every package placed by Vogel order on a Kuiper map (SUN-1's engine), coloured by state from READY to LIVE, with the genome's conflict edges; a page the owner can open on his phone; no game devices.
IG4 The automatic re-test: a script that, for each READY package, re-applies it on the current candidate head, runs ci.sh, and writes the result back into its READY record (package commit, candidate parent, integration commit, results, dependencies, release); conflicts go back to the owning lane's record, never to the integrator.
IG5 Browser tests on GitHub Actions: extend ci-chess.yml's Playwright job to Drone View, mobile Chromium and WebKit on the same commit (owner authorised workflow files, addendum 34).
IG6 Incremental Drone View deploy: a fast path in the existing workflow that rebuilds only Drone View, with the full estate rebuild kept as the authority and the two identities kept distinct.
IG7, IG8 The split of pilot.js, steps 1 and 2 (speed law; places), each proved by a differential test against the previous code.
IG9 Explore Code statements for every new Drone View file, so the estate index stays true as packages land.
IG10 to IG12 Integrators for train 5, 6 and 7 in parallel worktrees (I3 leads; each takes a slice of the genome's independent groups).
Already integrating: Z1 (release), I3 (train 5), I4 (status and live checks), L01b (ci.sh and the CVAA fold), I1 (browser checks), and the testers (F2, F3, F5, T06, T10) as verification.

Addendum 43 (22:20): IG13 Drone View's own code, separated and tested. Python scripts that (a) map which code in tools/explore/theme belongs only to Drone View, which is shared with Explore Code or GridAtlas, and which is duplicated (genome-spider's duplication marker), (b) give Drone View its own folder boundary and manifest (module list, owners, first-load set, on-demand set, vendored files with repo@sha), (c) refuse in CI any change that crosses the boundary without saying so, and (d) run Drone View's tests on their own (ci.sh --drone-view) locally and on GitHub Actions. Nothing moves until the map and the tests exist; then IG7 and IG8 move code along the map, each step proved by a differential test. Launched first among the integration lanes, with IG1.

Addendum 44 (22:23, owner, verbatim): "And explore code visualisers can map dependencies too". IG1, IG3 and IG13 use Explore Code's own visualisers and build_graph.json (https://code.globalgrid2050.com/explore-code/visual/index.html#view=map; the graph contract tools/explore/GRAPH-CONTRACT.md) for the dependency map, rather than building a new one: Drone View's modules, their dependencies, the packages that touch them, drawn with the tools the estate already has.
