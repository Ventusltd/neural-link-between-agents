# RELEASE (COORD-INT, ex SS-8): report, 11:40Z 7 Dec

1. CVAA PR 12 re-cut: cvaa #13, https://github.com/Ventusltd/cvaa/pull/13, head c9ca48d.
   - One commit, stamped 202612071111 from date -u at 11:11:47Z.
   - #12's 22 files, byte for byte.
   - Two cvaa.json historical corrections, for ece1a27 and 1e9dd7a: main's own monotonic findings since #11.
2. Coverage (the coordinator's 11:3xZ ask): cvaa #14, https://github.com/Ventusltd/cvaa/pull/14, head 86ba655, stacked on #13.
   - inoculate's source snapshot reads 16 MiB instead of 4. Cosmic has 6.65 MiB; at 4 MiB, about 115 files went unscanned without a word.
   - Proof: at 4 MiB, main hides 3 unknown-never-zero findings, and the waiting workflow stack hides 2 more. At 16 MiB the stack equals main, line for line.
3. GitHub CI on both PRs:
   - monotonic-utc-generations passes; selftest.mjs passes; 86 vaccine files = 86 lock entries.
   - The job is still red, on trillion-loop's three diary D5 lines, which main already has.
   - The selftest workflow's expected "5 not evaluated" is stale since dc04524, also on main.
   - Both are the coordinator's call.
4. Cosmic pin package: SW/pkgs/RELEASE, patches 0001 and 0002 on pkg/L01 974c8cf, and the final guard-kit/ files.
   - Final pin 86ba655, with the baseline re-measured with the whole tree read.
   - GREEN on main 25f97a2, on main + V2-D, and on main + IG5 + V2-QA + ST-5 + DATA.
   - Install after #13 and #14 merge, before the workflow pushes.
5. Workflow patches, checked on main 25f97a2: IG5 7d4e978 (= V2-QA 0001), V2-QA 0002, ST-5 A and B, DATA 8909996, V2-S2 8b068a0.
   - All apply, both stacks parse, and no line carries schedule:, cron, a token or a secret.
   - V2-S2's patch duplicates DATA's: push only one.
6. trains/7.md: the Drone View 7 release checklist, plus the coordinator's order: pin, then IG5, then ST-5 B, then DATA, after the DV6 pointer move.

Pushes made outside Neural: the cvaa branches release/pr12-recut and release/scan-budget, and PRs #13 and #14. Nothing else.
