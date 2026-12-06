#!/usr/bin/env python3
"""ZOOMOUT lane (APOGEE-71): apply the core edits to a Drone View theme folder (pilot.js, pilot-modes.js, pilot.html,
inject.py) and copy pilot-zoomout.js/.css in. Idempotent. Usage: apply_core.py <theme dir>"""
import shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

PILOT = [
    # state: the altitude ceiling and the smooth zoom target
    ("  var FASTV = [140, 400, 1000, 2500], fast = 0, cruise = 0, settle = false, timeScale = 1;\n",
     "  var FASTV = [140, 400, 1000, 2500], fast = 0, cruise = 0, settle = false, timeScale = 1;\n"
     "  // ZOOMOUT (APOGEE-71): climb to ~1000 km to see the whole GB transmission network; zoomT = height above ground the\n"
     "  // camera eases to (log scale: pinch, Ctrl+wheel, -/= keys); hiK widens the view a little near the top.\n"
     "  var MAXALT = 1000000, zoomT = null, hiK = 1;\n"),
    # level of detail: 4 = high (25 km+), 5 = whole network (150 km+)
    ("  function lodOf(agl, spd) { return Math.max(",
     "  function lodOf(agl, spd) { if (agl >= 150000) return 5; if (agl >= 25000) return 4; return Math.max("),
    # view: wide bbox of the visible ground footprint, and the height above ground
    ("             lod: lodOf(c.agl, cam.speed), reduced: REDUCED, mode: mode, project: vProject, projectXYZ: vProjectXYZ, line: vLine };\n  }\n",
     "             lod: lodOf(c.agl, cam.speed), reduced: REDUCED, mode: mode, project: vProject, projectXYZ: vProjectXYZ, line: vLine,\n"
     "             alt: c.agl, wide: wideBox(c.agl) };\n  }\n"
     "  // ZOOMOUT: lat/lon box of the ground the screen can see (8 edge rays; rays above the horizon stop at a far ring)\n"
     "  function wideBox(agl) {\n"
     "    if (!basis) return null;\n"
     "    var b = basis, h = Math.max(15, agl), far = clamp(h * 4, 20000, 1600000), s = 90, n = -90, w = 180, e = -180;\n"
     "    var pts = [[0, 0], [Wd / 2, 0], [Wd, 0], [0, Ht / 2], [Wd, Ht / 2], [0, Ht], [Wd / 2, Ht], [Wd, Ht]];\n"
     "    for (var i = 0; i <= pts.length; i++) {\n"
     "      var x = cam.x, y = cam.y;\n"
     "      if (i < pts.length) {\n"
     "        var a = (pts[i][0] - Wd / 2) / F, c = (Ht / 2 - pts[i][1]) / F;\n"
     "        var dx = b.r[0] * a + b.up[0] * c + b.fw[0], dy = b.r[1] * a + b.up[1] * c + b.fw[1], dz = b.up[2] * c + b.fw[2], hl = Math.hypot(dx, dy) || 1e-9;\n"
     "        var t = dz < -1e-4 ? h / -dz : Infinity, reach = Math.min(far, t * hl);\n"
     "        x += dx / hl * reach; y += dy / hl * reach;\n"
     "      }\n"
     "      var ll = toLL(x, y); if (ll[0] < s) s = ll[0]; if (ll[0] > n) n = ll[0]; if (ll[1] < w) w = ll[1]; if (ll[1] > e) e = ll[1];\n"
     "    }\n"
     "    return { s: s, n: n, w: w, e: e };\n"
     "  }\n"),
    # flyTo: allow the high end, an explicit duration
    ("agl = clamp(o.alt == null ? 230 : +o.alt || 0, 15, 6000);",
     "agl = clamp(o.alt == null ? 230 : +o.alt || 0, 15, MAXALT);"),
    ("      else flight.s = o._swoop ? 3.2 : clamp(2.2 + dkm * 0.6, 2.2, 5);\n",
     "      else flight.s = o._swoop ? 3.2 : clamp(2.2 + dkm * 0.6, 2.2, 5);\n"
     "      if (o.duration > 0) flight.s = clamp(+o.duration, 0.5, 12);\n"
     "      zoomT = null;\n"),
    # flyStep: large height changes interpolate on a log scale, and the ground track follows the height (zoom out, then pan)
    ("    } else { yaw = a.yaw + f.dyaw * k; pitch = a.pitch + (e.pitch - a.pitch) * k; }\n    placeCam(la, lo, z, yaw, pitch);\n",
     "    } else {\n"
     "      yaw = a.yaw + f.dyaw * k; pitch = a.pitch + (e.pitch - a.pitch) * k;\n"
     "      var z0 = Math.max(15, a.z), z1 = Math.max(15, e.z);\n"
     "      if (z1 / z0 > 6 || z0 / z1 > 6) {   // ZOOMOUT: constant zoom rate, and the ground moves when the view is high\n"
     "        z = Math.exp(Math.log(z0) + (Math.log(z1) - Math.log(z0)) * k);\n"
     "        var kh = (z - z0) / (z1 - z0); la = a.lat + (e.lat - a.lat) * kh; lo = a.lon + (e.lon - a.lon) * kh;\n"
     "      }\n"
     "    }\n"
     "    placeCam(la, lo, z, yaw, pitch);\n"),
    # frame: horizontal speed and climb scale with height; smooth zoom; pitch tips toward the ground high up; ceiling
    ("      var vmax = steerFn ? FASTV[3] : FASTV[fast];\n",
     "      var vmax = steerFn ? FASTV[3] : FASTV[fast];\n"
     "      if (agl0 > 5000) vmax = Math.max(vmax, agl0 * 0.5);   // ZOOMOUT: the ground keeps moving at a readable rate high up\n"),
    ("      cam.z += input.lift * dt * (80 + Math.max(0, agl0) * 0.4);\n      if (input.lift) settle = false;\n",
     "      cam.z += input.lift * dt * (80 + Math.max(0, agl0) * 0.6);\n      if (input.lift) { settle = false; zoomT = null; }\n"
     "      if (zoomT != null) {   // ZOOMOUT: ease the height above ground to zoomT on a log scale\n"
     "        var za = Math.max(15, agl0), zn = Math.exp(Math.log(za) + (Math.log(zoomT) - Math.log(za)) * Math.min(1, dt * 3.2));\n"
     "        cam.z += zn - za; settle = false; if (Math.abs(Math.log(zoomT / zn)) < 0.004) zoomT = null;\n"
     "      }\n"),
    ("      cam.z = clamp(cam.z, g + 15, 14000);\n    }\n",
     "      cam.z = clamp(cam.z, g + 15, g + MAXALT);\n"
     "      if (agl > 30000 && !(down && down.moved)) {   // ZOOMOUT: high up the camera tips toward the ground (still slightly 3D)\n"
     "        var pm = 0.3 - 1.55 * clamp(Math.log(agl / 30000) / Math.LN10, 0, 1);\n"
     "        if (cam.pitch > pm) cam.pitch += (pm - cam.pitch) * Math.min(1, dt * 1.6);\n"
     "      }\n"
     "    }\n"),
    ("    if (Math.hypot(cam.x, cam.y) > 20000) { var ll = toLL(cam.x, cam.y); setOrigin(ll[0], ll[1]); }   // floating origin follows the camera\n"
     "    var fk = REDUCED ? 1 : 1 - 0.16 * Math.min(1, Math.sqrt(cam.speed / 2500)); fovK += (fk - fovK) * Math.min(1, raw * 2); F = Fbase * fovK;\n",
     "    if (Math.hypot(cam.x, cam.y) > Math.max(20000, agl0 * 0.05)) { var ll = toLL(cam.x, cam.y); setOrigin(ll[0], ll[1]); }   // floating origin follows the camera\n"
     "    var fk = REDUCED ? 1 : 1 - 0.16 * Math.min(1, Math.sqrt(cam.speed / 2500)); fovK += (fk - fovK) * Math.min(1, raw * 2);\n"
     "    hiK = 1 - 0.28 * clamp((cam.z - ground(cam.x, cam.y) - 100000) / 600000, 0, 1); F = Fbase * fovK * hiK;   // ZOOMOUT: wider near the top\n"),
    # layers: high up (lod 4+) only layers that say they work country-wide draw (frame time; no 80 km patch of detail)
    ("      var l = layers[i]; if (l.visible === false || !l.draw) continue;\n",
     "      var l = layers[i]; if (l.visible === false || !l.draw) continue;\n"
     "      if (view.lod >= 4 && !l.wide && !l.coversGrid && !(l.maxLod >= view.lod) && !WIDE_OK[l.id]) continue;   // ZOOMOUT level of detail\n"),
    ("  function drawLayers(now) {\n",
     "  // ZOOMOUT: layers that are fine at any height (wire ground layers say coversGrid: pilot-horizon.js)\n"
     "  var WIDE_OK = { 'modes-fade': 1, 'goto-mark': 1, 'dark-ground': 1 };\n"
     "  function drawLayers(now) {\n"),
    ("      var l = layers[i], r = null; if (l.visible === false || !l.pick) continue;\n",
     "      var l = layers[i], r = null; if (l.visible === false || !l.pick) continue;\n"
     "      if (view.lod >= 4 && !l.wide && !(l.maxLod >= view.lod)) continue;   // ZOOMOUT: no picks from layers not drawn\n"),
    # a steering module may also climb to the ceiling (was 12 km)
    ("var tz = ground(cam.x, cam.y) + clamp(+r.agl, 15, 12000);", "var tz = ground(cam.x, cam.y) + clamp(+r.agl, 15, MAXALT);"),
    # ground pick reaches the far field when high
    ("if (t <= 0 || t > 400000) return null;", "if (t <= 0 || t > 4000000) return null;"),
    # ground imagery: lower zooms and a longer look-ahead when high
    ("    var z = clamp(15 - Math.round(Math.log(Math.max(1, agl / 450)) / Math.LN2), 10, 15);\n"
     "    var ahead = clamp(agl / Math.tan(Math.max(0.12, -cam.pitch)), 300, 30000) * 0.6;\n",
     "    var z = clamp(15 - Math.round(Math.log(Math.max(1, agl / 450)) / Math.LN2), agl > 20000 ? 5 : 10, 15);   // ZOOMOUT: z5 at the top\n"
     "    var ahead = clamp(agl / Math.tan(Math.max(0.12, -cam.pitch)), 300, Math.max(30000, agl * 1.5)) * 0.6;\n"),
    # wheel: Ctrl+wheel (trackpad pinch) zooms the height; plain wheel stays speed
    ("  cv.addEventListener('wheel', function (e) { cam.speed = cruise = clamp(cam.speed - e.deltaY * 0.05 * Math.max(1, FASTV[fast] / 140), 0, FASTV[fast]); userTook(); e.preventDefault(); }, { passive: false });\n",
     "  cv.addEventListener('wheel', function (e) {\n"
     "    if (e.ctrlKey || e.metaKey) { zoomBy(Math.exp(clamp(e.deltaY, -120, 120) * 0.012)); e.preventDefault(); return; }   // ZOOMOUT: pinch / Ctrl+wheel = height\n"
     "    var vm = Math.max(FASTV[fast], (cam.z - ground(cam.x, cam.y)) * 0.5);\n"
     "    cam.speed = cruise = clamp(cam.speed - e.deltaY * 0.05 * Math.max(1, vm / 140), 0, vm); userTook(); e.preventDefault(); }, { passive: false });\n"
     "  // ---- ZOOMOUT (APOGEE-71): height zoom. zoomBy(f) multiplies the target height above ground (f > 1 climbs);\n"
     "  // pushing past ~400 km asks for the whole network (PILOT.overview, from pilot-zoomout.js) once per gesture.\n"
     "  var zoomOver = 0;\n"
     "  function zoomBy(f) {\n"
     "    if (!(f > 0) || !isFinite(f)) return null;\n"
     "    if (f >= 1 && flight && flight.info && flight.info.source === 'overview') return null;   // already on the way up\n"
     "    if (flight) cancelFlight('cancelled'); if (steerFn) { steerFn = null; PILOT.emit('steer:cancel', {}); }\n"
     "    var a = zoomT != null ? zoomT : Math.max(15, cam.z - ground(cam.x, cam.y));\n"
     "    zoomT = clamp(a * f, 40, MAXALT); cruise = Math.min(cruise, Math.max(FASTV[fast], zoomT * 0.5));\n"
     "    if (REDUCED) { cam.z = ground(cam.x, cam.y) + zoomT; zoomT = null; }\n"
     "    var t = zoomT != null ? zoomT : cam.z - ground(cam.x, cam.y);\n"
     "    if (f > 1 && t > 400000 && typeof PILOT.overview === 'function' && performance.now() - zoomOver > 1500) { zoomOver = performance.now(); PILOT.overview(); }\n"
     "    PILOT.emit('zoom', { target: t });\n"
     "    return t;\n"
     "  }\n"
     "  PILOT.zoomBy = zoomBy;\n"
     "  PILOT.maxAlt = MAXALT;\n"
     "  // two-finger pinch on the view: fingers together = climb, apart = descend; a one-finger drag still looks round\n"
     "  var pinch = { ids: {}, d: 0 };\n"
     "  function pinchDist() { var k = Object.keys(pinch.ids); if (k.length < 2) return 0; var a = pinch.ids[k[0]], b = pinch.ids[k[1]]; return Math.hypot(a[0] - b[0], a[1] - b[1]); }\n"
     "  cv.addEventListener('pointerdown', function (e) { if (e.pointerType === 'mouse') return; pinch.ids[e.pointerId] = [e.clientX, e.clientY]; if (Object.keys(pinch.ids).length === 2) { pinch.d = pinchDist(); down = null; } });\n"
     "  cv.addEventListener('pointermove', function (e) {\n"
     "    if (!pinch.ids[e.pointerId]) return; pinch.ids[e.pointerId] = [e.clientX, e.clientY];\n"
     "    if (Object.keys(pinch.ids).length < 2 || !pinch.d) return;\n"
     "    var d = pinchDist(); if (d > 4 && Math.abs(d - pinch.d) > 2) { zoomBy(Math.pow(pinch.d / d, 1.6)); pinch.d = d; }\n"
     "  });\n"
     "  ['pointerup', 'pointercancel'].forEach(function (n) { cv.addEventListener(n, function (e) { delete pinch.ids[e.pointerId]; if (Object.keys(pinch.ids).length < 2) pinch.d = 0; }); });\n"
     "  cv.style.touchAction = 'none';\n"),
    # debug readout
    ("             flight: flight ? { arc: flight.arc, u: Math.min(1, flight.el / flight.s), s: flight.s } : null, ready: isReady };\n",
     "             flight: flight ? { arc: flight.arc, u: Math.min(1, flight.el / flight.s), s: flight.s } : null, ready: isReady,\n"
     "             lod: view ? view.lod : null, zoomT: zoomT, hiK: hiK };\n"),
]

