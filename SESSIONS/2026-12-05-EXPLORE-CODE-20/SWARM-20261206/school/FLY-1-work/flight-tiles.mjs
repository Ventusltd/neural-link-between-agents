#!/usr/bin/env node
// FLY-1 (owner addendum 77, 7 Dec 2026 10:39): "The map is glitchy with black marks in satellite view at times use a mjs file
// to study ways in which the flight in satellite drone view can be smoother if necessary use more of the grid explorer style
// for flying and populating detail only when hovering".
//
// What this is: a Node module that replays Drone View flights through Drone View's OWN imagery code, read from pilot.js at
// cosmic 25f97a2 with `git show` (never checked out) and run in a vm sandbox: tileXY, tileLL, srcOpen, retryAt, tileDone,
// tileImg, tileAbandon, tileGeo, geoOf, tileAncestor, tileOrder, zFine, tileWindow, tileLevels, pumpPrefetch, tileSweep,
// pruneTiles, setBasis, projV, drawTriV, drawLevel and drawSat, imported by name; the report prints each one's line range.
// Only the browser around them is simulated: the clock, the Image element (a tile answers after a latency drawn from a
// profile, inside the page's own in-flight cap), and a canvas that records each imagery triangle drawSat draws (clip, then
// drawImage). A grid of screen points then says, frame by frame, what each point of the ground shows: imagery and at which
// zoom, or nothing (the ground colour #020507 under the stylised wire: a black mark).
//
// The strategies are written as patches to those same functions (text replacements that must match exactly once, plus a
// few helpers), so the one that wins is already the shape of the change to pilot.js:
//   (a) today; (b) the nearest loaded parent tile scaled up instead of black (and the parents asked for first);
//   (c) coarser detail while moving fast, full detail when hovering; (d) prefetch along the heading;
//   (e) priority by screen area, and what has left the screen cancelled; (f) Grid Explorer's way (MapLibre GL 4.7.1, the
//   library its overlay.html loads: quadtree cover of the view with coarser tiles far away, the nearest loaded parent up to
//   10 levels, 16 requests in parallel, requests that leave the view aborted); and three more the replays found:
//   (w) the fine window reaches the bottom of the screen (the low band), (n) a mesh quad crossing the near plane is cut,
//   not dropped, and a coarse floor out to the horizon (the far ground, ST-2's near-black at 2,500 m); and combinations.
// --sheet tests ST-2's reading of the live sheet (8 to 14 % near-black at 2,500 m, tilt 35, no tile failed) against the code.
//
// Run:   node flight-tiles.mjs                     every flight x strategy x latency profile; tables on stdout
//        node flight-tiles.mjs --quick             fewer flights (a smoke run)
//        node flight-tiles.mjs --json out.json     the numbers as JSON too;  --only a,b,bc  a subset of strategies
//        node flight-tiles.mjs --sheet             only the satellite-sheet check (ST-2's near-black share at 2,500 m)
//        PILOT_JS=<pkg>/pilot.js node pkgrun.mjs out-pkg.json   the package itself through every flight (the study's pkg column);
//        node summarise.mjs <out.json> a w b ...   the tables of FLY-1-STUDY.md
// Env:   COSMIC=/home/claude/cosmic REF=25f97a2    where pilot.js is read from (git show REF:tools/explore/theme/pilot.js)
//        PILOT_JS=<file>                           read this pilot.js instead (a package's: the same flights through the fix)
// Honest scope: flat ground (relief is ignored for coverage), no decode or raster time, no failed tiles (the live checks had
// none), HTTP/2 assumed (the page's own cap of 12 in flight is the only concurrency limit; --net-cap 6 tries HTTP/1.1's six).
// Latency profiles come from the live imagery checks (IG5's and V2-QA's run logs), stated in LATENCY below. Lane FLY-1. Apache-2.0.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import vm from 'node:vm';

const ARGS = process.argv.slice(2);
const arg = (k, d) => { const i = ARGS.indexOf(k); return i >= 0 ? ARGS[i + 1] : d; };
const has = k => ARGS.includes(k);
const COSMIC = process.env.COSMIC || '/home/claude/cosmic', REF = process.env.REF || '25f97a2';
const SRC = process.env.PILOT_JS ? fs.readFileSync(process.env.PILOT_JS, 'utf8')
  : execFileSync('git', ['-C', COSMIC, 'show', `${REF}:tools/explore/theme/pilot.js`], { encoding: 'utf8', maxBuffer: 64 << 20 });
const SRC_NAME = process.env.PILOT_JS ? process.env.PILOT_JS : `cosmic ${REF}:tools/explore/theme/pilot.js`;

// ------------------------------------------------------------------------------------------------ 1. import by name
const LINES = SRC.split('\n');
const lineStart = []; { let o = 0; for (const l of LINES) { lineStart.push(o); o += l.length + 1; } }
const lineOf = off => { let lo = 0, hi = lineStart.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (lineStart[m] <= off) lo = m; else hi = m - 1; } return lo + 1; };
function braceEnd(src, from) {   // index after the brace that closes the first '{' at or after from (strings and comments skipped)
  let i = src.indexOf('{', from), depth = 0, st = null;
  for (; i < src.length; i++) {
    const c = src[i], n = src[i + 1];
    if (st === '//') { if (c === '\n') st = null; continue; }
    if (st === '/*') { if (c === '*' && n === '/') { st = null; i++; } continue; }
    if (st) { if (c === '\\') { i++; continue; } if (c === st) st = null; continue; }
    if (c === '/' && n === '/') { st = '//'; i++; continue; }
    if (c === '/' && n === '*') { st = '/*'; i++; continue; }
    if (c === "'" || c === '"' || c === '`') { st = c; continue; }
    if (c === '{') depth++; else if (c === '}' && --depth === 0) return i + 1;
  }
  throw new Error('unbalanced braces after ' + from);
}
const IMPORTED = {};
function fn(name) {
  const m = new RegExp('^[ \\t]*function ' + name + '\\s*\\(', 'm').exec(SRC);
  if (!m) throw new Error(`${SRC_NAME} has no function ${name}`);
  const a = m.index + m[0].indexOf('function'), b = braceEnd(SRC, a);
  IMPORTED[name] = [lineOf(a), lineOf(b - 1)];
  return SRC.slice(a, b);
}
function varLine(name) {   // a one-line `var NAME ...;` statement, as written
  const m = new RegExp('^[ \\t]*var ' + name + '\\b[^\\n]*', 'm').exec(SRC);
  if (!m) throw new Error(`${SRC_NAME} has no var ${name}`);
  IMPORTED['var ' + name] = [lineOf(m.index), lineOf(m.index)];
  return m[0].trim();
}
const VARS = ['SAT', 'cam', 'flight', 'satFails', 'tiles', 'lat0', 'imgPause', 'TILE_RETRY', 'RAD', 'TILE_MAX', 'GEO', 'ancK', 'orderCache', 'ZFINE', 'Wd', 'NEAR',
  'lastMissing', 'VX', 'gstat', 'levelGot'];
const FNS = ['clamp', 'toLocal', 'toLL', 'tileXY', 'tileLL', 'retryAt', 'srcOpen', 'tileWake', 'tileDone', 'tileImg', 'tileAbandon', 'tileGeo', 'geoOf',
  'tileAncestor', 'tileOrder', 'zFine', 'tileWindow', 'tileLevels', 'prefetchArrival', 'preDrop', 'pumpPrefetch', 'tileSweep', 'pruneTiles',
  'ground', 'setBasis', 'projV', 'drawTriV', 'drawLevel', 'drawSat'];
