// Journey TF7 (orders/TESTFIX-20.md: "Steering compass to a target by hand"). A person steers by hand to a named
// substation using only what the screen shows (the tape's magenta bug and, where the tree has it, the steering line of
// pilot-steer.js), with the left stick or N6's right-thumb arrow pad, from 2 km, 20 km and 200 km out, at 60 and at 20
// pictures a second. Measured per flight: time to arrive, touches, overshoot (how far past the target the hover ends,
// along the last track), closest pass, and whether the target stayed readable at every look.
// A2's harness: the page's own code in node, a clock only this test moves. GRID is off: the pointer needs no line data.
// Run: node tools/explore/theme/headless/journeys/steer_by_hand.mjs   (PILOT_THEME=<tree>/tools/explore/theme)
//   TF7_TARGETS=thorpe,cleve,abham  TF7_KM=2,20,200  TF7_RATES=60,20  TF7_CONTROLS=stick,pad  TF7_JSON=<file>
//   Defaults keep ci.sh short: Thorpe Marsh at 2, 20 and 200 km by stick at 60 and 20, and by pad at 20 where it exists.
// Lane TF7. Apache-2.0. Substation points: OpenStreetMap contributors (ODbL) via GridAtlas atlas-v9 (202608300453).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const HL = [process.env.PILOT_HEADLESS, path.resolve(HERE, '..'), '/tmp/vk/build/A2/headless']
  .filter(Boolean).map(d => path.resolve(d)).find(d => fs.existsSync(path.join(d, 'pilot-headless.mjs')));
if (!HL) { console.log('steer-by-hand journey: skipped, no harness (pkg/A2 brings it; or set PILOT_HEADLESS)'); process.exit(0); }
const { openPage } = await import(pathToFileURL(path.join(HL, 'pilot-headless.mjs')).href);
const { suite, assert } = await import(pathToFileURL(path.join(HL, 'check.mjs')).href);
const THEME = process.env.PILOT_THEME ? path.resolve(process.env.PILOT_THEME) : path.resolve(HERE, '../..');
const env = (k, d) => (process.env[k] || d).split(',').map(s => s.trim()).filter(Boolean);

const TARGETS = {
  thorpe: { name: 'Thorpe Marsh Substation', lat: 53.5755438, lon: -1.0894264 },
  cleve: { name: 'Cleve Hill Solar Park Substation', lat: 51.3397411, lon: 0.9387812 },
  abham: { name: 'Abham Substation', lat: 50.4716794, lon: -3.7303549 },
};
// A person's height for each distance out: low for a short hop, high for a long leg (the speed law grows with height).
const LEG = { 2: { agl: 300 }, 20: { agl: 2000 }, 200: { agl: 10000 } };
const PITCH = -0.35, START_BRG = 250, LOOK = 500, DISC = [70, 688], R = 60;
// N6's layout at 390x844 (test_pilot_onehand.mjs layout()): the pad's box and the FAST button above it.
const PADB = [300, 638, 44, 44], PADC = [PADB[0] + 22, PADB[1] + 22];
const HAS_STEER = fs.existsSync(path.join(THEME, 'pilot-steer.js'));
const HAS_PAD = /p-stick-pad\b/.test(fs.readFileSync(path.join(THEME, 'pilot-stick.js'), 'utf8'));
const SIDE = /^(.+), (\d+(\.\d)? k?m|distance unknown) straight line, (ahead|ahead-right|right|behind-right|behind|behind-left|left|ahead-left)$/;

