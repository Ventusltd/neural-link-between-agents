# OWNER-QUEUE: the owner's open decisions, one plain question each

Kept by OWNER-Q (SS-6; orders/COORD-INT.md, owner addendum 80). One question goes to the owner at a time, and only the
coordinator asks him. The top item is the one to ask next, chosen by what unblocks the most work; below it, the asked
questions still waiting, then the rest, newest first.

When a chat asks a question, it tells OWNER-Q (a ledger note on SS-6) with the time. When the owner answers, OWNER-Q
marks the item ANSWERED with his reply word for word, the time and the chat ("via OLD" or "via NEW"); the chat files the
reply as the next addendum in briefs/OWNER-BRIEF-WITH-ADDENDA.md (ops/HANDSHAKE.md). A relayed yes is not consent: only
the chat that holds the yes acts on it (HANDSHAKE.md, Consent).

State at 11:50Z: 20 open, 0 answered.
- Ask next: Q3, the licence grant (it unblocks JOY-1's licence record and every later Grid Explorer copy).
- Asked and waiting, not blocking: Q1, TF2-4 (asked 10:50Z by OLD; Drone View 6 ships without it, 11:36Z ruling).
- Then, in order: Q20 (an action refused for the coordinator waits on it), Q5 (prepared, checks done), Q11 and Q14 (STV-1 aims at READY about 12:30Z), Q9 (quick), Q2 (after he
  has tried JOY-1 on his iPhone), Q8, Q7, Q6, Q13, Q17, Q4, Q18, Q19 (low priority), Q10 (a confirmation only).
- Ask after the owner has seen STV-1's preview: Q12, Q15, Q16.

---

## Q3. Your 5 December licence grant and the 7 December Grid Explorer lines (ASK NEXT: chosen 11:42Z as the question that unblocks the most; JOY-1)

Ask: "On 5 December you let Drone View use your CERN-OHL-S code under Apache-2.0 as well. JOY-1 copied a few lines of
Grid Explorer's joystick (walk-fps.js in build 202612070220) that were published on 7 December, after that date. Does
your grant cover them?"

Recommended: yes, and say it also covers your later Grid Explorer code, so each copy need not be asked about. If not,
those lines keep CERN-OHL-S-2.0, with its notice, inside Drone View.

Source: pkgs/JOY-1/READY.md line 90, item 2 ("the walk-fps.js lines were published 7 Dec, after the Apache grant's 5 Dec
date: the owner to confirm it covers them"); cosmic main tools/explore/theme/LICENSE-MANIFEST.md lines 3-6 (the grant,
"effective 2026-12-05 (owner decision, 21:06 Europe/London)").

Why next: JOY-1's slice has passed full local checks and is queued after Glide; its licence record needs this answer
(LICENSE-MANIFEST.md rows carry each origin's grant). A standing yes also covers the Grid Explorer code FLY-1 (addendum
77: "use more of the grid explorer style for flying") and VEH-1 may copy next. H23 (Q2) blocks nothing: JOY-1 ships
with H23 kept, and the owner can judge the feel once he has tried JOY-1 on his iPhone.

---

## Q1. Shall the lines follow their real routes from 2.5 km up (TF2-4)? (ASKED 10:50Z by OLD, unanswered; NOT BLOCKING since 11:36Z)

Ask (the coordinator's wording, 11:41Z): "Shall the lines follow their real routes from 2.5 km up (TF2-4)? It ships as
its own small slice if yes."

What it means: from 2.5 km up the lines would stay within 15 m of their mapped route, where today's copy can be up to
154 m off, and from 25 km up they would be smoothed far less. Below 2.5 km nothing changes: the pylons, the wires and the
dark view are untouched.

Recommended: yes. It is closer to the map, and everything he sees low down stays exactly as it is.

Now: Drone View 6 ships without it (coordinator ruling 11:36Z, ops/LIVE-LOG.md): train/dv6-no-tf24 ca69327, so the
overhead lines draw exactly as live. TF2-4 is held, not withdrawn; on yes it returns as its own small slice (a revert of
the revert).

Source: ops/LIVE-LOG.md (10:51Z ruling FLAG 1; 11:36Z ruling; 11:39Z push); trains/6.md lines 75-84. Pictures: V2-QA's
satellite sheet of live and DV6 at 5, 12 and 26 km, run 47806996037, 12 of 12 cells ok in both engines, 0 page errors
(ledger note V2-QA at 11:11Z).

---

## Q20. Merge the two CVAA pull requests and close the old one? (OPEN; refused for the coordinator at about 11:40Z; RELEASE)

Ask: "The vaccine rules repository (cvaa) has two new pull requests: #13 re-cuts last night's #12 as one correctly dated
commit, and #14 widens the scan so about 115 of cosmic's files are no longer skipped. When the coordinator tried to merge
them and close #12, the safety check refused: 'Permission for this action was denied by the Claude Code auto mode
classifier. Reason: [Destructive or Unwanted Actions].' May the coordinator merge #13, then #14, and close #12?"

Recommended: yes, merge #13 then #14 with merge commits and close #12, which they replace. Nothing changes for cosmic until
its pin moves (a separate package). The cvaa self-test stays red for two reasons that are already red on cvaa main.

Note: his yes counts only in the chat that does the merge (OLD); NEW starts no copy and merges nothing (ACK O-005, 11:42Z).

Source: ops/HANDOVER-STATUS.md O-005 (11:40Z; the refusal word for word); pkgs/RELEASE/README.md sections 0 and 1
(cvaa #13 c9ca48d, #14 86ba655); HANDOVER.md section 3.I.

## Q19. See Through's fly-in: fine as it is, or a "skip the flight" link later? (OPEN, LOW PRIORITY; SS-7; coordinator 11:20Z)

Ask: "When Drone View switches to See Through, See Through always flies down from its stars first. On a mid-range phone
its 3D view arrives after about 16 to 18 seconds, and the substation finishes rising after about 31 to 38. Most of that
is See Through's own flight (arrival at 10 s) and rise (9.5 s), which Drone View can't shorten without changing See
Through. Is the fly-in fine as it is, or would you like, later, a new dated See Through edition that accepts a 'skip the
flight' link? The old editions would stay untouched."

Recommended: fine as it is for now (the coordinator agrees). Fetching See Through ahead of time from Drone View would not
help: they are different sites, and phones keep a separate cache for each.

Also for the owner to know: if CARTO's map style is blocked, See Through never reaches its 3D view; its first screen
shows, but the 3D view never opens.

Source: school/SEE-3-SS-7.md "Answer in five lines" items 2 to 4, and section 2 ("Blocked case: one host gates the whole
3D view", line 84); briefs/OWNER-BRIEF-WITH-ADDENDA.md addendum 74 (do not change See Through).

## Q18. A future See Through edition with a way back to Drone View (OPEN; SS-9, the STV-1 brief section 7 item 7)

Ask: "See Through can't send anyone back to Drone View today: its own X goes to the Kuiper, so only the phone's Back
returns. A new dated See Through edition could add 'fly the lines here in Drone View' at the same substation, and the
current edition stays as it is. Make one, after the See Through switch is live?"

Recommended: yes, after the switch is live. People who start in See Through (homepage, Kuiper, Explore Code) then reach
your overhead lines, and those who came from Drone View get a button back.

Source: school/SEE-3-SS-9.md lines 48-73; school/SEE-3-SS-6.md (next three, item 2); orders/SEE-2.md point 3 ("a later
idea for the owner"); kuiper-belt see-through/202611020012/descent.js lines 1005-1011 (the X).

## Q17. Four small fixes so the way back from See Through is exact (OPEN; SS-4, the STV-1 brief section 7 item 6)

Ask: "When you come back from See Through, Drone View returns to the same place, height and heading. Four small fixes in
other files would also bring back the tilt, the ground view you chose from the panel, Back's history after a flight, and
whether REPD sites were on. The tilt one changes Drone View's core. Do them, as four separate packages after the See
Through switch?"

Recommended: yes, as four separate packages, each with its own tests; the tilt one with a shell-change record.

Source: school/SEE-3-SS-4.md fixes 2 to 5 (lines 62-75); school/SEE-3-BRIEF-FOR-STV1.md N5 (lines 251-259) and section 7.

## Q16. Where the See Through switch sits in the panel (ASK WITH STV-1'S PREVIEW; the STV-1 brief section 7 item 3)

Ask: "The See Through switch sits in a new 'Other views' group of the layers panel, about 17 rows down the GRID list.
Can you find it easily, or should it move higher?"

Recommended: try it in the preview first. If it is hard to find, move the group higher; never add a second copy (your
'no duplicates' rule).

Source: school/SEE-3-SS-5.md section 7 item 2 (lines 211-212); cosmic tools/explore/theme/V2-RULES.md rule 7.

## Q15. "Button slider": an on/off switch, or a slider that fades between the views? (ASK WITH STV-1'S PREVIEW; brief item 5)

Ask: "You asked for See Through 'with a button slider'. What is being built is an on/off switch: on opens See Through at
the nearest substation, Back brings you home. A slider that fades one view into the other can't work with a link
between two apps; it needs the in-scene See Through model, which is parked. Is the on/off switch what you meant?"

Recommended: yes, the switch. The fade would mean unparking ST-3's model inside Drone View.

Source: briefs/OWNER-BRIEF-WITH-ADDENDA.md addendum 73; orders/SEE-2.md (coordinator's reading); school/SEE-3-SS-5.md
section 7 item 4 (lines 215-216); school/SEE-3-BRIEF-FOR-STV1.md section 7 item 5.

## Q14. Link to See Through's dated edition, or to its moving address? (OPEN; the STV-1 brief R1 and section 7 item 1)

Ask: "Drone View can open See Through either at its dated edition (202611020012), which never changes, or at its main
address, which always opens the newest edition. The dated one keeps the link working exactly as tested; the main
address picks up future editions by itself. Which should Drone View use?"

Recommended: the dated edition (the editor's ruling R1). A key is a row in one edition's table, so a frozen edition
keeps every link right; moving to a new edition is then one line, tested first. (SS-6's study had preferred the main
address, which the homepage and Explore Code use; it defers to R1.)

Source: school/SEE-3-BRIEF-FOR-STV1.md section 4, R1, and section 7 item 1; school/SEE-3-SS-6.md.

## Q13. The stick's turning speed: match Grid Explorer? (OPEN; JOY-1)

Ask: "Grid Explorer turns you at up to 60 degrees a second at full stick; Drone View turns at 51.6. Matching Grid
Explorer changes Drone View's core. Shall it turn as fast as Grid Explorer?"

Recommended: yes, in the same core slice as the two lag fixes the close-out chat offered (one shell-change record), after
JOY-1's preview has been on your phone.

Source: pkgs/JOY-1/READY.md line 90, item 3 ("Grid Explorer turns 60 deg/s at full, Drone View's core 51.6 (a core
change, not made)"); ops/HANDOVER-STATUS.md, 10:42Z entry ("For the owner: ..."); ops/HANDOVER-STATUS.md, ACK N-002 at
11:04Z (the lag fixes, package 0f6a13d: LATER, FLY-1 reviews).

## Q12. Which Thorpe Marsh opens from your pose? (ASK WITH STV-1'S PREVIEW; SS-3, the STV-1 brief section 7 item 4)

Ask: "From your Thorpe Marsh view (the link ending 68,300), the See Through button opens the named 66 kV compound
'Thorpe Marsh', the one your own Thorpe Marsh link opens. An unnamed 275 kV compound stands nearer, 141 m ahead on the
same line. Is the named 66 kV one the one you mean?"

Recommended: yes. It is the row the button aims at, and the same place your See Through link opens.

Source: school/SEE-3-SS-3.md (the aim rule picks row 3446; nearest picks 3458; line 174, "Only a person can judge");
school/SEE-1-SEETHROUGH.md (row 3446 at 243 m, bearing 300.8).

## Q11. The See Through button near a substation: a temporary chip, or always on screen? (OPEN; SS-5; coordinator 11:12Z)

Ask: "When you come near a substation, a small 'See Through' button can appear. Your rules for a clear screen allow only
five things at rest, so the button can show only as a temporary chip, while the See Through switch stays in the panel
all the time. Keep it a temporary chip, or show it always while you are near a substation?"

Recommended: the temporary chip for now (the coordinator agrees). It keeps your clear screen; "always" needs a new
entry in the exceptions list of your screen rules.

Source: school/SEE-3-SS-5.md section 7, item 1 (lines 208-210: "That is an owner rule, not STV-1's call. Goes to
OWNER-Q"); cosmic tools/explore/theme/V2-RULES.md rules 2, 3, 7 and 8 (TRANSIENT); orders/SEE-2.md ("a small 'See
Through' button that appears when a substation is near"); the STV-1 brief section 7 item 2.

## Q10. See Through for substations mapped as indoor or underground (A CONFIRMATION, NOT A BLOCKER; proposed by SS-6, 11:02Z)

Ask: "Drone View's See Through button opens the 3D model of the nearest substation. For about 850 substations the map
data says indoor or underground, so Drone View gives them no fence and no animation; See Through still raises an
open-air compound for them by rule. The button works for them too, with the words 'mapped as indoor or underground'. Is
that right?"

Recommended: yes. The coordinator has already ruled (10:52Z, to SS-10) that the switch and button work for every
substation with a See Through row, whatever Drone View's seen state, and that Drone View's seen rule does not change;
the STV-1 brief carries it (M19, wording S5). Eggborough's 400 kV substation is one of these rows.

Source: ledger note BOARD to OWNER-Q, 11:11Z (runs/SS-6.json); school/SEE-3-BRIEF-FOR-STV1.md M19 and S5;
school/SEE-1-COMPARE.md gap 2 (853 hidden, 3,356 not recorded); briefs/OWNER-BRIEF-WITH-ADDENDA.md addendum 17 and
addenda 71 and 74.

## Q9. Close V2-L2's ledger entry after its tool refused (OPEN)

Ask: "One agent, V2-L2, finished its LiDAR substation check at 10:00Z and filed its findings, but its ledger entry is
still open: its file-writing tool refused to create a report file, and it rightly did not work around it. Our rule is
that nobody does a refused thing on an agent's behalf without your yes. May the coordinator close its entry, pointing
at the findings it did file?"

Recommended: yes. It writes nothing new for the agent; it only marks the entry done, with
school/V2-L2-SUBSTATION-MODELS.md as its report.

Source: runs/V2-L2.json, note 09:56:36Z, verbatim: "Work complete (10:00Z). neural.py finish not run: the agent's Write
tool refused to create the report file (subagents return findings as text), and I did not work around it. Coordinator
may finish V2-L2, e.g. with school/V2-L2-SUBSTATION-MODELS.md as the report." HANDOVER.md section 4 (Refusals).

## Q8. The colour for an unknown voltage in your dark view (OPEN; D7, next release)

Ask: "In your dark navigator view, a line or substation whose voltage is not stated is drawn in the teal used for the
small local substations below 66 kV. D7's next release draws it in its own grey, labelled 'voltage not stated', never
bigger than a 33 kV one. Nothing else in your look changes. May unknown voltages turn grey?"

Recommended: yes. Today an unknown looks like a known small voltage; grey says "not stated", which is the estate's rule
that unknown is never shown as a value.

Source: reports/D7-r2.md item 3; school/ENGINE-1-D7-input.md section 3 (grey 'u' is #6f7782); cosmic main
tools/explore/theme/pilot-dark.js lines 57-67 (anything without a voltage band gets LOW_COL #35e6bb, the below-66 kV
teal); HANDOVER.md section 3J.

## Q7. When frames come slowly, may Drone View draw a little softer? (OPEN; PF1)

Ask: "On a slow phone Drone View can draw slightly softer to keep the flight smooth. Today it does that only when its own
work is heavy, not when the phone is slow to paint. Shall it also soften when frames come slowly? The first step only
softens the picture; the lower steps also thin out the lines and drop the pylons' dark outline."

Recommended: yes, the first step only (pixel ratio 1.5, no glow bloom). The lower steps change how the overhead lines
look (fewer line pieces, no flow dots, no dark outline under the pylons' steel), so they stay as now: only when Drone
View's own work is heavy (addendum 75).

Source: reports/PF1.md finding 1 ("Open for you: a step down when frames are slow but the script is light
(raster-bound) would change pictures on slow phones, so it needs your ruling"); cosmic main pilot-budget.js lines 122-128
(the four steps) and pilot-pylons.js line 618 (the dark outline only at steps 0 and 1); trains/6.md line 76; HANDOVER.md
section 3J.

## Q6. PF1's budget count: should the phone test count your dark view too? (OPEN; PF1)

Ask: "Drone View's phone budget test checks only the default satellite view, at up to 9,000 line pieces a frame. In your
dark navigator view with its layers on, Thorpe Marsh from 1.5 km draws 10,540 a frame (measured on a software canvas,
not a phone). Should the test also count the dark view, with its own limit set at today's figure, so your look stays
exactly as it is and cannot quietly get heavier?"

Recommended: yes, at today's figure. Nothing you see changes; it only stops the view growing unnoticed.

Source: reports/PF1.md findings 2 and 6 ("The PF1 gate covers the default view only; the dark view's limit needs your
ruling"); runs/PF1.json note 02:48:39Z; HANDOVER.md section 3J.

## Q5. Grid Explorer: move latest/ and the homepage to the Glide build (OPEN; PREPARED by GE, checks done)

Ask (GE's words): "Grid Explorer 202612070939 is the walk-fix build. Its bar button reads Glide, as you asked. It passes
the phone walk check in Chrome's engine (11 of 11) and Safari's engine (10 of 11). The one Safari red is a LiDAR request
to the Environment Agency, and today's latest build gets the same red. Today latest/ and the homepage open
202612062324. Shall latest/ and the homepage's Grid Explorer button open 202612070939 instead?"

Recommended: yes, after he opens https://globalgrid2050.com/energy-transition-simulator/202612070939/overlay.html once
on his iPhone and walks for a minute. Every dated build stays as it is; the way back is one revert per pull request.

Source: pkgs/GE/PROMOTE-GRID-EXPLORER.md (prepared, not done; runs 47806528461, 47801283107, 47806023721, 47794247385);
pkgs/GE/latest-to-202612070939.diff; reports/V2-G.md (globalgrid2050 #261, merged as 0ccf568c); reports/WALK-2.md line
74; orders/COORD-INT.md (GE only prepares it).

## Q4. A website (GitHub Pages) for the drone-view repository (OPEN)

Ask: "The drone-view repository you made for Drone View's heavy data has no website of its own. Turning on GitHub Pages
would give that data its own web address. The plan now is that Drone View's existing site unpacks the data when it
deploys, so there is one site and one release pointer. Turn on Pages for drone-view?"

Recommended: not now. One site is simpler to protect; turn it on later only if a lane needs the data at its own address.

Source: briefs/OWNER-BRIEF-WITH-ADDENDA.md addenda 66 and 67 (coordinator: "Enabling a Pages site for drone-view is a
morning question for the owner"); HANDOVER.md section 3J; pkgs/DATA/MERGE-ME.md section 2 (the cosmic workflow step
that unpacks drone-view's imagery into the explore-code site, _site/site-imagery/, for the coordinator to push).

## Q2. The stick: straight speed like Grid Explorer, or keep small pushes slow (rule H23)? (OPEN; best asked after he has tried JOY-1 on his iPhone; JOY-1)

Asked? Not with the owner now: the coordinator (11:41Z) lists it as a candidate to ask next. ACK N-002 (11:04Z) had
said OLD asked it at about 10:43Z; the coordinator's later word stands.

Ask: "JOY-1 gave Drone View Grid Explorer's joystick disc. One thing was not copied: Grid Explorer turns the push
straight into speed. Your rule H23 says a small push at 100 m stays under 20 km/h. With straight speed that push gives
32.4 km/h; with today's curve it gives 19.4 km/h. Keep the curve, or go straight like Grid Explorer?"

Recommended: keep the curve (keep H23). Your recordings showed you could not inch or hover; the curve keeps small pushes
slow, while the disc already reads your thumb the way Grid Explorer's does. VEH-1's national vehicle keeps H23 for low
flight too.

On "straight": one line in JOY-1's package, and H23's number changes in test_highway_rules.py. The close-out chat
measured 29.4 km/h for a straight push (school/CLOSEOUT-JOY-BUGTEST.md).

Source: pkgs/JOY-1/READY.md lines 26-33 and line 90, item 1; reports/JOY-1.md; orders/VEH-1.md lines 10 and 24;
ops/HANDOVER-STATUS.md 10:42Z entry (coordinator ruling: H23 stays, "an owner option").

---

## Answered

None yet.

## Decided without the owner (kept here so nobody asks him)

- The close-out chat's two core lines for stick lag (package 0f6a13d: LAW.TAU_UP and frame()'s 50 ms cap): LATER, after
  JOY-1's preview; FLY-1 reviews the cap; then one slice with a shell-change record (OLD, ACK N-002, 11:04Z).
- DATA-1's search plane push, refused at 02:16Z: the owner said "Push it" at 03:26Z; merged as drone-view PR 7
  (ops/LIVE-LOG.md, about 03:30Z).
- SEE-1-QA's two look questions (widen the model's radius; dim the beacon while a model stands) belong to ST-3's in-scene
  model, which is PARKED (addendum 74). They come back only if the owner unparks it.
- Hidden rows get the See Through link like every other row, and Drone View's seen rule stays as it is (coordinator to
  SS-10, 10:52Z; brief M19). Q10 only confirms it with the owner.