// a package's pilot.js (PILOT_JS) may carry more: imported when present, so the same flights replay through the fix
const VARS_OPT = ['turn', 'MOVE_T', 'CLIP', 'floorLast'], FNS_OPT = ['askBase', 'motionK', 'floorWindow', 'clipQuad'];
const hasVar = n => new RegExp('^[ \\t]*var ' + n + '\\b', 'm').test(SRC), hasFn = n => new RegExp('^[ \\t]*function ' + n + '\\s*\\(', 'm').test(SRC);
const BASE = { vars: VARS.concat(VARS_OPT.filter(hasVar)).map(varLine), fns: Object.fromEntries(FNS.concat(FNS_OPT.filter(hasFn)).map(n => [n, fn(n)])) };

// ------------------------------------------------------------------------------------------------ 2. the browser around it
// Latency profiles (seconds; a tile's latency is median x e^(sigma N(0,1)), seeded). From the live imagery checks:
//   runner: the satellite sheet on GitHub's runners (V2-QA logs sheet-dv6-*.log, r47791886427-sheet-*.log; IG5-SHEET lines):
//           34 to 43 tiles per cell, cells 3.4 to 3.7 s apart of which at least 1.5 s is the "no new tile" settle, so <= ~2.1 s
//           for 3 to 4 rounds of 12: <= ~0.6 s a tile, in Chromium and WebKit alike. Median 0.45 s, sigma 0.35.
//   slow:   the slowest live check (IG5-LIVE webkit, 2026-12-07T09:49:44Z: 43 tiles, "seconds": 8.0 including the boot and the
//           1.5 s settle): read as the worst case, about 4 rounds in ~6.5 s, so ~1.6 s a round. Median 1.2 s, sigma 0.6
//           (a phone on a weak signal is in this range; an assumption, not a measurement of a phone).
const LATENCY = { runner: { med: 0.45, sigma: 0.35 }, slow: { med: 1.2, sigma: 0.6 } };
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function gauss(r) { let u = 0, v = 0; while (u === 0) u = r(); while (v === 0) v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }

const W = 390, H = 844, STEP = 6, FPS = 30, MEASURE_EVERY = 2;              // phone screen (CSS px) and the sample grid's spacing
const NX = Math.floor(W / STEP), NY = Math.floor(H / STEP);
const EQ = 40075016.686;

function makeWorld(strat, prof, seed, netCap) {
  const clock = { t: 0 };
  const R = rng(seed);
  const net = { pending: new Set(), n: 0, aborted: 0, loaded: 0, wasted: 0, active: 0, cap: netCap || Infinity, queue: [] };
  const stats = { gridDrawn: 0 };
  const rec = { tris: [], path: [], clip: null };
  class SimImage {
    constructor() { this._src = ''; this.onload = this.onerror = null; this.crossOrigin = null; }
    get src() { return this._src; }
    set src(v) {
      v = String(v || ''); this._src = v;
      if (!v) { if (net.pending.delete(this)) { net.aborted++; net.active--; } else { const qi = net.queue.indexOf(this); if (qi >= 0) { net.queue.splice(qi, 1); net.aborted++; } } return; }
      const m = /\/tile\/(\d+)\/(\d+)\/(\d+)/.exec(v); this._z = +m[1]; this._y = +m[2]; this._x = +m[3]; this._drawn = false; this._t0 = clock.t;
      this._lat = prof.med * Math.exp(prof.sigma * gauss(R)); net.n++;
      if (net.active < net.cap) { net.active++; this._due = clock.t + this._lat; net.pending.add(this); } else net.queue.push(this);
    }
  }
  const cxRec = {
    save() {}, restore() { rec.clip = null; }, beginPath() { rec.path.length = 0; }, moveTo(x, y) { rec.path.push(x, y); }, lineTo(x, y) { rec.path.push(x, y); },
    closePath() {}, clip() { rec.clip = rec.path.slice(0, 6); }, setTransform() {}, fillRect() {}, stroke() {}, fill() {},
    drawImage(im) { if (rec.clip) { rec.tris.push(rec.clip, im); im._drawn = true; } }
  };
  const ctx = vm.createContext({ Math, Float32Array, Object, Array, JSON, Infinity, NaN, isFinite, console, Number, String });
  ctx.performance = { now: () => clock.t * 1000 };
  vm.runInContext(BASE.vars.join('\n'), ctx, { filename: 'pilot.js (vars)' });
  const fns = { ...BASE.fns };
  for (const [name, from, to] of strat.patches || []) {
    if (!(name in fns)) throw new Error('patch on unknown function ' + name);
    const n = fns[name].split(from).length - 1;
    if (n !== 1) throw new Error(`strategy ${strat.id}: patch on ${name} matches ${n} times: ${from}`);
    fns[name] = fns[name].replace(from, () => to);
  }
  vm.runInContext(Object.values(fns).join('\n'), ctx, { filename: 'pilot.js (functions, ' + strat.id + ')' });
  Object.assign(ctx, { Image: SimImage, PILOT: {}, credits() {}, NO_NET: false, imgOff: false, mode: 'sat', cv: { width: W }, cx: cxRec, demOK: false, gsrc: null,
    drawGrid() { stats.gridDrawn++; } });
  ctx.Wd = W; ctx.Ht = H; ctx.Fbase = Math.max(W, H) * 0.62; ctx.F = ctx.Fbase;   // pilot.js:1038 resize()
  if (strat.extra) vm.runInContext(strat.extra, ctx, { filename: 'strategy ' + strat.id });
  if (strat.init) strat.init(ctx);
  return { ctx, clock, net, stats, rec };
}

// the floating origin (pilot.js:156-159, setOrigin, without the layers it also moves)
function setOrigin(ctx, lat, lon) {
  const c = ctx.toLL(ctx.cam.x, ctx.cam.y);
  ctx.lat0 = lat; ctx.lon0 = lon; ctx.kx = 111320 * Math.cos(lat * Math.PI / 180); ctx.originVer++;
  const q = ctx.toLocal(c[0], c[1]); ctx.cam.x = q[0]; ctx.cam.y = q[1];
}

