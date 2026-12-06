// SN3 part 1: a scripted person flies by hand from 60 km to Thorpe Marsh Substation, with and without the steering
// compass, on A2's headless harness (the page's own code, the real GridAtlas atlas-v9 files, a clock only this moves).
// The person holds the stick (pointer events on the disc, through pilot-stick.js's own easing) and looks twice a second.
//   without: knows roughly where the place is (a guess at the heading, off by ERR degrees, as from a glance at a map),
//            turns to that heading by the strip's HDG, flies forward, and steers toward the place only once its name is
//            drawn on the screen; lets go when it slips under the nose (below 80% of the screen height) or leaves it.
//   with:    reads the steering line and the tape's magenta bug (rounded to 10 degrees, as an eye reads a tape), turns
//            toward it, flies forward, eases off under 5 km and 2 km, lets go when the line says arrived (it clears).
// Run: node compare.mjs   (CMP_RATE=60|20, CMP_ONLY=with|without, PILOT_THEME=<tree>/tools/explore/theme, CMP_OUT=file)
import fs from 'node:fs';
const { openPage } = await import('/tmp/vk/build/A2/headless/pilot-headless.mjs');
const THEME = process.env.PILOT_THEME || '/tmp/vk/build/wt/SN3/tools/explore/theme';
const RATE = +(process.env.CMP_RATE || 60), GAP = 1000 / RATE, LOOK = 500;
const T = { name: 'Thorpe Marsh Substation', lat: 53.57554, lon: -1.08943, rx: /thorpe marsh/i };
const AGL = 2000, PITCH = -0.35, KM = 60000;
const STARTS0 = [{ from: 'west-south-west (Peak District)', brg: 250 }, { from: 'south (Nottinghamshire)', brg: 180 }, { from: 'north-east (Humber)', brg: 45 }];
const STARTS = process.env.CMP_STARTS ? process.env.CMP_STARTS.split(',').map(i => STARTS0[+i]) : STARTS0;
const ERRS = (process.env.CMP_ERRS || '-15,15').split(',').map(Number);
const DISC = [70, 688], R = 60;

