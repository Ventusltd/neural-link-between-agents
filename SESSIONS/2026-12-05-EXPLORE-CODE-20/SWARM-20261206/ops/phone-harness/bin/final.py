"""T1 second pass: journeys run to arrival, and the checks the reviewers asked for.
usage: final.py <prefix> <step,step,...>   steps: alloff dismiss goname fly tour zoom back fail
PILOT_THEME selects the tree (default: origin/main worktree)."""
import sys, time, json, math
sys.path.insert(0, '/tmp/vk/review2/T1/bin')
from drv import *
from playwright.sync_api import sync_playwright

PFX = sys.argv[1] if len(sys.argv) > 1 else 'f'
STEPS = (sys.argv[2] if len(sys.argv) > 2 else 'dismiss,goname,fly,tour').split(',')
R_KM = 6378.137

def hav(a, b, c, d):
    p1, p2 = math.radians(a), math.radians(c); dp = p2 - p1; dl = math.radians(d - b)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_KM * math.asin(math.sqrt(h))

def brg(a, b, c, d):
    p1, p2 = math.radians(a), math.radians(c); dl = math.radians(d - b)
    y = math.sin(dl) * math.cos(p2); x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360

STATE = r'''() => { const P = window.PILOT; const c = typeof P.camLL === 'function' ? P.camLL() : P.camLL;
  const on = e => { if (!e) return false; const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.height > 0 && r.width > 0 && s.display !== 'none' && s.visibility !== 'hidden' && !e.closest('[hidden]'); };
  const txt = e => (e.innerText || '').replace(/\s+/g, ' ').trim();
  const card = document.querySelector('#card'), chip = document.querySelector('.p-goto-chip'), note = document.querySelector('#note');
  return { lat: +c.lat.toFixed(5), lon: +c.lon.toFixed(5), alt: Math.round(c.alt), hdg: Math.round(c.hdg), pitch: +(+c.pitch).toFixed(2), spd: Math.round(c.speed * 3.6),
    panel: P.openPanelName ? P.openPanelName() : null, hash: location.hash,
    card: on(card) ? txt(card).slice(0, 110) : null, cardFly: on(card) ? [...card.querySelectorAll('button')].filter(b => /Fly here/.test(b.innerText)).length : 0,
    chip: on(chip) ? txt(chip).slice(0, 70) : null, note: on(note) ? txt(note).slice(0, 110) : null,
    hud: txt(document.querySelector('#b-hudx') || document.body).slice(0, 70) }; }'''

def S(pg, label=None):
    s = pg.evaluate(STATE)
    if label: print(f'  [{label}]', json.dumps(s, ensure_ascii=False))
    return s

def esc(pg, n=4):
    for _ in range(n): pg.keyboard.press('Escape'); pg.wait_for_timeout(150)

def tap(pg, sel, t=4000, wait=700):
    pg.locator(sel).first.tap(timeout=t); pg.wait_for_timeout(wait)

def sheet_text(pg, n=600):
    return pg.evaluate("(() => { const e = document.querySelector('#p-sheet'); return e ? e.innerText : '(no #p-sheet)'; })()").replace('\n', ' | ')[:n]

def top_at(pg, x, y):
    return pg.evaluate(f"(() => {{ const e = document.elementFromPoint({x}, {y}); return e ? e.tagName + '#' + e.id + '.' + (typeof e.className === 'string' ? e.className : '') : null; }})()")

def follow(pg, target=None, max_s=70, name='flight'):
    """Poll once a second until the camera has been still for two polls. Returns (seconds, final state)."""
    t0 = time.time(); still = 0; last = None; s = None
    while time.time() - t0 < max_s:
        pg.wait_for_timeout(1000); s = S(pg)
        d = hav(s['lat'], s['lon'], target[0], target[1]) if target else None
        el = time.time() - t0
        if int(el) in (1, 3, 6, 10, 15, 20, 30, 45, 60): print(f"    t+{el:4.1f}s alt {s['alt']} m  spd {s['spd']} km/h  pitch {s['pitch']}" + (f"  to target {d:.2f} km" if d is not None else '') + f"  panel {s['panel']}")
        cur = (s['lat'], s['lon'], s['alt'])
        still = still + 1 if (last == cur and s['spd'] == 0) else 0
        last = cur
        if still >= 2 and el > 3: break
    el = time.time() - t0
    print(f"    {name}: camera still after about {el - 2:.0f} s" if still >= 2 else f"    {name}: STILL MOVING after {el:.0f} s")
    return el, s

