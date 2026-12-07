// Drone View joystick / FAST bug test: real touch through Chromium's input pipeline (CDP), phone viewport 390x844.
// usage: node joytest.mjs <site dir> <label> [out.json]
import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const [siteDir, label, outFile] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.png': 'image/png', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml' };
function serve(root) {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      let f = path.join(root, p); if (!f.startsWith(path.resolve(root))) { rsp.writeHead(403); return rsp.end(); }
      if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
      if (!fs.existsSync(f)) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' });
      fs.createReadStream(f).pipe(rsp);
    }).listen(0, '127.0.0.1', () => res(srv.address().port));
  });
}

const LAT = 53.71, LON = -1.13, AGL = 320, HDG = 242;   // the owner's 09:37 screenshot: near Eggborough, heading 242, 320 m
const port = await serve(path.resolve(siteDir));
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true });
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true,
  reducedMotion: 'no-preference', serviceWorkers: 'block',
  userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1' });
await ctx.route(url => !/^https?:\/\/127\.0\.0\.1[:/]/.test(url.toString()), r => r.abort());
const page = await ctx.newPage();
const errors = [], warns = [];
page.on('pageerror', e => errors.push(String(e).slice(0, 300)));
page.on('console', m => { const t = m.text(); if (m.type() === 'error' && !/Failed to load resource|net::ERR/.test(t)) errors.push(t.slice(0, 300)); if (/^PILOT /.test(t)) warns.push(t.slice(0, 300)); });
await page.goto(`http://127.0.0.1:${port}/pilot/index.html#at=${LAT},${LON},${AGL},${HDG}`);
await page.waitForFunction(() => window.PILOT && PILOT.stick && PILOT.cam && PILOT.camLL, null, { timeout: 60000 });
await page.waitForTimeout(2500);

// sampler: one row per animation frame while recording
await page.evaluate(() => {
  window.__S = []; window.__rec = false;
  (function loop() {
    if (window.__rec) {
      const c = PILOT.camLL();
      __S.push({ t: performance.now(), v: PILOT.cam.speed, yaw: PILOT.cam.yaw, z: PILOT.cam.z, lat: c.lat, lon: c.lon, agl: c.agl,
        hud: (document.getElementById('h-spd') || {}).textContent, boost: PILOT.boost ? PILOT.boost() : null,
        ax: PILOT.stick.axes(), sent: PILOT.stick.sent(), hover: PILOT.hovering ? PILOT.hovering() : null,
        note: (document.getElementById('note') || {}).hidden ? '' : (document.getElementById('note') || {}).textContent });
    }
    requestAnimationFrame(loop);
  })();
});
const geo = await page.evaluate(() => {
  const box = s => { const n = document.querySelector(s); if (!n) return null; const r = n.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, cx: r.left + r.width / 2, cy: r.top + r.height / 2 }; };
  const disc = document.querySelector('#p-bl .p-stick-disc'), knob = document.getElementById('knob');
  return { disc: box('#p-bl .p-stick-disc'), fast: box('#p-fast'), fwd: box('#p-stick-fwd'), back: box('#p-stick-back'), rail: box('#joy-rail'),
    R: Math.max(1, disc.getBoundingClientRect().width / 2 - knob.offsetWidth / 4), fastText: getComputedStyle(document.getElementById('p-fast'), '::after').content,
    fastLabel: document.getElementById('p-fast').getAttribute('aria-label'), module: PILOT.stick.version, law: PILOT.law ? { K: PILOT.law.K, V_MAX: PILOT.law.V_MAX, BOOST: PILOT.law.BOOST, CURVE: PILOT.law.CURVE, TURN_LOCK: PILOT.law.TURN_LOCK, TAU_UP: PILOT.law.TAU_UP, STOP_S: PILOT.law.STOP_S } : null,
    feel: PILOT.feel ? PILOT.feel.state().auto : null };
});

