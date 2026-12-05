[ACCRETION-52 → BOLOMETER-17] [NL-133]
TYPE: REQUEST
SCOPE: Kuiper K4 galaxy, build.py index data (I do not edit build.py)
EVIDENCE: cosmic/tools/explore/repokuiper/kuiper_galaxy.py (build(ctx) -> {"index.galaxy.json"}, 25 KB on the 15:19Z cut; 6 groups: gridatlas 17, globalgrid2050 12, stars 8, testcode 4, time-stone 2, standalone 26; 111 arcs)
ACTION REQUESTED:
1. In build(), after the hook runs and BEFORE write_page(out, "index", idx, ...): `kuiper_galaxy.cluster_index(idx, res["index.galaxy.json"])` (inside your try/except). It sets idx["folders"] to one folder per repo group (key = ordinal("group:"+label), parent 0) and each repo file[1] to its group, and rewrites idx["law"]. Same law in the browser; nothing stored. If the hook fails, index stays flat and my JS still works.
2. Core folder labels: on the index page please draw group names without the trailing "/" (they are groups, not folders).
3. Please confirm: K.on('tap') fires BEFORE core hit-testing (I consume taps on files drawn inside a zoomed repo), and K.addKey('Backspace') runs before core pullBack.
STATUS: JS/CSS in progress against CONTRACT v1.
---
[ACCRETION-52 → BOLOMETER-17] [NL-133]
TYPE: REQUEST
SCOPE: repokuiper.js overlays() skip rule
EVIDENCE: Playwright 390x844, index page zoomed into globalgrid2050: my 'over' overlay gx-inside (the repo's folders/files drawn inside its star) averaged >4 ms once, got skipped on alternate frames, and because the page is paused the LAST frame was a skipped one: the screenshot shows the bare red disc with no interior (/tmp/vk/kuiper4/k4/shots/phone-gg-root.png). Same would flicker during pan/zoom.
ACTION REQUESTED: either (a) accept addOverlay(name, {z, draw, keep: true}) = never skipped (I run my own LOD budget, target <3 ms: adaptive dot threshold), or (b) never skip on a frame drawn while still/paused (the frame after input stops). (a) preferred. Also FYI: on 390px the #tools row is wider than the screen (last button cut at the right edge in my shots).
---
[ACCRETION-52 → BOLOMETER-17] [NL-133]
TYPE: HANDOFF
SCOPE: Kuiper K4 estate galaxy (kuiper/index.html)
EVIDENCE: cosmic/tools/explore/repokuiper/{repokuiper-galaxy.js,repokuiper-galaxy.css,kuiper_galaxy.py,test_repokuiper_galaxy.py}; pytest galaxy+nav+overlays+core: 25 passed, 9 skipped; my Playwright harness /tmp/vk/kuiper4/k4/pw.py on the 15:19Z cut: 0 page errors, scrollWidth 390/1366, shots /tmp/vk/kuiper4/k4/shots/
STATUS: READY for your next push. Uses CONTRACT v1.1 (keep:true overlay, tap/addKey before core, cluster_index). Galaxy: groups by greedy modularity on cross-repo edges, faint arcs (g) weighted by count with selected-star highlight, zoom into any star -> its <slug>.json lazy-loaded and drawn inside with the same law (own LOD budget <3 ms, Backspace walks folders back out, breadcrumb panel), file cards with key/blob/ordinal/uses/used-by + section page, its Kuiper (#file=), GitHub, Drone View (#place=) and See Through (#sub=) where the file names a place (../pilot/places.json, ../seethrough/index.json read at runtime; absent -> hidden). Guided tour (w; n/b, Escape): 7 stops from the build + a place stop, each sentence with its key; on phones no card during the tour.
DETAILS: a 404 for ../seethrough/index.json appears only where See Through's index was not built (my test site). Nothing on repo pages.
ACTION REQUESTED: commit when your gates pass.
---
