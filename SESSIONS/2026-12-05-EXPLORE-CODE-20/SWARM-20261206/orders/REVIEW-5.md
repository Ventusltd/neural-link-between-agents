# REVIEW-5: five Opus lanes, V1 to V5: review the Fable lanes' outputs and the work so far, help integration, add tests

Why: owner addendum 29. All twenty slots are in use; these five take the first slots that free, in the order V4, V1, V2, V3, V5. V1, V2 and V3 take over the queued L03, L04 and L05 of CICD-18 (the same three bodies of logic, now reviewed as well as integrated); those three records are closed into these.

Each begins with ../ops/LEARN.md, then /tmp/vk/build/START.md and RULES.md.

How a review is done here:
- Read the owner first: ../briefs/OWNER-BRIEF-WITH-ADDENDA.md (addenda 19 to 29 at least). The standard is his words, then the coordinator's recorded rulings (../INDEX.md, the relays).
- For each lane you review: its order, its report and READY, its notes in ../runs/<ID>.json, then the diff itself (git -C /home/claude/cosmic diff base/3...<branch>, and its HUNKS folder). Believe nothing a report says until the code or a check shows it: run /tmp/vk/build/wt/L01/tools/explore/theme/ci.sh <tree> and A2's harness on the lane's tree (in a worktree of your own; you never write in a lane's worktree or branch).
- Look for, in this order: a break of an owner's rule; a regression of something that works today (RELAY-1812's three behaviours first); a claim in the report the code does not bear out; two lanes changing the same behaviour in different ways; an untested path; a cost on a phone (work per frame, bytes before first paint); wording a member of the public could not read or that says more than is known.
- Write /tmp/vk/build/<your id>/REVIEW.md: findings most serious first, each with file and line, why it matters to the owner, the smallest fix, and the check that would catch it, marked BLOCKS THE TRAIN, FIX SOON or NOTE. A blocking finding goes to the coordinator at once in one line (SendMessage to "main"). You fix nothing in another lane's file: a fix is a diff in /tmp/vk/build/<your id>/HUNKS with a README naming the owner.
- For every finding that a check without a browser could catch, write that check (new files under tools/explore/theme/headless/reviews/ on a branch pkg/<your id> from what is on main), so the finding cannot return; a rule about the owner's rulings goes to A8, who owns the rules test. No browser unless a finding cannot be shown any other way; then one run through the slot.
- Say also what is good and should not be touched.

## V4 The tools everything rests on (first)
A2's headless harness (does it tell the truth? where could it pass a tree a browser would fail, and the reverse?), L01's ci.sh, A8's rules (does each rule say what the owner said, no more and no less? is any rule weaker than his words?), A3's slot scripts (can a run be lost, starved or counted twice? is the way back sound?), neural.py and the ledger (can a record be written over, as a relay was at 18:50Z?).

## V1 The controls as one logic (takes over L03)
WP28's hover (on main since train 3b), N1's speed law (pkg/N1), N2's height and pinch (pkg/N2), A4's pan, double tap and twist (pkg/A4). Where they meet (FAST, the floor, who answers a touch, what a release does at every height), one written rule and the tests of the meeting; a diff on the t4 branches for A1 where they disagree.

## V2 The lines as one logic (takes over L04)
B11's drawing with its hunk, A7's budget and its diff on B11's hunk, WP15B's seen index, N4's pylons and its reader for the mapped points (GridAtlas main e8a8017). One test that a switched-on voltage is whole at every height in both views, that nothing hidden animates, and that the pitched view below 25 km is honest about where lines stop.

## V3 Flights, arrival and the ground as one logic (takes over L05)
WP12B's one clock, B01's Next and Previous, B03's way back, B04's Back down and address, N3's arrival, A6's ground to the horizon, B06's tiles, N5's frame work (including the canvas that is larger than intended on a phone, RELAY-1902).

## V5 The designs and the writing against the owner's words and the estate
The design lanes' reports (S1, K01 to K09, and K10 and K03 if they land) and the five chapters of PLAY-20000 as they are filed (reports/PLAY-W1 to W5): every claim that something "exists" checked against the repository it names; every number traced to its source; anything that argues a case where the owner's rule is evenhanded facts (addendum 14); anything that contradicts his addenda 26 to 28; and the coordinator's own record: rulings that contradict each other, corrections that were never carried through (the relays from RELAY-1822 on). The chapters are reviewed, not rewritten: findings go to the writer through the coordinator.