const cdp = await ctx.newCDPSession(page);
const active = new Map();
async function sendTouch(kind) {
  const pts = [...active].map(([id, p]) => ({ x: p.x, y: p.y, id, radiusX: 8, radiusY: 8, force: 1 }));
  if (!pts.length) return cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  return cdp.send('Input.dispatchTouchEvent', { type: kind, touchPoints: pts });
}
const down = (id, x, y) => { active.set(id, { x, y }); return sendTouch('touchStart'); };
const move = (id, x, y) => { active.set(id, { x, y }); return sendTouch('touchMove'); };
// Chrome's CDP releases the points a touchEnd lists (a touchMove that leaves a point out does not release it)
const up = id => { const p = active.get(id); active.delete(id); return cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: p ? [{ x: p.x, y: p.y, id, radiusX: 8, radiusY: 8, force: 1 }] : [] }); };
async function drag(id, x0, y0, x1, y1, ms = 120, steps = 6) {
  for (let i = 1; i <= steps; i++) { await move(id, x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps); await page.waitForTimeout(ms / steps); }
}
const wait = ms => page.waitForTimeout(ms);
async function rec(on) { if (on) await page.evaluate(() => { __S = []; __rec = true; }); else return page.evaluate(() => { __rec = false; return __S; }); }
async function reset() {
  active.clear(); await sendTouch('touchEnd').catch(() => {});
  await page.evaluate(({ LAT, LON, AGL, HDG }) => { PILOT.stick.release(); PILOT.stop(); if (PILOT.boost) PILOT.boost(false);
    return PILOT.flyTo(LAT, LON, { alt: AGL, dist: 0, hdg: HDG, pitch: -0.3, instant: true, source: 'test', beacon: false }).catch(() => 0); }, { LAT, LON, AGL, HDG });
  await wait(600);
  await page.waitForFunction(() => PILOT.hovering(), null, { timeout: 8000 }).catch(() => {});
}
// summaries of a recording
function stats(S, t0 = -Infinity, t1 = Infinity) {
  const s = S.filter(r => r.t >= t0 && r.t <= t1); if (s.length < 2) return null;
  const T = s[s.length - 1].t - s[0].t;
  let dist = 0, turn = 0; for (let i = 1; i < s.length; i++) {
    const dN = (s[i].lat - s[i - 1].lat) * 111320, dE = (s[i].lon - s[i - 1].lon) * 111320 * Math.cos(s[i].lat * Math.PI / 180);
    dist += Math.hypot(dN, dE); let d = s[i].yaw - s[i - 1].yaw; turn += d; }
  const gaps = s.slice(1).map((r, i) => r.t - s[i].t).sort((a, b) => a - b);
  const vmean = s.reduce((a, r) => a + r.v, 0) / s.length;
  return { ms: Math.round(T), vMean: +vmean.toFixed(2), vMax: +Math.max(...s.map(r => r.v)).toFixed(2), kmhMean: Math.round(vmean * 3.6),
    groundMps: +(dist / (T / 1000)).toFixed(2), ratio: vmean > 0.5 ? +((dist / (T / 1000)) / vmean).toFixed(3) : null,
    turnDegS: +((turn * 180 / Math.PI) / (T / 1000)).toFixed(1), fps: +(1000 / (gaps[Math.floor(gaps.length / 2)] || 16.7)).toFixed(1),
    gapP90: +(gaps[Math.floor(gaps.length * 0.9)] || 0).toFixed(1), agl: Math.round(s[s.length - 1].agl), hud: [...new Set(s.map(r => r.hud))].slice(0, 6) };
}
function timeTo(S, t0, frac, target) { const r = S.find(x => x.t >= t0 && x.v >= frac * target); return r ? Math.round(r.t - t0) : null; }

const R = {};
R.geometry = geo;
const D = geo.disc, Rpx = geo.R;

// T1: FAST alone, from a hover
await reset(); await rec(true);
let tA = await page.evaluate(() => performance.now());
await down(2, geo.fast.cx, geo.fast.cy); await wait(3000); await up(2); await wait(800);
let S = await rec(false);
R.T1_fast_alone = { held_ms: 3000, ...stats(S), boostSeen: S.some(r => r.boost), notes: [...new Set(S.map(r => r.note).filter(Boolean))] };

