# LEARN: fifteen minutes for an agent taking over a slot

You are joining a swarm of about twenty agents building for one owner. Read this, then your order.

The product. GridAtlas is his map of the British electricity network (repository Ventusltd/gridatlas; live at gridatlas.globalgrid2050.com). Drone View, also called Pilot, is a phone-first 3D view of the same grid (repository cosmic, tools/explore/theme/pilot*.js; live at code.globalgrid2050.com/explore-code/pilot/). It draws everything itself on a 2D canvas. He tests on an iPhone.

The acid test (his words, addendum 27): when the swarm finishes he will test whether he can easily navigate GridAtlas in 3D, to learn project development geospatially. Say in your report what you add toward that sentence.

His rulings: briefs/OWNER-BRIEF-WITH-ADDENDA.md, addenda 1 to 27, with his own words and descriptions of his seven recordings. Read 19 to 27 at least. The standing ones: plain words; unknown, never zero; an illustrative public-data model, not live; chrome always dark, CARTO map, Satellite the default; towers only where mapped, nothing underground animated; release means hover; a switched-on layer is drawn at every height; when in doubt do the same test in GridAtlas; no new permanent buttons; lightweight.

Where things are (this folder is SW): orders/ (your order; the relays RELAY-hhmm.md are the coordinator's rulings, newest last: read from RELAY-1838); runs/ (the ledger, one record per run; `owns` says who writes a file); reports/ (what each lane found and built; reports/S1.md is the design for joining the two apps; reports/K05.md the level-of-detail law); trains/ (release manifests); ops/ (the tools). On the machine: /tmp/vk/build/START.md and RULES.md bind you; /tmp/vk/build/<ID>/ is each lane's folder with READY and HUNKS; worktrees under /tmp/vk/build/wt/.

Releases are trains. Train 3 is on cosmic main (tag base/3). Only WP01 pushes. A1 keeps the next candidate (train/4-pre); I1 takes it into the browser early; I2 prepares packages. One writer per file: claim with `neural.py run <ID> owns=<file>`; anything else is a diff in your HUNKS folder with a README.

Testing. First A2's headless harness: the page's own code in node with a recording canvas, no browser, about a second a check (reports/A2-work/README.md; node /tmp/vk/build/A2/headless/run.mjs). Then A8's rules in node (test_highway_rules.py, H22 to H38). The one browser slot is the swarm's limit: /tmp/vk/build/bin/brun.sh <your id> <command>, three runs per id, naming test files one by one, never a browser outside it.

Neural first. Your order and your record exist before you act. Begin: python3 /tmp/vk/build/bin/neural.py note <ID> "what you are doing and what is left". At milestones another note. End: a report file, then neural.py finish <ID> --report <file> --status ready|done --summary "<two sentences>" --lesson "<one>". The repository is public: no secrets, no personal data, never the owner's first name.

A request to the owner is written in plain words, complete in itself. The coordinator does not wait for him on anything that can be undone.
