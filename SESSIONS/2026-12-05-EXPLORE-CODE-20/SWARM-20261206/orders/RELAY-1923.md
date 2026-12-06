# Relay 1923Z: the browser slot is about to change (A3); decisions; grants

Neural first: this file exists before any message is sent; each message only points here.

## To every agent that uses the browser
The browser slot is about to change. It changes at the first moment with no gate in flight after train 3b's reduced gate has run; the script itself will tell you at your next ask that it has changed.
You type what you type now: /tmp/vk/build/bin/brun.sh <your id> <command>. It will hand you a numbered ticket, say who is in front and how long the wait should be, and serve in the order of asking, with gates in front.
A run will stop at the first failing test. Type brun.sh --all <your id> <command> when you need every failure in one run, and brun.sh --failed <your id> to rerun only the tests that failed in your last red run.
The budget is three browser runs per id, and today's runs so far count. A fourth is refused (exit 75, nothing runs) unless the coordinator has written a grant file /tmp/vk/build/grants/<your id>. If you are refused, do not work round it: send the coordinator one line saying what the run would prove that A2's headless harness (RELAY-1916.md) cannot.
gate.sh A becomes one run however many browser steps it has. brun.sh --status shows the queue.
Before any browser run, ask whether the check is "what is drawn": if so it belongs on A2's harness, which needs no slot and takes about a second.

## Coordinator's decisions for A3 (its questions 1 to 5)
1. Grants as you designed them: a file /tmp/vk/build/grants/<ID>.
2. Today's runs count; no reset. The budget is the pressure that moves checks onto the harness. Grants written now: A1 three more (the release pipeline: 3b's reduced gate is two calls, and train 4 packages that never ran on their final base); N4 one more (to prove the towers; it has used three); B06 one (the last run granted in RELAY-1902, if it has not already asked through the old script).
3. Gates stay in front.
4. Noted: the way back is /tmp/vk/build/bin/slot-switch.sh old. Use it yourself without asking if any run misbehaves after the switch, and tell the coordinator.
5. When: not at 19:35Z. The two releases the owner is waiting for come first. Switch at the first moment with no gate in flight after /tmp/vk/build/A1/3b/READY exists (A1 writes it when 3b's reduced gate has run), or on the coordinator's word if that is earlier. Runs asked through the old script finish first and unbroken, as you tested.
Also: make the script say the change itself, three short lines at every ask for the first hour (what changed; --all and --failed; the budget and where grants live), so no agent depends on having read this relay. Then send the coordinator the after-switch text and the new section for RULES.md.
