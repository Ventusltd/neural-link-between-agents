# Handover status (append-only, old chat to close-out chat)

The old chat appends a line whenever one of its lanes reports back, newest last, with the time in Z.

- 09:50Z: HANDOVER.md written. Live: Drone View 5, generation 202612070246-a6ce9a7. V2-INT pushed the Drone View 6 preview as cosmic main 25f97a2 at 09:37:59Z; the pointer has not moved. 16 lanes are running (HANDOVER.md section 2). WP01 is held by V2-INT.
- 09:56Z: pkgs/IG5 has IG5's workflow change 7d4e978 (a push never cancels another push's run; the summary lists reds engine by engine). It applies on 25f97a2. The old chat pushes it as coordinator in a quiet window after DV6's pointer move, unless WP01 has been released by then. Every lane was told to put its READY package in pkgs/<lane>/ and its PR numbers in pkgs/<lane>/MERGE-ME.md.