def step(name):
    def deco(f):
        def run(pg, C):
            if name not in STEPS: return
            print(f'\n######## {name}')
            try: f(pg, C)
            except Exception as e: print('STEP FAIL', name, str(e)[:500])
            try: shot(pg, f'{PFX}-{name}-end')
            except Exception as e: print('shot fail', e)
        return run
    return deco

COUNT = r"""() => { const c = document.querySelector('canvas#pv') || document.querySelector('canvas'); const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data;
  const T = { b400: [64,128,255], r275: [255,77,77], g132: [51,230,102], o66: [255,171,46] }, n = { b400: 0, r275: 0, g132: 0, o66: 0, white: 0 };
  for (let i = 0; i < d.length; i += 4) { const r = d[i], gg = d[i+1], b = d[i+2]; for (const k in T) { const t = T[k]; if (Math.abs(r-t[0]) < 40 && Math.abs(gg-t[1]) < 40 && Math.abs(b-t[2]) < 40) n[k]++; } if (r > 235 && gg > 235 && b > 235) n.white++; }
  return n; }"""

def grid_layers_panel(pg):
    tap(pg, '#p-cat-grid')
    if not pg.locator('[data-p-grid-on]:visible').count(): tap(pg, '#p-sheet button:visible >> text=/^Grid/')
    try: tap(pg, '[data-p-grid-tab="layers"]', 1500, 300)
    except Exception: pass
    return pg.locator('[data-p-grid-on]')

@step('alloff')
def alloff(pg, C):
    esc(pg); print('  pixels of each voltage colour, grid as it opens:', pg.evaluate(COUNT)); shot(pg, PFX + '-alloff-0-as-opened')
    sw = grid_layers_panel(pg); n = sw.count(); was = [(sw.nth(i).get_attribute('data-p-grid-on'), sw.nth(i).get_attribute('aria-checked')) for i in range(n)]; print('  GRID switches:', was)
    taps = 2
    for i in range(n):
        if sw.nth(i).get_attribute('aria-checked') == 'true': sw.nth(i).scroll_into_view_if_needed(); sw.nth(i).tap(); taps += 1; pg.wait_for_timeout(300)
    print('  after', taps, 'taps (GRID, Grid, then one per layer):', [(sw.nth(i).get_attribute('data-p-grid-on'), sw.nth(i).get_attribute('aria-checked')) for i in range(n)])
    esc(pg); pg.wait_for_timeout(1500); c = pg.evaluate(COUNT); shot(pg, PFX + '-alloff-1-every-grid-layer-off')
    print('  RESULT every GRID layer off, pixels still drawn in voltage colours:', c, '=> a 400 kV line is still on screen =', c['b400'] > 50)
    print('  layers the core still draws:', pg.evaluate("window.PILOT.layers ? PILOT.layers().filter(l => l.visible !== false).map(l => l.id).join(' ') : '(no PILOT.layers)'"))
    sw = grid_layers_panel(pg)
    for i in range(sw.count()):
        k = sw.nth(i).get_attribute('data-p-grid-on')
        if dict(was).get(k) == 'true' and sw.nth(i).get_attribute('aria-checked') != 'true': sw.nth(i).scroll_into_view_if_needed(); sw.nth(i).tap(); pg.wait_for_timeout(300)
    esc(pg); pg.wait_for_timeout(2500); print('  switched back on:', pg.evaluate(COUNT))

@step('back')
def back(pg, C):
    esc(pg); h0 = pg.evaluate('history.length'); tap(pg, '#p-cat-subs'); tap(pg, '#p-sheet button:visible >> text=/^Find substations/')
    print('  history.length before the sheet', h0, 'with a panel open', pg.evaluate('history.length'), '| panel', pg.evaluate('PILOT.openPanelName()'))
    pg.go_back(); pg.wait_for_timeout(1500); inapp = '/pilot/' in pg.url
    print('  RESULT phone Back with a panel open: still in the app =', inapp, '| url', pg.url[:80], '| panel', pg.evaluate("window.PILOT && PILOT.openPanelName ? PILOT.openPanelName() : '(page gone)'"))
    if not inapp: pg.go_forward(); pg.wait_for_timeout(6000); S(pg, 'after Forward')