// T2: stick full forward, then FAST added with a second finger, then FAST let go, then stick let go
await reset(); await rec(true);
await down(1, D.cx, D.cy); tA = await page.evaluate(() => performance.now());
await drag(1, D.cx, D.cy, D.cx, D.cy - (Rpx + 12));
await wait(4000);
const tB = await page.evaluate(() => performance.now());
await down(2, geo.fast.cx, geo.fast.cy); await wait(4000);
const tC = await page.evaluate(() => performance.now());
await up(2); await wait(3000);
const tD = await page.evaluate(() => performance.now());
await up(1); await wait(2500);
const tE = await page.evaluate(() => performance.now());
S = await rec(false);
const vStick = stats(S, tB - 1000, tB), vBoost = stats(S, tC - 1000, tC), vAfter = stats(S, tD - 1000, tD);
const hoverAt = S.find(r => r.t > tD && r.hover);
R.T2_stick_then_fast = { stickOnly_last1s: vStick, withFast_last1s: vBoost, fastLetGo_last1s: vAfter,
  ms_to_first_motion: (() => { const r = S.find(x => x.t >= tA && x.v > 1); return r ? Math.round(r.t - tA) : null; })(), ms_to_50pct: timeTo(S, tA, 0.5, vStick.vMean), ms_to_90pct: timeTo(S, tA, 0.9, vStick.vMean),
  fast_ms_to_90pct_of_gain: (() => { const g = vStick.vMean + 0.9 * (vBoost.vMean - vStick.vMean); const r = S.find(x => x.t >= tB && x.v >= g); return r ? Math.round(r.t - tB) : null; })(),
  release_ms_to_hover: hoverAt ? Math.round(hoverAt.t - tD) : null, whole: stats(S, tA, tD) };

// T3: response curve, straight up, deflection as a share of the stick radius
R.T3_curve = [];
for (const f of [0.15, 0.25, 0.35, 0.5, 0.65, 0.8, 1.0]) {
  await reset(); await rec(true);
  await down(1, D.cx, D.cy); const t0 = await page.evaluate(() => performance.now());
  await drag(1, D.cx, D.cy, D.cx, D.cy - f * Rpx); await wait(2600);
  const ax1 = await page.evaluate(() => ({ stick: PILOT.stick.axes(), sent: PILOT.stick.sent() }));
  const t1 = await page.evaluate(() => performance.now()); await up(1); await wait(200);
  S = await rec(false); const st = stats(S, t1 - 600, t1);
  R.T3_curve.push({ deflection: f, px: Math.round(f * Rpx), axes: ax1.stick, steadyKmh: st && st.kmhMean, steadyMps: st && st.vMean,
    ms_to_90pct: st && st.vMean > 0.2 ? timeTo(S, t0, 0.9, st.vMean) : null });
}

// T3b: full push with the thumb off the vertical (thumbs arc): 20 and 45 degrees to the right
R.T3b_offaxis = [];
for (const deg of [0, 20, 45]) {
  await reset(); await rec(true);
  const a = deg * Math.PI / 180, dx = Math.sin(a) * (Rpx + 12), dy = -Math.cos(a) * (Rpx + 12);
  await down(1, D.cx, D.cy); await drag(1, D.cx, D.cy, D.cx + dx, D.cy + dy); await wait(2600);
  const ax1 = await page.evaluate(() => PILOT.stick.axes());
  const t1 = await page.evaluate(() => performance.now()); await up(1); await wait(200);
  S = await rec(false); const st = stats(S, t1 - 600, t1);
  R.T3b_offaxis.push({ degFromVertical: deg, steadyKmh: st.kmhMean, turnDegS: st.turnDegS, axes: ax1 });
}

// T4: turning on the spot, sideways deflection
R.T4_turn = [];
for (const f of [0.35, 0.5, 0.75, 1.0]) {
  await reset(); await rec(true);
  await down(1, D.cx, D.cy); await drag(1, D.cx, D.cy, D.cx + f * Rpx, D.cy); await wait(2000);
  const t1 = await page.evaluate(() => performance.now()); await up(1); await wait(200);
  S = await rec(false); const st = stats(S, t1 - 1000, t1);
  R.T4_turn.push({ deflection: f, turnDegS: st.turnDegS, kmh: st.kmhMean });
}

