#!/usr/bin/env python3
"""JOY-1 touch flight measurement (one brun.sh ticket; owner addendum 70).

Drone View's disc and right-thumb buttons against Grid Explorer's joystick, in headless Chromium at 390x844 with real
touch: every gesture is CDP Input.dispatchTouchEvent (hit-tested, pointerType touch, several fingers at once), never a
synthetic DOM event, except one window 'blur' event (a lost window, which has no touch equivalent).

Each scenario starts from a hover (Drone View: PILOT.flyTo instant to 53.72, -1.06 at 320 m above ground, heading 242,
the owner's screenshot pose near the Drax to Eggborough line; Grid Explorer: its Drone mode, 60 m/s, at the same point
and heading). The thumb goes down at the centre of the disc, slides to p x the full travel, holds, and lifts. Every
animation frame records time, speed and heading (Drone View: PILOT.cam.speed, PILOT.camLL().hdg and the core's own dt;
Grid Explorer: the map centre and bearing its tick sets, speed from the centre's motion over the dt its tick used).

  python3 joy_measure.py --out OUT.json [--dv LABEL=THEME ...] [--ge LABEL=OVERLAY_DIR ...] [--after]

--after adds the accelerator scenarios (hold 3 s, release; with the stick steering; touchcancel; a lost window).
Writes OUT.json after every scenario (a crash keeps what ran) and prints one summary line per scenario.
Exit 0 when every page opened and every scenario ran (assertions are not made here; this is a measurement).
"""
from __future__ import annotations

import argparse, functools, http.server, importlib.util, json, math, os, shutil, socketserver, sys, tempfile, threading, time, traceback
from pathlib import Path

POSE = {'lat': 53.72, 'lon': -1.06, 'agl': 320, 'hdg': 242}
STUB_JS = r"""
(function () {
  // JOY-1 stand-in for MapLibre GL 4.7.1: only what overlay.html's flight code calls. The camera state is recorded,
  // nothing is drawn. jumpTo/easeTo apply at once (easeTo's 900 ms easing only changes the pitch and zoom).
  function Evt() { this._h = {}; }
  Evt.prototype.on = function (t, f) { (this._h[t] = this._h[t] || []).push(f); return this; };
  Evt.prototype.once = Evt.prototype.on;
  Evt.prototype.off = function () { return this; };
  Evt.prototype.fire = function (t) { (this._h[t] || []).slice().forEach(function (f) { try { f({ type: t }); } catch (e) {} }); };
  function Map(o) {
    Evt.call(this);
    var c = o.center || [0, 0];
    this._c = { lng: +c[0], lat: +c[1] }; this._z = o.zoom || 0; this._p = o.pitch || 0; this._b = o.bearing || 0;
    var host = typeof o.container === 'string' ? document.getElementById(o.container) : o.container;
    this._canvas = document.createElement('canvas'); this._canvas.style.cssText = 'position:absolute;inset:0;width:100%;height:100%';
    if (host) host.appendChild(this._canvas);
    this.transform = { elevation: 0, cameraToCenterDistance: 1000, tileZoom: 15 };
    this.jumps = 0;
    window.__geMap = this;
  }
  Map.prototype = Object.create(Evt.prototype);
  Map.prototype.addControl = function () { return this; };
  Map.prototype.getCenter = function () { return { lng: this._c.lng, lat: this._c.lat }; };
  Map.prototype.getBearing = function () { return this._b; };
  Map.prototype.getPitch = function () { return this._p; };
  Map.prototype.getZoom = function () { return this._z; };
  Map.prototype.jumpTo = function (o) {
    if (o.center) { var c = Array.isArray(o.center) ? { lng: o.center[0], lat: o.center[1] } : o.center; this._c = { lng: +c.lng, lat: +c.lat }; }
    if (o.bearing != null) this._b = +o.bearing; if (o.pitch != null) this._p = +o.pitch; if (o.zoom != null) this._z = +o.zoom;
    this.jumps++; return this;
  };
  Map.prototype.easeTo = Map.prototype.jumpTo; Map.prototype.flyTo = Map.prototype.jumpTo;
  Map.prototype.getBounds = function () { var c = this._c; return { getSouth: function () { return c.lat - 0.01; }, getWest: function () { return c.lng - 0.01; },
    getNorth: function () { return c.lat + 0.01; }, getEast: function () { return c.lng + 0.01; }, contains: function () { return true; } }; };
  ['triggerRepaint', 'setStyle', 'addSource', 'addLayer', 'setTerrain', 'setMaxZoom', 'removeLayer', 'removeSource'].forEach(function (k) { Map.prototype[k] = function () { return this; }; });
  Map.prototype.getSource = function () { return null; }; Map.prototype.getLayer = function () { return null; };
  Map.prototype.queryTerrainElevation = function () { return 0; }; Map.prototype.getCanvas = function () { return this._canvas; };
  Map.prototype.getMaxZoom = function () { return 22; }; Map.prototype.querySourceFeatures = function () { return []; };
  Map.prototype.isSourceLoaded = function () { return true; }; Map.prototype.getTerrain = function () { return null; };
  window.maplibregl = { Map: Map, NavigationControl: function () {}, LngLat: function (a, b) { this.lng = a; this.lat = b; } };
})();
"""

