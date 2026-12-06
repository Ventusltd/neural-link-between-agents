/* Pilot module "highway" (HWY lane DARKSCADA / PYLON-52): the Grid Highway visual mode of Drone View.
   DEFAULT view (owner addendum 1); one switch (VIEW > Grid Highway, key Y; URL ?mode=highway / #hwy=1, off: hwy=0) gives a dark,
   GridAtlas-style view of the whole grid and SCADA-style readouts for the node in focus. It builds only on other
   modules through the PILOT contract v1 and their own controls; it owns no data and fetches nothing.
   - Layers on: 400 / 275 / 132 / 66 kV lines and substations (pilot-grid, via its own setOn), UKPN secondaries
     (pilot-ukpn; that module itself draws them only at close range), REPD sites (pilot-repd, via its own switch).
     The user's previous choices are remembered and put back when Grid Highway is switched off.
   - Glow: pilot-dark (ground 'wire', focus 10 km, focus vignette OFF so you are never in a tiny square) and
     pilot-darkfx (bloom, decorative dashes, pulse) are reused through their events ('dark:set'); nothing redrawn.
   - Palette: GridAtlas line colours by voltage (pinned below), GridAtlas SCADA readout style (black, #00ffff,
     Courier New). Node beacons: a light column on each substation, height and colour by voltage class; the focused
     node gets a tall cyan column and a ring.
   - Horizon (fallback only, when pilot-horizon.js is absent): a faint flat wireframe from the edge of the draped DARK wireframe out to the horizon (with the
     Earth's drop, R_ATLAS), so the ground never ends at a square. National view: 400 / 275 kV (transmission only)
     drawn in the GridAtlas colours from the grid module's coarse geometry above 10 km.
   - Readouts (in the existing HUD details, #hud-x status slot): ID, NAME, kV, LINKS, DIST of the focused node.
     The focus is the node a navigate call / tap / pick chose, else the nearest substation (labelled "nearest").
     LINKS = PILOT.graph neighbours when that module is loaded, else mapped line ends that snap to the substation
     (OSM geometry; network adjacency only). DIST = straight line from the camera (PILOT.dist, R_ATLAS 6378.137 km).
     Anything missing reads "unknown", never zero.
   - HONESTY: "SCADA" here is SCADA-style navigation and readouts, NOT operational telemetry. A permanent line under
     the HUD strip says "Illustrative network model from public data · not live"; the details add "not a connection
     study". No flows, loads, ratings or states are shown or implied.
   Events: in  'highway:set' {on}, 'highway:focus' node|null (navigate lanes: emit on arrival), 'pick',
               'grid:select', 'ukpn:select', 'dark:state';  out 'highway:state' {on, focus}.
   Handle: PILOT.highway = { on(), set(on), focus(node), state() } (namespaced, no window globals).
   Provenance: line colours Ventusltd/gridatlas atlas/releases/202608300453-atlas-v9/index.html lines 144-150
     (sha256 87a3aaf463843ce33ed5c151096395715cbc80f2575bcb7208f271e94d2ec467), the same values pilot-dark.js pins;
     readout style atlas/releases/202608300453-atlas-v9/ventusv8.css lines 1, 9, 12-19, 22
     (sha256 1d4be1b676666192183e772562f8cb7ee91e0c6e2ee8919f5f9d6d257f59a8b4). Values only, no code copied. */
