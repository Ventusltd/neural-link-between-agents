"""FLYHERE repro: drive Drone View "Fly here" (overview Pick on map + 3D tap chip) at 390x844 touch and
1366x768 mouse, and record a timeline (flyTo calls, depart/arrive, camera per frame, focus, overlays).
Usage: python3 repro.py <theme_dir> <out_json>"""
import functools, http.server, importlib.util, json, shutil, socketserver, sys, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

THEME = Path(sys.argv[1]); OUT = Path(sys.argv[2])
CH = str(sorted(Path('/opt/pw-browsers').glob('chromium-*/chrome-linux64/chrome'))[0])


def serve():
    spec = importlib.util.spec_from_file_location('inj', THEME / 'inject.py')
    inj = importlib.util.module_from_spec(spec); spec.loader.exec_module(inj)
    tmp = Path(tempfile.mkdtemp(prefix='flyhere-'))
    vers = inj.copy_assets(tmp); inj.sync_pilot(tmp, vers)
    (tmp / 'index.html').write_text('<!doctype html><p>hub</p>'); (tmp / 'favicon.ico').write_bytes(b'')
    (tmp / 'theme' / 'play-index.json').write_text('{}')
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=str(tmp))
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), h); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{srv.server_address[1]}/pilot/index.html?offline=1', srv, tmp


INSTR = r'''(() => {
  const P = window.PILOT, T = window.__fh = { t0: performance.now(), ev: [], fr: [] };
  const now = () => Math.round(performance.now() - T.t0);
  const of = P.flyTo; P.flyTo = function (lat, lon, o) { T.ev.push({ t: now(), k: 'flyTo', lat: +lat, lon: +lon, src: o && o.source, stack: new Error().stack.split('\n').slice(2, 5).join(' | ') }); const p = of.apply(this, arguments); p.then(() => T.ev.push({ t: now(), k: 'resolve', lat: +lat }), (e) => T.ev.push({ t: now(), k: 'reject', lat: +lat, why: String(e) })); return p; };
  ['depart', 'arrive', 'tap', 'steer:cancel', 'panel'].forEach(n => P.on(n, d => T.ev.push({ t: now(), k: n, d: d && JSON.parse(JSON.stringify(d)) })));
  P.onFrame(() => { const c = P.camLL(), f = P.debug().flight; T.fr.push({ t: now(), lat: +c.lat.toFixed(6), lon: +c.lon.toFixed(6), agl: Math.round(c.agl), hdg: Math.round(c.hdg), sp: Math.round(c.speed), u: f ? +f.u.toFixed(3) : null }); if (T.fr.length > 4000) T.fr.shift(); });
  T.state = () => { const a = document.activeElement, ov = document.querySelector('.p-goto-ov'), chip = document.querySelector('.p-goto-chip');
    return { t: now(), focus: a ? (a.id ? '#' + a.id : a.tagName + '.' + a.className + '[' + (a.textContent || '').trim().slice(0, 16) + ']') : null,
      focusVisible: a ? !!(a.offsetParent || a === document.body) : null,
      ovOpen: !!(ov && !ov.hidden), chip: !!(chip && chip.offsetParent), sheet: P.openPanelName && P.openPanelName(),
      cardOff: document.body.classList.contains('p-card-off'), cardMin: document.getElementById('card').classList.contains('min'),
      cardCap: (document.querySelector('#card .cap') || {}).textContent, cardName: document.getElementById('c-name').textContent,
      flight: P.debug().flight, hash: location.hash }; };
})()'''


