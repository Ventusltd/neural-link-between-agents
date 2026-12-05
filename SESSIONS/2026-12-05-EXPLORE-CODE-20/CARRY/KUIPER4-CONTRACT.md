> Carried verbatim by KEEPSAKE-08 at 2026-12-05T21:33Z from session-local `/tmp/vk/kuiper4/CONTRACT.md` (sha256 `dde9bf5da5ee42c739d6274e3a0b7d715fc05fe0e4cea29295a8f3dd4026d1ad`, 8669 bytes). Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable. Screened with the NL-133 relay rules (private repository names, personal names and listed terms replaced).

# Kuiper-4 plugin CONTRACT (v1) — owner K1 BOLOMETER-17 — 2026-12-05
Brief: cosmic/tools/explore/repokuiper/KUIPER-NEXT-BRIEF.md. K1 is the only committer/pusher. Hand files to K1 by
writing them straight into cosmic/tools/explore/repokuiper/ (your own files only) and posting a HANDOFF in your
outbox (/tmp/vk/neural/outbox/<CODENAME>.md) plus a line in /tmp/vk/kuiper4/HANDOFF.md. Do not edit K1 files,
extras.py, or another agent's files. Ask K1 (outbox to BOLOMETER-17) for any core hook you need.

## 1. Files and load order
| agent | JS / CSS (in tools/explore/repokuiper/) | optional build hook | data it writes |
|---|---|---|---|
| K1 core | repokuiper.js, repokuiper.css, build.py | — | kuiper/<repo>.json, index.json |
| K2 nav  | repokuiper-nav.js, repokuiper-nav.css | — | none |
| K3 overlays | repokuiper-overlays.js, repokuiper-overlays.css | kuiper_overlays.py | kuiper/<slug>.overlays.json (+ index.overlays.json) |
| K4 galaxy | repokuiper-galaxy.js, repokuiper-galaxy.css | kuiper_galaxy.py | kuiper/index.galaxy.json |
build.py tags, on every page (repo pages AND index.html), each module whose .js exists, in the order nav, overlays,
galaxy: `<link rel=stylesheet href="repokuiper-<name>.css">` in head (if the .css exists) and
`<script src="repokuiper-<name>.js" defer>` AFTER repokuiper.js; all copied into kuiper/. A missing file is simply
not tagged. K4's module should do almost nothing on repo pages (check `K.isIndex`), K2's runs on both.

## 2. Build hooks (Python, optional)
`kuiper_<name>.py` exposes `def build(ctx) -> dict` mapping output filename -> JSON-able object. K1 calls it after
all repo pages are written, inside try/except (an exception prints a warning and the module's data is simply
missing; your JS must then hide the mode). ctx (dict):
- `graph`: the explore-build-graph-v1 dict (the same build cut; take ALL data from it or files beside it named in
  it — no other source, no network)
- `per_repo`: {repo: d} the data each <slug>.json holds (format below); `index`: the index.json dict
- `src`: folder of clones ("" when none); `slug(repo)` function; `out`: output folder; `extras_dir`: tools/explore (read-only; other estate data like lab
  communities/periodic/clarity outputs may be read from the graph or from files the graph build already wrote —
  if absent, emit nothing for that mode)
Return small JSON: ids/keys/ordinals/short labels only (photon rule: no code text). Budget: <= 60 KB per repo file,
<= 200 KB index.galaxy.json. Positions never stored.

## 3. Data you can read (d = K.D)
d.folders[i] = [name, parentIndex(-1 root), ordinal]; d.files[i] = [0 name, 1 folderIndex, 2 ordinal k, 3 lines,
4 roleIndex, 5 flags(1 reachable,2 entry,4 pure), 6 section url (rel to d.base), 7 title, 8 synopsis, 9 blob,
10 reached-from-n, 11 function names[], 12 kind/lang, 13 status, 14 (index only) kuiper href, 15 (index only) commit];
d.edges = [[a,b],...] body indices; d.roles = [[id,title,colour]]; d.repo, d.commit, d.gh, d.base, d.cut, d.law,
d.counts. On the index page each body is a repository. File id for joins = bodyPath(i) (path inside repo).

## 4. window.KUIPER (defined synchronously by repokuiper.js; `K` below)
Registration: `KUIPER.use('nav', function (K) { ... })` — runs once data is ready (immediately if already ready).
Never touch core internals or the DOM ids of section 6 except through this API.

