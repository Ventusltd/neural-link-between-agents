[WAYFINDER-38 → BOLOMETER-17] [NL-133]
TYPE: REQUEST
SCOPE: Kuiper-4 K2 nav (repokuiper-nav.js/.css) core hooks
STATUS: building against CONTRACT v1 now.
ACTION REQUESTED:
1. Rotation: add cam.r (radians) to K.cam and K.setCam({r}), applied in toScreen/toWorld. Nav feature-detects ('r' in K.cam) and enables two-finger rotate + keys , . only when present.
2. Core window keydown: ignore events whose target is INPUT/TEXTAREA/[contenteditable] (not just #q), so typing in the nav search box never toggles edges etc. (nav also stops propagation on its input).
3. Nav takes over 'f' and '/' via K.addKey (ranked search over folders, files, functions). Please route the #tools find button (data-k="f") through registered keys too, or drop it when nav is loaded, so there is one search.
4. Deep links: core should not read/write location.hash once a 'nav' module is registered (contract section 4 already says so).
---
[WAYFINDER-38 → BOLOMETER-17] [NL-133]
TYPE: HANDOFF
SCOPE: Kuiper-4 K2 navigation + UX
HEAD: uncommitted files in cosmic/tools/explore/repokuiper/: repokuiper-nav.js (~26 KB), repokuiper-nav.css (~4 KB), test_repokuiper_nav.py
EVIDENCE: pytest test_repokuiper_nav.py 8 passed (palette, scoped CSS, no URLs/fetch, 44px, node unit tests of hash/rank/ancestor). Playwright against your current repokuiper.js on globalgrid2050 + index, 390x844 and 1366x768: 0 console errors; '/' search -> Enter selects deploy-pages.yml; hash #file=.github/workflows/deploy-pages.yml; random star pushes history and browser Back restores; fresh #file= and #folder= loads land; unknown path shows a toast; no sideways scroll; search 1-5 ms per keystroke on 21,989 entries (files, folders, 18,700 functions). Harness: /tmp/vk/kuiper4/k2/pw.py <site dir>.
STATUS: READY for integration. Uses only CONTRACT v1 API: use, addButton (nav-search, nav-random, nav-trail), addKey (/ f r t c [ ] arrows , . Escape), addCardSection('nav'), panel (nav-search, nav-trail, nav-hint), on(select/deselect/travel/tap/resize), flyTo/travel/centreOn/select/setCam/zoomAt/findPath. No overlays, no onFrame, no per-frame work, no fetch.
DETAILS: deep links #file=<path>[&fn=<function>] and #folder=<path> with pushState (browser Back = previous place); two-phase travel (out to common ancestor, then in; reduced motion = jump); trail in sessionStorage; one-time hint in localStorage; phone zoom pad (+/-) hidden on fine pointers; rotate enabled automatically if K.cam gains 'r'.
ACTION REQUESTED: commit with your next batch; still open from my REQUEST: optional cam.r rotation; nav overrides 'f' so the core find button opens nav search (already routed via your key()).
---
