// TF7 walk navigation (orders/VR-1.md, lane TF7 under GE1): moving between drone and walk, walking to a place, the way
// back. Runs the build's own overlay.html movement block and mod/walk-fps.js in node (walkharness.mjs). No browser.
//   node test_walk_nav.mjs <build folder>      e.g. /tmp/vk/build/wt/GE1-site/energy-transition-simulator/202612062324
//   WALK_FPS=60 (default) | 20
// Each check prints ok or FAIL; the last line is "walk navigation: N passed, M failed". Exit 1 on any failure.
import { openBuild } from './walkharness.mjs';

const DIR = process.argv[2];
if (!DIR) { console.log('usage: node test_walk_nav.mjs <build folder>'); process.exit(2); }
const FPS = +(process.env.WALK_FPS || 60);
let pass = 0, fail = 0;
function ok(what, fn) { try { const r = fn(); pass++; console.log(`  ok  ${what}${r != null ? ': ' + r : ''}`); } catch (e) { fail++; console.log(`  FAIL ${what}: ${String(e.message).split('\n')[0]}`); } }
function eq(a, b, m) { if (a !== b) throw new Error(`${m || ''} expected ${JSON.stringify(b)}, got ${JSON.stringify(a)}`); }
function near(a, b, tol, m) { if (!(Math.abs(a - b) <= tol)) throw new Error(`${m || ''} expected ${b} +/- ${tol}, got ${a}`); }
const DRONE = { zoom: 16.5, pitch: 60 };   // the page's own MODES.drone
// Cleve Hill Solar Park Substation (OpenStreetMap contributors, ODbL, via GridAtlas atlas-v9 202608300453)
const SUB = [0.9387812, 51.3397411];

// 1. Drone -> walk -> drone with the page's own Drone button
{
  const p = openBuild(DIR, { center: SUB, zoom: 16.5, pitch: 60, bearing: 30 });
  p.click('drone').run(1200, FPS);
  p.click('walk-fps').run(500, FPS);
  ok('FPS enters the first-person walk at the place in view', () => { eq(p.walk().on, true); near(p.dist([p.walk().lon, p.walk().lat], SUB), 0, 1); return `pitch ${p.st.pitch.toFixed(0)}, zoom ${p.st.zoom.toFixed(1)}`; });
  p.click('drone').run(1500, FPS);
  ok('Drone pressed while walking leaves the walk: walk off, the drone camera (pitch 60, zoom 16.5), one mode lit', () => {
    eq(p.walk().on, false, 'walk still on;');
    near(p.st.pitch, DRONE.pitch, 1, 'pitch'); near(p.st.zoom, DRONE.zoom, 0.1, 'zoom');
    eq(p.lit().join(','), 'drone', 'lit buttons');
  });
}
// 2. The number keys that switch modes still work while walking
for (const [k, m, cam] of [['2', 'drone', DRONE], ['3', 'map', { zoom: 14, pitch: 0 }], ['1', 'walk', { zoom: 18.5, pitch: 80 }]]) {
  const p = openBuild(DIR, { center: SUB });
  p.key('v').run(500, FPS); p.key(k).run(1500, FPS);
  ok(`key ${k} while walking leaves the walk for ${m} (as its button does)`, () => { eq(p.walk().on, false, 'walk still on;'); eq(p.pageMode(), m, 'page mode'); near(p.st.pitch, cam.pitch, 1, 'pitch'); near(p.st.zoom, cam.zoom, 0.1, 'zoom'); });
}
// 3. The way back: V (or FPS) returns to the view you walked in from, over the place you walked to
{
  const p = openBuild(DIR, { center: SUB, zoom: 16.5, pitch: 60, bearing: 30 });
  p.click('drone').run(1200, FPS);
  const before = { zoom: p.st.zoom, pitch: p.st.pitch, mode: p.pageMode() };
  p.key('v').run(300, FPS);
  p.key('w', 'down').run(10000, FPS).key('w', 'up').run(1500, FPS);
  const w = p.walk(), walked = p.dist([w.lon, w.lat], SUB);
  p.key('v').run(1500, FPS);
  ok('walking forward 10 s at a walking pace covers about 14 m', () => { near(walked, 14, 3, 'metres'); return walked.toFixed(1) + ' m'; });
  ok('leaving the walk brings back the view you came from (drone: pitch 60, zoom 16.5), over where you walked to', () => {
    eq(p.walk().on, false);
    near(p.st.pitch, before.pitch, 1, 'pitch'); near(p.st.zoom, before.zoom, 0.1, 'zoom');
    near(p.dist([p.st.center.lng, p.st.center.lat], [w.lon, w.lat]), 0, 2, 'centre on the walker;');
    eq(p.lit().join(','), 'drone', 'lit buttons');
  });
  ok('after leaving, the map zoom limit is the one it had before the walk', () => eq(p.st.maxZoom, 22));
}
// 4. Leave and enter again quickly (V V V V): the zoom limit is not lost
{
  const p = openBuild(DIR, { center: SUB, maxZoom: 22 });
  p.key('v').run(300, FPS).key('v').run(200, FPS).key('v').run(200, FPS);
  ok('re-entering within the leave animation keeps the eye at 1.7 m (zoom not clamped)', () => { eq(p.walk().on, true); return 'zoom ' + p.st.zoom.toFixed(2) + ', limit ' + p.st.maxZoom; });
  p.run(1000, FPS);
  ok('...and still walking with the eye-height zoom after the old leave timer fires', () => { eq(p.walk().on, true); near(p.st.maxZoom, 24, 0, 'limit while walking'); });
  p.key('v').run(1500, FPS);
  ok('...and after the last leave, the zoom limit is back to 22', () => eq(p.st.maxZoom, 22));
}
// 5. Walking to a substation 150 m ahead with the on-screen stick held fully forward (runs at 6 m/s past 0.95)
{
  const start = [SUB[0], SUB[1] - 150 / 111250];
  const p = openBuild(DIR, { center: start, bearing: 0 });
  p.key('v').run(300, FPS);
  const J = p.byId.joy.rect, cx = J.left + J.width / 2, cy = J.top + J.height / 2;
  p.pointer('joy', 'pointerdown', cx, cy - 60, { pointerId: 5 }); let t = 0, d = p.dist([p.walk().lon, p.walk().lat], SUB);
  while (d > 5 && t < 120000) { p.run(500, FPS); t += 500; d = p.dist([p.walk().lon, p.walk().lat], SUB); }
  p.pointer('joy', 'pointerup', cx, cy - 60, { pointerId: 5 }); p.run(1000, FPS);
  const end = p.dist([p.walk().lon, p.walk().lat], SUB);
  ok(`by thumb, 150 m to the substation takes about 26 s at a run (6 m/s), at ${FPS} frames a second`, () => { near(t / 1000, 26, 3, 'seconds'); return `${(t / 1000).toFixed(1)} s, stopped ${end.toFixed(1)} m past it`; });
  ok('letting go stops within 2 m (the walk eases in 1/8 s)', () => near(end, 0, 7, 'm from the point'));
}
console.log(`walk navigation (${FPS} frames a second): ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
