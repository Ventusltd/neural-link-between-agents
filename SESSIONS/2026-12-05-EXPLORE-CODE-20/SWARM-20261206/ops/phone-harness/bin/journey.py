import sys, time, json; sys.path.insert(0, '/tmp/vk/review2/T1/bin')
from drv import *
from playwright.sync_api import sync_playwright
PFX = sys.argv[1] if len(sys.argv) > 1 else 'j'
COUNT = r'''() => { const c = document.querySelector('canvas#pv') || document.querySelector('canvas'); const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data;
  const T = { b400: [64,128,255], r275: [255,77,77], g132: [51,230,102], o66: [255,171,46] }, n = { b400: 0, r275: 0, g132: 0, o66: 0, white: 0 };
  for (let i = 0; i < d.length; i += 4) { const r = d[i], gg = d[i+1], b = d[i+2]; for (const k in T) { const t = T[k]; if (Math.abs(r-t[0]) < 40 && Math.abs(gg-t[1]) < 40 && Math.abs(b-t[2]) < 40) n[k]++; } if (r > 235 && gg > 235 && b > 235) n.white++; }
  n.w = c.width; n.h = c.height; return n; }'''
def state(pg, label):
    s = pg.evaluate('''() => { const P = window.PILOT, c = typeof P.cam === 'function' ? P.cam() : P.cam, ll = typeof P.camLL === 'function' ? P.camLL() : P.camLL; return { hash: location.hash, cam: c && JSON.stringify(c).slice(0, 200), ll: ll && JSON.stringify(ll).slice(0, 120), hud: (document.querySelector('#b-hudx')||{}).innerText, panel: P.openPanelName && P.openPanelName(), alert: (document.querySelector('#hud-alert')||{}).innerText, note: (document.querySelector('#note')||{}).innerText, card: (document.querySelector('#card')||{}).innerText } }''')
    print(f'== {label}:', json.dumps(s)[:900].replace('\\n', ' ')); return s
def sheet_text(pg, n=900): return pg.evaluate("(document.querySelector('.p-sheet, #p-sheet, [class*=p-sheet]:not(nav)')||document.body).innerText").replace('\n', ' | ')[:n]
def step(name):
    def deco(f):
        def run(pg):
            print(f'\n######## {name}')
            try: f(pg)
            except Exception as e: print('STEP FAIL', name, str(e)[:400]); 
            try: shot(pg, f'{PFX}-{name}-end')
            except Exception as e: print('shot fail', e)
        return run
    return deco
def close_all(pg):
    for _ in range(4): pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
def tap(pg, sel, t=4000): pg.locator(sel).first.tap(timeout=t); pg.wait_for_timeout(700)
def cdp_drag(c, pg, x1, y1, x2, y2, hold=1500, steps=8):
    s = c.new_cdp_session(pg); pt = lambda x, y: [{'x': x, 'y': y, 'id': 1}]
    s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': pt(x1, y1)})
    for i in range(1, steps + 1):
        s.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': pt(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps)}); pg.wait_for_timeout(30)
    pg.wait_for_timeout(hold); s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); s.detach()

@step('A-find-go')
def find_go(pg):
    tap(pg, '#p-cat-go'); pg.locator('#p-sheet-q').fill('Sellindge'); shot(pg, PFX + '-A1-typed'); show(pg, 'typed in GO')
    tap(pg, 'button[aria-label^="Find substations near"]'); pg.wait_for_timeout(5000); shot(pg, PFX + '-A2-subs-result'); show(pg, 'after SUBS'); print('sheet:', sheet_text(pg, 1500)); state(pg, 'after SUBS search')
@step('B-find-fly')
def find_fly(pg):
    before = state(pg, 'before fly')
    rows = pg.evaluate('''() => [...document.querySelectorAll('[class*=subfind] li, [class*=subfind] button')].filter(e => e.getBoundingClientRect().height > 0).slice(0, 14).map(e => e.tagName + '.' + e.className + ' ' + e.innerText.replace(/\\n/g, ' / ').slice(0, 90))'''); [print('  row', r) for r in rows]
    fly = pg.locator('button:visible', has_text='Fly here'); print('fly-here buttons visible:', fly.count())
    if fly.count() == 0:
        r = pg.locator('[class*=subfind] li button:visible, [class*=subfind] li:visible').first; r.tap(timeout=3000); pg.wait_for_timeout(1200); shot(pg, PFX + '-B1-row-tapped'); show(pg, 'row tapped'); fly = pg.locator('button:visible', has_text='Fly here'); print('fly-here now:', fly.count())
    fly.first.tap(timeout=3000); pg.wait_for_timeout(1000); shot(pg, PFX + '-B2-fly-1s'); state(pg, 'fly +1s'); pg.wait_for_timeout(7000); shot(pg, PFX + '-B3-fly-8s'); state(pg, 'fly +8s'); show(pg, 'after fly')