def run(page, touch, label):
    log = {'label': label}
    page.wait_for_function('window.PILOT && PILOT.debug && PILOT.debug().ready', timeout=30000)
    page.evaluate('PILOT._timeScale = 1')
    page.wait_for_function('!PILOT.debug().flight', timeout=30000)   # opening swoop done
    page.wait_for_timeout(300)
    page.evaluate(INSTR)
    W, H = page.viewport_size['width'], page.viewport_size['height']

    def tap(x, y):
        if touch: page.touchscreen.tap(x, y)
        else: page.mouse.click(x, y)

    def tap_el(sel):
        b = page.locator(sel).first.bounding_box(); tap(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2)

    # ---- A: tap chip on the 3D view
    cam0 = page.evaluate('PILOT.camLL()')
    tap(W * 0.5, H * 0.62)
    page.wait_for_timeout(250)
    log['A_after_ground_tap'] = page.evaluate('__fh.state()')
    tapev = page.evaluate("__fh.ev.filter(e => e.k === 'tap').slice(-1)[0]")
    log['A_tap'] = tapev
    page.wait_for_timeout(400)   # beyond the 450 ms double-tap window
    if page.locator('.p-goto-chip .p-goto-fly').count():
        tap_el('.p-goto-chip .p-goto-fly')
    page.wait_for_timeout(120)
    log['A_after_fly_click'] = page.evaluate('__fh.state()')
    page.wait_for_function('!PILOT.debug().flight', timeout=20000)
    page.wait_for_timeout(300)
    log['A_arrived'] = page.evaluate('__fh.state()')
    log['A_cam_end'] = page.evaluate('PILOT.camLL()')
    log['A_cam0'] = cam0
    log['A_events'] = page.evaluate('__fh.ev.splice(0)')
    log['A_frames'] = page.evaluate('__fh.fr.splice(0)')

    # ---- B: GO sheet -> Pick on map -> tap point -> Fly here
    opened = page.evaluate("(() => { const b = [...document.querySelectorAll('button')].find(b => /^GO$/i.test(b.textContent.trim()) && b.offsetParent); if (b) { b.focus(); return b.id || b.className; } return null; })()")
    log['B_go_button'] = opened
    if opened:
        tap_el('#p-cat-go')
    else:
        page.evaluate("PILOT.openPanel('goto')")
    page.wait_for_timeout(300)
    log['B_sheet'] = page.evaluate('__fh.state()')
    tap_el('#p-sheet [data-p-panel="goto"]')
    page.wait_for_timeout(300)
    log['B_goto_panel'] = page.evaluate('__fh.state()')
    tap_el('.p-goto-mapbtn')
    page.wait_for_timeout(300)
    log['B_ov_open'] = page.evaluate('__fh.state()')
    tap(W * 0.5 + 60, H * 0.4)
    page.wait_for_timeout(200)
    log['B_sel'] = page.evaluate("(() => { const t = document.querySelector('.p-goto-ovtxt').textContent; return t; })()")
    tap_el('.p-goto-ovfly')
    page.wait_for_timeout(120)
    log['B_after_fly_click'] = page.evaluate('__fh.state()')
    page.wait_for_function('!PILOT.debug().flight', timeout=30000)
    page.wait_for_timeout(300)
    log['B_arrived'] = page.evaluate('__fh.state()')
    log['B_cam_end'] = page.evaluate('PILOT.camLL()')
    log['B_events'] = page.evaluate('__fh.ev.splice(0)')
    log['B_frames'] = page.evaluate('__fh.fr.splice(0)')
    return log


def main():
    url, srv, tmp = serve()
    res = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CH)
        for (w, h, touch) in [(390, 844, True), (1366, 768, False)]:
            ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch, device_scale_factor=1)
            ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort())
            page = ctx.new_page(); errs = []
            page.on('pageerror', lambda e: errs.append(str(e)))
            page.on('console', lambda m: errs.append('console:' + m.text) if m.type in ('error', 'warning') else None)
            page.goto(url)
            try:
                lg = run(page, touch, f'{w}x{h}{" touch" if touch else " mouse"}')
            except Exception as e:
                import traceback; lg = {'label': f'{w}x{h}', 'error': traceback.format_exc()[-900:], 'state': page.evaluate('window.__fh && __fh.state()')}
            page.screenshot(path=str(OUT.parent / f'shot-{w}x{h}.png'))
            lg['errors'] = errs[:20]
            res.append(lg); ctx.close()
        b.close()
    srv.shutdown(); shutil.rmtree(tmp, ignore_errors=True)
    OUT.write_text(json.dumps(res, indent=1))


main()
