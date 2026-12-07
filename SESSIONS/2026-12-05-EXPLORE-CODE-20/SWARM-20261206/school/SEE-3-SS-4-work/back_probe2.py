#!/usr/bin/env python3
"""SS-4 back probe (study only, SEE-3). Drone View from a local build of cosmic 25f97a2 -> a local stand-in See Through
page in the same tab -> back. Reads the pose and state before and after, in Chromium with the back-forward cache off
(Playwright's default, --disable-back-forward-cache: the "page was evicted" case) and on (that flag removed), then tries
WebKit. Writes one JSON file. Usage: back_probe.py <theme dir> <out.json>"""
import functools, http.server, importlib.util, json, math, shutil, socketserver, sys, tempfile, threading, time, traceback
from pathlib import Path

THEME = Path(sys.argv[1]).resolve()        # unpatched theme (cosmic 25f97a2)
FIX = Path(sys.argv[3]).resolve()          # scratch copy with SS-4's candidate fixes
OUT = Path(sys.argv[2])
CH = next((str(c) for c in sorted(Path('/opt/pw-browsers').glob('chromium-*/chrome-linux64/chrome'))), None)


def build_site(theme):
    spec = importlib.util.spec_from_file_location('inject_ss4_' + theme.parent.parent.parent.name, theme / 'inject.py')
    inj = importlib.util.module_from_spec(spec); spec.loader.exec_module(inj)
    tmp = Path(tempfile.mkdtemp(prefix='ss4-site-'))
    vers = inj.copy_assets(tmp); inj.sync_pilot(tmp, vers)
    (tmp / 'index.html').write_text('<!doctype html><title>Explore Code</title><p>hub</p>')
    (tmp / 'favicon.ico').write_bytes(b'')
    (tmp / 'theme' / 'play-index.json').write_text('{}')
    st = Path(tempfile.mkdtemp(prefix='ss4-st-'))
    d = st / 'kuiper-belt' / 'see-through'; d.mkdir(parents=True)
    # stand-in: like See Through's link reader, it settles the address with replaceState (no new entry of its own)
    (d / 'index.html').write_text(
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        '<title>See Through (stand-in)</title><h1>See Through stand-in</h1><p id="h"></p>'
        '<script>document.getElementById("h").textContent = location.hash;'
        'setTimeout(function () { history.replaceState(null, "", location.pathname + location.hash); }, 300);</script>')
    (st / 'favicon.ico').write_bytes(b'')
    return tmp, st


def serve(root):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(root)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


LIFE = '''(() => { const L = (window.__life = []);
  addEventListener('pageshow', e => L.push(['pageshow', e.persisted, Math.round(performance.now())]));
  addEventListener('pagehide', e => L.push(['pagehide', e.persisted, Math.round(performance.now())]));
  document.addEventListener('visibilitychange', () => L.push(['vis', document.visibilityState, Math.round(performance.now())]));
})();'''

STATE = '''(() => { const c = PILOT.camLL(), lp = PILOT.layersPanel, cat = lp ? lp.catalogue() : null, st = {};
  if (cat) { (cat.grounds || []).forEach(e => st['g:' + e.id] = e.state); (cat.layers || []).forEach(e => st[e.id] = e.state); }
  const ls = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (/^(p-|pilot\\.)/.test(k)) ls[k] = localStorage.getItem(k); }
  const nav = performance.getEntriesByType('navigation')[0] || {};
  let nrr = null; try { nrr = nav.notRestoredReasons ? JSON.parse(JSON.stringify(nav.notRestoredReasons)) : null; } catch (e) { nrr = String(e); }
  return { lat: c.lat, lon: c.lon, agl: c.agl, hdg: c.hdg, pitch: c.pitch, speed: c.speed, href: location.href,
    hlen: history.length, hstate: history.state, panel: PILOT.openPanelName ? PILOT.openPanelName() : null,
    hudx: document.body.classList.contains('p-hudx'), cardOff: document.body.classList.contains('p-card-off'),
    posHist: PILOT.posHistory ? PILOT.posHistory.list().length : null, backState: PILOT.posHistory ? PILOT.posHistory._state() : null,
    canBack: PILOT.posHistory ? PILOT.posHistory.canBack() : null, view: PILOT.hash ? PILOT.hash('view') : null,
    layers: st, ls: ls, mark: window.__ss4mark || null, life: window.__life || null,
    after: sessionStorage.getItem('ss4-after'), navType: nav.type || null, nrr: nrr, ready: !!PILOT.debug().ready }; })()'''


def m_between(a, b):
    x = (b['lon'] - a['lon']) * math.cos(math.radians((a['lat'] + b['lat']) / 2)) * 111320
    return round(math.hypot(x, (b['lat'] - a['lat']) * 111320), 1)