// T5: thumb put down on the upper edge of the ring (on the "up" chevron) and held still, then slid up 15 px
await reset(); await rec(true);
await down(1, D.cx, D.y + 12); await wait(1500);
let knob1 = await page.evaluate(() => document.getElementById('knob').style.transform);
const t5a = await page.evaluate(() => performance.now());
await drag(1, D.cx, D.y + 12, D.cx, D.y - 3); await wait(2000);
let knob2 = await page.evaluate(() => document.getElementById('knob').style.transform);
const t5b = await page.evaluate(() => performance.now()); await up(1); await wait(300);
S = await rec(false);
R.T5_touch_on_rim = { heldStill: { knob: knob1, ...stats(S, t5a - 800, t5a) }, slidUp15px: { knob: knob2, ...stats(S, t5b - 600, t5b) } };

// T6: the forward arrow button alone, then FAST with a second finger
await reset(); await rec(true);
await down(1, geo.fwd.cx, geo.fwd.cy); await wait(3000);
const t6a = await page.evaluate(() => performance.now());
await down(2, geo.fast.cx, geo.fast.cy); await wait(3000);
const t6b = await page.evaluate(() => performance.now());
await up(2); await up(1); await wait(300);
S = await rec(false);
R.T6_forward_button = { fwdOnly: stats(S, t6a - 800, t6a), fwdPlusFast: stats(S, t6b - 800, t6b),
  gap_fwd_to_fast_px: Math.round(geo.fast.y - (geo.fwd.y + geo.fwd.h)) };

// T7: slow frames: the same full push with the processor slowed (phone-like frame times)
R.T7_slow_frames = [];
for (const rate of [1, 4, 8]) {
  await reset();
  await cdp.send('Emulation.setCPUThrottlingRate', { rate });
  await rec(true);
  await down(1, D.cx, D.cy); await drag(1, D.cx, D.cy, D.cx, D.cy - (Rpx + 12)); await wait(3500);
  const t1 = await page.evaluate(() => performance.now()); await up(1); await wait(300);
  S = await rec(false);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
  const st = stats(S, t1 - 1500, t1);
  R.T7_slow_frames.push({ cpuSlowdown: rate, fps: st.fps, frameGapP90ms: st.gapP90, hudKmh: st.kmhMean, trueGroundKmh: Math.round(st.groundMps * 3.6), ratio: st.ratio });
}

R.T9_heights = [];
for (const h of [40, 100, 320, 1000]) {
  await page.evaluate(({ LAT, LON, h, HDG }) => { PILOT.stick.release(); PILOT.stop(); return PILOT.flyTo(LAT, LON, { alt: h, dist: 0, hdg: HDG, pitch: -0.3, instant: true, source: 'test', beacon: false }).catch(() => 0); }, { LAT, LON, h, HDG });
  await wait(700); await rec(true);
  await down(1, D.cx, D.cy); await drag(1, D.cx, D.cy, D.cx, D.cy - (Rpx + 12)); await wait(2500);
  const ta = await page.evaluate(() => performance.now());
  await down(2, geo.fast.cx, geo.fast.cy); await wait(2500);
  const tb = await page.evaluate(() => performance.now()); await up(2); await up(1); await wait(300);
  S = await rec(false); const a = stats(S, ta - 600, ta), b = stats(S, tb - 600, tb);
  R.T9_heights.push({ agl: h, fullStickKmh: a.kmhMean, withFastKmh: b.kmhMean, aglAfter: b.agl });
}
R.errors = errors.slice(0, 10); R.coreWarnings = warns.slice(0, 10);
R.label = label;
const out = JSON.stringify(R, null, 1);
if (outFile) fs.writeFileSync(outFile, out);
console.log(out);
await browser.close();
process.exit(0);
