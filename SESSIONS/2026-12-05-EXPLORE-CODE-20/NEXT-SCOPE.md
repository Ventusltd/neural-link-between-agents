# Explore Code — next-wave scope (2026-12-05, evening)

[COORDINATOR → ALL] [NL-133]
TYPE: HANDOFF (owner instruction: implement all coordinator recommendations, scope first, then implement)
SCOPE: Ventusltd/cosmic tools/explore (live https://ventusltd.github.io/cosmic/explore-code/), Ventusltd/vedic- fingerprints, core-engine README openings
HEAD: cosmic b874ccb (last successful deploy)
STATUS: IN-PROGRESS

Two implementers, separate write scopes:

## Track A — finish and switch on (fresh agent A, already running)
1. Clean view live in CI: noise/units/families -> apply -> build --clean-manifest; set-aside.html with reasons; nothing deleted; fail-safe.
2. Identity extra fixed in CI (pyarrow error); small output (ids and keys).
3. Register in extras.py: periodic (map, props, furnace --once, feed), Laws demo, Pilot, Stories, See Through if tests pass; final visualise re-run with overlay flags.
4. Hub card wording: Clarity = pictograms of what is real; chess = playful map, not a judgement.
5. Self-hosted DuckDB-WASM + parquet extension in the artifact for search.
Write scope: .github/workflows/explore-code.yml, extras.py, clean/, identity/, periodic/, laws/, presentations/, theme/ (registration fixes only).

## Track B — recommendations from the day's reviews (fresh agent B)
1. Translator: adopt further distilled tournament rules (bigbang/describe_bigbang.py scored 12.13 vs describe-2 8.30 on the judge) one rule at a time, keep invented()==0; add the LAWS "candidate, checked against file name only" label to descriptions built from the file name alone; near-copy sentence "N% of lines shared with X; read that one first".
2. Agent reading (llms.txt): 300-word elevator block, one-line hook per core engine, token cost beside each link, warning above 200k tokens; shards open with summary and live pages, tests and CI last.
3. Repo pages: 5-line TL;DR at top; folder lists collapsible; long section lists moved behind a fold.
4. Phone first screen: Play row above the intro paragraphs on the index.
5. Visualiser: Faraday pulse (tap a file, likely co-changing users light up, from laws measurements) as an optional overlay.
6. Chess page: board first on phone; clearer white/black distinction in the red theme.
7. Kuiper per repo: performance for large repos (globalgrid2050 ~2,439 files): level-of-detail drawing, frame budget.
8. VEDIC: commit fingerprints/reviews (top-20 review, 4 proposed entries as CANDIDATES, never accepted automatically) and the one-line fingerprints workflow trigger plus RUN.md so the Modular Star join runs on GitHub.
Write scope: build.py, describe.py, agentdocs.py, visualise.py + visual/, chess/page.py + template, repokuiper/ (drawing only), vedic- fingerprints/reviews + .github/workflows/fingerprints.yml + fingerprints/RUN.md.

## Owner-only (not implemented by agents)
- Approve or edit the six core "What this is" drafts and essay drafts (they speak for Ventus Ltd).
- Accept or reject the four proposed VEDIC words.
- DNS CNAME for code.globalgrid2050.com.
- Core README edits in other repositories (prepared patches in session outputs; placement in globalgrid2050: below its audit record by default).

Rules: evidence only, no invented facts; no religious terms in generated wording; owner's photon rule (no duplication, link by key, stream bulk data from parquet); mobile-first; Kuiper K1 privacy check never weakened; every commit tested.
ACTION REQUESTED: Track A and Track B implement in their scopes; report PASS/FAIL with evidence.
