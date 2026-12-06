import sys, time, json; sys.path.insert(0, '/tmp/vk/review2/T1/bin')
from drv import *
from playwright.sync_api import sync_playwright
KB_TOP = 844 - 336   # iPhone 390x844 portrait: keyboard + accessory bar is about 336 px; the page is NOT resized on iOS
RECTS = r'''(sel) => [...document.querySelectorAll(sel)].map(e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return { cls: e.tagName + '.' + (typeof e.className === 'string' ? e.className : '') + '#' + e.id, txt: (e.innerText || '').replace(/\n/g, ' / ').slice(0, 70), top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right), shown: s.display !== 'none' && s.visibility !== 'hidden' && r.height > 0 && !e.closest('[hidden]') }; }).filter(o => o.shown)'''
def st(pg): return pg.evaluate("JSON.stringify({ll: typeof PILOT.camLL === 'function' ? PILOT.camLL() : PILOT.camLL, cam: PILOT.cam, panel: PILOT.openPanelName && PILOT.openPanelName(), hash: location.hash, note: (document.querySelector('#note')||{}).innerText, chip: [...document.querySelectorAll('[class*=goto-chip], [class*=goto-tap], .p-goto-fly')].filter(e => e.getBoundingClientRect().height > 0).map(e => e.className + ':' + e.innerText.slice(0, 40))})")
srv, tmp, url = serve()
with sync_playwright() as p:
    # ---- X1 keyboard vs find suggestions
    b, C, pg, errs = phone(p); pg.goto(url, wait_until='load'); pg.wait_for_timeout(6000)
    print('\n#### X1 keyboard vs suggestions (keyboard top assumed y=%d)' % KB_TOP)
    pg.locator('#p-cat-go').tap(); pg.wait_for_timeout(600); pg.locator('#p-sheet-q').tap(); pg.wait_for_timeout(400)
    print('visualViewport', pg.evaluate('JSON.stringify({h: visualViewport.height, off: visualViewport.offsetTop, focus: document.activeElement.id})'))
    pg.keyboard.type('Sell', delay=120); pg.wait_for_timeout(3500); shot(pg, 'x1-go-typed-Sell')
    q = pg.evaluate(RECTS, '#p-sheet-q'); print(' input', q)
    for o in pg.evaluate(RECTS, '[class*=sheet] li, [class*=sheet] [role=option], [class*=goto] li, [class*=sug], [role=listbox], [class*=sheet] button'): print('  ', 'COVERED' if o['bottom'] > KB_TOP else 'clear  ', o['top'], o['bottom'], o['cls'][:50], '|', o['txt'][:60])
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.locator('#p-cat-subs').tap(); pg.wait_for_timeout(500); pg.locator('.p-sheet-home button:visible', has_text='Find substations').first.tap(); pg.wait_for_timeout(700)
    inp = pg.locator('[class*=subfind] input:visible').first; inp.tap(); pg.keyboard.type('Bram', delay=120); pg.wait_for_timeout(4000); shot(pg, 'x1-subfind-typed-Bram')
    print(' subfind input', pg.evaluate(RECTS, '[class*=subfind] input'))
    for o in pg.evaluate(RECTS, '[class*=subfind] li, [class*=subfind] button, [class*=subfind] [class*=status], [class*=subfind] select'): print('  ', 'COVERED' if o['bottom'] > KB_TOP else 'clear  ', o['top'], o['bottom'], o['cls'][:50], '|', o['txt'][:60])
    pg.keyboard.press('Enter'); pg.wait_for_timeout(5000); shot(pg, 'x1-subfind-Bram-entered')
    for o in pg.evaluate(RECTS, '[class*=subfind] li, [class*=subfind] [class*=status]')[:14]: print('  after Enter:', 'COVERED' if o['bottom'] > KB_TOP else 'clear  ', o['top'], o['bottom'], '|', o['txt'][:70])
    print(' focus still in input (keyboard stays up on a phone):', pg.evaluate("document.activeElement && document.activeElement.tagName + '#' + document.activeElement.id + '.' + document.activeElement.className"))
    for _ in range(4): pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    # ---- X2 tap outside an open sheet: does it reach the map?
    print('\n#### X2 dismissing tap'); print(' closed-sheet baseline: tap map at 195,300'); s0 = st(pg); pg.touchscreen.tap(195, 300); pg.wait_for_timeout(1500); s1 = st(pg); print('  before', s0); print('  after ', s1); shot(pg, 'x2-a-tap-map-no-sheet')
    for _ in range(3): pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    pg.locator('#p-cat-grid').tap(); pg.wait_for_timeout(700); s0 = st(pg); el = pg.evaluate("(() => { const e = document.elementFromPoint(195, 200); return e.tagName + '#' + e.id + '.' + (typeof e.className === 'string' ? e.className : ''); })()"); print(' sheet open; element at 195,200 =', el)
    pg.touchscreen.tap(195, 200); pg.wait_for_timeout(1500); s1 = st(pg); print('  before', s0); print('  after ', s1); shot(pg, 'x2-b-tap-map-sheet-open')
    pg.touchscreen.tap(195, 200); pg.wait_for_timeout(1500); print('  after 2nd tap', st(pg)); shot(pg, 'x2-c-second-tap')
    print(' stick usable with sheet open?', pg.evaluate("(() => { const j = document.querySelector('#joy'); if (!j) return 'no joy'; const r = j.getBoundingClientRect(); const t = document.elementFromPoint(r.left + r.width/2, r.top + r.height/2); return 'joy rect ' + Math.round(r.top) + '-' + Math.round(r.bottom) + ' top element: ' + (t ? t.tagName + '#' + t.id + '.' + t.className : null) + ' display ' + getComputedStyle(j).display + ' vis ' + getComputedStyle(j).visibility; })()"))
    b.close()
    # ---- X3 grid failure box vs HUD at 390 px (all grid data hosts fail)
    print('\n#### X3 grid failure'); b, C, pg, errs = phone(p, block=('grid_400kv', 'grid_275kv', 'grid_132kv', 'grid_66kv', 'grid_substations')); t = time.time(); pg.goto(url, wait_until='load')
    seen = None
    for i in range(40):
        pg.wait_for_timeout(1000)
        a = pg.evaluate("(() => { const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.height > 0 && s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > 0 && !e.closest('[hidden]'); }; return [...document.querySelectorAll('#hud-alert, #note, [class*=grid-fail], [class*=grid-err], [class*=grid-status], [role=alert], [role=status]')].filter(vis).filter(e => /fail|unavailable|could not|retry|not loaded|error|timeout/i.test(e.innerText)).map(e => { const r = e.getBoundingClientRect(); return { id: e.tagName + '#' + e.id + '.' + e.className, txt: e.innerText.replace(/\\n/g, ' / ').slice(0, 200), top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right) }; }); })()")
        if a and not seen: seen = round(time.time() - t, 1); print(' first failure message after', seen, 's:', a); shot(pg, 'x3-a-first-failure')
    print(' failure elements at 40 s:', a); shot(pg, 'x3-b-failure-40s')
    hud = pg.evaluate(RECTS, '#hud, #b-hudx, #b-back, #h-tape'); print(' hud rects', [(h['cls'][:20], h['top'], h['bottom'], h['left'], h['right']) for h in hud])
    for f in a or []:
        for h in hud:
            if f['top'] < h['bottom'] and f['bottom'] > h['top'] and f['left'] < h['right'] and f['right'] > h['left']: print('  OVERLAP', f['id'][:40], (f['top'], f['bottom']), 'with', h['cls'][:20], (h['top'], h['bottom']))
    print(' topmost at HUD points:', pg.evaluate("[[40,26],[195,20],[195,38],[350,26]].map(p => { const e = document.elementFromPoint(p[0], p[1]); return p + ' -> ' + (e ? e.tagName + '#' + e.id + '.' + (typeof e.className === 'string' ? e.className : '') : null); })"))
    pg.locator('#p-cat-grid').tap(); pg.wait_for_timeout(500); pg.locator('.p-sheet-home button:visible', has_text='Grid').first.tap(); pg.wait_for_timeout(800); shot(pg, 'x3-c-grid-panel-failed')
    print(' grid panel:', pg.evaluate("(document.querySelector('.p-grid-tog')||document.body).innerText").replace('\n', ' | ')[:600]); print(' retry buttons', pg.locator('[data-p-grid-retry]:visible').count())
    print(' blocked requests', len([n for n in NETLOG if n[1] == 'BLOCKED']), sorted(set(n[0].split('/')[2] for n in NETLOG if n[1] == 'BLOCKED')))
    b.close()
srv.shutdown()