DV_RECORDER = r"""() => {
  const P = window.PILOT;
  if (window.__recInstalled) return true;
  window.__recInstalled = true; window.__rec = []; window.__recOn = false; window.__t0 = performance.now(); window.__sim = 0;
  const spd = document.getElementById('h-spd');
  P.onFrame(function (dt) {
    if (!window.__recOn) return;
    window.__sim += dt;
    const c = P.camLL(), st = P.feel && P.feel.state ? P.feel.state() : {}, ax = P.stick ? P.stick.axes() : {}, se = P.stick && P.stick.sent ? P.stick.sent() : {};
    let acc = null; try { acc = P.stick && typeof P.stick.accel === 'function' ? P.stick.accel() : null; } catch (e) { acc = null; }
    window.__rec.push({ t: +(performance.now() - window.__t0).toFixed(1), sim: +window.__sim.toFixed(4), v: +P.cam.speed.toFixed(3), hdg: +c.hdg.toFixed(3),
      agl: +c.agl.toFixed(2), thr: +(ax.thr || 0).toFixed(4), yaw: +(ax.yaw || 0).toFixed(4), sthr: +(se.thr || 0).toFixed(4), syaw: +(se.yaw || 0).toFixed(4),
      boost: P.boost ? (P.boost() ? 1 : 0) : -1, strip: spd ? spd.textContent : '', settling: st.settling ? 1 : 0, lat: c.lat, lon: c.lon,
      acc: acc ? (acc.on ? 1 : 0) : null, accd: acc && acc.demand != null ? +acc.demand.toFixed(4) : null });
  });
  return true;
}"""

GE_RECORDER = r"""() => {
  if (window.__recInstalled) return true;
  window.__recInstalled = true; window.__rec = []; window.__recOn = false; window.__t0 = performance.now();
  const m = window.__geMap, knob = document.getElementById('knob');
  function loop(t) {
    if (window.__recOn && m) { const c = m.getCenter();
      window.__rec.push({ t: +(performance.now() - window.__t0).toFixed(1), raf: t, lat: c.lat, lon: c.lng, hdg: ((m.getBearing() % 360) + 360) % 360,
        kx: knob ? parseFloat(knob.style.left || '40') : null, ky: knob ? parseFloat(knob.style.top || '40') : null,
        spd: (document.getElementById('spd') || {}).textContent || '' }); }
    requestAnimationFrame(loop);
  }
  requestAnimationFrame(loop);
  return true;
}"""


def chromium():
    for c in sorted(Path('/opt/pw-browsers').glob('chromium-*/chrome-linux64/chrome')):
        return str(c)
    return None


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(directory: Path):
    h = functools.partial(Quiet, directory=str(directory))
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), h)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f'http://127.0.0.1:{srv.server_address[1]}'


def publish_dv(theme: Path, root: Path) -> Path:
    spec = importlib.util.spec_from_file_location('inject_' + root.name.replace('-', '_'), theme / 'inject.py')
    inj = importlib.util.module_from_spec(spec); spec.loader.exec_module(inj)
    site = root / 'site'
    vers = inj.copy_assets(site)
    inj.sync_pilot(site, vers)
    (site / 'index.html').write_text('<!doctype html><title>Explore Code</title><p>hub</p>')
    (site / 'favicon.ico').write_bytes(b'')
    (site / 'theme').mkdir(parents=True, exist_ok=True)
    (site / 'theme' / 'play-index.json').write_text('{}')
    return site