const t = suite(`steer by hand: compass, stick${HAS_PAD ? ' and pad' : ''} to a target (${HAS_STEER ? 'steering line' : 'tape bug only, no steering line in this tree'})`);
function dest(lat, lon, brg, m) { const r = Math.PI / 180, b = brg * r, d = m / 6378137, p1 = lat * r, p2 = Math.asin(Math.sin(p1) * Math.cos(d) + Math.cos(p1) * Math.sin(d) * Math.cos(b)); return [p2 / r, lon + Math.atan2(Math.sin(b) * Math.sin(d) * Math.cos(p1), Math.cos(d) - Math.sin(p1) * Math.sin(p2)) / r]; }
const cam = p => p.eval(() => { const c = PILOT.camLL(); return { lat: c.lat, lon: c.lon, agl: c.agl, hdg: c.hdg, speed: PILOT.cam.speed }; });
// What a person can read: the steering line (words) if the tree has it, else the tape bug alone (no distance on the strip).
function look(p, T) {
  return p.eval((a, b, hasSteer) => {
    const c = PILOT.camLL(), m = PILOT.dist(c.lat, c.lon, a, b), g = PILOT.compass && PILOT.compass.guide && PILOT.compass.guide();
    const ct = PILOT.compass && PILOT.compass.target && PILOT.compass.target();
    const bugOn = !!(g && isFinite(g.bearingDeg) && ct && Math.abs(ct.lat - a) < 1e-6 && Math.abs(ct.lon - b) < 1e-6);
    const rel = g && isFinite(g.bearingDeg) ? ((g.bearingDeg - c.hdg + 540) % 360) - 180 : null;
    let s = null, line = null, lineShown = false, sr = null;
    if (hasSteer && PILOT.steer && PILOT.steer.state) {
      s = PILOT.steer.state(); const el = document.getElementById('p-steer');
      lineShown = !!(el && !el.hidden && !document.body.classList.contains('p-hudx'));
      line = el && el.querySelector('button') ? el.querySelector('button').textContent.replace('▲', '') : null;
      const r = el && el.querySelector('[role="status"]'); sr = r ? r.textContent : null;
    }
    return { m, agl: c.agl, rel, bugOn, active: s ? !!s.active : bugOn, sRel: s && s.active ? s.relativeDeg : null, sM: s && s.active ? s.distanceM : null, line, lineShown, sr };
  }, T.lat, T.lon, HAS_STEER);
}
function words2m(w) { const m = SIDE.exec(w || ''); if (!m || m[2] === 'distance unknown') return null; const v = parseFloat(m[2]); return / km$/.test(m[2]) ? v * 1000 : v; }