@step('C-grid-find')
def grid_find(pg):
    close_all(pg); tap(pg, '#p-cat-grid'); tap(pg, '.p-sheet-home button:visible >> text=/^Grid/'); shot(pg, PFX + '-C1-grid-panel'); show(pg, 'grid panel'); print('sheet:', sheet_text(pg, 1200))
    tap(pg, '[data-p-grid-tab="find"]'); tap(pg, '[data-p-grid-cls="400"]'); pg.wait_for_timeout(800); shot(pg, PFX + '-C2-grid-find'); show(pg, 'grid find 400'); print('sheet:', sheet_text(pg, 1200))
    tap(pg, '.p-grid-jump'); pg.wait_for_timeout(1500); shot(pg, PFX + '-C3-jump'); state(pg, 'after jump tap'); show(pg, 'after jump')
    f = pg.locator('[data-p-grid-fly]:visible'); print('grid fly buttons', f.count())
    if f.count(): f.first.tap(timeout=3000); pg.wait_for_timeout(8000); state(pg, 'grid fly +8s'); print('pix', pg.evaluate(COUNT))
@step('D-next-prev')
def next_prev(pg):
    close_all(pg); state(pg, 'before next'); tap(pg, '#p-cat-go'); tap(pg, '#b-next'); pg.wait_for_timeout(1000); shot(pg, PFX + '-D1-next-1s'); state(pg, 'next +1s'); show(pg, 'after next')
    pg.wait_for_timeout(9000); state(pg, 'next +10s'); shot(pg, PFX + '-D2-next-10s')
    try: tap(pg, '#b-next', 2000); print('second Next tappable without reopening GO')
    except Exception as e: print('second Next NOT tappable directly:', str(e)[:120]); tap(pg, '#p-cat-go'); tap(pg, '#b-next')
    pg.wait_for_timeout(1500); state(pg, 'next2'); tap(pg, '#b-prev'); pg.wait_for_timeout(6000); state(pg, 'prev +6s')
@step('E-zoom-out')
def zoom(pg, ):
    close_all(pg); show(pg, 'flight controls'); state(pg, 'before climb')
    r = pg.evaluate("(() => { const e = document.querySelector('#joy-rail'); const b = e.getBoundingClientRect(); return [b.left + b.width/2, b.top, b.bottom, b.width, b.height]; })()"); print('rail', r)
    x, top, bot = r[0], r[1], r[2]; mid = (top + bot) / 2
    t = time.time(); cdp_drag(C, pg, x, mid, x, top + 2, hold=10000); print('climb hold 10 s'); state(pg, 'after 10s climb'); shot(pg, PFX + '-E1-climb10'); print('pix', pg.evaluate(COUNT))
    cdp_drag(C, pg, x, mid, x, top + 2, hold=20000); state(pg, 'after 30s climb'); shot(pg, PFX + '-E2-climb30'); print('pix', pg.evaluate(COUNT))
    cdp_drag(C, pg, x, mid, x, bot - 2, hold=15000); state(pg, 'after 15s descend'); shot(pg, PFX + '-E3-descend15')
    # pinch
    s = C.new_cdp_session(pg); P2 = lambda d: [{'x': 195 - d, 'y': 400, 'id': 1}, {'x': 195 + d, 'y': 400, 'id': 2}]
    s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': P2(120)})
    for d in range(110, 20, -10): s.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': P2(d)}); pg.wait_for_timeout(40)
    s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); pg.wait_for_timeout(1500); state(pg, 'after pinch-in gesture'); shot(pg, PFX + '-E4-pinch')