def ang(a, b):
    return round(abs((a - b + 540) % 360 - 180), 2)


def scenario(p, label, base, st_url, bfcache, host_rules, sheet=True, fly=True, flipit=True):
    r = {'label': label, 'bfcache_flag_removed': bfcache, 'sheet': sheet, 'fly': fly, 'flips_on': flipit, 'steps': []}
    kw = {'executable_path': CH} if CH else {}
    kw['args'] = [host_rules]
    if bfcache:
        kw['ignore_default_args'] = ['--disable-back-forward-cache']
    b = p.chromium.launch(**kw)
    r['browser'] = b.version
    try:
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=1)
        ctx.add_init_script(LIFE)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        cdp_events = []
        try:
            cdp = ctx.new_cdp_session(pg); cdp.send('Page.enable')
            cdp.on('Page.backForwardCacheNotUsed', lambda e: cdp_events.append(e))
        except Exception as e:
            r['cdp_error'] = str(e)[:300]
        start = base + '?offline=1#at=51.44470,0.70900,180,75'
        pg.goto(base.replace('/pilot/index.html', '/index.html'))   # a page before Drone View: where leaving goes
        pg.goto(start)
        pg.wait_for_function('window.PILOT && PILOT.debug && PILOT.debug().ready && !PILOT.debug().flight', timeout=30000)
        pg.wait_for_function('!!(window.PILOT && PILOT.layersPanel && PILOT.posHistory && PILOT.sheet)', timeout=20000)
        pg.wait_for_timeout(400)
        r['steps'].append(['loaded', pg.evaluate(STATE)])
        pg.keyboard.press('Shift')                    # a keydown: pilot-back's "acted"
        if fly:
            pg.evaluate('PILOT.flyTo(51.4600, 0.7300, { alt: 300, dist: 0, hdg: 40, pitch: -0.5, instant: true, beacon: false, source: "test" })')
        pg.wait_for_timeout(1600)                     # still for more than 1 s: the pose is written
        if sheet:
            pg.evaluate('PILOT.sheet.open("grid")')   # the GRID sheet, where TF15's rows (and STV-1's switch row) live
        pg.wait_for_timeout(400)
        flips = {} if not flipit else pg.evaluate('''(() => { const lp = PILOT.layersPanel, cat = lp.catalogue(), done = {};
          (cat.layers || []).forEach(e => { if (e.state === 'on' || e.state === 'off') { try { done[e.id] = [e.state, lp.set(e.id, e.state !== 'on')]; } catch (x) { done[e.id] = [e.state, 'error ' + x]; } } });
          const g = (cat.grounds || []).find(e => e.id === 'slate'); if (g && g.state === 'off') { try { done['g:slate'] = ['off', lp.set('slate', true)]; } catch (x) { done['g:slate'] = ['off', 'error ' + x]; } }
          return done; })()''')
        r['flips'] = flips
        pg.wait_for_timeout(1200)
        # the last move less than 1 s before leaving: only the pagehide / hidden write can carry it
        if fly:
            pg.evaluate('PILOT.flyTo(51.4620, 0.7330, { alt: 420, dist: 0, hdg: 200, pitch: -0.95, instant: true, beacon: false, source: "test" })')
        else:   # look around without a flight (no position history step): turn and tilt only
            pg.evaluate('PILOT.cam.yaw = 200 * Math.PI / 180; PILOT.cam.pitch = -0.95')
        pg.wait_for_timeout(250)
        before = pg.evaluate(STATE)
        r['steps'].append(['before', before])
        pg.evaluate('''window.__ss4mark = 'same-document';
          addEventListener('pagehide', e => { try { sessionStorage.setItem('ss4-after', JSON.stringify({ href: location.href, persisted: e.persisted, hlen: history.length })); } catch (x) {} });''')
        pg.evaluate('(u) => { const a = document.createElement("a"); a.id = "ss4go"; a.href = u; a.textContent = "ST"; a.style.cssText = "position:fixed;z-index:2147483647;left:0;top:300px;width:80px;height:60px;background:#c00;color:#fff"; document.body.appendChild(a); }', st_url)
        pg.click('#ss4go')
        pg.wait_for_url('**/see-through/**', timeout=15000)
        pg.wait_for_timeout(1500)
        r['steps'].append(['seethrough', pg.evaluate('({ href: location.href, hlen: history.length, life: window.__life, ref: document.referrer })')])
        t0 = time.time()
        pg.go_back(wait_until='commit', timeout=20000)
        pg.wait_for_function('window.PILOT && PILOT.debug && PILOT.debug().ready', timeout=30000)
        r['back_commit_to_ready_s'] = round(time.time() - t0, 2)
        pg.wait_for_function('!!(PILOT.layersPanel && PILOT.posHistory)', timeout=20000)
        pg.wait_for_timeout(900)
        after = pg.evaluate(STATE)
        r['steps'].append(['after', after])
        r['diff'] = {'restored_from_bfcache': after['mark'] == 'same-document',
                     'metres': m_between(before, after), 'heading_deg': ang(before['hdg'], after['hdg']),
                     'height_m': round(after['agl'] - before['agl'], 1), 'pitch_before': round(before['pitch'], 3), 'pitch_after': round(after['pitch'], 3),
                     'view_before': before['view'], 'view_after': after['view'],
                     'layers_changed': {k: [before['layers'].get(k), after['layers'].get(k)] for k in set(before['layers']) | set(after['layers']) if before['layers'].get(k) != after['layers'].get(k)},
                     'panel': [before['panel'], after['panel']], 'posHist': [before['posHist'], after['posHist']],
                     'hstate': [before['hstate'], after['hstate']], 'backState': [before['backState'], after['backState']],
                     'href': [before['href'], after['href']]}
        # one more back press: where does it go?
        u0 = pg.url
        try:
            pg.go_back(wait_until='commit', timeout=6000)
        except Exception as e:
            r['second_back_error'] = str(e).splitlines()[0][:300]
        pg.wait_for_timeout(2000)
        try:
            r['second_back'] = pg.evaluate('''(() => { const P = window.PILOT; if (!P || !P.camLL) return { href: location.href, pilot: false };
              const c = P.camLL(); return { href: location.href, pilot: true, mark: window.__ss4mark || null, hlen: history.length, hstate: history.state,
              lat: c.lat, lon: c.lon, agl: c.agl, hdg: c.hdg, panel: P.openPanelName ? P.openPanelName() : null, backState: P.posHistory ? P.posHistory._state() : null }; })()''')
            r['second_back']['url_changed'] = r['second_back']['href'] != u0
            if r['second_back'].get('pilot'):
                r['second_back']['moved_m'] = m_between(after, r['second_back'])
        except Exception as e:
            r['second_back_eval_error'] = str(e).splitlines()[0][:300]
        u1 = pg.url
        try:
            pg.go_back(wait_until='commit', timeout=6000)
        except Exception as e:
            r['third_back_error'] = str(e).splitlines()[0][:300]
        pg.wait_for_timeout(1500)
        r['third_back'] = {'href': pg.url, 'url_changed': pg.url != u1}
        r['cdp_bfcache_not_used'] = cdp_events
        r['page_errors'] = errs[:8]
        ctx.close()
    except Exception as e:
        r['error'] = traceback.format_exc()[-1500:]
    finally:
        b.close()
    return r