@step('dismiss')
def dismiss(pg, C):
    X, Y = 30, 455
    print(' a) no sheet: one tap on the ground at', (X, Y), 'top element', top_at(pg, X, Y))
    s0 = S(pg, 'before'); pg.touchscreen.tap(X, Y); pg.wait_for_timeout(900); s1 = S(pg, 'after'); shot(pg, PFX + '-dismiss-a-no-sheet')
    pg.wait_for_timeout(6500); esc(pg, 2); S(pg, 'chip expired')
    print(' b) SUBS sheet open: one tap at the same point')
    tap(pg, '#p-cat-subs'); print('   top element at point:', top_at(pg, X, Y)); S(pg, 'sheet open')
    pg.touchscreen.tap(X, Y); pg.wait_for_timeout(900); s2 = S(pg, 'after dismissing tap'); shot(pg, PFX + '-dismiss-b-sheet-open-one-tap')
    print('   RESULT one tap: sheet closed =', s2['panel'] is None, '| chip raised =', bool(s2['chip']), '| card opened =', bool(s2['card']))
    pg.wait_for_timeout(6500); esc(pg, 2)
    print(' c) SUBS sheet open: two quick taps at the same point')
    tap(pg, '#p-cat-subs'); s3 = S(pg, 'sheet open'); t = time.time(); pg.touchscreen.tap(X, Y); pg.touchscreen.tap(X, Y); gap = time.time() - t
    pg.wait_for_timeout(2500); s4 = S(pg, f'2.5 s after two taps ({gap * 1000:.0f} ms for both)'); shot(pg, PFX + '-dismiss-c-sheet-open-two-taps')
    moved = hav(s3['lat'], s3['lon'], s4['lat'], s4['lon']) * 1000
    print(f"   RESULT two taps: sheet closed = {s4['panel'] is None} | camera moved {moved:.0f} m, speed {s4['spd']} km/h, alt {s3['alt']} -> {s4['alt']} m => flight started = {moved > 5 or s4['spd'] > 0}")
    follow(pg, None, 40, 'unwanted flight')
    S(pg, 'after it settles'); esc(pg, 2)

@step('goname')
def goname(pg, C):
    esc(pg); s0 = S(pg, 'before'); tap(pg, '#p-cat-go'); pg.locator('#p-sheet-q').fill('Sellindge'); tap(pg, 'button[aria-label^="Go: fly"]', wait=6000)
    s1 = S(pg, '6 s after GO with a substation name'); print('  sheet:', sheet_text(pg, 700)); shot(pg, PFX + '-goname')
    print('  RESULT camera moved', round(hav(s0['lat'], s0['lon'], s1['lat'], s1['lon']), 1), 'km; Sellindge Substation is', round(hav(s1['lat'], s1['lon'], 51.10571, 0.97221), 1), 'km away')
    follow(pg, None, 30, 'after GO')

@step('fly')
def fly(pg, C):
    T = (51.10571, 0.97221)
    esc(pg); tap(pg, '#p-cat-subs'); tap(pg, '#p-sheet button:visible >> text=/^Find substations/')
    q = pg.locator('#p-subfind-q'); q.fill('Sellindge'); q.press('Enter'); pg.wait_for_timeout(5000)
    b = pg.locator('[data-p-subfind-act="fly"]').first; bb = b.bounding_box()
    dock = pg.locator('#p-cat-go').bounding_box()
    cx, cy = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
    print(f"  first result's Fly there button at y {bb['y']:.0f}-{bb['y'] + bb['height']:.0f}; category row starts at y {dock['y']:.0f}; top element at its centre: {top_at(pg, cx, cy)}")
    row = pg.locator('.p-subfind-row').first.bounding_box(); print(f"  first result row y {row['y']:.0f}-{row['y'] + row['height']:.0f} (screen is 844 high)")
    shot(pg, PFX + '-fly-0-results'); b.scroll_into_view_if_needed(); pg.wait_for_timeout(400); shot(pg, PFX + '-fly-1-scrolled')
    s0 = S(pg, 'before Fly there'); d0 = hav(s0['lat'], s0['lon'], *T); print(f'  distance to Sellindge before: {d0:.1f} km (over 50 miles = {d0 > 80.467})')
    b.tap(timeout=4000); pg.wait_for_timeout(1000); S(pg, 'fly +1 s'); shot(pg, PFX + '-fly-2-plus1s')
    el, s = follow(pg, T, 80, 'Fly there')
    d = hav(s['lat'], s['lon'], *T); be = brg(s['lat'], s['lon'], *T); off = (be - s['hdg'] + 540) % 360 - 180
    S(pg, 'arrived'); shot(pg, PFX + '-fly-3-arrived-sheet-as-is')
    print(f"  RESULT arrival: camera {d * 1000:.0f} m from the substation, bearing to it {be:.0f} deg, heading {s['hdg']} deg (off by {off:.0f}), height {s['alt']} m, pitch {s['pitch']} rad ({math.degrees(s['pitch']):.0f} deg), sheet open = {s['panel']}")
    esc(pg); pg.wait_for_timeout(600); shot(pg, PFX + '-fly-4-arrived-sheet-closed'); S(pg, 'sheet closed')

