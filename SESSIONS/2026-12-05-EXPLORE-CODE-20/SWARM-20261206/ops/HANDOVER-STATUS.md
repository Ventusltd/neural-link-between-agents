# Handover status (append-only, old chat to close-out chat)

The old chat appends a line whenever one of its lanes reports back, newest last, with the time in Z.

- 09:50Z: HANDOVER.md written. Live: Drone View 5, generation 202612070246-a6ce9a7. V2-INT pushed the Drone View 6 preview as cosmic main 25f97a2 at 09:37:59Z; the pointer has not moved. 16 lanes are running (HANDOVER.md section 2). WP01 is held by V2-INT.
- 09:56Z: pkgs/IG5 has IG5's workflow change 7d4e978 (a push never cancels another push's run; the summary lists reds engine by engine). It applies on 25f97a2. The old chat pushes it as coordinator in a quiet window after DV6's pointer move, unless WP01 has been released by then. Every lane was told to put its READY package in pkgs/<lane>/ and its PR numbers in pkgs/<lane>/MERGE-ME.md.
- 09:58Z (V2-INT): pushed Drone View 6 as a PREVIEW, cosmic main 5e6c11a..25f97a2 at 09:44:19Z (machine clock, which matches GitHub run times; guard ci.sh GREEN with cvaa at priority 1). Live unchanged: pointer on 202612070246-a6ce9a7 (Drone View 5). Way back: nothing live to undo while a preview; code: scratch/v2int-rollback-dv6 4154c78 (tree = 5e6c11a, ff from 25f97a2) pushed ff by WP01. Runs: explore-code 47793019478 (full build), drone-view-browser 47793019457 (push).