MODES = [   # base maps from pilot-modes.js: low zooms and a far look point when high (else a small patch shows from 1000 km)
    ("    return Math.max(9, Math.min(zmax || 18, z));\n",
     "    return Math.max(agl > 20000 ? 4 : 9, Math.min(zmax || 18, z));   // ZOOMOUT: z4 at the top\n"),
    ("reach = Math.min(4000, Math.max(0, c.agl) / down * 0.8);",
     "reach = Math.min(c.agl > 20000 ? c.agl * 1.5 : 4000, Math.max(0, c.agl) / down * 0.8);"),
    ("var zb = Math.max(6, z - 3),", "var zb = Math.max(3, z - 3),"),
]

HTML = [
    ('<link rel="stylesheet" href="pilot-opening.css">', '<link rel="stylesheet" href="pilot-opening.css"><link rel="stylesheet" href="pilot-zoomout.css">'),
    ('<script src="pilot-opening.js"></script>\n', '<script src="pilot-opening.js"></script>\n<script src="pilot-zoomout.js"></script>\n'),
]

INJECT = [
    ("'stick', 'opening', 'legible')", "'stick', 'opening', 'zoomout', 'legible')"),
]


def edit(f: Path, pairs):
    s = f.read_text(encoding='utf-8')
    for old, new in pairs:
        if new in s:
            continue
        n = s.count(old)
        if n != 1:
            raise SystemExit(f'{f.name}: anchor found {n} times: {old[:70]!r}')
        s = s.replace(old, new)
    f.write_text(s, encoding='utf-8')


def main(theme: Path):
    edit(theme / 'pilot.js', PILOT)
    edit(theme / 'pilot-modes.js', MODES)
    edit(theme / 'pilot.html', HTML)
    edit(theme / 'inject.py', INJECT)
    for n in ('pilot-zoomout.js', 'pilot-zoomout.css'):
        if (HERE / n).resolve() != (theme / n).resolve():
            shutil.copyfile(HERE / n, theme / n)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