@step('tour')
def tour(pg, C):
    esc(pg); s0 = S(pg, 'before Next'); tap(pg, '#p-cat-go'); tap(pg, '#b-next', wait=1000); S(pg, 'Next +1 s'); shot(pg, PFX + '-tour-1-next-1s')
    el, s1 = follow(pg, None, 80, 'Next'); S(pg, 'after Next'); shot(pg, PFX + '-tour-2-next-arrived')
    print(f"  RESULT Next: flew {hav(s0['lat'], s0['lon'], s1['lat'], s1['lon']):.1f} km, hash {s1['hash']}, sheet open = {s1['panel']}")
    try: tap(pg, '#b-prev', 2500, 1000); print('  Previous tapped with the sheet still open')
    except Exception as e: print('  Previous not tappable, reopening GO:', str(e)[:100]); tap(pg, '#p-cat-go'); tap(pg, '#b-prev', wait=1000)
    el, s2 = follow(pg, None, 80, 'Previous'); S(pg, 'after Previous'); esc(pg); pg.wait_for_timeout(500); shot(pg, PFX + '-tour-3-prev-arrived')
    print(f"  RESULT Previous: flew {hav(s1['lat'], s1['lon'], s2['lat'], s2['lon']):.1f} km, hash {s2['hash']}")
    # where am I after a manual hop: push the stick forward 4 s, then reload
    j = pg.evaluate("(() => { const b = document.querySelector('#joy').getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2, b.height]; })()")
    s = C.new_cdp_session(pg); pt = lambda x, y: [{'x': x, 'y': y, 'id': 1}]
    s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': pt(j[0], j[1])})
    for i in range(1, 9): s.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': pt(j[0], j[1] - j[2] * 0.45 * i / 8)}); pg.wait_for_timeout(30)
    pg.wait_for_timeout(4000); s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); s.detach()
    pg.wait_for_timeout(300); a = S(pg, 'stick released (0.3 s)'); pg.wait_for_timeout(4000); b = S(pg, 'stick released (4.3 s)')
    print(f"  RESULT stick: after release the camera moved {hav(a['lat'], a['lon'], b['lat'], b['lon']) * 1000:.0f} m in 4 s, speed {b['spd']} km/h (hover on release = {b['spd'] == 0})")
    pg.locator('#p-stick-back').tap(); pg.wait_for_timeout(200)
    cdp = C.new_cdp_session(pg); bx = pg.locator('#p-stick-back').bounding_box()
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': bx['x'] + 22, 'y': bx['y'] + 22, 'id': 1}]}); pg.wait_for_timeout(5000)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); cdp.detach(); c = S(pg, 'after holding the down arrow 5 s')
    pg.reload(wait_until='load'); pg.wait_for_timeout(8000); r = S(pg, 'after reload')
    print(f"  RESULT reload: was at {c['lat']},{c['lon']} ({c['hash']}); after reload at {r['lat']},{r['lon']}: {hav(c['lat'], c['lon'], r['lat'], r['lon']):.1f} km away")

