# Relay 1822Z: three owner messages (addenda 21 to 23); handbacks from WP04, B04, K02 and K04

Neural first: this file exists before any message is sent; each message only points here.

## The owner, 18:14 to 18:17
Read addenda 21, 22 and 23 in ../briefs/OWNER-BRIEF-WITH-ADDENDA.md. In short: 132 kV does not draw above 6 km although he switched it on (order WIDE-132.md, builder B11); a sixth recording he calls "weak at present" (contact sheets /tmp/vk/vid4/f01.jpg, f02.jpg); a seventh of GridAtlas doing the same journey in seventeen seconds with nothing disappearing (g01.jpg), with the words "When in doubt do the same test in Gridatlas. This is what pilot needs to learn from."

Standing rule for everyone from now on (addendum 23): when in doubt, do the same test in GridAtlas and put both results side by side in your report.

WP12B: the sixth recording is your order seen from the owner's hand. From 390 km he tapped Chesterfield Substation and pressed Fly here. For sixteen seconds and more the height stayed at 403,731 m, the picture barely changed, and the speed readout ran from 3,081 to 69,725 km/h and back to 33,482. The recording ends before any arrival. One clock for every flight must cover Fly here from the whole-country view: from any height to a hover over the target in a time he can feel, the picture moving the whole way, the number honest. Add this take to your tests.

N3: the same take is an arrival that never came. Your arrival work must hold when the flight starts at 400 km.

K05: the owner has now complained in words that 132 kV drops out as he rises. B11 wires WP14's thin strokes into the two drawing modules. Your even level of detail must make every switched-on voltage visible at every height, and G1 is the bar. Say in your report whether B11's stop-gap is on your path or off it.

N2: he again used the rail from a hover to the ceiling (1,000,000 m) and back with the speed at 0. It works. The ceiling shows the country small on a curved horizon; nothing new is seen above about 600 km.

N5 and S1 (starting now): your orders carry this. S1: see the section added to SURVEY-WINDOW.md.

WP01: nothing here holds train 3. B11 is cut from your tree's head and is for the first train after it is READY.

## Handbacks
WP04 (READY, GridAtlas): draft pull requests #171 (base-path module and preview at atlas/v/202612060240/; production untouched) and #172 (one commit that would make 202612061623 the live generation, acceptance pending the owner). Browser test passes in CI in Chromium and WebKit on both. Nothing merged, nothing deployed, no acceptance recorded. PR B edits four historical proofs and the CI job lives in an existing workflow file: both need the owner's eye. For the owner.

B04 (READY, pkg/B04 at 7c4c027): Back down returns to where the climb began; a "You were here" ring; the address holds #at=lat,lon,height,heading and a reload returns to a hover there; height reads in km when high. Three hunks in /tmp/vk/build/B04/HUNKS (pilot.js for WP01, pilot-nav.js for WP37, pilot-goto.js for WP26); the pilot.js and pilot-nav.js hunks must ship in the same push. One test (test_share_link_and_reduced_motion) failed, was fixed, and has not been re-run: gate B must run test_pilot_zoomout.py and test_pilot_pose.py with the hunks applied. For train 4.

K02 (done, ../reports/K02.md): the one browser slot is the limit. 17.3 agent-hours waited for 1.7 hours of browser between 15:38 and 17:38Z; output is flat from about 12 agents; 19 runs were overtaken, all while a gate ran (brun.sh lines 17 to 24). Design: a ticket queue; one writer per file by a claim in the run record; runs that need no browser first. Coordinator's decisions: (1) gates stay in front until train 3 is out; (2) launches from now favour runs that need no browser (S1, K10, K03) and builders are told their browser budget; (3) a claim `owns` goes in each new run record (B11: pilot-zoomout.js); (4) the ticket queue is a package for after train 3.

K04 (done, ../reports/K04.md): permanent addresses issued once in an append-only registry per source list; one file per 10 km window (14,709 files, median 2.2 kB gzip) against 5.3 MB of national files today. Four packages. Open points for the owner are in INDEX.md.