class Touch:
    """Fingers on the touch screen, through CDP (hit-tested like a real touch; one event per changed finger)."""
    def __init__(self, cdp):
        self.cdp, self.pts = cdp, {}

    def _send(self, typ):
        pts = [{'x': float(x), 'y': float(y), 'id': i, 'radiusX': 4, 'radiusY': 4, 'force': 1} for i, (x, y) in self.pts.items()]
        self.cdp.send('Input.dispatchTouchEvent', {'type': typ, 'touchPoints': pts if typ in ('touchStart', 'touchMove') else []})

    def down(self, i, x, y):
        self.pts[i] = (x, y); self._send('touchStart')

    def move(self, i, x, y):
        self.pts[i] = (x, y); self._send('touchMove')

    def lift_all(self):
        self.pts = {}; self._send('touchEnd')

    def cancel_all(self):
        self.pts = {}; self._send('touchCancel')

    def lift(self, i):   # one finger of several: Chromium releases a finger missing from the next list
        self.pts.pop(i, None)
        self._send('touchMove' if self.pts else 'touchEnd')


def slide(pg, touch, i, x0, y0, x1, y1, steps=4):
    for k in range(1, steps + 1):
        touch.move(i, x0 + (x1 - x0) * k / steps, y0 + (y1 - y0) * k / steps)
        pg.wait_for_timeout(16)


def now(pg):
    return pg.evaluate('performance.now() - window.__t0')


# ------------------------------------------------------------------ analysis
def dist_m(a, b):
    la = math.radians((a['lat'] + b['lat']) / 2)
    return math.hypot((b['lat'] - a['lat']) * 111320.0, (b['lon'] - a['lon']) * 111320.0 * math.cos(la))


def ge_speeds(rec):
    out = []
    for k in range(1, len(rec)):
        dt = min(0.1, max(0.0, (rec[k]['raf'] - rec[k - 1]['raf']) / 1000.0))
        d = dist_m(rec[k - 1], rec[k])
        out.append({'t': rec[k]['t'], 'v': (d / dt) if dt > 0 else 0.0, 'hdg': rec[k]['hdg'], 'kx': rec[k]['kx'], 'ky': rec[k]['ky']})
    return out


def dh(a, b):
    return (b - a + 540) % 360 - 180