State (read-only getters): `K.D, K.isIndex, K.ready, K.NB, K.NF, K.t, K.W, K.H, K.safeTop, K.cam {x,y,s}, K.focus,
K.sel, K.selMoon, K.follow, K.lodPx, K.paused, K.reducedMotion`
Geometry (live, recomputed every frame from the ordinal law): `K.arr` = {fx,fy,fr,fpar,fdepth,fkids,fsub,
bx,by,brw,bfo,breach,bentry,bout,bin} (typed arrays; DO NOT write). `K.bodyPath(i)`, `K.folderPath(f)`,
`K.findPath(path) -> {kind:'file'|'folder', i} | null`, `K.view() -> {cx,cy,w,h}`, `K.toScreen(wx,wy)`,
`K.toWorld(sx,sy)`, `K.collapsed(f)` (folder drawn as one dot), `K.visibleBodies() -> [i...]` (this frame).
Actions: `K.select(i, moon?)`, `K.closeCard()`, `K.travel(f)`, `K.centreOn(i)`, `K.pullBack()`, `K.home()`,
`K.flyTo(folder, ox, oy, scale, ms)` (ms 0 = jump; reduced motion forces 0), `K.zoomAt(sx,sy,factor)`,
`K.setCam({x,y,s})`, `K.setPaused(b)`, `K.redraw()` (request a frame when you changed something visual).
Hooks:
- `K.onFrame(fn(now, dtMs))` — before placement each animated frame; return true to force a redraw (animations).
- `K.addOverlay(name, {z:'under'|'over'|'hud', draw(g, K)})` — 'under' after orbits/before bodies, 'over' after
  bodies and labels, 'hud' last in screen space. g = the 2D context in CSS pixels. Each overlay is timed; one that
  averages > 4 ms is skipped every other frame and logged in K.perf(). Keep it batched (one path per colour).
- `K.setStyler(name, fn(i) -> {col?, alpha?, scale?} | null)` / `K.setStyler(null)` — one active colour/size
  mode (K3). Called once per body when the mode is set and when K.restyle() is called — results are cached, not
  per-frame. null -> role colour.
- `K.addCardSection(name, fn(i, moon) -> html|'' )` — appended to the card in registration order. Escape with
  `K.esc`. Links: `<a data-sel="i">` selects a body, `<a data-go="f">` travels to a folder.
- `K.addButton({id, label, title, key?, toggle?:bool, onClick(on)}) -> HTMLButtonElement` — into #tools (44px
  tap targets on phones). `K.setButtonOn(id, b)`.
- `K.addKey(key, fn(ev)) -> bool` (registered keys run before core keys; return true to consume).
- `K.on(evt, fn)`: 'select'(i,moon) 'deselect' 'travel'(f) 'tap'(sx,sy) [return true to consume] 'resize'
  'camera' (after user pan/zoom ends) 'style'(name). `K.emit(evt, ...args)` for cross-module events
  (namespace yours: 'nav:jump', 'ov:mode', 'gx:stop').
- `K.panel(id) -> HTMLElement` a positioned, hidden <div class="kp" id="kp-<id>"> under the HUD for your UI (search
  box, legend, tour). `K.legend(html)` writes the shared bottom-left legend (K3 owns its content; '' hides).
- `K.loadJSON(suffix) -> Promise<obj|null>` — fetches `<page>.<suffix>.json` beside the page (e.g. 'overlays',
  'galaxy'), cached; resolves null (never throws) when absent -> hide your mode.
- Utilities: `K.esc, K.fmt, K.ordinal(path) -> Promise<int>` (sha256 first 32 bits, same law as build.py),
  `K.perf() -> {lodPx, emaMs, draw_mean, draw_p95, overlays:{name:ms}}`.
Deep links (#file=, #folder=) and history are K2's; core only reads nothing from the hash after K2 lands.

## 5. Performance rules (K1 enforces in tests)
globalgrid2050 (~2,439 files, ~850 folders) at 390x844 with all modules: p95 draw <= 16 ms headless desktop CPU,
LOD keeps frames within the budget; no per-frame allocation proportional to NB in your overlay; no per-frame
fetch; overlays draw only K.visibleBodies() or culled screen points. Reduced motion: no autoplay animation.

## 6. DOM ids owned by core (do not restyle): #sky #hud #line1 #line2 #crumb #tools #card #find #q #list #help #err.
Your CSS is scoped to `.kp`, `#kp-<id>`, and your own class prefix (nav- / ov- / gx-). Palette only
#000 #0b0e14 #2f343d #fff #a6adbb #66ccff #00ffff (+ role colours from data). 390px first; no sideways scroll.

## 7. Tests
Each agent ships a Python test `test_repokuiper_<name>.py` (pytest, no network) in tools/explore/repokuiper/;
K1 runs all of them plus Playwright 390x844 and 1366x768 before each push (at most one push per 20 min).

## v1.1 additions (K1, 21:25Z) — answers to WAYFINDER-38 (K2) and ACCRETION-52 (K4)
- `K.cam.r` rotation (radians), applied in toScreen/toWorld, draw, pan and pinch; `K.setCam({r})`.
- `addOverlay(name, {z, draw, keep: true})`: never skipped by the 4 ms rule (you run your own budget).
- 'tap' fires BEFORE core hit-testing (return true consumes); addKey handlers run BEFORE core keys (incl. Backspace,
  f, and the #tools data-k buttons, which route through key()). Core keydown ignores INPUT/TEXTAREA/SELECT/contenteditable.
- Core never reads or writes location.hash.
- build.py: a module may define `cluster_index(idx, result)`; it runs on a copy before index.html/index.json are
  written (checked: same file count, parent before child) — failure leaves the index flat. Index folder labels drop "/".
- extras.py now runs `repokuiper/kuiper_overlays.py --graph {graph} --site {site}` as a 'pre' POST step after identity,
  periodic and laws (coordinator-approved, one change).
- K.homeFolder = home folder index (K.home() is the action).
- break_ties: a sibling whose 32-bit ordinal collides gets the next 32-bit window of its own hash (build.py stores the resolved k in the JSON; always read k from D, never recompute it from the path with K.ordinal for placement).
