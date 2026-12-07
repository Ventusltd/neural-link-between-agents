// SS-2 harness: runs See Through's real descent.js (kuiper-belt@55cd1ee see-through/202611020012/) in Node under a
// minimal fake DOM, with a fake clock that drives the page's own requestAnimationFrame loop, so readLink, linkKey,
// flyTo, frame, arrive, writeLink and setView run unchanged. MapLibre and see3d are stubs that only record calls.
// Usage: node harness.cjs <edition dir> <wafer-meta.json or "fail"> '<hash>' [mapReadyMs] [phone|desktop] [seconds]
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');

function makeRun(stDir, waferPath, hash, mapReadyMs, kind, simSeconds) {
  let clock = 0; const timers = []; let rafCb = null; const log = [];
  const W = kind === 'phone' ? 390 : 1280, H = kind === 'phone' ? 844 : 800;
  const t = () => (clock / 1000).toFixed(2) + 's';
  const ctx2d = new Proxy({}, { get: (o, k) => k === 'measureText' ? () => ({ width: 10 }) : /^create.*Gradient$/.test(String(k)) ? () => ({ addColorStop() {} }) : k === 'getImageData' ? () => ({ data: new Uint8ClampedArray(4) }) : (k in o ? o[k] : () => {}), set: (o, k, v) => { o[k] = v; return true; } });
  class El {
    constructor(tag) { this.tagName = String(tag).toUpperCase(); this.children = []; this.style = { setProperty() {}, removeProperty() {} }; this.dataset = {}; this.attrs = {}; this._text = '';
      this.classList = { add() {}, remove() {}, toggle() {}, contains() { return false; } }; this.clientWidth = W; this.clientHeight = H; this.value = ''; this.parentNode = null; }
    set textContent(v) { this._text = String(v); this.children = []; } get textContent() { return this._text + this.children.map(c => c.textContent).join(''); }
    appendChild(c) { this.children.push(c); c.parentNode = this; if (c.tagName === 'SCRIPT' && c.onload) ctx.setTimeout(() => c.onerror && c.onerror(), 0); return c; }
    insertBefore(c) { return this.appendChild(c); } removeChild(c) { this.children = this.children.filter(x => x !== c); return c; }
    get firstChild() { return this.children[0] || null; } remove() {}
    setAttribute(k, v) { this.attrs[k] = String(v); } getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; } removeAttribute(k) { delete this.attrs[k]; }
    addEventListener() {} removeEventListener() {} setPointerCapture() {} releasePointerCapture() {} focus() {} blur() {}
    getBoundingClientRect() { return { left: 0, top: 0, right: W, bottom: H, width: W, height: H }; }
    getContext() { return ctx2d; } querySelector() { return null; } querySelectorAll() { return []; }
  }
  const winListeners = {};
  const location = { href: '', protocol: 'https:', host: 'ventusltd.github.io', origin: 'https://ventusltd.github.io', pathname: '/kuiper-belt/see-through/202611020012/', search: '', hash: hash };
  const history = { length: 2, replaceState(s, ti, url) { const i = url.indexOf('#'); location.hash = i < 0 ? '' : url.slice(i); log.push([t(), 'history.replaceState', url]); },
    pushState(s, ti, url) { log.push([t(), 'history.pushState', url]); }, back() { log.push([t(), 'history.back']); } };
  const fakeMap = function (o) { const h = {}; this.on = (ev, fn) => { (h[ev] = h[ev] || []).push(fn); }; this.off = () => {}; this.jumpTo = () => {}; this.easeTo = () => {};
    this.setLayoutProperty = (id, k, v) => log.push([t(), 'map.setLayoutProperty', id + ' ' + k + ' ' + v]); this.addSource = () => {}; this.addLayer = () => {}; this.getSource = () => null; this.getLayer = () => null;
    this.resize = () => {}; this.remove = () => {}; this.loaded = () => true; this.areTilesLoaded = () => true; this.project = () => ({ x: 0, y: 0 }); this.getCanvas = () => new El('canvas');
    this.setPaintProperty = () => {}; this.setFilter = () => {};
    log.push([t(), 'maplibregl.Map created']);
    if (mapReadyMs >= 0) ctx.setTimeout(() => { log.push([t(), 'map load fired']); (h.load || []).forEach(f => f()); }, Math.max(0, mapReadyMs - clock)); };
  const ctx = { console, Math, JSON, Date, Promise, Object, Array, String, Number, Boolean, RegExp, Error, TypeError, parseInt, parseFloat, isFinite, isNaN, URL,
    Int32Array, Int16Array, Uint8Array, Uint8ClampedArray, Float32Array, Float64Array, Map, Set, Symbol, encodeURIComponent, decodeURIComponent,
    innerWidth: W, innerHeight: H, devicePixelRatio: kind === 'phone' ? 3 : 1, location, history,
    navigator: { maxTouchPoints: kind === 'phone' ? 5 : 0, userAgent: 'node' }, matchMedia: () => ({ matches: kind === 'phone', addEventListener() {}, addListener() {} }),
    performance: { now: () => clock }, requestAnimationFrame: cb => { rafCb = cb; return 1; }, cancelAnimationFrame: () => { rafCb = null; },
    setTimeout: (fn, ms) => { timers.push({ at: clock + (ms || 0), fn }); return timers.length; }, clearTimeout: id => { if (timers[id - 1]) timers[id - 1].fn = null; },
    setInterval: () => 0, clearInterval: () => {},
    sessionStorage: { getItem: () => null, setItem() {} }, localStorage: { getItem: () => null, setItem() {} },
    getComputedStyle: () => ({ display: 'block' }),
    addEventListener: (ev, fn) => { (winListeners[ev] = winListeners[ev] || []).push(fn); }, removeEventListener() {},
    maplibregl: { Map: fakeMap, LngLat: function () {} },
    SeeThrough3D: { enter: (o) => log.push([t(), 'SeeThrough3D.enter', 'rec ' + JSON.stringify({ i: o.rec.i, name: o.rec.name, volt: o.rec.volt })]), exit: () => log.push([t(), 'SeeThrough3D.exit']) },
    fetch: (u) => { log.push([t(), 'fetch', u]);
      if (/wafer-meta\.json$/.test(u)) { if (waferPath === 'fail') return Promise.reject(new Error('offline')); if (waferPath === 'hang') return new Promise(() => {}); const j = JSON.parse(fs.readFileSync(waferPath, 'utf8')); return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(j) }); }
      return Promise.reject(new Error('not served')); }
  };
  const document = { currentScript: { src: 'https://ventusltd.github.io/kuiper-belt/see-through/202611020012/descent.js' }, createElement: tag => new El(tag), head: new El('head'), body: new El('body'),
    documentElement: new El('html'), addEventListener() {}, removeEventListener() {}, referrer: '', visibilityState: 'visible', hidden: false, getElementById: () => null, fonts: { ready: Promise.resolve() } };
  ctx.document = document; ctx.window = ctx; ctx.self = ctx; ctx.globalThis = ctx;
  vm.createContext(ctx);
  for (const f of ['kuiper-law.js', 'grid-data.js', 'descent.js']) {
    if (f === 'descent.js') document.currentScript = { src: 'https://ventusltd.github.io/kuiper-belt/see-through/202611020012/descent.js' };
    vm.runInContext(fs.readFileSync(path.join(stDir, f), 'utf8'), ctx, { filename: f });
  }
  const M = ctx.KGModules.filter(x => x.id === 'descent')[0]; M.standalone = true;
  const host = new El('div');
  M.open(host);
  const api = ctx.__descent;
  async function settle() { for (let k = 0; k < 5; k++) await new Promise(r => setImmediate(r)); }
  let lastCap = '', lastNote = '', lastFlight = null, lastView = null, lastIn3d = false;
  function watch() { const s = api.state(); if (!s) return;
    if (s.note !== lastNote) { lastNote = s.note; log.push([t(), 'note', s.note]); }
    if (s.cap !== lastCap) { lastCap = s.cap; log.push([t(), 'caption', s.cap]); }
    if (s.flight !== lastFlight) { lastFlight = s.flight; log.push([t(), 'flight', String(s.flight) + ' T=' + s.T]); }
    if (s.view !== lastView) { lastView = s.view; log.push([t(), 'view', s.view]); }
    if (s.in3d !== lastIn3d) { lastIn3d = s.in3d; log.push([t(), 'in3d', String(s.in3d)]); } }
  async function step(ms) {
    const end = clock + ms;
    while (clock < end) {
      clock = Math.min(end, clock + 1000 / 60);
      for (const tm of timers) if (tm.fn && tm.at <= clock) { const f = tm.fn; tm.fn = null; try { f(); } catch (e) { log.push([t(), 'timer error', String(e && e.message)]); } }
      await settle();
      if (rafCb) { const cb = rafCb; rafCb = null; try { cb(clock); } catch (e) { log.push([t(), 'frame error', String(e && e.message)]); } }
      watch();
    }
  }
  function fireHash(h) { location.hash = h; (winListeners.hashchange || []).forEach(f => f({})); }
  return { api, step, settle, log, fireHash, location, ctx, input: () => api.state() && api.state().note };
}

module.exports = { makeRun };

if (require.main === module) {
  (async () => {
    const [stDir, waferPath, hash, mapReadyMs, kind, secs] = process.argv.slice(2);
    const R = makeRun(stDir, waferPath, hash, mapReadyMs == null ? 3000 : +mapReadyMs, kind || 'phone', +(secs || 14));
    await R.step(+(secs || 14) * 1000);
    R.log.forEach(l => console.log(l.join('  ')));
    const s = R.api.state();
    console.log('FINAL', JSON.stringify({ T: s.T, name: s.name, view: s.view, in3d: s.in3d, space: s.space, spaceSource: s.spaceSource, link: s.link, hash: R.location.hash }));
  })().catch(e => { console.error('ERR', e && e.stack); process.exit(1); });
}