// ------------------------------------------------------------------------------------------------ 3. what the screen shows
// For each sample point below the horizon: the ground point (flat ground at 0), and which imagery triangle drawn last covers it.
function groundPoint(ctx, sx, sy) {
  const b = ctx.basis, a = (sx - W / 2) / ctx.F, c = (H / 2 - sy) / ctx.F;
  const dx = b.r[0] * a + b.up[0] * c + b.fw[0], dy = b.r[1] * a + b.up[1] * c + b.fw[1], dz = b.up[2] * c + b.fw[2];
  if (dz >= -1e-6) return null;
  const t = -ctx.cam.z / dz;
  return [ctx.cam.x + dx * t, ctx.cam.y + dy * t, t * Math.hypot(dx, dy, dz)];
}
const COV = new Int8Array(NX * NY);
function rasterise(T) {   // painter's order: the last imagery triangle over a sample point is what it shows (its image's zoom)
  COV.fill(-1);
  for (let i = 0; i < T.length; i += 2) {
    const p = T[i], z = T[i + 1]._z;
    const x0 = p[0], y0 = p[1], x1 = p[2], y1 = p[3], x2 = p[4], y2 = p[5];
    const bx0 = Math.max(0, Math.ceil(Math.min(x0, x1, x2) / STEP - 0.5)), bx1 = Math.min(NX - 1, Math.floor(Math.max(x0, x1, x2) / STEP - 0.5));
    const by0 = Math.max(0, Math.ceil(Math.min(y0, y1, y2) / STEP - 0.5)), by1 = Math.min(NY - 1, Math.floor(Math.max(y0, y1, y2) / STEP - 0.5));
    if (bx1 < bx0 || by1 < by0) continue;
    const d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2); if (!d) continue;
    for (let gy = by0; gy <= by1; gy++) {
      const py = (gy + 0.5) * STEP;
      for (let gx = bx0; gx <= bx1; gx++) {
        const px = (gx + 0.5) * STEP;
        const l0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / d, l1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / d;
        if (l0 >= -1e-6 && l1 >= -1e-6 && l0 + l1 <= 1 + 1e-6) COV[gy * NX + gx] = z;
      }
    }
  }
}
// sets: per level drawn, a Set of 'x/y' at its zoom (what the strategy wants); zs: their zooms
function measureFrame(w, info) {
  const { ctx, rec } = w; rasterise(rec.tris);
  const cam = ctx.cam, b = ctx.basis, F = ctx.F;
  const hy = H / 2 + Math.tan(cam.pitch) * F;   // pilot.js:1073 drawSky
  const lat0 = ctx.lat0, lon0 = ctx.lon0, kx = ctx.kx;
  const cosl = Math.cos((lat0 + cam.y / 111320) * Math.PI / 180), K = Math.log2(EQ * cosl * F / 256);
  let ground = 0, black = 0, blackIn = 0, sharp = 0, lagSum = 0, lagN = 0;
  const zf = info.zFull, sets = info.sets, zs = info.zs;
  for (let gy = 0; gy < NY; gy++) {
    const py = (gy + 0.5) * STEP; if (py <= hy + 2) continue;
    const c = (H / 2 - py) / F, dz = b.up[2] * c + b.fw[2]; if (dz >= -1e-6) continue;
    const t = -cam.z / dz, ux = b.up[0] * c + b.fw[0], uy = b.up[1] * c + b.fw[1];
    for (let gx = 0; gx < NX; gx++) {
      const a = ((gx + 0.5) * STEP - W / 2) / F, dx = b.r[0] * a + ux, dy = b.r[1] * a + uy;
      ground++;
      const z = COV[gy * NX + gx];
      if (z < 0) {
        black++;
        if (sets) {   // inside what the strategy wants (one of the levels it drew)?
          const lat = lat0 + (cam.y + dy * t) / 111320, lon = lon0 + (cam.x + dx * t) / kx, r = lat * Math.PI / 180;
          const fx = (lon + 180) / 360, fy = (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2;
          for (let i = 0; i < zs.length; i++) { const n = 2 ** zs[i]; if (sets[i].has(Math.floor(fx * n) * 4194304 + Math.floor(fy * n))) { blackIn++; break; } }
        }
        continue;
      }
      const s = t * Math.sqrt(dx * dx + dy * dy + dz * dz), zref = Math.min(18, Math.floor(K - Math.log2(s)));
      if (gx >= NX * 0.2 && gx < NX * 0.8) { lagSum += Math.max(0, zref - z); lagN++; }
      if (z >= Math.min(zf, zref)) sharp++;
    }
  }
  return { ground, black, blackIn, sharp, lag: lagN ? lagSum / lagN : 0, tris: rec.tris.length / 2 };
}

// ------------------------------------------------------------------------------------------------ 4. the strategies
// Each is a set of patches on the imported functions (each must match exactly once) and helpers run in the same sandbox.
const H_MOTION = `
// (c) populating detail only when hovering: while the fine window moves faster than one fine tile in MOVE_T seconds, the
// fine tiles are not asked for; the motion level zM (the zoom whose tile the window takes MOVE_T s to cross, at most three
// levels coarser) is asked for in their place, and drawLevel shows it as the fine cells' nearest loaded parent. Hovering or
// slow, the fine tiles are asked for as today. vEff is the ground speed of the window centre: the camera's speed plus the
// turn's sweep of the point ahead; it rises at once and falls with a 0.4 s time constant (no flicker between zooms).
var MOVE_T = 4, vEff = 0, lastYaw = null, lastT = 0, zMot = 99;
function motionStep(agl) {
  var t = performance.now() / 1000, dt = Math.max(1e-3, t - lastT), d = lastYaw == null ? 0 : (cam.yaw - lastYaw) % (2 * Math.PI);
  if (d > Math.PI) d -= 2 * Math.PI; else if (d < -Math.PI) d += 2 * Math.PI;
  lastYaw = cam.yaw; lastT = t;
  var ahead = clamp(agl / Math.tan(Math.max(0.12, -cam.pitch)), 300, Math.max(30000, agl * 1.5)) * 0.6;
  var v = Math.abs(cam.speed) + Math.abs(d) / dt * ahead;
  vEff = v >= vEff ? v : vEff + (v - vEff) * Math.min(1, dt / 0.4);
  var lat = toLL(cam.x, cam.y)[0];
  zMot = vEff < 0.5 ? 99 : Math.floor(Math.log(40075016.686 * Math.cos(lat * RAD) / (vEff * MOVE_T)) / Math.LN2);
}
function askFine(w) {   // the fine window's request: its own tiles when slow, else its cells' parents at the motion level
  var k = clamp(w.z - zMot, 0, 3), seen = {}, got = levelGot[0];
  for (var n = 0; n < w.list.length; n++) {
    var x = w.list[n][0], y = w.list[n][1], tl;
    if (!k) tl = tileImg(x, y, w.z);
    else { tl = tiles[w.z + '/' + x + '/' + y] || null; var key = (x >> k) + '/' + (y >> k); if (!seen[key]) { seen[key] = 1; var p = tileImg(x >> k, y >> k, w.z - k); if (p) p.used = frameNo; } }
    got[n] = tl; if (tl) tl.used = frameNo;
  }
}
`;
const P_MOTION = [
  ['drawSat', 'var cl = toLL(cam.x, cam.y), lv', 'motionStep(agl); var cl = toLL(cam.x, cam.y), lv'],
  ['drawSat', 'ask = q === 0 || !flight; got.length = li.length;', 'ask = q === 0 || !flight; got.length = li.length; if (q === 0 && !flight) { askFine(lv[0]); continue; }']
];
const H_BOTTOM = `
// (w) the fine window reaches the bottom of the screen: its centre is brought back so that, wherever the tile grid falls, the
// window's near edge (R tiles before the centre's tile) is behind the ground point at the screen's bottom edge. Low down (z18,
// under ~80 m) the window centred 0.6 x ahead began up to 90 m in front of that point, and the coarser levels cannot fill
// the gap: drawLevel skips every mesh quad with a corner behind the near plane (pilot.js:1150), and the quad under the
// camera of a z15 or z13 tile is 181 m or 724 m across.
function bottomAhead(agl, pitch, z, R, lat) {
  var below = -pitch + Math.atan((Ht / 2) / F), d = below >= 1.5 ? 0 : agl / Math.tan(below);
  return d + R * 40075016.686 * Math.cos(lat * RAD) / Math.pow(2, z) * 0.9;
}
`;
const P_BOTTOM = [['tileWindow', "la = lat + Math.cos(yaw) * ahead / 111320;", "ahead = Math.min(ahead, bottomAhead(agl, pitch, z, Wd < 600 ? (z < 15 ? 2 : 1) : 2, lat)); la = lat + Math.cos(yaw) * ahead / 111320;"]];
const H_PARENT = `
// (b) the nearest loaded parent, scaled up, instead of black: the ancestor search goes up to ANC_UP levels (MapLibre's
// maxOverzooming is 10), and the 1 to 4 parents three levels up that cover the fine window are asked for first, every frame,
// so a parent is there to draw (as the arrival prefetch already does: coarse first, K08).
var ANC_UP = 10;
function requestBase(lv) {
  var w = lv[0], k = Math.min(3, w.z - 5), seen = {};
  if (k < 1) return;
  for (var n = 0; n < w.list.length; n++) {
    var px = w.list[n][0] >> k, py = w.list[n][1] >> k, key = px + '/' + py;
    if (seen[key]) continue; seen[key] = 1;
    var t = tileImg(px, py, w.z - k); if (t) t.used = frameNo;
  }
}
`;
const P_PARENT = [
  ['tileAncestor', 'k <= 3 && z - k >= 0', 'k <= ANC_UP && z - k >= 0'],
  ['drawSat', 'if (flight) pumpPrefetch();', 'if (flight) pumpPrefetch(); requestBase(lv);']
];
const H_AHEAD = `
// (d) prefetch along the heading: once the view's own tiles are asked for, the fine window LEAD_S seconds ahead (turn
// included) is asked for with whatever slots are left.
var LEAD_S = 3, lastYawD = null, lastTD = 0, yawRateD = 0;
function prefetchAhead(agl) {
  var t = performance.now() / 1000, dt = Math.max(1e-3, t - lastTD);
  if (lastYawD != null) yawRateD = yawRateD * 0.8 + 0.2 * ((((cam.yaw - lastYawD) % (2 * Math.PI)) + 3 * Math.PI) % (2 * Math.PI) - Math.PI) / dt;
  lastYawD = cam.yaw; lastTD = t;
  var d = Math.abs(cam.speed) * LEAD_S; if (d < 30 && Math.abs(yawRateD) < 0.05) return;
  var yaw = cam.yaw + yawRateD * LEAD_S, ll = toLL(cam.x + Math.sin(cam.yaw) * d, cam.y + Math.cos(cam.yaw) * d);
  var w = tileWindow(ll[0], ll[1], agl, yaw, cam.pitch);
  for (var n = 0; n < w.list.length; n++) { var tl = tileImg(w.list[n][0], w.list[n][1], w.z); if (tl) tl.used = frameNo; }
}
`;
const P_AHEAD = [['drawSat', 'for (q = lv.length - 1; q >= 0; q--)', 'prefetchAhead(agl); for (q = lv.length - 1; q >= 0; q--)']];
const H_AREA = `
// (e) priority by screen area: every tile of every level is looked up (no request) and measured on screen (its corners
// projected, the box clipped to the canvas); the ones with screen area are asked for largest first; a tile with none is not
// asked for at all. Cancelling: every 5 frames a tile still loading whose box has left the canvas is abandoned.
function screenArea(x, y, z) {
  var G = geoOf(x, y, z), nx = G.nw[0], ny = G.nw[1], w0 = G.se[0] - nx, h0 = G.se[1] - ny, bx0 = 1e9, by0 = 1e9, bx1 = -1e9, by1 = -1e9, front = 0;
  for (var c = 0; c < 4; c++) { projV(nx + w0 * (c & 1), ny + h0 * (c >> 1), 0, 60 + c); if (VZ[60 + c] > NEAR * 4) { front++; bx0 = Math.min(bx0, VX[60 + c]); bx1 = Math.max(bx1, VX[60 + c]); by0 = Math.min(by0, VY[60 + c]); by1 = Math.max(by1, VY[60 + c]); } }
  if (!front) return 0;
  if (front < 4) { by1 = Ht; bx0 = Math.min(bx0, 0); bx1 = Math.max(bx1, Wd); }   // reaches under the camera: open towards the bottom
  var ax0 = Math.max(0, bx0), ax1 = Math.min(Wd, bx1), ay0 = Math.max(0, by0), ay1 = Math.min(Ht, by1);
  return ax1 > ax0 && ay1 > ay0 ? (ax1 - ax0) * (ay1 - ay0) : 0;
}
var AREA_Q = [], AREA_FROM = 0;   // AREA_FROM 1: the fine level is asked for by (c)'s askFine, the rest by area
function requestByArea(lv) {
  AREA_Q.length = 0;
  if (AREA_FROM) askFine(lv[0]);
  for (var q = AREA_FROM; q < lv.length; q++) {
    var got = levelGot[q], li = lv[q].list, zq = lv[q].z; got.length = li.length;
    for (var n = 0; n < li.length; n++) {
      var tl = got[n] = tiles[zq + '/' + li[n][0] + '/' + li[n][1]] || null; if (tl) tl.used = frameNo;
      if (tl && (tl.ok || tl.loading)) continue;
      var a = screenArea(li[n][0], li[n][1], zq); if (a > 0) AREA_Q.push([a, q, n]);
    }
  }
  AREA_Q.sort(function (p, r) { return r[0] - p[0] || p[1] - r[1]; });
  for (var i = 0; i < AREA_Q.length; i++) { var e = AREA_Q[i], L = lv[e[1]], c = L.list[e[2]], t = tileImg(c[0], c[1], L.z); if (t) { t.used = frameNo; levelGot[e[1]][e[2]] = t; } }
}
function sweepOffscreen() { for (var i = pend.length - 1; i >= 0; i--) { var t = pend[i]; if (t.used !== frameNo && !(pre && t.pre === pre.id) && screenArea(t.x, t.y, t.z) <= 0) tileAbandon(t); } }
`;
const REQ_LOOP = `for (var q = 0; q < lv.length; q++) {
      var got = levelGot[q], li = lv[q].list, zq = lv[q].z, ask = q === 0 || !flight; got.length = li.length;
      for (var n = 0; n < li.length; n++) { var tl = got[n] = ask ? tileImg(li[n][0], li[n][1], zq) : tiles[zq + '/' + li[n][0] + '/' + li[n][1]] || null; if (tl) tl.used = frameNo; }
    }`;
const P_AREA = [
  ['drawSat', REQ_LOOP, 'requestByArea(lv);'],
  ['drawSat', 'if (frameNo % 15 === 0) tileSweep(lv);', 'if (frameNo % 5 === 0) sweepOffscreen();']
];
// (f) Grid Explorer: MapLibre GL 4.7.1 (overlay.html:4-5 loads it; maplibre-gl-dev.js lines cited) applied to Drone View's camera.
//   coveringTiles (50100-50190): a quadtree from z0, nodes that touch the view kept; a node is split while its distance from
//     the reference point (the camera, as with terrain on: Grid Explorer calls setTerrain, overlay.html:302) is within
//     radius + 2^(maxZ - z) - 2 tiles of maxZ (radius 2/256*512 = 4 with terrain, line 50120), so far ground is coarser;
//     the view reaches 85 % of the way to the horizon (getHorizon, 50383-50385; farZ 50560-50571);
//   maxZ: coveringZoomLevel = round(zoom + 1) for 256 px raster tiles, the source's maxzoom 17 (overlay.html:43) over-zoomed;
//   order: by distance from the centre in maxZ units with each tile's own x, y (line 50176, as written);
//   requests: at most MAX_PARALLEL_IMAGE_REQUESTS 16 (1521; 8 only while isMoving(), which jumpTo, Grid Explorer's flight,
//     does not hold: overlay.html:147); a tile that leaves the wanted set is removed and its request aborted (41463, 36650);
//   missing tiles: the nearest loaded parent up to maxOverzooming 10 levels (41614, 41328-41348) drawn scaled.
const H_GE = `
var ANC_UP = 10, GE_LIST = [];
function geCover(lat, lon, agl, yaw, pitch) {
  // the view on flat ground: rays through the screen corners, the far edge at 85 % of the way to the horizon row
  var hy = Ht / 2 + Math.tan(pitch) * F, top = Math.max(0, Ht / 2 - 0.85 * (Ht / 2 - hy)), poly = [];
  [[0, Ht], [Wd, Ht], [Wd, top], [0, top]].forEach(function (s) {
    var b = basis, a = (s[0] - Wd / 2) / F, c = (Ht / 2 - s[1]) / F, dx = b.r[0] * a + b.up[0] * c + b.fw[0], dy = b.r[1] * a + b.up[1] * c + b.fw[1], dz = b.up[2] * c + b.fw[2];
    var t = dz < -1e-4 ? cam.z / -dz : 1e7; poly.push([cam.x + dx * t, cam.y + dy * t]);
  });
  // maxZ: MapLibre's zoom for this camera = the scale at the screen centre (m per px), + 1 for 256 px tiles, rounded, <= 17
  var c0 = poly.length ? null : null, b = basis, cd = -b.fw[2], dist = cd > 1e-3 ? cam.z / cd : 1e7;
  var cosl = Math.cos(lat * RAD), zMap = Math.log(40075016.686 * cosl / (512 * dist / F)) / Math.LN2, maxZ = Math.max(5, Math.min(17, Math.round(zMap + 1)));
  var n = Math.pow(2, maxZ), cp = tileXY(lat, lon, maxZ), cl = toLL(cam.x + b.fw[0] * dist, cam.y + b.fw[1] * dist), cc = tileXY(cl[0], cl[1], maxZ);
  var out = [], stack = [[0, 0, 0]], R = 4;
  while (stack.length) {
    var it = stack.pop(), z = it[2], x = it[0], y = it[1];
    if (!touches(poly, x, y, z)) continue;
    var s = Math.pow(2, maxZ - z), dx = Math.max(x * s - cp[0], 0, cp[0] - (x + 1) * s), dy = Math.max(y * s - cp[1], 0, cp[1] - (y + 1) * s);
    if (z === maxZ || (Math.max(dx, dy) > R + s - 2 && z >= 0)) { out.push([x, y, z, (cc[0] - 0.5 - x) * (cc[0] - 0.5 - x) + (cc[1] - 0.5 - y) * (cc[1] - 0.5 - y)]); continue; }
    for (var i = 0; i < 4; i++) stack.push([2 * x + (i % 2), 2 * y + (i >> 1), z + 1]);
  }
  out.sort(function (p, q) { return p[3] - q[3]; });
  GE_LIST = out;
  var by = {}; out.forEach(function (t) { (by[t[2]] = by[t[2]] || []).push([t[0], t[1]]); });
  var zs = Object.keys(by).map(Number).sort(function (a, b) { return b - a; });
  return zs.map(function (z) { var tc = tileXY(lat, lon, z); return { z: z, R: 0, fx: tc[0], fy: tc[1], list: by[z] }; });
}
var RECTS = {}, RECTS_OV = -1, RECTS_N = 0;
function touches(poly, x, y, z) {   // the tile's ground rectangle against the view's ground quadrilateral (separating axes)
  if (RECTS_OV !== originVer || RECTS_N > 20000) { RECTS = {}; RECTS_OV = originVer; RECTS_N = 0; }
  var key = z + '/' + x + '/' + y, rr = RECTS[key];
  if (!rr) { var a = tileLL(x, y, z), b2 = tileLL(x + 1, y + 1, z), p = toLocal(a[0], a[1]), q = toLocal(b2[0], b2[1]); rr = RECTS[key] = [Math.min(p[0], q[0]), Math.max(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[1], q[1])]; RECTS_N++; }
  var rx0 = rr[0], rx1 = rr[1], ry0 = rr[2], ry1 = rr[3];
  var px0 = 1e18, px1 = -1e18, py0 = 1e18, py1 = -1e18;
  for (var i = 0; i < 4; i++) { px0 = Math.min(px0, poly[i][0]); px1 = Math.max(px1, poly[i][0]); py0 = Math.min(py0, poly[i][1]); py1 = Math.max(py1, poly[i][1]); }
  if (px1 < rx0 || px0 > rx1 || py1 < ry0 || py0 > ry1) return false;
  var R4 = [[rx0, ry0], [rx1, ry0], [rx1, ry1], [rx0, ry1]];
  for (i = 0; i < 4; i++) {
    var e0 = poly[i], e1 = poly[(i + 1) % 4], nx = e1[1] - e0[1], ny = e0[0] - e1[0], mn = 1e30, mx = -1e30, pmn = 1e30, pmx = -1e30;
    for (var k = 0; k < 4; k++) { var d = R4[k][0] * nx + R4[k][1] * ny; mn = Math.min(mn, d); mx = Math.max(mx, d); var e = poly[k][0] * nx + poly[k][1] * ny; pmn = Math.min(pmn, e); pmx = Math.max(pmx, e); }
    if (mx < pmn || mn > pmx) return false;
  }
  return true;
}
function geRequest(lv) {
  var want = {};
  for (var q = 0; q < lv.length; q++) { var got = levelGot[q] || (levelGot[q] = []), li = lv[q].list, zq = lv[q].z; got.length = li.length;
    for (var n = 0; n < li.length; n++) { want[zq + '/' + li[n][0] + '/' + li[n][1]] = 1; var tl = got[n] = tiles[zq + '/' + li[n][0] + '/' + li[n][1]] || null; if (tl) tl.used = frameNo; } }
  for (var i = 0; i < GE_LIST.length; i++) { var c = GE_LIST[i], t = tileImg(c[0], c[1], c[2]); if (t) t.used = frameNo; }
  for (q = 0; q < lv.length; q++) for (n = 0; n < lv[q].list.length; n++) levelGot[q][n] = tiles[lv[q].z + '/' + lv[q].list[n][0] + '/' + lv[q].list[n][1]] || null;
  for (i = pend.length - 1; i >= 0; i--) if (!want[pend[i].z + '/' + pend[i].x + '/' + pend[i].y]) tileAbandon(pend[i]);   // removed: aborted
}
`;
const P_GE = [
  ['tileAncestor', 'k <= 3 && z - k >= 0', 'k <= ANC_UP && z - k >= 0'],
  ['drawSat', 'lv = tileLevels(cl[0], cl[1], agl, cam.yaw, cam.pitch)', 'lv = geCover(cl[0], cl[1], agl, cam.yaw, cam.pitch)'],
  ['drawSat', REQ_LOOP, 'geRequest(lv);'],
  ['drawSat', 'if (frameNo % 15 === 0) tileSweep(lv);', ''],
  ['tileImg', 'inflight >= TILE_MAX', 'inflight >= 16']
];
// a coarse floor to the horizon (for the dark edge, ST-2): a camera-centred ring at the zoom where 5 tiles span the view's
// ground out to 85 % of the horizon row, asked for first and drawn under everything (like the z13 cover, at any height).
const H_NEAR = `
// (n) a mesh quad that crosses the near plane is clipped to it, not skipped (pilot.js:1150 skipped it), so a coarse level
// draws up to the camera: the z15 / z13 quads under a low camera, and every big tile of a coarse floor.
var CX = new Float32Array(64), CY = new Float32Array(64), QP = [];
function clipQuad(im, dpr, o0, o1, o2, o3, ua, ub, va, vb, near) {
  var src = [[o0, ua, va], [o1, ub, va], [o2, ub, vb], [o3, ua, vb]], out = [], i;
  for (i = 0; i < 4; i++) {
    var A = src[i], B = src[(i + 1) % 4], za = VZ[A[0]], zb = VZ[B[0]];
    if (za >= near) out.push([CX[A[0]], CY[A[0]], za, A[1], A[2]]);
    if ((za >= near) !== (zb >= near)) { var t = (near - za) / (zb - za);
      out.push([CX[A[0]] + (CX[B[0]] - CX[A[0]]) * t, CY[A[0]] + (CY[B[0]] - CY[A[0]]) * t, near, A[1] + (B[1] - A[1]) * t, A[2] + (B[2] - A[2]) * t]); }
  }
  if (out.length < 3) return false;
  var x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (i = 0; i < out.length; i++) { var o = 50 + i; VX[o] = Wd / 2 + out[i][0] * F / out[i][2]; VY[o] = Ht / 2 - out[i][1] * F / out[i][2]; VZ[o] = out[i][2];
    x0 = Math.min(x0, VX[o]); x1 = Math.max(x1, VX[o]); y0 = Math.min(y0, VY[o]); y1 = Math.max(y1, VY[o]); }
  if (x1 < 0 || x0 > Wd || y1 < 0 || y0 > Ht) return false;
  for (i = 1; i + 1 < out.length; i++) drawTriV(im, dpr, 50, 50 + i, 51 + i, out[0][3], out[0][4], out[i][3], out[i][4], out[i + 1][3], out[i + 1][4]);
  return true;
}
`;
const P_NEAR = [
  ['projV', 'VZ[o] = d;', 'VZ[o] = d; CX[o] = x; CY[o] = y;'],
  ['drawLevel', 'if (VZ[o0] < near || VZ[o1] < near || VZ[o2] < near || VZ[o3] < near) continue;',
   'if (VZ[o0] < near || VZ[o1] < near || VZ[o2] < near || VZ[o3] < near) { if (clipQuad(im, dpr, o0, o1, o2, o3, ox + s * i / N, ox + s * (i + 1) / N, oy + s * j / N, oy + s * (j + 1) / N, near)) { st.quads++; drew = true; } continue; }']
];
const H_FLOOR = `
// the far ground (ST-2's near-black at 2,500 m): a camera-centred 3 x 3 floor at the zoom whose tile is at least two thirds
// of the way to the geometric horizon (sqrt(2 R h), as pilot-horizon.js's limb), so it reaches the horizon; asked for after
// the view's own tiles and drawn under everything with a 2 x 2 mesh (it shows only far away). Needs (n): its big tiles cross
// the near plane.
function floorLevel(lat, lon, agl) {
  var reach = Math.min(Math.sqrt(2 * 6378137 * Math.max(15, agl)), 400000);
  var z = clamp(Math.floor(Math.log(40075016.686 * Math.cos(lat * RAD) * 1.5 / reach) / Math.LN2), 3, 12), t = tileXY(lat, lon, z);
  return { z: z, R: 1, fx: t[0], fy: t[1], list: tileOrder(t[0], t[1], 1), floor: true };
}
`;
const P_FLOOR = [
  ['drawSat', 'w = lv[0];', 'w = lv[0]; var fl = floorLevel(cl[0], cl[1], agl); if (fl.z < lv[lv.length - 1].z) { lv.push(fl); levelGot[lv.length - 1] = levelGot[lv.length - 1] || []; }'],
  ['drawSat', 'var m = drawLevel(lv[q], levelGot[q], q === 0, L, flat, NM, dpr);', 'var m = drawLevel(lv[q], levelGot[q], q === 0, L, flat, lv[q].floor ? 2 : NM, dpr);']
];

function strat(id, name, parts) {
  const s = { id, name, patches: [], extra: 'var LAST_LV = null;\n' };
  for (const p of parts) { s.patches.push(...p.patches); s.extra += p.extra || ''; }
  s.patches.push(['drawSat', 'st.missing = missing;', 'st.missing = missing; LAST_LV = lv;']);   // the study reads the levels drawn (no behaviour change)
  return s;
}
const PARENT = { patches: P_PARENT, extra: H_PARENT }, MOTION = { patches: P_MOTION, extra: H_MOTION }, AHEAD = { patches: P_AHEAD, extra: H_AHEAD },
  AREA = { patches: P_AREA, extra: H_AREA }, GE = { patches: P_GE, extra: H_GE }, FLOOR = { patches: P_FLOOR, extra: H_FLOOR }, NEARC = { patches: P_NEAR, extra: H_NEAR }, BOTTOM = { patches: P_BOTTOM, extra: H_BOTTOM };
const STRATS = [
  strat('a', '(a) today', []),
  strat('b', '(b) nearest parent', [PARENT]),
  strat('c', '(c) detail when hovering', [MOTION]),
  strat('d', '(d) prefetch ahead', [AHEAD]),
  strat('e', '(e) screen-area priority', [AREA]),
  strat('f', '(f) Grid Explorer', [GE]),
  strat('w', '(w) window to the screen bottom', [BOTTOM]),
  strat('bw', '(b)+(w)', [PARENT, BOTTOM]),
  strat('bcw', '(b)+(c)+(w)', [PARENT, MOTION, BOTTOM]),
  Object.assign(strat('bcwe', '(b)+(c)+(w)+(e)', [PARENT, { patches: [P_MOTION[0]], extra: H_MOTION }, BOTTOM, AREA]), { init: c => { c.AREA_FROM = 1; } }),
  strat('n', '(n) near-plane clip', [NEARC]),
  strat('bcwn', '(b)+(c)+(w)+(n)', [PARENT, MOTION, BOTTOM, NEARC]),
  strat('bcwnF', '(b)+(c)+(w)+(n)+floor', [PARENT, MOTION, BOTTOM, NEARC, FLOOR]),
  Object.assign(strat('bcwenF', '(b)+(c)+(w)+(e)+(n)+floor', [PARENT, { patches: [P_MOTION[0]], extra: H_MOTION }, BOTTOM, AREA, NEARC, FLOOR]), { init: c => { c.AREA_FROM = 1; } })
];

// ------------------------------------------------------------------------------------------------ 5. flights
// The camera is moved as the core moves it (pilot.js:1396-1404: yaw, then position along the heading; 1424: the field of view
// narrows with speed); the pitch is the core's default -0.32 rad (pilot.js:139). Speeds the stick or JOY-1's accelerator can
// reach: the law's FAST top is 34 m/s at 68 m, 160 m/s at 320 m, 342 m/s at 900 m (pilot.js:1347-1352 LAW.cap with boost),
// so 77 and 136 m/s at 68 m are reachable only by a module's cruise (PILOT.setSpeed); they are flown anyway and marked.
const START = { lat: 53.72, lon: -1.06, hdg: 242 };   // the owner's screenshot pose (JOY-1-COMPARE.md)
function lawFastTop(agl) { const h = Math.max(15, agl), v = Math.max(Math.min(0.25 * h, 250), 0.05 * h); return Math.max(10, Math.min(2 * v, Math.max(160, 0.38 * h))); }
function flights(quick) {
  const F = [];
  for (const h of [68, 320, 900]) F.push({ id: `hover-${h}`, kind: 'hover', agl: h, warm: 0, seg: [{ t: 12, v: 0, yr: 0 }] });
  for (const h of [68, 320, 900]) for (const v of [10, 30, 77, 136]) {
    if (quick && !(v === 30 || v === 136)) continue;
    F.push({ id: `fly-${v}-at-${h}`, kind: 'straight', agl: h, v, warm: 6, reach: v <= lawFastTop(h), seg: [{ t: 20, v, yr: 0 }, { t: 10, v: 0, yr: 0 }] });
  }
  for (const h of [320, 900]) F.push({ id: `turn-30-at-${h}`, kind: 'turn', agl: h, warm: 6, seg: [{ t: 7, v: 30, yr: 0.9 }, { t: 7, v: 30, yr: -0.9 }, { t: 8, v: 0, yr: 0 }] });
  F.push({ id: 'spin-at-320', kind: 'turn', agl: 320, warm: 6, seg: [{ t: 7, v: 0, yr: 0.9 }, { t: 8, v: 0, yr: 0 }] });
  F.push({ id: 'climb-68-to-900', kind: 'climb', agl: 68, warm: 6, seg: [{ t: 7, v: 0, yr: 0, lift: 1 }, { t: 8, v: 0, yr: 0 }] });
  if (!quick) F.push({ id: 'national-1000-at-10km', kind: 'straight', agl: 10000, v: 1000, warm: 6, reach: true, extra: 'VEH-1', seg: [{ t: 20, v: 1000, yr: 0 }, { t: 10, v: 0, yr: 0 }] });
  return F;
}

// ------------------------------------------------------------------------------------------------ 6. one run
function run(S, flight, profName, seed, netCap) {
  const prof = LATENCY[profName];
  const w = makeWorld(S, prof, seed, netCap), { ctx, clock, net } = w;
  setOrigin(ctx, START.lat, START.lon);
  ctx.cam.x = 0; ctx.cam.y = 0; ctx.cam.z = flight.agl; ctx.cam.yaw = START.hdg * Math.PI / 180; ctx.cam.pitch = -0.32; ctx.cam.speed = 0;
  const dt = 1 / FPS, rows = [];
  let segs = [], t0 = 0;
  if (flight.warm) segs.push({ t: flight.warm, v: 0, yr: 0, warm: true });
  segs = segs.concat(flight.seg);
  const total = segs.reduce((s, x) => s + x.t, 0);
  let si = 0, segT = 0, frame = 0, fovK = 1, hoverStart = null;
  const loadedAt = new Map();
  while (clock.t < total - 1e-9) {
    const seg = segs[si];
    // network: deliver what has arrived (onload runs between frames)
    for (const im of [...net.pending].sort((a, b) => a._due - b._due)) {
      if (im._due > clock.t) continue;
      net.pending.delete(im); net.active--; net.loaded++; loadedAt.set(im, clock.t);
      if (im.onload) im.onload();
      if (net.queue.length) { const nx = net.queue.shift(); net.active++; nx._due = clock.t + nx._lat; net.pending.add(nx); }
    }
    // the camera (pilot.js:1396-1408, 1424)
    const c = ctx.cam;
    c.yaw += seg.yr * dt; c.speed = seg.v;
    c.x += Math.sin(c.yaw) * c.speed * dt; c.y += Math.cos(c.yaw) * c.speed * dt;
    if (seg.lift) { const a = Math.max(0, c.z); c.z += dt * (a < 600 ? 40 + a * 0.3 : 40 + 600 * 0.3 + (a - 600) * 0.6); c.z = Math.min(c.z, 900); }
    if (Math.hypot(c.x, c.y) > Math.max(20000, c.z * 0.05)) { const ll = ctx.toLL(c.x, c.y); setOrigin(ctx, ll[0], ll[1]); }
    const fk = 1 - 0.16 * Math.min(1, Math.sqrt(c.speed / 2500)); fovK += (fk - fovK) * Math.min(1, dt * 2); ctx.F = ctx.Fbase * fovK;
    ctx.frameNo++; frame++;
    ctx.setBasis();
    w.rec.tris.length = 0;
    ctx.drawSat(w.ctx.cx, { cam: { agl: c.z } });
    if (frame % MEASURE_EVERY) { clock.t += dt; segT += dt; if (segT >= seg.t - 1e-9) { si++; segT = 0; } continue; }
    // measure: "inside what the strategy wants" = inside one of the levels drawSat drew this frame (its windows, or its cover)
    const lvD = ctx.LAST_LV || [], sets = lvD.map(L => new Set(L.list.map(q => q[0] * 4194304 + q[1]))), zs = lvD.map(L => L.z);
    const zFull = ctx.zFine(c.z);
    const m = measureFrame(w, { zFull, sets, zs });
    // the fine window's tiles on screen: wanted, drawn exactly, from a parent, missing (pilot.js:1126-1127's rule)
    const fineL = lvD[0] || null;
    let wanted = 0, exact = 0, parent = 0, missing = 0;
    if (fineL) for (const q of fineL.list) {
      const t = ctx.tiles[fineL.z + '/' + q[0] + '/' + q[1]];
      if (!onScreen(ctx, q[0], q[1], fineL.z)) continue;
      wanted++;
      if (t && t.ok) exact++; else if (ancestorAny(ctx, q[0], q[1], fineL.z, S.patches.some(p => p[2].includes('ANC_UP')) ? 10 : 3)) parent++; else missing++;
    }
    rows.push({ t: clock.t, seg: si, warm: !!seg.warm, hover: seg.v === 0 && seg.yr === 0 && !seg.lift, agl: c.z, speed: c.speed, ...m, wanted, exact, parent, missing,
      req: net.n, aborted: net.aborted, inflight: ctx.inflight });
    clock.t += dt; segT += dt;
    if (segT >= seg.t - 1e-9) { si++; segT = 0; }
  }
  // wasted: aborted, or loaded and never drawn in any frame
  let neverDrawn = 0; for (const im of loadedAt.keys()) if (!im._drawn) neverDrawn++;
  return summarise(S, flight, profName, rows, net, neverDrawn, segs);
}
function onScreen(ctx, x, y, z) {
  const G = ctx.geoOf(x, y, z), nx = G.nw[0], ny = G.nw[1], w0 = G.se[0] - nx, h0 = G.se[1] - ny;
  let bx0 = 1e9, by0 = 1e9, bx1 = -1e9, by1 = -1e9, front = 0;
  for (let c = 0; c < 4; c++) { ctx.projV(nx + w0 * (c & 1), ny + h0 * (c >> 1), 0, 56 + c); if (ctx.VZ[56 + c] > ctx.NEAR * 4) { front++; bx0 = Math.min(bx0, ctx.VX[56 + c]); bx1 = Math.max(bx1, ctx.VX[56 + c]); by0 = Math.min(by0, ctx.VY[56 + c]); by1 = Math.max(by1, ctx.VY[56 + c]); } }
  if (!front) return false;
  if (front < 4) { by1 = H; bx0 = Math.min(bx0, 0); bx1 = Math.max(bx1, W); }
  return bx1 > 0 && bx0 < W && by1 > 0 && by0 < H;
}
function ancestorAny(ctx, x, y, z, up) { for (let k = 1; k <= up && z - k >= 0; k++) { const a = ctx.tiles[(z - k) + '/' + (x >> k) + '/' + (y >> k)]; if (a && a.ok) return true; } return false; }

function summarise(S, flight, prof, rows, net, neverDrawn, segs) {
  const fly = rows.filter(r => !r.warm);
  const moving = fly.filter(r => !r.hover), hov = fly.filter(r => r.hover);
  const mean = (a, f) => a.length ? a.reduce((s, r) => s + f(r), 0) / a.length : 0;
  const share = r => r.ground ? r.black / r.ground : 0, shareIn = r => r.ground ? r.blackIn / r.ground : 0, sharp = r => r.ground ? r.sharp / r.ground : 0;
  const tFly = fly.length * MEASURE_EVERY / FPS;
  const reqFly = fly.length ? fly[fly.length - 1].req - (rows[rows.length - fly.length - 1] || { req: 0 }).req : 0;
  const abFly = fly.length ? fly[fly.length - 1].aborted - (rows[rows.length - fly.length - 1] || { aborted: 0 }).aborted : 0;
  // time to full detail in the final hover: from the hover's first frame until the screen's sharp share reaches 98 % of its
  // final value and the fine window has no tile drawn from a parent or missing
  let tFull = null;
  const lastSeg = rows.length ? rows[rows.length - 1].seg : 0, fin = rows.filter(r => r.seg === lastSeg && r.hover);
  if (fin.length) {
    const target = Math.max(...fin.map(sharp));
    const i = fin.findIndex(r => sharp(r) >= 0.98 * target - 1e-9 && r.parent === 0 && r.missing === 0);
    tFull = i >= 0 ? +(fin[i].t - fin[0].t).toFixed(2) : null;
  }
  return {
    strategy: S.id, name: S.name, flight: flight.id, reach: flight.reach !== false, profile: prof,
    black: +(100 * mean(fly, share)).toFixed(2), blackMax: +(100 * Math.max(0, ...fly.map(share))).toFixed(1),
    blackIn: +(100 * mean(fly, shareIn)).toFixed(2), blackInMax: +(100 * Math.max(0, ...fly.map(shareIn))).toFixed(1),
    framesBlackIn: +(100 * fly.filter(r => r.blackIn > 0).length / Math.max(1, fly.length)).toFixed(1),
    sharpMoving: +(100 * mean(moving, sharp)).toFixed(1), sharpHover: +(100 * mean(hov, sharp)).toFixed(1),
    lagMoving: +mean(moving, r => r.lag).toFixed(2), lagHover: +mean(hov, r => r.lag).toFixed(2),
    wanted: +mean(fly, r => r.wanted).toFixed(1), exact: +mean(fly, r => r.exact).toFixed(1), parent: +mean(fly, r => r.parent).toFixed(1), missing: +mean(fly, r => r.missing).toFixed(1),
    reqPerS: +(reqFly / Math.max(1e-9, tFly)).toFixed(2), requests: net.n, aborted: net.aborted, neverDrawn,
    wastedPct: +(100 * (net.aborted + neverDrawn) / Math.max(1, net.n)).toFixed(1),
    tris: +mean(fly, r => r.tris).toFixed(0), trisMax: Math.max(0, ...fly.map(r => r.tris)), tFull
  };
}

// ------------------------------------------------------------------------------------------------ 7. the satellite sheet check
// ST-2 (school/SEE-1-COMPARE.md): the live sheet run 47740773735 shows 8 to 14 % near-black (grey < 12) in the box
// (20,150)-(370,650) of a 390 x 844 picture at 2,500 m, tilt 35, with 0 tiles failed. Here: the same poses, every tile loaded,
// the share of that box that no imagery reaches (ground outside every window, drawn #020507 under the wire), and the share
// darkened by pilot-horizon.js's feather (FEATHER [0.16, 0.34, 0.55, 0.78] over the outer EDGE_BAND 0.22 of the lit extent,
// pilot-horizon.js:28-29, 168-199), and the sky rows under grey 12 (drawSky's gradient #000 -> #06202a, pilot.js:1074).
function sheetCheck() {
  const out = [];
  const poses = [['Thorpe Marsh', 53.5755438, -1.0894264, 240]];
  for (const [place, lat, lon, hdg] of poses) for (const [agl, tilt] of [[233, 12], [500, 35], [2500, 35]]) for (const sid of (process.env.PILOT_JS ? ['a'] : ['a', 'n', 'bcwnF'])) {
    const S = STRATS.find(s => s.id === sid);
    const w = makeWorld(S, { med: 0.05, sigma: 0 }, 7), { ctx, clock, net } = w;
    setOrigin(ctx, lat, lon); Object.assign(ctx.cam, { x: 0, y: 0, z: agl, yaw: hdg * Math.PI / 180, pitch: -tilt * Math.PI / 180, speed: 0 });
    for (let f = 0; f < 600; f++) {
      for (const im of [...net.pending]) if (im._due <= clock.t) { net.pending.delete(im); net.active--; if (im.onload) im.onload(); }
      ctx.frameNo++; ctx.setBasis(); w.rec.tris.length = 0; ctx.drawSat(ctx.cx, { cam: { agl } }); clock.t += 1 / 60;
    }
    // the box, at 2 px; for each pixel: sky (and its grey), imagery, or bare ground
    const hy = H / 2 + Math.tan(ctx.cam.pitch) * ctx.F;
    const T = w.rec.tris, lit = ctx.lit;
    let n = 0, bare = 0, skyDark = 0, feather = 0;
    for (let y = 151; y < 650; y += 2) for (let x = 21; x < 370; x += 2) {
      n++;
      if (y <= hy) { const g = Math.round(0.299 * 6 * (y / hy) + 0.587 * 32 * (y / hy) + 0.114 * 42 * (y / hy)); if (g < 12) skyDark++; continue; }
      let hit = false;
      for (let i = 0; i < T.length && !hit; i += 2) { const p = T[i]; if (inTri(x, y, p)) hit = true; }
      if (!hit) { bare++; continue; }
      if (lit) { const g = groundPoint(ctx, x, y); if (g) { const band = 0.22 * Math.min(lit.x1 - lit.x0, lit.y1 - lit.y0) / 2, e = Math.min(g[0] - lit.x0, lit.x1 - g[0], g[1] - lit.y0, lit.y1 - g[1]); if (e < band * 0.5) feather++; } }
    }
    out.push({ place, agl, tilt, strategy: sid, zFine: ctx.zFine(agl), levels: ctx.tileLevels(lat, lon, agl, ctx.cam.yaw, ctx.cam.pitch).map(L => `z${L.z} ${2 * L.R + 1}x${2 * L.R + 1}`).join(' + '),
      horizonY: +hy.toFixed(0), bare: +(bare / n).toFixed(3), skyDark: +(skyDark / n).toFixed(3), featherOuterHalf: +(feather / n).toFixed(3) });
  }
  return out;
}
function inTri(px, py, p) {
  const [x0, y0, x1, y1, x2, y2] = p, d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2); if (!d) return false;
  const l0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / d, l1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / d;
  return l0 >= -1e-6 && l1 >= -1e-6 && l0 + l1 <= 1 + 1e-6;
}

