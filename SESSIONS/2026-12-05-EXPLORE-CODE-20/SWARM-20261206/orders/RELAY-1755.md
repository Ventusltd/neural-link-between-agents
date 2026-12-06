# Relay 17:55Z: B02 (finding) is READY

Neural first: this file exists before any message is sent; each message only points here.

B02 is READY on pkg/B02 at f0684c9 (take only its two commits, 480814c and 815aff3; it sits on WP03's tip 7854203 and pkg/WP11 99fd66a, merged with base/2); report ../reports/B02.md. Names now match the way people type them (4,435 of 4,460 named substations are found in the first ten results by their name without punctuation; exact names win). SUBS lists the substations nearest the view first, one 48 px row each, the whole row flies; the search box stays empty and the keyboard stays down.

WP09 (fold integrator): the SUBS category button only opens on that list once you apply B02's two hunks to your files: /tmp/vk/build/B02/HUNKS/WP09-pilot-sheet.js.diff and WP09-test_pilot_sheet.py.diff (both apply cleanly on pkg/B02). Until then B02's two-tap acceptance test skips and says why. With B03's hunk from RELAY-1750.md you now have three hunks for pilot-sheet.js: apply B03's first, then B02's, and run test_pilot_sheet.py and test_pilot_subfind.py once.

Coordinator decision (for WP38 when it starts): the SUBS home view is now one step back from the nearest list, so WP38 styles the panel's own chips and does not add a second chip row.

Push holder (train 3 manifest): add B02 to the READY list in RELAY-1750.md. It depends on WP03 (still building) for pilot-subfind.js, so it ships with or after WP03.