@step('F-layers-off')
def layers(pg):
    close_all(pg); print('pix before', pg.evaluate(COUNT)); tap(pg, '#p-cat-grid'); tap(pg, '.p-sheet-home button:visible >> text=/^Grid/')
    try: tap(pg, '[data-p-grid-tab="layers"]', 1500)
    except Exception: pass
    sw = pg.locator('[data-p-grid-on]'); n = sw.count(); print('switches', n, [(sw.nth(i).get_attribute('data-p-grid-on'), sw.nth(i).get_attribute('aria-checked'), sw.nth(i).inner_text().replace('\n', ' / ')[:70]) for i in range(n)])
    taps = 0
    for i in range(n):
        if sw.nth(i).get_attribute('aria-checked') == 'true': sw.nth(i).scroll_into_view_if_needed(); sw.nth(i).tap(); taps += 1; pg.wait_for_timeout(300)
    print('taps to switch all off:', taps, [(sw.nth(i).get_attribute('data-p-grid-on'), sw.nth(i).get_attribute('aria-checked')) for i in range(n)]); shot(pg, PFX + '-F1-all-off-panel')
    close_all(pg); pg.wait_for_timeout(1500); print('pix all off (current spot)', pg.evaluate(COUNT)); state(pg, 'all off'); shot(pg, PFX + '-F2-all-off-here')
    print('layers', pg.evaluate("(window.PILOT.layers ? window.PILOT.layers() : []).map(l => l.id + ':' + (l.visible !== false)).join(' ')") if pg.evaluate("!!window.PILOT.layers") else 'no PILOT.layers()')
    pg.evaluate("window.PILOT.flyToPlace && window.PILOT.flyToPlace(0)"); pg.wait_for_timeout(9000); print('pix all off (place 0 London)', pg.evaluate(COUNT)); state(pg, 'all off at place 0'); shot(pg, PFX + '-F3-all-off-london')
    pg.reload(wait_until='load'); pg.wait_for_timeout(9000); print('pix after reload', pg.evaluate(COUNT)); state(pg, 'after reload'); shot(pg, PFX + '-F4-reload')
    tap(pg, '#p-cat-grid'); tap(pg, '.p-sheet-home button:visible >> text=/^Grid/'); sw = pg.locator('[data-p-grid-on]'); print('switches after reload', [(sw.nth(i).get_attribute('data-p-grid-on'), sw.nth(i).get_attribute('aria-checked')) for i in range(sw.count())])
    for i in range(sw.count()):
        if sw.nth(i).get_attribute('aria-checked') != 'true': sw.nth(i).scroll_into_view_if_needed(); sw.nth(i).tap(); pg.wait_for_timeout(300)
    close_all(pg); pg.wait_for_timeout(6000); print('pix all back on', pg.evaluate(COUNT)); shot(pg, PFX + '-F5-all-on')
@step('G-back')
def back(pg):
    close_all(pg); h0 = pg.evaluate('history.length'); u0 = pg.url; tap(pg, '#p-cat-subs'); tap(pg, '.p-sheet-home button:visible >> text=/^Find substations/'); show(pg, 'subfind panel'); shot(pg, PFX + '-G1-subfind'); print('sheet:', sheet_text(pg, 900))
    bk = pg.locator('.p-sheet-back:visible'); print('sheet back visible', bk.count(), 'history', h0, pg.evaluate('history.length'))
    pg.go_back(); pg.wait_for_timeout(1500); print('after browser back: url', pg.url[:120], 'panel', pg.evaluate("window.PILOT && PILOT.openPanelName && PILOT.openPanelName()"), 'title', pg.title()); shot(pg, PFX + '-G2-browser-back')
    if '/pilot/' not in pg.url: pg.go_forward(); pg.wait_for_timeout(3000); state(pg, 'after forward (state kept?)')

srv, tmp, url = serve()
with sync_playwright() as p:
    b, C, pg, errs = phone(p)
    pg.goto(url, wait_until='load'); pg.wait_for_timeout(7000); state(pg, 'open'); print('pix open', pg.evaluate(COUNT))
    for f in [find_go, find_fly, grid_find, next_prev, zoom, layers, back]: f(pg)
    print('\nERRS', len(errs)); [print(' ', e) for e in errs if 'ERR_FAILED' not in e[1]][:30]
    print('NET fails', [n[0][:110] for n in NETLOG if n[1] in (0, 'BLOCKED') or (isinstance(n[1], int) and n[1] >= 400)][:25])
    b.close()
srv.shutdown()