@step('zoom')
def zoom(pg, C):
    esc(pg); s0 = S(pg, 'before'); tap(pg, '#p-cat-view'); print('  VIEW sheet:', sheet_text(pg, 500)); shot(pg, PFX + '-zoom-0-view-sheet')
    tap(pg, '#p-sheet button:visible >> text=/Whole network/', wait=1000)
    el, s1 = follow(pg, None, 60, 'Whole network'); S(pg, 'whole network'); shot(pg, PFX + '-zoom-1-whole-as-is'); esc(pg); pg.wait_for_timeout(500); shot(pg, PFX + '-zoom-2-whole-sheet-closed')
    tap(pg, '#p-cat-view'); print('  VIEW sheet now:', sheet_text(pg, 500))
    tap(pg, '#p-sheet button:visible >> text=/Back down|Whole network/', wait=1000)
    el, s2 = follow(pg, None, 60, 'Back down'); S(pg, 'back down'); esc(pg); pg.wait_for_timeout(500); shot(pg, PFX + '-zoom-3-back-down')
    print(f"  RESULT whole network and back: height {s0['alt']} -> {s1['alt']} -> {s2['alt']} m; returned {hav(s0['lat'], s0['lon'], s2['lat'], s2['lon']) * 1000:.0f} m from where I was, heading {s0['hdg']} -> {s2['hdg']}")
    # pinch out (fingers together) = zoom out on a map
    s = C.new_cdp_session(pg); P2 = lambda d: [{'x': 195 - d, 'y': 330, 'id': 1}, {'x': 195 + d, 'y': 330, 'id': 2}]
    s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': P2(140)})
    for d in range(130, 20, -10): s.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': P2(d)}); pg.wait_for_timeout(40)
    s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); s.detach(); pg.wait_for_timeout(2500); s3 = S(pg, 'after a pinch (fingers together)')
    print(f"  RESULT pinch: height {s2['alt']} -> {s3['alt']} m, heading {s2['hdg']} -> {s3['hdg']}"); shot(pg, PFX + '-zoom-4-pinch')

FAILJS = r'''() => { const rx = /could not|unavailable|failed|not be loaded|unreachable|unknown, not absent/i; const out = [];
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.height > 0 && r.width > 0 && s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > 0 && !e.closest('[hidden]'); };
  for (const e of document.querySelectorAll('body *')) { if (e.closest('#p-sheet') || e.closest('#credit')) continue;
    const own = [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(' ').trim(); if (!own || !rx.test(own) || !vis(e)) continue;
    let box = e; while (box.parentElement && box.parentElement !== document.body && !/fixed|absolute/.test(getComputedStyle(box).position)) box = box.parentElement;
    const r = box.getBoundingClientRect(); const under = new Set();
    for (let x = r.left + 4; x < r.right; x += 24) for (let y = r.top + 4; y < r.bottom; y += 12) for (const el of document.elementsFromPoint(x, y)) { if (el === box || box.contains(el) || el.contains(box) || el.tagName === 'CANVAS' || el === document.body || el === document.documentElement) continue; const rr = el.getBoundingClientRect(); if (rr.height > 0 && vis(el)) under.add(el.tagName + '#' + el.id + '.' + (typeof el.className === 'string' ? el.className.split(' ')[0] : '') + '@' + Math.round(rr.top) + '-' + Math.round(rr.bottom)); }
    out.push({ box: box.tagName + '#' + box.id + '.' + (typeof box.className === 'string' ? box.className : ''), text: own.slice(0, 120), top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right), sharesPixelsWith: [...under].slice(0, 12) }); }
  return out; }'''