function flight(key, km, control, rate) {
  const T = TARGETS[key], L = LEG[km], D = km * 1000, S0 = dest(T.lat, T.lon, START_BRG, D);
  const p = openPage({ theme: THEME, reducedMotion: false, storage: { 'p-grid-on': { 400: false, 275: false, 132: false, 66: false, subs: false }, 'p-stick-pad-hint': '1' } });
  p.until(() => window.PILOT && PILOT.debug().ready && !PILOT.debug().flight, { what: 'the page' });
  p.rect('#p-bl .p-stick-disc', [10, 628, 120, 120]).rect('#p-stick-fwd', PADB);
  p.pose({ lat: S0[0], lon: S0[1], agl: L.agl, hdg: 0, pitch: PITCH, frames: 10 });
  p.run(500);
  // The target is set as a person sets it: "Steer here" on the place's card where the tree has it; otherwise a Fly here
  // the stick stops at once, which leaves the compass's target (the tape bug) on the place.
  p.eval((a, b, n) => { PILOT.card({ title: n, lat: a, lon: b, cap: 'SUBSTATION' }); return 1; }, T.lat, T.lon, T.name);
  let how;
  if (HAS_STEER && p.eval(() => !!document.querySelector('#c-x [data-p-steer]'))) { p.click('#c-x [data-p-steer]'); how = 'Steer here'; }
  else {
    p.click('#c-x [data-p-card-fly]'); p.frames(2);
    p.pointer('pointerdown', DISC[0], DISC[1], { on: '#p-bl .p-stick-disc', id: 11 }); p.frames(2);
    p.pointer('pointerup', DISC[0], DISC[1], { on: '#p-bl .p-stick-disc', id: 11 });
    how = 'Fly here stopped by the stick';
  }
  p.run(1500);
  const moved = p.eval((a, b) => { const q = PILOT.camLL(); return PILOT.dist(q.lat, q.lon, a, b); }, S0[0], S0[1]);
  const sel = control === 'pad' ? '#p-stick-fwd' : '#p-bl .p-stick-disc', C = control === 'pad' ? PADC : DISC;
  const RR = control === 'pad' ? p.eval(() => (PILOT.stick && PILOT.stick.PAD) ? PILOT.stick.PAD.R_PX : 48) : R;
  const BOOST = control === 'pad' ? p.eval(() => (PILOT.stick && PILOT.stick.PAD) ? PILOT.stick.PAD.BOOST_PX : 16) : 0;
  const gap = 1000 / rate, n = Math.max(1, Math.round(LOOK / gap));
  let on = false, at = [0, 0], touches = 0, t0 = p.now, path = 0, last = cam(p), closest = Infinity, unread = [], staleMax = 0, said = [];
  let arrivedAt = null, fast = false, fastS = 0, hdgs = [];
  const stick = (yaw, thr, boost) => {
    const reach = boost ? RR + BOOST + 6 : RR;
    const x = Math.round(C[0] + yaw * RR), y = Math.round(C[1] - (boost ? reach : thr * RR));
    if (!on && (yaw || thr)) { p.pointer('pointerdown', C[0], C[1], { on: sel, id: 11 }); on = true; touches++; }
    if (on && (x !== at[0] || y !== at[1])) p.pointer('pointermove', x, y, { on: sel, id: 11 });
    at = [x, y];
    if (on && !yaw && !thr && !boost) { p.pointer('pointerup', x, y, { on: sel, id: 11 }); on = false; }
  };
  const LIMIT = Math.max(120000, D / 20 * 1000 * 3);   // three times the leg at 20 m/s or two minutes
  let prevRel = null;
  while (p.now - t0 < LIMIT) {
    const o = look(p, T);
    if (HAS_STEER && o.sr && o.sr !== said[said.length - 1]) said.push(o.sr);
    if (!o.active) { arrivedAt = (p.now - t0) / 1000; break; }
    // readable: the bug is on the tape, and (with the line) the line is shown, names the place, and its distance is true
    const why = [];
    if (!o.bugOn) why.push('no bug');
    if (HAS_STEER) {
      if (!o.lineShown) why.push('line hidden');
      const lm = words2m(o.line);
      if (lm == null) why.push('line unreadable: ' + o.line);
      else { const err = Math.abs(lm - o.m) / Math.max(o.m, 1); staleMax = Math.max(staleMax, err); if (err > 0.12 && Math.abs(lm - o.m) > 60) why.push(`line says ${o.line.match(SIDE)[2]}, true ${Math.round(o.m)} m`); }
      if (o.line && !o.line.startsWith(T.name)) why.push('line names another place');
    }
    if (why.length) unread.push(`${Math.round((p.now - t0) / 1000)} s: ${why.join('; ')}`);
    const relRead = o.sRel != null ? o.sRel : o.rel;
    const rel = relRead == null ? 0 : Math.round(relRead / 10) * 10;   // the bug read to 10 degrees
    // On a tree without the line there is no distance on the strip: the person flies on until the bug swings behind.
    if (!HAS_STEER && prevRel != null && Math.abs(relRead) > 100 && Math.abs(prevRel) < 60) { arrivedAt = null; break; }
    prevRel = relRead;
    const m = o.sM != null ? o.sM : (HAS_STEER ? words2m(o.line) : Infinity);
    const far = m > 5 * o.agl && m > 10000;
    const thr = Math.abs(rel) > 60 ? 0.2 : 1;   // a plain person: full ahead once facing it, let go when told it is below
    fast = control === 'pad' && HAS_PAD && far && Math.abs(rel) <= 20;
    stick(Math.abs(rel) <= 5 ? 0 : Math.sign(rel) * Math.max(0.35, Math.min(1, Math.abs(rel) / 45)), thr, fast);
    if (rate >= 60) p.frames(n); else for (let i = 0; i < n; i++) { p.sleep(gap - 1000 / 60); p.frames(1); }
    const c = cam(p), dm = p.eval((a, b) => { const q = PILOT.camLL(); return PILOT.dist(q.lat, q.lon, a, b); }, T.lat, T.lon);
    path += p.eval((a, b, c2, d2) => PILOT.dist(a, b, c2, d2), last.lat, last.lon, c.lat, c.lon); last = c; closest = Math.min(closest, dm);
    hdgs.push(c.hdg); if (fast) fastS += n * gap / 1000;
  }
  const secs = (p.now - t0) / 1000;
  const before = cam(p), brgIn = p.eval((a, b, c2, d2) => PILOT.bearing(a, b, c2, d2), before.lat, before.lon, T.lat, T.lon);
  stick(0, 0, false); p.run(3000);
  const c = cam(p), endM = p.eval((a, b) => { const q = PILOT.camLL(); return PILOT.dist(q.lat, q.lon, a, b); }, T.lat, T.lon);
  // overshoot: how far the hover lies beyond the target along the last track (0 if it stopped short)
  const brgOut = p.eval((a, b, c2, d2) => PILOT.bearing(a, b, c2, d2), T.lat, T.lon, c.lat, c.lon);
  const along = endM * Math.cos((brgOut - before.hdg) * Math.PI / 180);
  const o = look(p, T); if (HAS_STEER && o.sr && o.sr !== said[said.length - 1]) said.push(o.sr);
  const errs = p.problems();
  p.close && p.close();
  return { key, name: T.name, km, control, rate, how, agl: L.agl, arrived: arrivedAt != null, secs, touches, pathKm: path / 1000, closestM: closest, endM, overshootM: Math.max(0, along), endSpeed: c.speed, endAgl: c.agl,
    unread, staleMax, moved, said: said.length, saidLast: said[said.length - 1] || '', fastS, errs: errs.map(e => e.message || String(e)).slice(0, 3) };
}

