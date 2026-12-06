// A small stand-in for the page, enough to load pilot.js and pilot-stick.js in Node and step real frames.
// Not a browser: no layout, no pixels. It exists so the speed path (pointer -> stick -> core -> law -> HUD) can be
// exercised while the one browser slot is busy. Lane N1 scratch tool; not shipped.
import vm from 'node:vm';
import { readFileSync } from 'node:fs';
import path from 'node:path';

export function makePage(theme, opts = {}) {
  const html = readFileSync(path.join(theme, 'pilot.html'), 'utf8');
  const all = [];
  let clock = 1000;
  const grad = { addColorStop() {} };
  const ctx2d = new Proxy({ measureText: () => ({ width: 10 }), getImageData: () => ({ data: new Uint8ClampedArray(4) }),
    createLinearGradient: () => grad, createRadialGradient: () => grad, createPattern: () => grad }, {
    get: (t, k) => (k in t ? t[k] : (t[k] = function () {})), set: (t, k, v) => { t[k] = v; return true; } });
  function El(tag, id) {
    const L = {}, A = {}, cls = new Set();
    const style = new Proxy({ setProperty(a, b) { this['--' + a] = b; }, getPropertyValue(a) { return this['--' + a] || ''; } }, {
      get: (t, k) => (k in t ? t[k] : ''), set: (t, k, v) => { t[k] = v; return true; } });
    const el = {
      tagName: String(tag || 'div').toUpperCase(), style, hidden: false, textContent: '', innerHTML: '', children: [], parentNode: null,
      offsetWidth: 44, offsetHeight: 44, clientWidth: 390, clientHeight: 844, scrollWidth: 0, width: 390, height: 844, title: '', type: '', className: '',
      _r: { x: 0, y: 0, w: 120, h: 120 }, _L: L, _A: A,
      classList: { add: (...a) => a.forEach(x => cls.add(x)), remove: (...a) => a.forEach(x => cls.delete(x)), contains: x => cls.has(x),
        toggle: (x, f) => { const on = f === undefined ? !cls.has(x) : !!f; if (on) cls.add(x); else cls.delete(x); return on; } },
      setAttribute(k, v) { A[k] = String(v); if (k === 'id') el.id = String(v); }, getAttribute: k => (k in A ? A[k] : null), removeAttribute(k) { delete A[k]; }, hasAttribute: k => k in A,
      addEventListener(t, fn, o) { (L[t] = L[t] || []).push({ fn, capture: o === true || !!(o && o.capture) }); }, removeEventListener() {},
      appendChild(c) { if (c.parentNode) c.parentNode.removeChild(c); el.children.push(c); c.parentNode = el; return c; },
      insertBefore(c, ref) { if (c.parentNode) c.parentNode.removeChild(c); const i = el.children.indexOf(ref); if (i < 0) el.children.push(c); else el.children.splice(i, 0, c); c.parentNode = el; return c; },
      removeChild(c) { el.children = el.children.filter(x => x !== c); c.parentNode = null; return c; },
      remove() { if (el.parentNode) el.parentNode.removeChild(el); },
      contains: c => { for (let n = c; n; n = n.parentNode) if (n === el) return true; return false; },
      closest(sel) { for (let n = el; n; n = n.parentNode) if (n.id && sel.split(',').some(s => s.trim() === '#' + n.id)) return n; return null; },
      matches: () => false, querySelector: () => null, querySelectorAll: () => [],
      getBoundingClientRect: () => ({ left: el._r.x, top: el._r.y, right: el._r.x + el._r.w, bottom: el._r.y + el._r.h, width: el._r.w, height: el._r.h, x: el._r.x, y: el._r.y }),
      getClientRects: () => [1], setPointerCapture() {}, releasePointerCapture() {}, focus() {}, blur() {}, getContext: () => ctx2d,
      get firstChild() { return el.children[0] || null; }, get nextSibling() { const p = el.parentNode; if (!p) return null; return p.children[p.children.indexOf(el) + 1] || null; },
      get offsetParent() { return el.parentNode; },
    };
    if (id) el.id = id;
    all.push(el);
    return el;
  }
  // an event goes to the capture listeners from the root down, then to the target's own, then bubbles (as the page does)
  function fire(target, type, e) {
    e = Object.assign({ type, target, defaultPrevented: false, _stop: false, button: 0, pointerId: 1, pointerType: 'touch', clientX: 0, clientY: 0, isTrusted: true,
      preventDefault() { this.defaultPrevented = true; }, stopPropagation() { this._stop = true; } }, e || {});
    const chain = []; for (let n = target; n; n = n.parentNode) chain.push(n);
    chain.push(document, win);
    for (const n of chain.slice().reverse()) { if (e._stop) break; for (const l of (n._L[type] || []).slice()) if (l.capture && n !== target) l.fn(e); }
    for (const n of chain) { if (e._stop) break; for (const l of (n._L[type] || []).slice()) if (!l.capture || n === target) l.fn(e); }
    return e;
  }
  const body = El('body'), docEl = El('html');
  const ids = [...html.matchAll(/\bid="([\w-]+)"/g)].map(m => m[1]);
  ids.forEach(id => body.appendChild(El(id === 'pv' ? 'canvas' : 'div', id)));
  const document = { _L: {}, body, documentElement: docEl, hidden: false, referrer: '',
    getElementById: id => all.find(e => e.id === id && (e.parentNode || e === body)) || null,
    createElement: t => El(t), querySelectorAll: () => [], querySelector: () => null, getAnimations: () => [],
    addEventListener(t, fn, o) { (this._L[t] = this._L[t] || []).push({ fn, capture: o === true || !!(o && o.capture) }); }, removeEventListener() {} };
  let raf = null; const store = new Map();
  const win = { _L: {}, document, innerWidth: 390, innerHeight: 844, devicePixelRatio: 2, navigator: { webdriver: false, userAgent: 'node' },
    location: { search: opts.search || '?offline=1', hash: opts.hash || '', href: 'http://127.0.0.1/pilot/index.html' + (opts.search || '?offline=1'), pathname: '/pilot/index.html' },
    history: { length: 1, replaceState() {}, pushState() {}, back() {} },
    performance: { now: () => clock }, console,
    matchMedia: q => ({ matches: !!opts.reduced && /reduced-motion/.test(q), addEventListener() {}, addListener() {} }),
    localStorage: { getItem: k => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)), removeItem: k => store.delete(k) },
    requestAnimationFrame: cb => { raf = cb; return 1; }, cancelAnimationFrame() {},
    setTimeout: (fn, ms) => { timers.push({ at: clock + (ms || 0), fn }); return timers.length; }, clearTimeout: i => { if (timers[i - 1]) timers[i - 1].fn = null; },
    getComputedStyle: () => ({ bottom: '12px', display: 'block', visibility: 'visible', color: 'rgb(255,255,255)', font: '12px monospace', fontFamily: 'monospace', fontSize: '12px', getPropertyValue: () => '' }),
    addEventListener(t, fn, o) { (this._L[t] = this._L[t] || []).push({ fn, capture: o === true || !!(o && o.capture) }); }, removeEventListener() {},
    fetch: u => (/places\.json/.test(u) ? Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(JSON.parse(readFileSync(path.join(theme, 'pilot-places.json'), 'utf8'))) }) : Promise.reject(new Error('offline'))),
    Image: function () { return { set src(v) {} }; }, KeyboardEvent: function (t, o) { Object.assign(this, o, { type: t }); },
    Math, Date, JSON, Promise, Object, Array, String, Number, Error, TypeError, RegExp, isFinite, parseFloat, parseInt, Float32Array, Uint8ClampedArray, Set, Map, encodeURIComponent, decodeURIComponent };
  const timers = [];
  store.set('p-stick-hint', '1');
  win.window = win; win.self = win; win.globalThis = win;
  vm.createContext(win);
  const load = f => vm.runInContext(readFileSync(path.join(theme, f), 'utf8'), win, { filename: f });
  return {
    win, document, load, fire, el: id => document.getElementById(id), all,
    get now() { return clock; },
    // one frame of the page, dt seconds later; due timers run first
    frame(dt) { clock += (dt || 1 / 60) * 1000; for (const t of timers) if (t.fn && t.at <= clock) { const f = t.fn; t.fn = null; f(); } const cb = raf; raf = null; if (cb) cb(clock); },
    run(seconds, each, fps) { const n = Math.round(seconds * (fps || 60)); for (let i = 0; i < n; i++) { this.frame(1 / (fps || 60)); if (each) each(clock); } },
  };
}