def summarise(kind, rec, marks):
    """kind 'dv' or 'ge'; rec: samples with t, v, hdg; marks: {'press': ms, 'release': ms}."""
    if kind == 'ge':
        rec = ge_speeds(rec)
    if not rec:
        return {'samples': 0}
    p, r = marks.get('press', 0), marks.get('release', 1e12)
    held = [s for s in rec if p <= s['t'] <= r]
    after = [s for s in rec if s['t'] > r]
    at = lambda T: min(held, key=lambda s: abs(s['t'] - (p + T)))['v'] if held else None
    out = {'samples': len(rec), 'hold_s': round((r - p) / 1000, 2) if r < 1e12 else None}
    if held:
        out['v_0.5s'] = round(at(500), 2); out['v_1s'] = round(at(1000), 2); out['v_end_hold'] = round(held[-1]['v'], 2)
        out['v_max_hold'] = round(max(s['v'] for s in held), 2)
        out['v_2s'] = round(at(2000), 2) if (r - p) >= 1900 else None
        out['v_3s'] = round(at(3000), 2) if (r - p) >= 2900 else None
        # heading rate over the last second of the hold (deg/s)
        last = [s for s in held if s['t'] >= held[-1]['t'] - 1000]
        if len(last) > 2 and last[-1]['t'] > last[0]['t']:
            sw = sum(dh(last[k - 1]['hdg'], last[k]['hdg']) for k in range(1, len(last)))
            out['turn_dps_last1s'] = round(sw / ((last[-1]['t'] - last[0]['t']) / 1000), 2)
        sw = sum(dh(held[k - 1]['hdg'], held[k]['hdg']) for k in range(1, len(held)))
        out['turned_deg_hold'] = round(sw, 2)
        # monotonic rise check for the accelerator (fraction of frames where speed did not fall)
        dec = sum(1 for k in range(1, len(held)) if held[k]['v'] < held[k - 1]['v'] - 1e-6)
        out['frames_speed_fell_in_hold'] = dec
    if after and r < 1e12:
        stop = next((s for s in after if s['v'] <= 0.05), None)
        out['release_to_stop_s'] = round((stop['t'] - r) / 1000, 3) if stop else None
        out['v_0.5s_after'] = round(min(after, key=lambda s: abs(s['t'] - (r + 500)))['v'], 2)
        out['v_1s_after'] = round(min(after, key=lambda s: abs(s['t'] - (r + 1000)))['v'], 2)
        out['v_end'] = round(after[-1]['v'], 3)
        sw = sum(dh(after[k - 1]['hdg'], after[k]['hdg']) for k in range(1, len(after)))
        out['turned_deg_after_release'] = round(sw, 2)
        if kind == 'dv':
            hv = next((s for s in after if s.get('strip') == 'HOVER'), None)
            out['release_to_HOVER_strip_s'] = round((hv['t'] - r) / 1000, 3) if hv else None
            out['strip_end'] = after[-1].get('strip')
    if kind == 'dv' and held:
        out['strip_end_hold'] = held[-1].get('strip'); out['thr_end_hold'] = held[-1].get('thr'); out['sent_thr_end_hold'] = held[-1].get('sthr')
        out['yaw_end_hold'] = held[-1].get('yaw'); out['boost_end_hold'] = held[-1].get('boost')
        out['agl_start'] = rec[0].get('agl'); out['agl_end'] = rec[-1].get('agl')
        if held[-1].get('accd') is not None:
            out['acc_demand_end_hold'] = held[-1].get('accd')
        sims = [s['sim'] for s in rec if 'sim' in s]
        if len(sims) > 1 and rec[-1]['t'] > rec[0]['t']:
            out['sim_per_wall'] = round((sims[-1] - sims[0]) / ((rec[-1]['t'] - rec[0]['t']) / 1000), 3)
    if kind == 'ge' and held:
        out['knob_end_hold'] = [held[-1]['kx'], held[-1]['ky']]
    # a thin time series for the report: every 100 ms
    series, nxt = [], 0
    for s in rec:
        if s['t'] >= nxt:
            series.append([round(s['t']), round(s['v'], 2), round(s['hdg'], 2)] + ([s.get('strip')] if kind == 'dv' else []))
            nxt = s['t'] + 100
    out['series_100ms'] = series
    return out


# ------------------------------------------------------------------ Drone View
def dv_open(browser, url):
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=3)
    ctx.add_init_script("try { localStorage.setItem('p-stick-hint', '1'); } catch (e) {}")
    pg = ctx.new_page(); errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort())
    pg.goto(url + '/pilot/index.html?offline=1', wait_until='load')
    pg.wait_for_function('window.PILOT && PILOT.debug && PILOT.debug().ready && PILOT.stick', timeout=30000)
    pg.wait_for_timeout(800)
    cdp = ctx.new_cdp_session(pg)
    t = Touch(cdp)
    # automated browsers get the plain start, no opening (pilot-opening.js:29-31); record that it is so
    pg.evaluate(DV_RECORDER)
    return ctx, pg, cdp, t, errs


def dv_pose(pg):
    pg.evaluate('''p => { if (PILOT.stick && PILOT.stick.release) PILOT.stick.release(); if (PILOT.boost) PILOT.boost(false); PILOT.stop();
      PILOT.flyTo(p.lat, p.lon, { instant: true, alt: p.agl, dist: 0, hdg: p.hdg, pitch: -0.3, beacon: false, label: 'JOY-1 pose', source: 'test' }).catch(function () {}); return true; }''', POSE)
    pg.wait_for_timeout(500)
    return pg.evaluate('({ v: PILOT.cam.speed, agl: PILOT.camLL().agl, hdg: PILOT.camLL().hdg, strip: document.getElementById("h-spd").textContent })')


def dv_geom(pg):
    return pg.evaluate('''() => { const d = document.querySelector('#joy .p-stick-disc').getBoundingClientRect(), k = document.getElementById('knob');
      const box = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return r.width ? { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, h: r.height } : null; };
      return { x: d.left + d.width / 2, y: d.top + d.height / 2, w: d.width, h: d.height, kw: k ? k.offsetWidth : 0, fast: box('#p-fast'), fwd: box('#p-stick-fwd'), back: box('#p-stick-back'), rail: box('#joy-rail'),
               fastText: (document.getElementById('p-fast') || {}).textContent, fastAfter: (() => { const e = document.getElementById('p-fast'); return e ? getComputedStyle(e, '::after').content : null; })(),
               fastLabel: (document.getElementById('p-fast') || { getAttribute: () => null }).getAttribute('aria-label') }; }''')


