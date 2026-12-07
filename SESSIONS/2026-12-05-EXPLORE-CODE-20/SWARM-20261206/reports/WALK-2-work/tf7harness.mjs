// TF7 walk navigation harness: runs Grid Explorer's own overlay.html movement block (MODES, setMode, the page's tick)
// and mod/walk-fps.js, unchanged, in node against a stand-in map and page. No browser, no MapLibre: it proves what the
// code does with modes, keys, buttons, the camera it asks for and time; it cannot prove pixels, terrain or real touch.
// Clock: fixed, moved only by the test. easeTo lands at the end of its duration (linear), jumpTo at once.
import fs from 'node:fs';
import vm from 'node:vm';

export function openBuild(dir, { center = [0.9388, 51.3397], zoom = 16.5, pitch = 60, bearing = 0, maxZoom = 22, elev = 0 } = {}) {
  let now = 1000, tid = 0; const raf = [], timers = [];
  const listeners = new Map();   // element -> [{type, fn, capture}]
  function El(id, tag = 'div') {
    const e = { id, tagName: tag.toUpperCase(), style: {}, children: [], textContent: '', innerHTML: '', title: '', parentNode: null, onclick: null,
      classList: { s: new Set(), add(c) { this.s.add(c); }, remove(c) { this.s.delete(c); }, toggle(c, on) { if (on === undefined) on = !this.s.has(c); on ? this.s.add(c) : this.s.delete(c); return on; }, contains(c) { return this.s.has(c); } },
      addEventListener(type, fn, o) { const L = listeners.get(e) || []; L.push({ type, fn, capture: o === true || !!(o && o.capture) }); listeners.set(e, L); },
      appendChild(c) { c.parentNode = e; e.children.push(c); return c; },
      insertBefore(c, ref) { c.parentNode = e; const i = ref ? e.children.indexOf(ref) : -1; i >= 0 ? e.children.splice(i, 0, c) : e.children.push(c); return c; },
      get nextSibling() { const p = e.parentNode; if (!p) return null; const i = p.children.indexOf(e); return p.children[i + 1] || null; },
      getBoundingClientRect() { return e.rect || { left: 0, top: 0, width: 120, height: 120 }; },
      setPointerCapture() {}, releasePointerCapture() {}, requestPointerLock() {}, clientHeight: 844, clientWidth: 390 };
    return e;
  }
  const byId = {};
  const doc = El('document'); doc.body = El('body'); doc.pointerLockElement = null; doc.exitPointerLock = () => {};
  doc.getElementById = id => byId[id] || null;
  doc.createElement = tag => El('', tag);
  const bar = El('bar'); byId.bar = bar;
  for (const b of ['sat', 'dark', 'wire', 'tilt', 'here', 'survey', 'rows', 'detect', 'pylons', 'walk', 'drone', 'map2d']) { const x = El(b, 'button'); byId[b] = x; bar.appendChild(x); }
  for (const id of ['joy', 'knob', 'info', 'spd']) byId[id] = El(id);
  byId.joy.rect = { left: 20, top: 680, width: 120, height: 120 };
  const win = El('window');
  // stand-in map: centre, zoom, pitch, bearing; easeTo is recorded and lands after its duration
  const canvas = El('canvas', 'canvas');
  let ease = null; const log = [], onceEnd = []; const moveend = () => { const q = onceEnd.splice(0); for (const f of q) f(); };
  const st = { center: { lng: center[0], lat: center[1] }, zoom, pitch, bearing, maxZoom };
  const flag = () => { let on = true; return { enable() { on = true; }, disable() { on = false; }, isEnabled() { return on; } }; };
  const map = {
    getCenter: () => ({ lng: st.center.lng, lat: st.center.lat }), getZoom: () => st.zoom, getPitch: () => st.pitch, getBearing: () => st.bearing,
    getMaxZoom: () => st.maxZoom, setMaxZoom: z => { st.maxZoom = z; if (st.zoom > z) st.zoom = z; },
    jumpTo(o) { const was = ease; ease = null; if (was) moveend(); apply(o); log.push(['jumpTo', o]); moveend(); },
    // WALK-2: once('moveend'), fired as MapLibre 4.7.1 does: at once after jumpTo, when an ease lands or is interrupted
    once(type, fn) { if (type === 'moveend') onceEnd.push(fn); return map; },
    easeTo(o) { const was = ease; ease = null; if (was) moveend(); log.push(['easeTo', o]); ease = { from: { lng: st.center.lng, lat: st.center.lat, zoom: st.zoom, pitch: st.pitch, bearing: st.bearing }, o, t0: now, d: o.duration == null ? 500 : o.duration }; },
    getCanvas: () => canvas, queryTerrainElevation: () => 0, transform: { elevation: elev, cameraToCenterDistance: 1.5 * 844 },
    dragPan: flag(), dragRotate: flag(), scrollZoom: flag(), keyboard: flag(), touchZoomRotate: flag(), touchPitch: flag(),
    triggerRepaint() {}, on() {}, loaded: () => true,
  };
  function apply(o) {
    if (o.center) st.center = { lng: o.center[0], lat: o.center[1] };
    if (o.zoom != null) st.zoom = Math.min(o.zoom, st.maxZoom);
    if (o.pitch != null) st.pitch = o.pitch; if (o.bearing != null) st.bearing = o.bearing;
  }
  function stepEase() {
    if (!ease) return; const k = Math.min(1, (now - ease.t0) / Math.max(1, ease.d)), f = ease.from, o = ease.o, L = (a, b) => a + (b - a) * k;
    const c = o.center ? { lng: L(f.lng, o.center[0]), lat: L(f.lat, o.center[1]) } : null;
    if (c) st.center = c; if (o.zoom != null) st.zoom = Math.min(L(f.zoom, o.zoom), st.maxZoom); if (o.pitch != null) st.pitch = L(f.pitch, o.pitch); if (o.bearing != null) st.bearing = L(f.bearing, o.bearing);
    if (k >= 1) { ease = null; moveend(); }
  }
  const ctx = {
    window: null, document: doc, map, console, Math, Map, Set, WeakMap, JSON, Date, Number, String, Array, Object, Promise,
    performance: { now: () => now },
    requestAnimationFrame: fn => { raf.push(fn); return raf.length; },
    setTimeout: (fn, ms) => { const id = ++tid; timers.push({ id, at: now + (ms || 0), fn }); return id; }, clearTimeout: id => { const i = timers.findIndex(t => t.id === id); if (i >= 0) timers.splice(i, 1); },
    addEventListener: (type, fn, o) => win.addEventListener(type, fn, o), fetch: () => Promise.reject(new Error('no network')),
  };
  ctx.window = ctx; ctx.globalThis = ctx;
  vm.createContext(ctx);
  // the page's movement block, verbatim from overlay.html
  const html = fs.readFileSync(dir + '/overlay.html', 'utf8');
  const a = html.indexOf('// ---- Walk and fly over the real map'), b = html.indexOf('// ----', a + 10);
  if (a < 0 || b < 0) throw new Error('movement block not found in overlay.html');
  const block = html.slice(a, b);
  vm.runInContext(block + '\n;globalThis.__page = { setMode, MODES, get mode() { return mode; }, joy, keys };', ctx);
  vm.runInContext("window.SIM = { map, blocks: [], info(t) { document.getElementById('info').textContent = t; }, repaint() {}, addBlock(b) { this.blocks.push(b); return b; }, removeWhere() {} };", ctx);
  vm.runInContext(fs.readFileSync(dir + '/mod/walk-fps.js', 'utf8'), ctx);
  // events: capture listeners on document, then the target's own (capture first), then bubbling to document and window
  function fire(target, type, ev) {
    let stopped = false, stoppedNow = false;
    const e = Object.assign({ type, target, key: '', pointerId: 1, pointerType: 'touch', buttons: 1, clientX: 0, clientY: 0, movementX: 0, movementY: 0,
      stopPropagation() { stopped = true; }, stopImmediatePropagation() { stopped = stoppedNow = true; }, preventDefault() {} }, ev);
    const run = (el, capture) => { for (const l of (listeners.get(el) || []).filter(l => l.type === type && (capture == null || l.capture === capture))) { if (stoppedNow) return; l.fn(e); } };
    const path = []; for (let p = target; p; p = p.parentNode) path.push(p); if (target !== doc && target !== win) path.push(doc);
    run(win, true); if (stopped) return e;
    for (let i = path.length - 1; i > 0; i--) { run(path[i], true); if (stopped) return e; }
    run(target, true); if (!stoppedNow) run(target, false);
    if (type === 'click' && target.onclick && !stopped) target.onclick(e);
    if (stopped) return e;
    for (let i = 1; i < path.length; i++) { run(path[i], false); if (stopped) return e; }
    if (path[path.length - 1] !== win) run(win, false);
    return e;
  }
  function frame(ms) {
    now += ms; for (const t of timers.splice(0)) { if (t.at <= now) t.fn(); else timers.push(t); }
    stepEase(); const q = raf.splice(0); for (const fn of q) fn(now);
  }
  const page = {
    map, st, log, ctx, byId, doc,
    get now() { return now; },
    run(ms, fps = 60) { const dt = 1000 / fps; for (let t = 0; t < ms - 1e-9; t += dt) frame(dt); return page; },
    key(k, type) { const ev = { key: k, target: doc.body }; if (!type || type === 'down') fire(doc.body, 'keydown', ev); if (!type || type === 'up') fire(doc.body, 'keyup', ev); return page; },
    click(id) { const el = byId[id] || doc.body.children.concat(bar.children).find(c => c.id === id); if (!el) throw new Error('no element ' + id); fire(el, 'click', {}); return page; },
    fpsButton() { return bar.children.find(c => c.id === 'walk-fps'); },
    pointer(id, type, x, y, o = {}) { fire(byId[id] || canvas, type, { clientX: x, clientY: y, ...o }); return page; },
    walk: () => vm.runInContext('walkFps.state()', ctx), fps: () => vm.runInContext('window.walkFps', ctx), pageMode: () => vm.runInContext('__page.mode', ctx),
    lit: () => ['walk', 'drone', 'map2d', 'walk-fps'].filter(id => { const el = byId[id] || bar.children.find(c => c.id === id); return el && el.classList.contains('on'); }),
    dist(a, b) { const r = Math.PI / 180, x = Math.sin((b[1] - a[1]) * r / 2) ** 2 + Math.cos(a[1] * r) * Math.cos(b[1] * r) * Math.sin((b[0] - a[0]) * r / 2) ** 2; return 2 * 6378137 * Math.asin(Math.sqrt(x)); },
  };
  page.run(100);   // walk-fps waits for SIM with setTimeout(…, 100)
  if (!page.fpsButton()) throw new Error('walk-fps did not attach');
  return page;
}