const keys = env('TF7_TARGETS', 'thorpe'), kms = env('TF7_KM', '2,20,200').map(Number), rates = env('TF7_RATES', '60,20').map(Number);
const controls = env('TF7_CONTROLS', HAS_PAD ? 'stick,pad' : 'stick').filter(c => c !== 'pad' || HAS_PAD);
const out = [];
const save = () => { if (process.env.TF7_JSON) fs.writeFileSync(process.env.TF7_JSON, JSON.stringify(out, null, 1)); };
for (const key of keys) for (const km of kms) for (const control of controls) for (const rate of rates) {
  out.push(flight(key, km, control, rate));
}
save();
for (const j of out) {
  const { km, control, rate } = j;
  const tag = `${j.name} from ${km} km (${j.agl} m up), ${control}, ${rate}/s`;
  t.note(`${tag}: ${j.arrived ? 'arrived in ' + j.secs.toFixed(1) + ' s' : 'did not arrive (' + j.secs.toFixed(1) + ' s)'}, ${j.touches} touches, path ${j.pathKm.toFixed(1)} km, closest ${Math.round(j.closestM)} m, hover ${Math.round(j.endM)} m off, overshoot ${Math.round(j.overshootM)} m, ${j.unread.length} unreadable looks, line's distance off by up to ${(j.staleMax * 100).toFixed(0)} %${j.fastS ? ', FAST ' + j.fastS.toFixed(0) + ' s' : ''}; target set by ${j.how} (moved ${Math.round(j.moved)} m doing so)`);
  if (!HAS_STEER) {
    t.ok(`${tag}: the strip gives the distance to the target, so a person can tell when to ease off`, () => assert.fail('no steering line: the collapsed strip shows the bug only, no distance; flew past at ' + Math.round(j.closestM) + ' m and hovered ' + Math.round(j.endM) + ' m off'),
      { unless: 'expected: not in this tree: the steering line (pkg/SN3, train 5)' });
    continue;
  }
  t.ok(`${tag}: arrives (the line clears itself, saying the place is below)`, () => { assert.equal(j.arrived, true, 'gave up after ' + j.secs.toFixed(0) + ' s'); assert.match(j.saidLast, /is below you/); });
  t.ok(`${tag}: the target stays readable at every look (bug on the tape, line shown, its distance true to 12 %)`, () => assert.equal(j.unread.length, 0, j.unread.slice(0, 4).join(' | ')));
  t.ok(`${tag}: the hover is within 2 km of the place and overshoots it by under 1 km`, () => { assert.ok(j.endM <= 2000, Math.round(j.endM) + ' m off'); assert.ok(j.overshootM <= 1000, Math.round(j.overshootM) + ' m past'); });
  t.ok(`${tag}: no wandering (path under 1.15 times the leg) and at most 3 touches`, () => { assert.ok(j.pathKm <= 1.15 * km + 0.3, j.pathKm.toFixed(1) + ' km'); assert.ok(j.touches <= 3, j.touches + ' touches'); });
  t.ok(`${tag}: no page error`, () => assert.equal(j.errs.length, 0, j.errs.join(' | ')));
}
await t.done();