def dv_run(pg, t, name, gesture, after_ms, results, out_path, label):
    try:
        start = dv_pose(pg)
        pg.evaluate('window.__rec = []; window.__sim = 0; window.__t0 = performance.now(); window.__recOn = true;')
        pg.wait_for_timeout(150)
        marks = gesture()
        pg.wait_for_timeout(after_ms)
        rec = pg.evaluate('window.__recOn = false; window.__rec')
        res = summarise('dv', rec, marks); res['start'] = start; res['marks'] = marks
        res['note'] = pg.evaluate('(() => { const n = document.getElementById("note"); return n && !n.hidden ? n.textContent : ""; })()')
        results[f'{label}/{name}'] = res
        print(f"{label}/{name}: " + json.dumps({k: v for k, v in res.items() if k not in ('series_100ms', 'start', 'marks')}), flush=True)
    except Exception as e:
        results[f'{label}/{name}'] = {'error': repr(e), 'trace': traceback.format_exc()[-1500:]}
        print(f'{label}/{name}: ERROR {e!r}', flush=True)
        try:
            t.cancel_all()
        except Exception:
            pass
    Path(out_path).write_text(json.dumps(results, indent=1))


def dv_scenarios(browser, label, url, after, results, out_path):
    ctx, pg, cdp, t, errs = dv_open(browser, url)
    g = dv_geom(pg)
    travel = g['w'] / 2 - 10 if after else max(1, g['w'] / 2 - g['kw'] / 4)
    results[f'{label}/geometry'] = dict(g, travel_px=travel)
    print(f'{label}/geometry: ' + json.dumps(results[f'{label}/geometry']), flush=True)
    cx, cy = g['x'], g['y']

    def push(fx, fy, hold, cancel=False, blur=False):
        def go():
            t.down(1, cx, cy); m = {'press': now(pg)}
            slide(pg, t, 1, cx, cy, cx + fx * travel, cy + fy * travel)
            pg.wait_for_timeout(hold)
            m['axes_held'] = pg.evaluate('PILOT.stick.axes()')
            if blur:
                pg.evaluate("window.dispatchEvent(new Event('blur'))"); m['release'] = now(pg); m['how'] = 'window blur, finger still down'
                pg.wait_for_timeout(1500); t.lift_all()
            elif cancel:
                t.cancel_all(); m['release'] = now(pg); m['how'] = 'touchcancel'
            else:
                t.lift_all(); m['release'] = now(pg); m['how'] = 'touchend'
            return m
        return go

    for p in (0.25, 0.5, 1.0):
        dv_run(pg, t, f'forward-{int(p * 100)}', push(0, -p, 2000), 2500, results, out_path, label)
    for p in (0.25, 0.5, 1.0):
        dv_run(pg, t, f'turn-right-{int(p * 100)}', push(p, 0, 2000), 1200, results, out_path, label)
    dv_run(pg, t, 'forward-100-touchcancel', push(0, -1.0, 2000, cancel=True), 2500, results, out_path, label)
    dv_run(pg, t, 'forward-100-window-blur', push(0, -1.0, 2000, blur=True), 1000, results, out_path, label)

    fb = g.get('fast')
    if fb:
        def fast_alone(hold):
            def go():
                t.down(2, fb['x'], fb['y']); m = {'press': now(pg)}
                pg.wait_for_timeout(hold)
                m['axes_held'] = pg.evaluate('PILOT.stick.axes()'); m['boost_held'] = pg.evaluate('PILOT.boost ? PILOT.boost() : null')
                m['pressed_attr'] = pg.evaluate("document.getElementById('p-fast').getAttribute('aria-pressed')")
                t.lift_all(); m['release'] = now(pg); m['how'] = 'touchend'
                return m
            return go

        def fast_with_stick(fx, fy, hold, release='all'):
            def go():
                t.down(1, cx, cy); m = {'press': now(pg)}
                slide(pg, t, 1, cx, cy, cx + fx * travel, cy + fy * travel)
                t.down(2, fb['x'], fb['y'])   # second finger: the right thumb on FAST while the left holds the disc
                pg.wait_for_timeout(hold)
                m['axes_held'] = pg.evaluate('PILOT.stick.axes()'); m['boost_held'] = pg.evaluate('PILOT.boost ? PILOT.boost() : null')
                m['fingers'] = 2
                if release == 'fast-first':
                    t.lift(2); m['release'] = now(pg); m['how'] = 'FAST finger lifted, disc finger still down'
                    pg.wait_for_timeout(2000)
                    m['axes_after_fast_lift'] = pg.evaluate('PILOT.stick.axes()'); m['boost_after_fast_lift'] = pg.evaluate('PILOT.boost ? PILOT.boost() : null')
                    t.lift_all(); m['disc_release'] = now(pg)
                else:
                    t.lift_all(); m['release'] = now(pg); m['how'] = 'both fingers lifted'
                return m
            return go

        hold_fast = 3000 if after else 2000
        dv_run(pg, t, f'fast-alone-{hold_fast // 1000}s', fast_alone(hold_fast), 2500, results, out_path, label)
        dv_run(pg, t, 'fast-with-stick-forward-50', fast_with_stick(0, -0.5, 2000), 2500, results, out_path, label)
        if after:
            dv_run(pg, t, 'accelerator-with-stick-steering-right-50', fast_with_stick(0.5, 0, 3000), 2500, results, out_path, label)
            dv_run(pg, t, 'accelerator-lifted-first-steering-held', fast_with_stick(0.5, 0, 3000, release='fast-first'), 500, results, out_path, label)

            def fast_cancel():
                def go():
                    t.down(2, fb['x'], fb['y']); m = {'press': now(pg)}
                    pg.wait_for_timeout(3000); t.cancel_all(); m['release'] = now(pg); m['how'] = 'touchcancel'
                    return m
                return go
            dv_run(pg, t, 'accelerator-3s-touchcancel', fast_cancel(), 2500, results, out_path, label)
    results[f'{label}/page_errors'] = errs[:20]
    Path(out_path).write_text(json.dumps(results, indent=1))
    ctx.close()


