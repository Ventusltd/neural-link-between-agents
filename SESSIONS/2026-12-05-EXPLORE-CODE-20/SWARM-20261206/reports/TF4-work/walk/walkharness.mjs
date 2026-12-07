// TF4: a node stand-in for Grid Explorer's walk-fps.js (no browser, no WebGL): a fake MapLibre map with a terrain
// function, a fake document with #joy, #knob, #bar, and a page clock that only the test moves. Apache-2.0.
import fs from 'node:fs'; import vm from 'node:vm';
class ET { constructor() { this.l = {}; } addEventListener(t, f, o) { (this.l[t] = this.l[t] || []).push({ f, cap: o === true || (o && o.capture) }); }
  removeEventListener() {} dispatch(t, e) { e.type = t; let stop = false; e.stopPropagation = () => { stop = true; }; e.stopImmediatePropagation = () => { stop = true; e._imm = true; }; e.preventDefault = () => {};
    for (const h of [...(this.l[t] || [])].sort((a, b) => b.cap - a.cap)) { h.f(e); if (e._imm) break; } return stop; } }
class El extends ET { constructor(id, rect) { super(); this.id = id; this.style = {}; this.children = []; this._rect = rect || [0, 0, 0, 0]; this.classList = { s: new Set(), add(c) { this.s.add(c); }, remove(c) { this.s.delete(c); }, contains(c) { return this.s.has(c); } }; this.innerHTML = ''; this.textContent = ''; }
  getBoundingClientRect() { const [x, y, w, h] = this._rect; return { left: x, top: y, width: w, height: h, right: x + w, bottom: y + h }; }
  setPointerCapture() {} appendChild(c) { this.children.push(c); return c; } insertBefore(c) { this.children.push(c); return c; } get clientHeight() { return this._rect[3]; } requestPointerLock() {} }
export function openWalk({ file, ground = () => 50, fps = '60', w = 390, h = 844 } = {}) {
  const GAPS = fps === 'uneven' ? [16.7, 33.3, 16.7, 70, 25, 50, 16.7, 45] : [1000 / +fps];
  let now = 1000, raf = [], gi = 0; const jumps = [];
  const canvas = new El('canvas', [0, 0, w, h]);
  const joy = new El('joy', [w - 24 - 120, h - 40 - 120, 120, 120]), knob = new El('knob'), bar = new El('bar'), map2d = new El('map2d');
  const els = { joy, knob, bar, map2d };
  const doc = new ET(); doc.createElement = t => new El(t); doc.getElementById = id => els[id] || null; doc.body = new El('body'); doc.pointerLockElement = null; doc.exitPointerLock = () => {};
  let center = { lng: -1.2, lat: 52.2 }, bearing = 0, info = '', maxZoom = 22;
  const enabled = () => { let on = true; return { isEnabled: () => on, enable: () => { on = true; }, disable: () => { on = false; } }; };
  const map = { getCanvas: () => canvas, transform: { elevation: 0, cameraToCenterDistance: 1.5 * h }, queryTerrainElevation: ([lo, la]) => ground(lo, la),
    getCenter: () => center, getBearing: () => bearing, dragPan: enabled(), dragRotate: enabled(), scrollZoom: enabled(), keyboard: enabled(), touchZoomRotate: enabled(),
    jumpTo(o) { const z = Math.min(maxZoom, o.zoom); jumps.push({ ...o, zoom: z, asked: o.zoom }); center = { lng: o.center[0], lat: o.center[1] }; bearing = o.bearing; }, easeTo(o) { center = { lng: o.center[0], lat: o.center[1] }; } };
  // MapLibre 4.7.1's camera (Transform.getCameraPosition): altitude = cos(pitch) * cameraToCenterDistance / pixelPerMeter +
  // elevation, with the zoom held at the map's max zoom (24 at most) and the elevation of the centre's ground
  map.setMaxZoom = z => { maxZoom = Math.min(24, z); }; map.getMaxZoom = () => maxZoom;
  map.transform.getCameraPosition = () => { const j = jumps[jumps.length - 1]; if (!j) return null;
    const mpp = 40075016.686 * Math.cos(j.center[1] * Math.PI / 180) / (512 * Math.pow(2, j.zoom));
    return { lngLat: { lng: j.center[0], lat: j.center[1] }, altitude: Math.cos(j.pitch * Math.PI / 180) * map.transform.cameraToCenterDistance * mpp + ground(j.center[0], j.center[1]) }; };
  const win = new ET();
  const g = { window: win, document: doc, performance: { now: () => now }, requestAnimationFrame: f => raf.push(f), setTimeout: (f) => 0, Math, Set, Map, WeakMap, Number, Object, console,
    addEventListener: (t, f, o) => win.addEventListener(t, f, o) };
  win.SIM = { map, blocks: [], info: s => { info = s; } }; g.SIM = win.SIM;
  const ctx = vm.createContext(g); g.window = g; Object.assign(g, { SIM: win.SIM });
  vm.runInContext(fs.readFileSync(file, 'utf8'), ctx, { filename: file });
  const frame = () => { const gap = GAPS[gi++ % GAPS.length]; now += gap; const q = raf; raf = []; for (const f of q) f(now); };
  const W = () => g.walkFps;
  const ptr = (el, type, x, y, id = 1, pointerType = 'touch') => el.dispatch(type, { clientX: x, clientY: y, pointerId: id, pointerType, button: 0 });
  return { W, frame, run: ms => { const end = now + ms; while (now < end) frame(); }, get now() { return now; }, map, joy, canvas, doc, win: g, jumps, ptr,
    key: (type, key) => doc.dispatch(type, { key, target: {} }), blur: () => win.dispatch('blur', {}), info: () => info,
    // the words on the page's own elements (a status line under the crosshair), tags stripped
    statusText: () => doc.body.children.map(c => String(c.innerHTML || c.textContent || '')).join(' ').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' '),
    // a camera altitude: the eye is d * cos(pitch) above the centre's ground (place() inverts this); read it back from the last jump
    eye: () => { const s = W().state(); return { ...s, eyeAbove: s.eyeZ - ground(s.lon, s.lat) }; } };
}