(function () {
  'use strict';
  if (!window.PILOT) return;
  var P = window.PILOT, D = document, W = window;
  P.module('highway', { version: '1', owner: 'HWY DARKSCADA / PYLON-52' });

  // ---- S01 GridAtlas palette (pinned above)
  var KV = { '400': '#0054ff', '275': '#ff0000', '220': '#ff9900', '132': '#00cc00', '66': '#b200ff' };
  var UKPN_COL = '#ff00ff', SUB_COL = '#ffffff', CYAN = '#00ffff';
  var TAG = 'Illustrative network model from public data · not live';
  var NOTE = 'SCADA-style readouts, not operational telemetry · not a connection study · unknown, never zero';
  var R_ATLAS = 6378137;
  function clsOf(kv) { kv = +kv || 0; if (kv > 1000) kv /= 1000; return kv >= 400 ? 400 : kv >= 275 ? 275 : kv >= 220 ? 220 : kv >= 132 ? 132 : kv >= 66 ? 66 : kv > 0 ? 33 : 0; }
  function colOf(kv) { var c = clsOf(kv); return KV[String(c)] || (c ? SUB_COL : SUB_COL); }
  var esc = P.esc || function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  function reduced() { return !!(P.reduced || (W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches)); }

  // ---- S02 state
  var S = { on: false, prev: null, focus: null, auto: null, subs: [], subsT: 0, autoT: 0, hudT: 0, hudHtml: '', dark: null, links: {} };
  // Owner addendum 1 (2026-12-06 14:50): Grid Highway is the DEFAULT Drone View. It starts on unless the URL says
  // otherwise (?hwy=0 / #hwy=0, or an explicit base view ?view=sat|map|street or ?mode=... / #mode=...) or the user switched it off
  // last time (localStorage 'p-highway' = '0'). Picking MAP / SAT / STREET in VIEW leaves Grid Highway so that view shows.
  var URLS = location.search + location.hash;
  var URL_ON = /[?&#]mode=highway(?:[&#]|$)/.test(URLS) || /[?#&]hwy=1(?:[&#]|$)/.test(URLS);
  var URL_OFF = /[?#&]hwy=0(?:[&#]|$)/.test(URLS) || /[?&#](?:mode|view)=(?:map|sat|street)(?:[&#]|$)/.test(URLS);
  function stored() { try { return localStorage.getItem('p-highway'); } catch (e) { return null; } }
  function store(on) { try { localStorage.setItem('p-highway', on ? '1' : '0'); } catch (e) { /* private mode */ } }
  var START_ON = URL_ON || (!URL_OFF && stored() !== '0');

  function gridApi() { var l = P.layer && P.layer('grid'); return l && l._api ? l._api : null; }
  function layerVis(id) { var l = P.layer && P.layer(id); return l ? l.visible !== false : null; }
  function darkInfo(cb) { var got = null; try { P.emit('dark:debug', { reply: function (d) { got = d; } }); } catch (e) { /* none */ } cb(got); }

  // ---- S03 switch all grid layers on (each module's own control), remember and restore the user's choices
  var GRID_KINDS = ['400', '275', '132', '66', 'subs'];
  function allLayersOn() {
    var api = gridApi(), prev = { grid: null, ukpn: layerVis('ukpn'), repd: layerVis('repd'), dark: null };
    if (api && api.on && api.setOn) {
      prev.grid = {}; GRID_KINDS.forEach(function (k) { prev.grid[k] = !!api.on[k]; });
      GRID_KINDS.forEach(function (k) { if (!api.on[k]) api.setOn(k, true); });
    }
    if (prev.ukpn === false) setUkpn(true);
    if (prev.repd === false) setRepd(true);
    darkInfo(function (d) { prev.dark = d ? { on: !!d.on, km: d.km, ground: d.ground } : null; });
    P.emit('dark:set', { mask: false, quiet: true, ground: 'wire', km: 10, on: true });
    return prev;
  }
  function restore(prev) {
    if (!prev) return;
    var api = gridApi();
    if (api && api.setOn && prev.grid) GRID_KINDS.forEach(function (k) { if (!!api.on[k] !== prev.grid[k]) api.setOn(k, prev.grid[k]); });
    if (prev.ukpn === false) setUkpn(false);
    if (prev.repd === false) setRepd(false);
    var d = prev.dark || { on: false, km: 2, ground: 'dim' };
    P.emit('dark:set', { mask: true, quiet: false, km: d.km, ground: d.ground, on: d.on });
  }
  function setUkpn(on) {
    if (P.setLayerVisible) P.setLayerVisible('ukpn', on);
    var own = D.querySelector('.p-ukpn-acts [aria-pressed]'); if (own) own.setAttribute('aria-pressed', on ? 'true' : 'false');
  }
  function setRepd(on) {
    var cb = D.querySelector('.p-repd-tog input[type=checkbox]');
    if (cb) { if (cb.checked !== on) cb.click(); } else if (P.setLayerVisible) P.setLayerVisible('repd', on);
  }

  // ---- S04 node focus: navigate / tap / pick, else the nearest substation
  function normNode(n, how) {
    if (!n || !isFinite(+n.lat) || !isFinite(+n.lon)) return null;
    return { id: n.id != null ? String(n.id) : null, name: n.name || n.title || null, kv: n.kv != null ? n.kv : n.voltage_kv,
      voltage: n.voltage || null, lat: +n.lat, lon: +n.lon, kind: n.kind || n.type || null, how: how || 'selected',
      connections: n.connections != null ? n.connections : n.degree != null ? n.degree : n.neighbours || n.neighbors || null };
  }
  function setFocus(n, how) {
    S.focus = normNode(n, how);
    if (S.focus && !S.focus.id) S.focus.id = idFor(S.focus);
    S.hudT = 0; emitState();
  }
  function idFor(n) {   // a stable display id: the grid layer's own index when the point is one of its substations
    var G = P.graph;   // pilot-graph.js ids (gridatlas.navigate nid) first, so both apps name the node the same way
    if (G && typeof G.nearest === 'function') {
      try { var r = G.nearest(n.lat, n.lon); if (r && r.node && r.km != null && r.km < 0.03) return String(r.node.nid || r.node.id); } catch (e0) { /* fall through */ }
    }
    var api = gridApi(), sb = api && api.subs && api.subs(), e = sb && api.endSub ? api.endSub(n.lat, n.lon) : null;
    if (e && e.d < 30) return 'grid-sub-' + e.i;
    return 'pt:' + n.lat.toFixed(5) + ',' + n.lon.toFixed(5);
  }
  P.on('highway:focus', function (n) { setFocus(n, 'selected'); });
  P.on('pick', function (d) {
    var it = d && d.item; if (!it || !S.on) return;
    var kind = /^grid-sub-/.test(it.id) ? 'substation' : /^repd:/.test(it.id) ? 'REPD site' : /^grid-\d+-/.test(it.id) ? 'line' : d.layer === 'ukpn' ? 'UKPN secondary' : null;
    if (!kind) return;
    var kvm = /^(\d+) kV/.exec(it.cap || '') || /(\d+) kV/.exec(it.cap || '');
    setFocus({ id: it.id, name: it.title, lat: it.lat, lon: it.lon, kind: kind, kv: kvm ? +kvm[1] : null }, 'selected');
  });
  P.on('grid:select', function (d) { if (S.on && d && (!S.focus || S.focus.name !== d.name)) setFocus({ name: d.name, kv: d.kv, lat: d.lat, lon: d.lon, kind: 'substation' }, 'selected'); });
  P.on('ukpn:select', function (d) { if (S.on && d) setFocus({ id: 'ukpn:' + d.id, name: 'UKPN secondary ' + (d.id || ''), kv: d.voltage, lat: d.lat, lon: d.lon, kind: 'UKPN secondary' }, 'selected'); });
  P.on('dark:state', function (d) { S.dark = d || null; });

  function refreshAuto(c) {
    var done = false;
    try {
      P.emit('grid:query', { lat: c.lat, lon: c.lon, n: 1, reply: function (l) {
        if (done) return; done = true; var o = l && l[0];
        S.auto = o ? normNode({ name: o.name, kv: o.kv, voltage: o.voltage, lat: o.lat, lon: o.lon, kind: 'substation' }, 'nearest') : null;
        if (S.auto) S.auto.id = idFor(S.auto);
      } });
    } catch (e) { /* grid module missing: no auto focus */ }
  }
  function refreshSubs(c) {
    var rM = Math.max(3000, Math.min(60000, (c.agl || 0) * 8)), done = false;
    try {
      P.emit('grid:query', { lat: c.lat, lon: c.lon, n: 140, radiusM: rM, reply: function (l) {
        if (done) return; done = true; S.subs = (l || []).map(function (o) { return { lat: o.lat, lon: o.lon, kv: o.kv, name: o.name }; });
      } });
    } catch (e) { S.subs = []; }
  }

  // ---- S05 LINKS: graph module first, else mapped line ends snapping to the substation (pilot-grid geometry)
  function linksOf(n) {
    if (!n) return null;
    var c = n.connections;
    if (typeof c === 'number' && isFinite(c)) return { n: c, src: 'network model' };
    if (Array.isArray(c)) return { n: c.length, src: 'network model' };
    var G = P.graph;
    if (G && typeof G.neighbours === 'function' && n.id) {
      try {
        var nb = G.neighbours(n.id); if (Array.isArray(nb)) return { n: nb.length, src: 'network model' };
        if (G.get && G.get(n.id)) return { n: null, src: 'no link inferred in the network model' };   // unknown, never "none"
      } catch (e) { /* fall through */ }
    }
    if (n.kind && n.kind !== 'substation') return null;
    var key = n.id + '|' + loadedKinds().join(',');
    if (S.links[key] !== undefined) return S.links[key];
    return (S.links[key] = lineEnds(n));
  }
  function loadedKinds() { var api = gridApi(); return api && api.lines ? ['400', '275', '132', '66'].filter(function (k) { var L = api.lines(k); return L && L.lines; }) : []; }
  function lineEnds(n) {
    var api = gridApi(), kinds = loadedKinds(); if (!api || !api.endSub || !kinds.length) return null;
    var me = api.endSub(n.lat, n.lon); if (!me || me.d > 60) return null;
    var cnt = 0, box = 0.03;
    kinds.forEach(function (k) {
      var Lk = api.lines(k), ll = Lk.ll;
      Lk.lines.forEach(function (L) {
        var a = L.s * 2, b = (L.s + L.n - 1) * 2, hit = false;
        [a, b].forEach(function (i) {
          if (hit || Math.abs(ll[i] - n.lat) > box || Math.abs(ll[i + 1] - n.lon) > box * 1.7) return;
          var e = api.endSub(ll[i], ll[i + 1]); if (e && e.i === me.i) hit = true;
        });
        if (hit) cnt++;
      });
    });
    return { n: cnt, src: 'mapped line ends (' + kinds.join('/') + ' kV loaded)' };
  }

  // ---- S06 readouts (HUD details) + the permanent honesty line under the HUD strip
  var HDG = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
  function fmtD(m) { if (m == null || !isFinite(m)) return 'unknown'; return m < 1000 ? Math.round(m) + ' m' : (m / 1000).toFixed(m < 10000 ? 2 : m < 100000 ? 1 : 0) + ' km'; }
  function kvText(n) {
    if (n.voltage) {
      var vs = String(n.voltage).split(/[;,]/).map(function (x) { return parseFloat(x) / 1000; })   // OSM voltage is in volts.filter(function (x) { return x > 0; });
      if (vs.length) return vs.sort(function (a, b) { return b - a; }).map(function (x) { return Math.round(x * 100) / 100; }).join(' / ') + ' kV';
    }
    var c = clsOf(n.kv); return c ? c + ' kV class' : 'unknown';
  }
  function readout() {
    var n = S.focus || S.auto, c = P.camLL ? P.camLL() : null;
    var rows, head = 'GRID HIGHWAY · FOCUS ' + (n ? (n.how === 'nearest' ? 'nearest node' : 'selected node') : 'none');
    if (n) {
      var d = c && P.dist ? P.dist(c.lat, c.lon, n.lat, n.lon) : null, br = c && P.bearing ? P.bearing(c.lat, c.lon, n.lat, n.lon) : null;
      var lk = linksOf(n), sw = colOf(n.kv);
      rows = [['ID', esc(n.id || 'unknown')], ['NAME', esc(n.name || 'unknown') + (n.kind && n.kind !== 'substation' ? ' <small>' + esc(n.kind) + '</small>' : '')],
        ['kV', '<i class="p-highway-sw" style="background:' + sw + '"></i>' + esc(kvText(n))],
        ['LINKS', lk ? (lk.n == null ? 'unknown' : lk.n ? esc(lk.n) : 'none found') + ' <small>' + esc(lk.src) + '</small>' : 'unknown'],
        ['DIST', esc(fmtD(d)) + (d != null && br != null && d > 1 ? ' ' + HDG[Math.round(((br % 360) + 360) % 360 / 45) % 8] : '') + ' <small>straight line</small>']];
    } else rows = [['ID', 'unknown'], ['NAME', 'unknown'], ['kV', 'unknown'], ['LINKS', 'unknown'], ['DIST', 'unknown']];
    return '<div class="p-highway-scada" role="group" aria-label="Grid Highway readout"><p class="p-highway-h">' + esc(head) + '</p>' +
      '<dl class="p-highway-dl">' + rows.map(function (r) { return '<div><dt>' + r[0] + '</dt><dd data-p-highway="' + r[0].toLowerCase() + '">' + r[1] + '</dd></div>'; }).join('') + '</dl>' +
      '<p class="p-highway-note">' + esc(TAG) + ' · ' + esc(NOTE) + '</p></div>';
  }
  function renderHud(force) {
    if (!S.on) { P.hud('status:highway', null); S.hudHtml = ''; return; }
    var h = readout(); if (!force && h === S.hudHtml) return;
    S.hudHtml = h; P.hud('status:highway', h);
  }
  var tag = null;
  function renderTag() {
    var hud = D.getElementById('hud'); if (!hud) return;
    if (!tag) { tag = D.createElement('p'); tag.className = 'p-highway-tag'; tag.setAttribute('role', 'note'); tag.textContent = TAG; }
    if (S.on && tag.parentNode !== hud) { var x = D.getElementById('hud-alert'); hud.insertBefore(tag, x || null); }
    tag.hidden = !S.on;
  }

  // ---- S07 VIEW > Grid Highway switch (routed into the VIEW sheet by pilot-sheet; top HUD row without it)
  function renderSwitch() {
    var h = '<button type="button" class="p-sheet-row p-sheet-sw p-highway-btn" role="switch" aria-checked="' + S.on + '" data-p-highway-toggle aria-keyshortcuts="Y">' +
      '<span class="p-sheet-row-t">Grid Highway<small>Dark SCADA-style view: every grid layer, glow by voltage, node beacons, readouts · not live</small></span>' +
      '<i class="p-sheet-sw-k" aria-hidden="true"></i></button>';
    var el = P.hud('top:highway', h);
    if (el && !el.__pHwy) { el.__pHwy = 1; el.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('[data-p-highway-toggle]')) userSet(!S.on); }); }
  }

  // ---- S08 layers: horizon wireframe (2), national transmission glow (32), node beacons (52)
  function niceStep(m) { var p = Math.pow(10, Math.floor(Math.log(m) / Math.LN10)), f = m / p; return (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * p; }
  var horizon = {
    id: 'hwy-horizon', title: 'Grid Highway horizon wireframe', order: 2, visible: false,
    draw: function (g, v) {
      var hz = P.layer && P.layer('horizon'); if (hz && hz.visible !== false) return;   // pilot-horizon.js owns the horizon when loaded
      var c = v.cam, agl = Math.max(0, c.agl || 0), z0 = (c.alt != null ? c.alt : 0) - agl;
      var sp = niceStep(Math.max(400, agl * 1.2)), E = Math.min(600000, Math.max(40000, agl * 60)), n = Math.ceil(E / sp);
      if (n > 16) { sp = niceStep(E / 16); n = Math.ceil(E / sp); }
      var cxy = P.fromLatLon(c.lat, c.lon), cx = Math.round(cxy[0] / sp) * sp, cy = Math.round(cxy[1] / sp) * sp;
      var dk = S.dark && S.dark.ground === 'wire' && S.dark.on ? S.dark : null, dc = dk ? P.fromLatLon(dk.lat, dk.lon) : null, dr2 = dk ? Math.pow(dk.radiusM * 1.25, 2) : -1;
      var near = [], far = [], PIECES = 2;   // phone budget: about 4k short segments
      function pt(x, y) { var dx = x - cxy[0], dy = y - cxy[1]; return v.projectXYZ(x, y, z0 - (dx * dx + dy * dy) / (2 * R_ATLAS)); }
      for (var dir = 0; dir < 2; dir++) for (var i = -n; i <= n; i++) {
        for (var j = -n; j < n; j++) {
          for (var p = 0; p < PIECES; p++) {
            var t0 = j * sp + p * sp / PIECES, t1 = t0 + sp / PIECES;
            var x0 = dir ? cx + t0 : cx + i * sp, y0 = dir ? cy + i * sp : cy + t0, x1 = dir ? cx + t1 : x0, y1 = dir ? y0 : cy + t1;
            var mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
            if (dc && (mx - dc[0]) * (mx - dc[0]) + (my - dc[1]) * (my - dc[1]) < dr2) continue;   // the draped DARK wireframe is there
            var a = pt(x0, y0), b = pt(x1, y1); if (!a || !b) continue;
            if ((a.x < 0 && b.x < 0) || (a.x > v.w && b.x > v.w) || (a.y < 0 && b.y < 0) || (a.y > v.h && b.y > v.h)) continue;
            var dd = Math.hypot(mx - cxy[0], my - cxy[1]); (dd < E * 0.35 ? near : far).push(a.x, a.y, b.x, b.y);
          }
        }
      }
      g.lineWidth = 1;
      [[near, 'rgba(102,204,255,0.16)'], [far, 'rgba(102,204,255,0.08)']].forEach(function (q) {
        var s = q[0]; if (!s.length) return; g.beginPath();
        for (var k = 0; k < s.length; k += 4) { g.moveTo(s[k], s[k + 1]); g.lineTo(s[k + 2], s[k + 3]); }
        g.strokeStyle = q[1]; g.stroke();
      });
    }
  };
  var NAT_MIN_AGL = 10000, NAT_CAP = 9000;   // core clamps flight to 14 km AGL today; the national zoom lane lifts it
  var national = {
    id: 'hwy-national', title: 'Grid Highway transmission network (400 / 275 kV)', order: 32, visible: false,
    draw: function (g, v) {
      if ((v.cam.agl || 0) < NAT_MIN_AGL) return;
      var api = gridApi(); if (!api || !api.lines) return;
      var b = v.bbox, used = 0; g.lineCap = 'round'; g.lineJoin = 'round';
      ['275', '400'].forEach(function (k) {
        var L = api.lines(k); if (!L || !L.cll) return;
        var ll = L.cll, ok = L.cok, s = [];
        for (var i = 0; i < ok.length && used < NAT_CAP; i++) {
          if (!ok[i]) continue;
          var la = ll[i * 2], lo = ll[i * 2 + 1], la2 = ll[i * 2 + 2], lo2 = ll[i * 2 + 3];
          if (b && ((la < b.s && la2 < b.s) || (la > b.n && la2 > b.n) || (lo < b.w && lo2 < b.w) || (lo > b.e && lo2 > b.e))) continue;
          var p = v.project(la, lo, null), q = v.project(la2, lo2, null); if (!p || !q) continue;
          used++; s.push(p.x, p.y, q.x, q.y);
        }
        if (!s.length) return;
        g.beginPath(); for (var j = 0; j < s.length; j += 4) { g.moveTo(s[j], s[j + 1]); g.lineTo(s[j + 2], s[j + 3]); }
        var w = k === '400' ? 2.5 : 2.0; g.strokeStyle = KV[k];
        g.globalAlpha = 0.12; g.lineWidth = w * 5; g.stroke();
        g.globalAlpha = 0.3; g.lineWidth = w * 2.4; g.stroke();
        g.globalAlpha = 1; g.lineWidth = w; g.stroke();
      });
      g.globalAlpha = 1; national._used = used;
    }
  };
  var sprites = {};
  function sprite(col) {
    if (sprites[col]) return sprites[col];
    var c = D.createElement('canvas'); c.width = c.height = 32;
    var x = c.getContext('2d'), gr = x.createRadialGradient(16, 16, 0, 16, 16, 16);
    gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.2, col); gr.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = gr; x.fillRect(0, 0, 32, 32); return (sprites[col] = c);
  }
  var KV_H = { 400: 1, 275: 0.8, 220: 0.7, 132: 0.6, 66: 0.45, 33: 0.32, 0: 0.32 };
  var beacons = {
    id: 'hwy-beacons', title: 'Grid Highway node beacons', order: 52, visible: false,
    draw: function (g, v, now) {
      var c = v.cam, agl = Math.max(0, c.agl || 0), base = Math.max(40, Math.min(5000, agl * 0.14)), drawn = 0, max = (v.lod || 0) >= 2 ? 90 : 140;
      var ph = reduced() ? 1 : 0.75 + 0.25 * Math.sin((now || 0) / 420);
      g.lineCap = 'round';
      for (var i = 0; i < S.subs.length && drawn < max; i++) {
        var o = S.subs[i], cl = clsOf(o.kv), col = colOf(o.kv), z = P.ground(o.lat, o.lon), h = base * (KV_H[cl] || 0.32);
        var a = v.project(o.lat, o.lon, z), t = v.project(o.lat, o.lon, z + h);
        if (!a || !t || (a.x < -20 && t.x < -20) || (a.x > v.w + 20 && t.x > v.w + 20) || (t.y > v.h + 20) || (a.y < -20)) continue;
        g.strokeStyle = col; g.globalAlpha = 0.18; g.lineWidth = 5; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(t.x, t.y); g.stroke();
        g.globalAlpha = 0.9; g.lineWidth = 1.4; g.stroke();
        var r = cl >= 275 ? 7 : cl >= 132 ? 5.5 : 4.5; g.globalAlpha = ph; g.drawImage(sprite(col), t.x - r, t.y - r, r * 2, r * 2);
        drawn++;
      }
      g.globalAlpha = 1; beacons._drawn = drawn;
      var n = S.focus || S.auto; if (!n) return;
      var z0 = P.ground(n.lat, n.lon), hh = Math.max(120, base * 2.2), p0 = v.project(n.lat, n.lon, z0), p1 = v.project(n.lat, n.lon, z0 + hh);
      if (!p0 || !p1) return;
      g.strokeStyle = CYAN; g.globalAlpha = 0.22 * ph; g.lineWidth = 9; g.beginPath(); g.moveTo(p0.x, p0.y); g.lineTo(p1.x, p1.y); g.stroke();
      g.globalAlpha = 1; g.lineWidth = 2; g.stroke();
      var rr = Math.max(30, hh * 0.25), xy = P.fromLatLon(n.lat, n.lon); g.beginPath();
      for (var k = 0; k <= 36; k++) { var an = k / 36 * Math.PI * 2, q = v.projectXYZ(xy[0] + Math.cos(an) * rr, xy[1] + Math.sin(an) * rr, z0); if (!q) { g.beginPath(); continue; } if (k) g.lineTo(q.x, q.y); else g.moveTo(q.x, q.y); }
      g.globalAlpha = 0.7; g.lineWidth = 1.5; g.stroke(); g.globalAlpha = 1;
      if (P.label && n.name) P.label(n.name, p1.x, p1.y, { pri: 95, color: CYAN, r: 4, weight: 700, max: 36, group: 'highway', key: 'highway-focus' });
    }
  };
  var LAYERS = [horizon, national, beacons];
  LAYERS.forEach(function (l) { P.addLayer(l); });

  P.onFrame(function () {
    if (!S.on || !P.camLL) return;
    var c = P.camLL(), now = performance.now();
    if (now - S.subsT > 1000) { S.subsT = now; refreshSubs(c); }
    if (now - S.autoT > 600) { S.autoT = now; refreshAuto(c); }
    if (now - S.hudT > 250) { S.hudT = now; renderHud(false); }
  });

  // ---- S09 on / off, URL
  function stripUrlMode() {
    if (P.hash && P.hash('mode') === 'highway') P.hash('mode', null);
    if (/[?&]mode=highway/.test(location.search)) {
      var s = location.search.replace(/([?&])mode=highway(&|$)/, function (m, a, b) { return b ? a : ''; }).replace(/[?&]$/, '');
      try { history.replaceState(null, '', location.pathname + s + location.hash); } catch (e) { /* ignore */ }
    }
  }
  function emitState() { P.emit('highway:state', { on: S.on, focus: S.focus || S.auto || null }); }
  function set(on) {
    on = !!on; if (on === S.on) return;
    S.on = on;
    if (on) { S.prev = allLayersOn(); S.subsT = S.autoT = S.hudT = 0; if (P.hash) P.hash('hwy', null); }
    else { restore(S.prev); S.prev = null; S.focus = null; S.auto = null; S.subs = []; if (P.hash) P.hash('hwy', '0'); stripUrlMode(); }
    LAYERS.forEach(function (l) { l.visible = on; });
    D.documentElement.classList.toggle('p-highway-on', on);
    renderSwitch(); renderTag(); renderHud(true); emitState();
  }
  function userSet(on) { set(on); store(S.on); }
  P.on('highway:set', function (d) { if (d && 'on' in d) userSet(!!d.on); });
  // a base view chosen by the user (VIEW > MAP / SAT / STREET or key M) after start leaves Grid Highway
  var readyT = 0, lastMode = null;
  P.on('mode', function (d) {
    var nm = d && d.name, was = lastMode; lastMode = nm;
    if (S.on && readyT && performance.now() - readyT > 1500 && was && nm !== was) userSet(false);
  });
  try { P.key('y', 'grid highway', function () { userSet(!S.on); }, { owner: 'highway', el: '[data-p-highway-toggle]' }); } catch (e) { /* key taken: the switch still works */ }
  P.highway = {
    on: function () { return S.on; }, set: userSet,
    focus: function (n) { setFocus(n, 'selected'); return S.focus; },
    state: function () { return { on: S.on, focus: S.focus || S.auto || null, subs: S.subs.length, beacons: beacons._drawn || 0, national: national._used || 0, tag: TAG, palette: KV }; }
  };
  renderSwitch();
  P.ready(function () { renderSwitch(); readyT = performance.now(); if (!lastMode && P.mode) lastMode = P.mode(); if (START_ON) setTimeout(function () { set(true); }, 0); });
})();