# ------------------------------------------------------------------ Grid Explorer
def ge_open(browser, url):
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=3)
    pg = ctx.new_page(); errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))

    def route(r):
        u = r.request.url
        if 'maplibre-gl' in u and u.endswith('.js'):
            return r.fulfill(body=STUB_JS, headers={'content-type': 'text/javascript'})
        if 'maplibre-gl' in u and u.endswith('.css'):
            return r.fulfill(body='', headers={'content-type': 'text/css'})
        if u.startswith('http://127.0.0.1') and u.split('?')[0].endswith('/mod/index.json'):
            return r.fulfill(body='[]', headers={'content-type': 'application/json'})   # the overlay alone: its own joystick
        if u.startswith('http://127.0.0.1'):
            return r.continue_()
        return r.abort()
    pg.route('**/*', route)
    q = f"?lon={POSE['lon']}&lat={POSE['lat']}&bearing={POSE['hdg']}"
    pg.goto(url + '/overlay.html' + q, wait_until='load')
    pg.wait_for_function('window.__geMap && document.getElementById("joy")', timeout=30000)
    pg.evaluate("document.getElementById('drone').click()")   # Drone mode: 60 m/s (overlay.html:116)
    pg.wait_for_timeout(300)
    pg.evaluate(GE_RECORDER)
    cdp = ctx.new_cdp_session(pg)
    return ctx, pg, cdp, Touch(cdp), errs