def main():
    from playwright.sync_api import sync_playwright
    site, st = build_site(THEME)
    fsite, _st2 = build_site(FIX)
    s1, s2, s3 = serve(site), serve(st), serve(fsite)
    base = 'http://127.0.0.1:%d/pilot/index.html' % s1.server_address[1]
    fbase = 'http://127.0.0.1:%d/pilot/index.html' % s3.server_address[1]
    # localhost vs 127.0.0.1: two sites, as Drone View's host and github.io are
    st_url = 'http://localhost:%d/kuiper-belt/see-through/#key=k1&space=s1&sub=Grain&view=3d' % s2.server_address[1]
    host_rules = '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost'
    res = {'chromium': CH, 'base': base, 'st_url': st_url, 'runs': []}
    with sync_playwright() as p:
        res['runs'].append(scenario(p, 'A main, cache off, button path: flown, sheet closed, no switches', base, st_url, False, host_rules, sheet=False, fly=True, flipit=False))
        res['runs'].append(scenario(p, 'B main, cache off, fresh arrival: no flight, sheet closed, look around only', base, st_url, False, host_rules, sheet=False, fly=False, flipit=False))
        res['runs'].append(scenario(p, 'C fixes, cache off, as run 1: flown, sheet open, switches flipped', fbase, st_url, False, host_rules))
        res['runs'].append(scenario(p, 'D fixes, cache on, as run 1', fbase, st_url, True, host_rules))
        res['webkit'] = 'not tried again (run 1 recorded the refusal)'
    s1.shutdown(); s2.shutdown(); s3.shutdown()
    for d in (site, st, fsite, _st2): shutil.rmtree(d, ignore_errors=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, default=str))
    for run in res['runs']:
        print(run['label'], '|', json.dumps(run.get('diff'), default=str)[:1500], '| err:', (run.get('error') or '')[-400:])
        print('  second back:', json.dumps(run.get('second_back'), default=str)[:600], run.get('second_back_error', ''))
        print('  third back:', json.dumps(run.get('third_back'), default=str), run.get('third_back_error', ''))
        print('  cdp:', json.dumps(run.get('cdp_bfcache_not_used'), default=str)[:900])
    print('webkit:', res['webkit'])


if __name__ == '__main__':
    main()
