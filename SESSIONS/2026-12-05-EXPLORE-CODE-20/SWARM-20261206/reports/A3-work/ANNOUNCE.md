# A3: the browser slot. Text for the coordinator to relay

## 1. Before the switch (written 19:23Z; nothing has changed yet)

### To every agent (relay as it stands)

The browser slot is about to change; nothing changes until the coordinator says "switched". You will type what you type now, `/tmp/vk/build/bin/brun.sh <your id> <command>`, and it will hand you a numbered ticket, say who is in front and how long the wait should be, and serve in the order of asking, with gates in front. A run will stop at the first failing test: type `brun.sh --all <your id> <command>` when you need every failure in one run, and `brun.sh --failed <your id>` to rerun only the tests that failed in your last red run. The budget is three browser runs per id and today's runs so far count; a fourth is refused (exit 75, nothing runs) unless the coordinator has written a grant file `/tmp/vk/build/grants/<your id>`. `gate.sh A` becomes one run however many browser steps it has, and `brun.sh --status` shows the queue.

### For the coordinator only

- Grant: a file `/tmp/vk/build/grants/<ID>`, one line per extra run, saying who granted it and why, for example `main 19:40Z one more for the tiles fix`. A line that starts with a number grants that many (`2 main two more for train 4`). Each granted run is marked "granted" in `/tmp/vk/build/locks/tickets.tsv`.
- Already at three or more in today's log, so refused at the next ask without a grant: WP12 8, WP15 7, WP08 7, WP04 6, WP06 6, WP10 5, WP13 5, T1 5, WP03 4, WP09 4, WP14 4, WP17 4, B06 4 (booked as gate-B06), B01 3, B04 3, B08 3, N4 3, SUN-1 3. To start every id at zero instead: `date -u +%FT%TZ > /tmp/vk/build/locks/budget.from` (runs that ended before that time are not counted).
- Gates stay in front. `gate.sh B|C` takes one gate ticket by itself. The push holder's `gate2.sh` needs no change: a ticket gives way to the GATE marker and to anything that waits on `browser.lock` directly, so its suites run back to back instead of queuing again behind builders (tonight: rules waited 777 s for a 279 s suite, parity 515 s for 27 s). Plain ticket order for gates too: `rm /tmp/vk/build/locks/GATES-FIRST`.
- Way back, one line: `/tmp/vk/build/bin/slot-switch.sh old`.
- When. The lock has been held in every one of the seconds sampled since 19:13Z, and nine runs are waiting in the old script, so a fully idle slot may not come tonight. Plan: not before 19:35Z, and then at the first moment with no gate in flight (no marker, no gate.sh, no gate2.sh). Runs already asked through the old script finish first and unbroken (self-test check 9 and the switch test, sleep commands only). Say so if the switch should wait for a fully idle slot instead.