// ------------------------------------------------------------------------------------------------ 8. main
export { STRATS, flights, run, sheetCheck, IMPORTED, LATENCY, makeWorld, measureFrame };
const isMain = import.meta.url === `file://${process.argv[1]}`;
if (isMain) {
  const t0 = Date.now();
  console.log(`FLY-1 flight-tiles.mjs: Drone View's imagery code from ${SRC_NAME}`);
  console.log('imported (pilot.js lines): ' + Object.entries(IMPORTED).map(([k, v]) => `${k} ${v[0]}${v[1] !== v[0] ? '-' + v[1] : ''}`).join(', '));
  if (has('--sheet') || !has('--no-sheet')) {
    const sc = sheetCheck();
    console.log('\nSatellite sheet poses (ST-2): share of the box (20,150)-(370,650) with no imagery, sky under grey 12, and imagery in the outer half of the horizon feather');
    for (const r of sc) console.log(`  ${r.place} ${r.agl} m tilt ${r.tilt} [${r.strategy}] zFine ${r.zFine}; levels ${r.levels}; horizon y ${r.horizonY}; bare ground ${r.bare}; dark sky ${r.skyDark}; feather ${r.featherOuterHalf}`);
    if (has('--sheet')) process.exit(0);
  }
  const only = arg('--only', null), profiles = (arg('--profile', 'both') === 'both' ? ['runner', 'slow'] : [arg('--profile')]);
  const netCap = +arg('--net-cap', 0) || 0;
  const SS = only ? STRATS.filter(s => only.split(',').includes(s.id)) : STRATS;
  const FL = flights(has('--quick'));
  const results = [];
  let k = 0; const N = profiles.length * FL.length * SS.length;
  for (const prof of profiles) for (const fl of FL) for (const S of SS) { results.push(run(S, fl, prof, 1234 + FL.indexOf(fl), netCap)); if (++k % 20 === 0) process.stderr.write(`${k}/${N} runs, ${((Date.now() - t0) / 1000).toFixed(0)} s\n`); }
  const cols = ['black', 'blackIn', 'blackInMax', 'framesBlackIn', 'sharpMoving', 'sharpHover', 'tFull', 'reqPerS', 'wastedPct', 'tris'];
  for (const prof of profiles) {
    console.log(`\n== latency profile ${prof} (median ${LATENCY[prof].med} s, sigma ${LATENCY[prof].sigma})${netCap ? ', network cap ' + netCap : ''}`);
    console.log(['flight', 'strategy', ...cols].join('\t'));
    for (const fl of FL) for (const S of SS) { const r = results.find(x => x.profile === prof && x.flight === fl.id && x.strategy === S.id); console.log([fl.id + (r.reach ? '' : '*'), S.id, ...cols.map(k => r[k])].join('\t')); }
  }
  if (arg('--json')) fs.writeFileSync(arg('--json'), JSON.stringify({ source: SRC_NAME, imported: IMPORTED, latency: LATENCY, results }, null, 1));
  console.log(`\n${results.length} runs in ${((Date.now() - t0) / 1000).toFixed(1)} s. * = a speed the stick and accelerator cannot reach at that height (a module's cruise can).`);
}