function dest(lat, lon, brg, m) { const r = Math.PI / 180, b = brg * r, d = m / 6378137, p1 = lat * r, p2 = Math.asin(Math.sin(p1) * Math.cos(d) + Math.cos(p1) * Math.sin(d) * Math.cos(b)); return [p2 / r, lon + Math.atan2(Math.sin(b) * Math.sin(d) * Math.cos(p1), Math.cos(d) - Math.sin(p1) * Math.sin(p2)) / r]; }
let page;
function hav(a, b) { const r = Math.PI / 180, x = Math.sin((b.lat - a.lat) * r / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin((b.lon - a.lon) * r / 2) ** 2; return 2 * 6378137 * Math.asin(Math.sqrt(x)); }
function open() {
  page = openPage({ theme: THEME, reducedMotion: false, mirror: '/home/claude/gridatlas', storage: { 'p-grid-on': { 400: true, 275: true, 132: false, 66: false, subs: true } } });
  page.until(() => window.PILOT && PILOT.debug().ready && !PILOT.debug().flight, { what: 'the page' });
  page.until(() => { const a = PILOT.layer('grid') && PILOT.layer('grid')._api; return a && ['400', '275', 'subs'].every(k => a.state[k].state === 'ready'); }, { frames: 3600, idle: 20, what: 'GRID files' });
  page.rect('#p-bl .p-stick-disc', [10, 628, 120, 120]);
}
const cam = () => page.eval(() => { const c = PILOT.camLL(); return { lat: c.lat, lon: c.lon, agl: c.agl, hdg: c.hdg, speed: PILOT.cam.speed }; });
const dTo = () => page.eval((a, b) => { const c = PILOT.camLL(); return PILOT.dist(c.lat, c.lon, a, b); }, T.lat, T.lon);
let stickOn = false, stickAt = [0, 0], moves = 0;
function stick(yaw, thr) {
  const x = Math.round(DISC[0] + yaw * R), y = Math.round(DISC[1] - thr * R);
  if (!stickOn && (yaw || thr)) { page.pointer('pointerdown', DISC[0], DISC[1], { on: '#p-bl .p-stick-disc', id: 11 }); stickOn = true; moves++; }
  if (stickOn && (x !== stickAt[0] || y !== stickAt[1])) { page.pointer('pointermove', x, y, { on: '#p-bl .p-stick-disc', id: 11 }); if (Math.abs(x - stickAt[0]) + Math.abs(y - stickAt[1]) > 6) moves++; }
  stickAt = [x, y];
  if (stickOn && !yaw && !thr) { page.pointer('pointerup', x, y, { on: '#p-bl .p-stick-disc', id: 11 }); stickOn = false; stickAt = [0, 0]; }
}
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
function fly(start, mode, err) {
  open();
  const s = dest(T.lat, T.lon, start.brg, KM);
  page.pose({ lat: s[0], lon: s[1], agl: AGL, hdg: 0, pitch: PITCH, frames: 10 });
  page.run(500);
  const true0 = page.eval((a, b) => { const c = PILOT.camLL(); return PILOT.bearing(c.lat, c.lon, a, b); }, T.lat, T.lon);
  if (mode === 'with') page.eval((a, b, n) => PILOT.steer.set(a, b, n), T.lat, T.lon, T.name);
  moves = 0; stickOn = false;
  const rec = { mode, start: start.from, err: mode === 'without' ? err : null, rate: RATE, bearingFromStart: Math.round(true0), path: 0, closest: Infinity, seenAt: null, lines: [], said: [] };
  const guess = (true0 + (err || 0) + 360) % 360;
  let t = 0, last = cam(), nextLook = 0, seen = false, done = null, yaw = 0, thr = 0, maxT = 600000, lastSaid = '';
  while (t < maxT && !done) {
    if (t >= nextLook) {
      nextLook = t + LOOK;
      const c = cam(), d = dTo(); rec.closest = Math.min(rec.closest, d);
      if (mode === 'with') {
        const st = page.eval(() => PILOT.steer.state());
        const sr = page.eval(() => { const e = document.querySelector('#p-steer [role="status"]'); return e ? e.textContent : ''; });
        if (sr && sr !== lastSaid) { lastSaid = sr; rec.said.push(sr); }
        if (!st.active) { done = 'the line said arrived and cleared'; yaw = thr = 0; }
        else {
          const rel = Math.round(st.relativeDeg / 10) * 10;   // the bug read off the tape
          yaw = Math.abs(rel) <= 5 ? 0 : Math.sign(rel) * clamp(Math.abs(rel) / 45, 0.35, 1);   // past the stick's dead zone
          thr = Math.abs(rel) > 60 ? 0.2 : st.distanceM < 2000 ? 0.35 : st.distanceM < 5000 ? 0.6 : 1;
          if (rec.lines.length < 3 || rec.lines[rec.lines.length - 1] !== st.words && rec.lines.length < 40) rec.lines.push(st.words);
        }
      } else {
        const sh = page.shot(), named = sh.labelsDrawn.some(l => T.rx.test(l.t)), p = page.project(T.lat, T.lon);
        if (named && !seen) { seen = true; rec.seenAt = Math.round(d); }
        if (seen) {
          if (!p || !p.inside || p.y > 0.8 * 844) { done = p && p.inside ? 'it slipped under the nose' : 'it left the screen'; yaw = thr = 0; }
          else { const k = (p.x - 195) / 195; yaw = Math.abs(k) < 0.05 ? 0 : Math.sign(k) * clamp(Math.abs(k) * 1.5, 0.35, 1); thr = Math.abs(yaw) > 0.6 ? 0.3 : 1; }
        } else {
          const rel = ((guess - c.hdg + 540) % 360) - 180;   // the HDG readout against the guess
          yaw = Math.abs(rel) <= 3 ? 0 : Math.sign(rel) * clamp(Math.abs(rel) / 45, 0.35, 1); thr = Math.abs(rel) > 60 ? 0.2 : 1;
          if (rec.path > 2.2 * KM) done = 'gave up: flown 132 km and the name never appeared';
        }
      }
      stick(yaw, thr);
    }
    const n = Math.max(1, Math.round(LOOK / GAP));
    if (RATE >= 60) page.frames(n); else for (let i = 0; i < n; i++) { page.sleep(GAP - 1000 / 60); page.frames(1); }
    t += n * GAP;
    const c = cam(); rec.path += hav(last, c); last = c;
  }
  stick(0, 0); page.run(2500);
  const end = dTo();
  Object.assign(rec, { outcome: done || 'out of time', seconds: +(t / 1000).toFixed(1), touches: moves, endM: Math.round(end), closest: Math.round(Math.min(rec.closest, end)), path: Math.round(rec.path), pathRatio: +(rec.path / KM).toFixed(2), overshootM: Math.round(end - Math.min(rec.closest, end)), endAgl: Math.round(cam().agl), onScreen: !!(page.project(T.lat, T.lon) || {}).inside });
  return rec;
}
const out = [];
for (const st of STARTS) {
  if (process.env.CMP_ONLY !== 'without') { const r = fly(st, 'with'); out.push(r); console.log(JSON.stringify({ ...r, lines: r.lines.slice(0, 3), said: r.said })); }
  if (process.env.CMP_ONLY !== 'with') for (const e of ERRS) { const r = fly(st, 'without', e); out.push(r); console.log(JSON.stringify(r)); }
}
if (process.env.CMP_OUT) fs.writeFileSync(process.env.CMP_OUT, JSON.stringify(out, null, 1));
