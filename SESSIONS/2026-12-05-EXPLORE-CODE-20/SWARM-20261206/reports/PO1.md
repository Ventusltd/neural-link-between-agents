# PO1: Explore Code without badges, streaks or other reward devices (owner addenda 38 to 40)

Branch pkg/PO1, one commit f452b16 on cosmic origin/main d2988c0 (train 4b). Nothing was pushed.

What changes, for a reader of Explore Code's own pages (index, topics, journeys, s/NNNN sections):
- The bar at the top keeps only these: the Explore Code home link, the Read/Map/Pilot/Clarity mode slot that ide.js fills
  (the contract and the pl:hud-ready event are unchanged), Random file (key r, with a plain arrow where the dice was), and
  Fly there on sections that name a coordinate system.
- Removed: badges (13), the streak, the pages and streak readout, visit and day counting, code of the day, pattern hunt
  (and the "hunts" list in play-index.json), praise toasts, the chime, "visited" marks on cards, and the pulsing dot.
- Kept as plain facts: Open the live tool and Open live chips, the topic role strips, the "About this build" fold, and
  the phone fixes that work with JS off.
- Nothing is stored. Entries an older version left under localStorage "ec-play:*" are removed on load; other keys stay.
- pilot.css: the dead .pl-toast rule (and its "badges still count" comment) is removed. Drone View loads no play layer anyway.
- tools/explore/chess is untouched and does not depend on the play layer.

Files: tools/explore/theme/{play.js, play.css, inject.py, pilot.css, README.md, test_theme.py} changed;
test_no_reward_wording.py and test_play_neutral.py are new. inject.py was a hot file under the old WP rules: the change
is confined to build_index (the hunt list dropped) and two docstrings.

Proof (summary lines from the logs):
- test_theme.py + test_no_reward_wording.py: 15 passed, 1 skipped (the skip is the optional real-build scan).
- Real build: /tmp/base/explore-code was copied, injected (2385 pages) and scanned with REWARD_SCAN_SITE: 6 passed.
- The scanner finds 56 lines in the old play.js and 19 in the old play.css.
- test_play_neutral.py (browser, brun.sh, 390x844): 1 passed. The first run failed on the test's own body click
  (html took the pointer) after every product assertion had passed; the click is now a blur.
- Chess: tools/explore/chess/test_*.py 54 passed, 2 skipped (need the real graph at its default path).
- ci-chess offline (newcode.py + chess_gate.py with a local graph): perft, board, tournament and page all PASS. Result: PASS.
- ci.sh on ca60783 (the same tree before the one-line test fix): broken 0, expected 16. "ci.sh with cvaa: GREEN".

Way back: git revert f452b16 (one commit; it touches only tools/explore/theme). Every page gets the old play.js again on
the next build. Visitors' old localStorage progress is already cleared by then and does not come back.

## Also done
- Lesson S5 (owner addendum 53, orders/GRIDATLAS-SCHOOL.md): SW/school/GA-S5.md. Finding: Drone View has no fixed
  release to go back to. explore-code.yml rebuilds the whole site from main on every push and every night (cron 41 3),
  so a revert is a new build and is never byte-identical. The lesson ends with a test outline (build the parent twice,
  then build the revert, and compare SHA-256 lists) and the shape of a pointer-based fix.
- Server restart about 23:30Z: resumed. The killed ci.sh was re-run after rebasing onto d2988c0.

## Findings
- ide.js names its section-position bar "ide-level"/"ide-xp" (the visible text is "SEC n / N", a position, not a score).
  Left as it is; renaming it is cosmetic.
  not a vaccine: a class name only, no wording a person sees.
- The reward wording guard is test_no_reward_wording.py in cosmic. It runs in ci.sh's static sweep once merged.
  vaccine filed: test_no_reward_wording (cosmic pkg/PO1 f452b16)