def ge_scenarios(browser, label, url, results, out_path, only_cancel=False):
    ctx, pg, cdp, t, errs = ge_open(browser, url)
    g = pg.evaluate('''() => { const r = document.getElementById('joy').getBoundingClientRect(), k = document.getElementById('knob');
      return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, h: r.height, kw: k.offsetWidth, mode: document.getElementById('spd').textContent }; }''')
    travel = g['w'] / 2 - 10
    results[f'{label}/geometry'] = dict(g, travel_px=travel)
    print(f'{label}/geometry: ' + json.dumps(results[f'{label}/geometry']), flush=True)
    cx, cy = g['x'], g['y']

    def reset():
        pg.evaluate('''p => { const m = window.__geMap; m.jumpTo({ center: [p.lon, p.lat], bearing: p.hdg }); return true; }''', POSE)
        pg.wait_for_timeout(300)

    def run(name, fx, fy, hold, after_ms, cancel=False):
        try:
            reset()
            pg.evaluate('window.__rec = []; window.__t0 = performance.now(); window.__recOn = true;')
            pg.wait_for_timeout(150)
            t.down(1, cx, cy); m = {'press': now(pg)}
            slide(pg, t, 1, cx, cy, cx + fx * travel, cy + fy * travel)
            pg.wait_for_timeout(hold)
            if cancel:
                t.cancel_all(); m['how'] = 'touchcancel'
            else:
                t.lift_all(); m['how'] = 'touchend'
            m['release'] = now(pg)
            pg.wait_for_timeout(after_ms)
            rec = pg.evaluate('window.__recOn = false; window.__rec')
            res = summarise('ge', rec, m); res['marks'] = m
            results[f'{label}/{name}'] = res
            print(f"{label}/{name}: " + json.dumps({k: v for k, v in res.items() if k not in ('series_100ms', 'marks')}), flush=True)
        except Exception as e:
            results[f'{label}/{name}'] = {'error': repr(e), 'trace': traceback.format_exc()[-1500:]}
            print(f'{label}/{name}: ERROR {e!r}', flush=True)
            try:
                t.cancel_all()
            except Exception:
                pass
        Path(out_path).write_text(json.dumps(results, indent=1))

    if not only_cancel:
        for p in (0.25, 0.5, 1.0):
            run(f'forward-{int(p * 100)}', 0, -p, 2000, 1500)
        for p in (0.25, 0.5, 1.0):
            run(f'turn-right-{int(p * 100)}', p, 0, 2000, 1000)
    run('forward-100-touchcancel', 0, -1.0, 2000, 1500, cancel=True)
    results[f'{label}/page_errors'] = errs[:20]
    Path(out_path).write_text(json.dumps(results, indent=1))
    ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--dv', action='append', default=[], help='LABEL=THEME_DIR (a Drone View theme folder)')
    ap.add_argument('--ge', action='append', default=[], help='LABEL=DIR (a Grid Explorer build folder holding overlay.html)')
    ap.add_argument('--ge-cancel-only', action='append', default=[], help='LABEL=DIR: only the touchcancel scenario')
    ap.add_argument('--after', action='store_true')
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    ch = chromium()
    results = {'meta': {'pose': POSE, 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'chromium': ch, 'viewport': '390x844 dpr 3, touch',
                        'load1': os.getloadavg()[0], 'dv': a.dv, 'ge': a.ge, 'after': a.after}}
    tmp = Path(tempfile.mkdtemp(prefix='joy1-measure-'))
    servers, failed = [], 0
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(**({'executable_path': ch} if ch else {}))
            for spec in a.dv:
                label, theme = spec.split('=', 1)
                try:
                    site = publish_dv(Path(theme), tmp / label)
                    srv, url = serve(site); servers.append(srv)
                    dv_scenarios(b, label, url, a.after, results, a.out)
                except Exception as e:
                    failed += 1; results[f'{label}/open'] = {'error': repr(e), 'trace': traceback.format_exc()[-2000:]}
                    print(f'{label}: COULD NOT RUN {e!r}', flush=True)
            for spec, only in [(s, False) for s in a.ge] + [(s, True) for s in a.ge_cancel_only]:
                label, d = spec.split('=', 1)
                try:
                    srv, url = serve(Path(d)); servers.append(srv)
                    ge_scenarios(b, label, url, results, a.out, only_cancel=only)
                except Exception as e:
                    failed += 1; results[f'{label}/open'] = {'error': repr(e), 'trace': traceback.format_exc()[-2000:]}
                    print(f'{label}: COULD NOT RUN {e!r}', flush=True)
            b.close()
    finally:
        for s in servers:
            s.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
        results['meta']['load1_end'] = os.getloadavg()[0]
        Path(a.out).write_text(json.dumps(results, indent=1))
    errors = [k for k, v in results.items() if isinstance(v, dict) and 'error' in v]
    print(f'joy_measure: {len(results) - 1} entries, {len(errors)} errors: {errors}; out {a.out}', flush=True)
    return 1 if failed or errors else 0


if __name__ == '__main__':
    sys.exit(main())