def fail(p, url):
    print('\n######## fail (every grid data host refused)')
    b, C, pg, errs = phone(p, block=('grid_400kv', 'grid_275kv', 'grid_132kv', 'grid_66kv', 'grid_substations'))
    try:
        t = time.time(); pg.goto(url, wait_until='load'); first = None; a = []
        for i in range(30):
            pg.wait_for_timeout(1000); a = pg.evaluate(FAILJS)
            if a and first is None:
                first = round(time.time() - t, 1); print(f'  first failure message after {first} s'); [print('   ', json.dumps(o, ensure_ascii=False)) for o in a]; shot(pg, PFX + '-fail-1-first')
        print('  at 30 s:'); [print('   ', json.dumps(o, ensure_ascii=False)) for o in a] or print('    (no failure message on screen)'); shot(pg, PFX + '-fail-2-at-30s')
        blk = [n[0] for n in NETLOG if n[1] == 'BLOCKED']; print(f'  grid data requests refused in the first {time.time() - t:.0f} s: {len(blk)} (by file: ' + ', '.join(f"{k} {sum(1 for u in blk if k in u)}" for k in ('grid_400kv', 'grid_275kv', 'grid_132kv', 'grid_66kv', 'grid_substations')) + ')')
        hud = pg.evaluate("(() => { const r = document.querySelector('#hud').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), Math.round(r.left), Math.round(r.right)]; })()"); print('  HUD strip rect (top, bottom, left, right):', hud)
        for o in a: print(f"  RESULT box {o['box'][:30]} y {o['top']}-{o['bottom']}: covers the HUD strip = {o['top'] < hud[1] and o['bottom'] > hud[0]}")
        print('  topmost elements across the HUD strip:', pg.evaluate("[[40,26],[120,20],[195,38],[300,20],[350,26]].map(p => { const e = document.elementFromPoint(p[0], p[1]); return p + ' -> ' + (e ? e.tagName + '#' + e.id : null); })"))
        if pg.locator('#p-datafail').count():
            print('  data status:', pg.evaluate("JSON.stringify(PILOT.data.status ? (s => ({state: s.state, failures: s.failures, tried: (s.tried || []).length}))(PILOT.data.status()) : null)"))
            rb = pg.locator('.p-datafail-retry').bounding_box(); print('  Retry button', {k: round(v) for k, v in rb.items()}, 'top element at its centre:', top_at(pg, rb['x'] + rb['width'] / 2, rb['y'] + rb['height'] / 2))
        # first touch of the stick raises the flight help note: does it land on the failure box?
        r = pg.evaluate("(() => { const e = document.querySelector('#joy-rail'); if (!e) return null; const b = e.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; })()")
        if r:
            pg.touchscreen.tap(r[0], r[1]); pg.wait_for_timeout(700)
            n = pg.evaluate("(() => { const e = document.querySelector('#note'); if (!e) return null; const r = e.getBoundingClientRect(); return r.height > 0 && !e.hidden ? [Math.round(r.top), Math.round(r.bottom), Math.round(r.left), Math.round(r.right), e.innerText.slice(0, 50)] : null; })()")
            print('  help note after first stick touch (top, bottom, left, right, text):', n); a2 = pg.evaluate(FAILJS); [print('   ', json.dumps(o, ensure_ascii=False)) for o in a2]; shot(pg, PFX + '-fail-3-with-note')
            for o in a2:
                if n and o['box'].find('#note') < 0: print(f"  RESULT failure box y {o['top']}-{o['bottom']} and help note y {n[0]}-{n[1]}: overlap = {o['top'] < n[1] and o['bottom'] > n[0] and o['left'] < n[3] and o['right'] > n[2]}")
        tap(pg, '#p-cat-subs'); tap(pg, '#p-sheet button:visible >> text=/^Find substations/'); q = pg.locator('#p-subfind-q'); q.fill('Sellindge'); q.press('Enter'); pg.wait_for_timeout(5000)
        print('  Find substations with no grid data:', sheet_text(pg, 900)[-420:]); shot(pg, PFX + '-fail-4-find-without-data'); a3 = pg.evaluate(FAILJS); [print('    with sheet open:', json.dumps(o, ensure_ascii=False)) for o in a3]
    except Exception as e: print('STEP FAIL fail', str(e)[:500])
    try: shot(pg, PFX + '-fail-end')
    except Exception: pass
    b.close()

srv, tmp, url = serve()
print('theme', THEME, '| steps', STEPS)
with sync_playwright() as p:
    if any(s in STEPS for s in ('alloff', 'dismiss', 'goname', 'fly', 'tour', 'zoom', 'back')):
        b, C, pg, errs = phone(p)
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(7000); S(pg, 'open')
        for f in [alloff, dismiss, goname, fly, tour, zoom, back]: f(pg, C)
        print('\npage errors:', [e for e in errs if e[0] == 'pageerror'][:8])
        b.close()
    if 'fail' in STEPS: fail(p, url)
srv.shutdown()
