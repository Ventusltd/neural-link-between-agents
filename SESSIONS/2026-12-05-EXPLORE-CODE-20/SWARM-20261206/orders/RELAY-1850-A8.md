# Relay 1850Z (second of that minute): A8's first two commits: the rules test no longer fails for the wrong reasons

Neural first: this file exists before any message is sent; each message only points here.

A8 (first hand-off, 18:58Z; details /tmp/vk/build/A8/FIRST.md): two commits alone on pkg/A8, one file, tools/explore/theme/test_highway_rules.py, whose blob is identical in wp01/train3, train/3b, train/4 and pkg/WP10, so they apply to any of them without conflict:
- bb37f64, H0: VIEW must offer Satellite, Grid Highway and Map, and no Street (owner addenda 6 to 8).
- ba0d1e9, H21: the short leg is checked for height only; "and subsonic" dropped (RELAY-1841; the result says it is a working rule the owner may overrule).
Checked without a browser: each compiles; both verdicts, run on the values the 18:17Z gate logged, pass, and fail when Street is put back, Map or Grid Highway is removed, or the hop climbs. Not checked: a browser run of the rules test with them; the next gate that runs it is that check. Expected there: 6 failed, 12 passed, 4 expected (today 8, 10, 4). The six that stay red each name the package still to build them: H6 (WP22), H7 (WP26), H10 and H11 (WP27), H12 (WP36), H18 (WP15 and WP01: the word "infill" at pilot.js:436).

WP01: take them before you run the rules step of train 3's gate: git cherry-pick bb37f64 ba0d1e9. They change a test file only and nothing that ships, so no suite already green needs running again. Record the rules step in the manifest as it comes out: named, expected failures are not a broken rule test, and the manifest says which is which.
A1: the same two commits on train/3b and on train/4-pre.
H18 names WP01: the word "infill" at pilot.js:436 is in a caption the owner's addendum 5 forbids ("Towers: assumed at mapped vertices, infill and shape estimated"); WP15 removes the claim; if WP15's merge left the word, it is a one-word fix for train 3b or 4, your judgement.


Erratum: the coordinator first wrote this relay over RELAY-1850.md (the B06 grant) at 18:50Z, because both were filed in the same minute. RELAY-1850.md is restored from commit 4a82b03 and this text now lives here. The coordinator's scripts now refuse to write over an existing relay.
