/* Pilot module "pace" (Grid Highway lane EXPLORE, SEXTET-19): idle pacing, so a Drone View left open on a phone stops
   burning battery while nothing moves.

   Technique lifted from Explore Code's Kuiper frame loop (tools/explore/repokuiper/repokuiper.js frame(): a frame is
   skipped when the camera signature is unchanged and no tween is running, and idle motion is paced to 30 frames a
   second). Here, through the core hook PILOT.setPace(fn) (core-pace.diff): fn(now) returns the minimum gap in ms
   between painted frames; 0 paints every animation frame.

   Policy (gap by state):
     active   0 ms    camera moved since the last painted frame (flight, stick, keys, steer, a module orbit), any
                      pointer/key/wheel/touch input in the last ACTIVE_MS, a hold is set, or a flight/steer is running
     rest     33 ms   still for ACTIVE_MS .. DEEP_MS: about 30 frames a second (beacons and glow still breathe)
     deep     100 ms  still for longer than DEEP_MS: about 10 frames a second
   The core keeps its fps estimate (PILOT.debug().fps, read by darkfx adaptive quality) from unpaced frames only, so
   pacing never lowers render quality. The hidden-tab stop in the core is unchanged.

   PILOT.pace = {
     hold(id, on)   a module that animates without moving the camera (a countdown, a strike flash) asks for full rate
     wake()         treat now as input (e.g. after data arrives that should draw at once)
     stats()        {state, gap, idleMs, holds:[ids], painted, skipped}
     off(b)         disable pacing (b true) or re-enable it; ?pace=0 in the URL also disables it
   } */
(function () {
  'use strict';
  if (!window.PILOT) return;
  var P = window.PILOT;
  if (P.pace) return;
  if (P.module) P.module('pace', { version: '1', owner: 'HWY-EXPLORE' });
  var ACTIVE_MS = 1500, DEEP_MS = 15000, GAP_REST = 33, GAP_DEEP = 100;
  var lastInput = performance.now(), lastSig = '', holds = {}, disabled = /[?&]pace=0\b/.test(location.search);
  var st = { state: 'active', gap: 0, idleMs: 0, painted: 0, skipped: 0 };

  function sig() {
    var c = P.cam; if (!c) return '';
    return [c.x, c.y, c.z, c.yaw, c.pitch, c.speed].map(function (v) { return Math.round((+v || 0) * 1000); }).join(',');
  }
  function busy() {
    try { if (P.flying && P.flying()) return true; } catch (e) { /* optional */ }
    for (var k in holds) if (holds[k]) return true;
    return false;
  }
  function wake() { lastInput = performance.now(); }
  ['pointerdown', 'pointermove', 'keydown', 'wheel', 'touchstart', 'touchmove'].forEach(function (t) {
    window.addEventListener(t, function (e) { if (t !== 'pointermove' || e.buttons || e.pointerType === 'touch') wake(); }, { capture: true, passive: true });
  });
  window.addEventListener('resize', wake);
  if (P.on) ['navigate:start', 'flight:start', 'card', 'mode'].forEach(function (n) { try { P.on(n, wake); } catch (e) { /* optional event */ } });

  // gap for the next frame; called by the core once per animation frame, before it decides to paint
  function gapFor(now) {
    var s = sig();
    if (s !== lastSig) { lastSig = s; lastInput = now; }   // the camera moved on the last painted frame: stay at full rate
    var idle = now - lastInput;
    st.idleMs = Math.max(0, Math.round(idle));
    if (disabled || busy() || idle < ACTIVE_MS) { st.state = 'active'; st.gap = 0; }
    else if (idle < DEEP_MS) { st.state = 'rest'; st.gap = GAP_REST; }
    else { st.state = 'deep'; st.gap = GAP_DEEP; }
    return st.gap;
  }

  P.pace = {
    hold: function (id, on) { if (on) holds[String(id)] = 1; else delete holds[String(id)]; wake(); },
    wake: wake,
    off: function (b) { disabled = !!b; wake(); },
    stats: function () { return { state: st.state, gap: st.gap, idleMs: st.idleMs, holds: Object.keys(holds), painted: st.painted, skipped: st.skipped, disabled: disabled }; },
    _gap: gapFor,   // tests
    _count: function (painted) { if (painted) st.painted++; else st.skipped++; }
  };
  if (typeof P.setPace === 'function') P.setPace(gapFor, P.pace._count);
})();
