# IG9: Explore Code statements for Drone View (INTEGRATE-18, addenda 42 to 44)

**Status: ready.** Branch pkg/IG9 at 62b8d58, 4 commits on train/5-pre 69b71d6. Never pushed. Hand-off: /tmp/vk/build/IG9/TO-I3.md, READY.

## How Explore Code writes a statement (what had to be right)
build.py, run by explore-code.yml on every push, writes every file's statement at build time with describe.py. Nothing
generated is committed. A Drone View file's "What it achieves" comes from its own leading comment. "Cannot conclude" is
fixed text ("whether this code runs, is used by a live app today, or is correct"). Why it matters, Uses and Used by
come from the graph edges. So the inputs are (1) each file's header comment, (2) the generator's cleaning rules, and
(3) the edges that say what loads a file. Human essays (Tier 1) are for people only; I wrote none.

## What I found (local build of cosmic at train/5-pre, with vedic-)
- Most Drone View statements described the work record, not the purpose: "(lane A5; WP22's hand-off, package 1 of
  design S1)", "(FLUID-5 lane N2; owner addenda 19 to 23, )", "G1 (outside review, ChatGPT item 9): ...". A cut at a
  code "?" left one sentence unfinished.
- pilot-pylons.js and pilot-viewwords.js are loaded on demand through B14's pilot-lazy meta. The graph called them
  "not reached from any entry point (candidate for review)" with "no other file was found to import it". Both claims
  were untrue.
- run.mjs and pilot_compass.py pages said "No statement of purpose was found", or showed names only, because the
  synopsis had taken the comment's only sentence. test_highway_rules.py's docstring is longer than the 80 lines read,
  so its statement fell back to the file name.
- (Resolved since.) At 9630efd, pilot-pylons.js was in the tree with no tag or lazy meta in pilot.html, so
  test_pilot_static failed. I3's 632d2a0 fixed it.

## What pkg/IG9 does
1. describe.py describe-4 (CHANGELOG.md entry; tests in test_describe.py Version4):
   - A parenthesis holding a work record (lane, package, relay, addendum, review item, order code) or holding code is
     dropped whole. So is a bare order label at the start.
   - Sentences of order codes only, list lead-ins and /tmp paths are skipped.
   - A label-only first sentence takes the next sentence.
   - Long docstrings are read.
   - When the synopsis took the comment, achieves points to it.
2. build.py: the pilot-lazy meta is a script-src edge (GRAPH-CONTRACT.md, test_build.py).
3. tools/explore/drone_view_statements.py and its test. Every Drone View code file at a commit must have a current
   statement from its own header: it fails on missing, stale, no purpose or work record, and reports describe flags and
   unreached files as notes. It self-builds HEAD, or reads CI's build_graph.json.
4. explore-code.yml runs the check warn-only on each deploy's own graph. It never blocks the deploy.
5. Comment-only header rewording in 4 test files. No pilot*.js/.css/.html byte changed, so first-load size is unchanged.

## Results
- `drone_view_statements: 178 Drone View files at 62b8d58fca (same commit; 2.1.0), 178 with a current statement in their own words, 0 failing (missing 0, stale 0, no purpose 0, work record 0); notes: 4 with describe flags, 4 not reached`
- Across cosmic, 307 of 568 statements change, nearly all by losing work records. I read every change outside
  periodic/: there are no regressions. Other repositories were not built locally, but the same rules apply to them in CI.
- Tests: test_describe 61 OK, test_build 39 OK, test_agentdocs 24 OK, test_visualise OK, test_drone_view_statements 3
  OK, bigbang arena/describe_bigbang/TRUSS/CADASTRE/FEEDER OK. test_PRIMER-48 fails identically on train/5-pre
  (describe.CODE_VERBS is None; not IG9's).

## Open (owners)
- Notes left, not failures:
  - describe flags on pilot-budget.js (broken English), pilot-sheet.css (identifiers), test_pilot_height.py and
    test_pilot_horizon.py (repetitive).
  - pilot-learn.js says "adopted from that chapter" once its work-record parenthesis is gone (owner R1). Rewording
    costs first-load bytes, so I left it.
  - pilot-stamp.js's header quotes a `<meta ...>` tag that the HTML-tag cleaner garbles. This happens across the whole
    estate and predates describe-4.
- Data files (patterns.json, headless/twins/*.json) have no statement by Explore Code's own rule (EXT).
- IG13: when Drone View has its own manifest, DRONE_VIEW in drone_view_statements.py should read it.
- Visualisers (addendum 44): the pilot-lazy edge shows in build_graph.json and visual/ with no change needed.
