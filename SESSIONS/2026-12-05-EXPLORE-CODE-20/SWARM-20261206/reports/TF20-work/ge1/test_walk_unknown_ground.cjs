// Grid Explorer walk mode: unknown ground is never shown as 0 m (TF20, VR-1 lane B labels; owner: "unknown is never zero").
// walk-fps.js's ground() turned a missing terrain height (no terrain source, a tile not loaded yet: MapLibre's
// queryTerrainElevation returns null; MapLibre 4.7.1 also answers exactly 0 for a DEM tile not loaded yet) into 0, so the walk line read "ground 0.0 m (open terrain tiles, an estimate)"
// and the eye was set 1.7 m above sea level wherever the terrain was unknown.
// No browser: walk-fps.js runs in node's vm against a stand-in map. One frame is driven by hand.
// Run: node test_walk_unknown_ground.cjs <path to mod/walk-fps.js>    (prints "N checks passed" or the first failure; exit 1)
'use strict';
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const FILE = process.argv[2];
if (!FILE || !fs.existsSync(FILE)) { console.log('walk unknown ground: FAIL, give the path to mod/walk-fps.js'); process.exit(1); }

function run(elev, loaded = true) {   // elev: what queryTerrainElevation answers (null = terrain unknown); loaded: the DEM source; the transform's elevation stays 0
  let info = '', raf = null;
  const el = () => ({ style: {}, classList: { add() {}, remove() {} }, addEventListener() {}, appendChild() {}, insertBefore() {}, setPointerCapture() {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 100 }) });
  const map = {
    getCanvas: () => Object.assign(el(), { clientHeight: 844 }), queryTerrainElevation: elev === undefined ? undefined : () => elev,
    transform: { elevation: 0, cameraToCenterDistance: 1266 }, getCenter: () => ({ lng: -1.0894264, lat: 53.5755438 }), getBearing: () => 0,
    getMaxZoom: () => 22, setMaxZoom() {}, jumpTo(o) { map.last = o; }, easeTo() {},
    dragPan: { isEnabled: () => true, enable() {}, disable() {} }, dragRotate: { isEnabled: () => true, enable() {}, disable() {} },
    scrollZoom: { isEnabled: () => true, enable() {}, disable() {} }, keyboard: { isEnabled: () => true, enable() {}, disable() {} },
    touchZoomRotate: { enable() {}, disable() {} }, getTerrain: () => ({ source: 'dem', exaggeration: 1 }), isSourceLoaded: id => id === 'dem' && loaded };
  const doc = { createElement: el, body: el(), getElementById: () => null, addEventListener() {}, pointerLockElement: null };
  const win = { SIM: { map, blocks: [], info: t => { info = t; } }, document: doc, addEventListener() {}, performance: { now: () => 1000 },
    requestAnimationFrame: f => { raf = f; }, setTimeout: f => f() };
  win.window = win;
  vm.runInNewContext(fs.readFileSync(FILE, 'utf8'), win, { filename: FILE });
  win.walkFps.enter();
  raf && raf(1016);
  return { info, state: win.walkFps.state(), cam: map.last };
}

let n = 0;
const ok = (what, fn) => { try { fn(); n++; console.log('  ok  ' + what); } catch (e) { console.log('  FAIL ' + what + ': ' + e.message.split('\n')[0]); console.log(`walk unknown ground: ${n} checks passed, 1 failed`); process.exit(1); } };

const unk = run(null);
ok('terrain unknown: the walk line does not say the ground is 0 m', () => assert.doesNotMatch(unk.info, /ground -?0(\.0)? m/, unk.info));
ok('terrain unknown: the walk line says the ground height is unknown', () => assert.match(unk.info, /ground (height )?unknown/i, unk.info));
ok('terrain unknown: walkFps.state().ground is null, not 0', () => assert.strictEqual(unk.state.ground, null));
ok('terrain unknown: the camera still moves to the walker (one frame drawn)', () => assert.ok(unk.cam && isFinite(unk.cam.zoom), JSON.stringify(unk.cam)));
const none = run(undefined);
ok('no terrain source at all: also unknown, never 0 m', () => { assert.doesNotMatch(none.info, /ground -?0(\.0)? m/, none.info); assert.strictEqual(none.state.ground, null); });
const sea = run(0, true);
ok('a real 0 m answer from loaded terrain is still shown as 0.0 m (the shore is at sea level)', () => assert.match(sea.info, /ground 0\.0 m \(open terrain tiles, an estimate\)/, sea.info));
const pending = run(0, false);
ok('MapLibre 4.7.1 answers exactly 0 for a DEM tile not loaded yet (GE-WALK-STUDY item 7): unknown, not 0 m', () => { assert.doesNotMatch(pending.info, /ground -?0(\.0)? m/, pending.info); assert.strictEqual(pending.state.ground, null); });
const flatPending = run(0.04, false);
ok('a height that is not exactly 0 is shown while the source loads (a measured difference, not the placeholder)', () => assert.match(flatPending.info, /ground 0\.0 m/, flatPending.info));
const known = run(42.25);
ok('known terrain: the height and its estimate label are kept', () => assert.match(known.info, /ground 42\.3 m \(open terrain tiles, an estimate\)/, known.info));
ok('known terrain: walkFps.state().ground is the number', () => assert.strictEqual(known.state.ground, 42.25));
console.log(`walk unknown ground: ${n} checks passed`);
