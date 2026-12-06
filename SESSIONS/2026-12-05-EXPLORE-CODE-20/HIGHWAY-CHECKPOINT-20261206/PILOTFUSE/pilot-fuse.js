/* Pilot module "fuse" (TWINLINK-48, Grid Highway lane PILOTFUSE): GridAtlas 2D and Drone View 3D hand off to each other.
   Licence: Apache-2.0 (Ventus Ltd). Built only against window.PILOT and the vendored shared core window.GRIDNAV
   (gridnav-core.js, NAVIGATE-CONTRACT.md v1 sections 4 and 6); a small fallback keeps the same formulas if it is absent.

   Shared hand-off URL (contract section 4; all optional except latitude + longitude):
     latitude, longitude   WGS84 degrees of the VIEW CENTRE (what GridAtlas centres its map on)
     zoom                  GridAtlas zoom 3..18; tied to a camera distance by GRIDNAV.zoomToAltitudeM (512 px tiles,
                           60 deg vertical FOV, 844 px reference), so the same ground height is in view in both apps
     alt                   Drone View camera distance to the view centre in metres (written by Drone View; wins over zoom)
     node                  node id (sub:, ukpn:, line:, repd:, pt:) or name, as window.gridatlas.navigate takes it
     repd_ref              the existing GridAtlas / Pipeline News REPD deep-link parameter
     layers                'all' or exactly the layers to show: 400,275,132,66,subs,ukpn,repd
     mode=highway          the Grid Highway view; source_app is read and ignored
   Drone View: the core reads latitude/longitude (pilot.js pick: #at wins unless it is still the same place); this module
   gives the camera (north-up unless bearing= is given, the point at the screen centre) and, once the start flight lands,
   applies layers / mode and navigates to the node. GridAtlas: "Open in GridAtlas 2D" (GO sheet and every node card)
   opens https://gridatlas.globalgrid2050.com/ with the same parameters in the same tab, so Back returns here.
   Nothing here is live telemetry: it moves a camera between published, illustrative network data. Unknown stays unknown. */
(function () {
  'use strict';
  if (typeof window === 'undefined' || !window.PILOT) return;
  var P = window.PILOT, D = document, W = window;
  P.module('fuse', { version: '1', owner: 'TWINLINK-48' });

  var GA_HOME = 'https://gridatlas.globalgrid2050.com/';   // GridAtlas custom domain (CNAME on gridatlas main)
  var R_M = 6378137, FOV = 60, VIEW_H = 844, Z_MIN = 3, Z_MAX = 18, ALT_MAX = 1000000;   // as gridnav-core.js
  function camMax() { return +P.maxAlt > 0 ? +P.maxAlt : 6000; }   // the core flyTo ceiling (PILOT.maxAlt); stays centred when it caps
  var PITCH = -0.9;               // hand-off look-down (rad), about 52 degrees: 3D, but the point stays centred
  var LAYERS = ['400', '275', '132', '66', 'subs', 'ukpn', 'repd'];
  var GRID_KEYS = ['400', '275', '132', '66', 'subs'];
  var RE_ID = /^(sub|ukpn|line|repd|pt):[A-Za-z0-9._\-~,+]{1,160}$/;
  function core() { return W.GRIDNAV && W.GRIDNAV.decodeParams ? W.GRIDNAV : null; }

  // ---------------------------------------------------------------- zoom <-> camera distance (contract formula)
  function zoomToDist(zoom, lat) {
    var g = core(); if (g && g.zoomToAltitudeM) return g.zoomToAltitudeM(zoom, lat);
    return 2 * Math.PI * R_M * Math.cos(lat * Math.PI / 180) / (512 * Math.pow(2, zoom)) * (VIEW_H / 2) / Math.tan(FOV / 2 * Math.PI / 180);
  }
  function distToZoom(r, lat) {
    var g = core(); if (g && g.altitudeToZoom) return g.altitudeToZoom(r, lat);
    var mpp = r * Math.tan(FOV / 2 * Math.PI / 180) / (VIEW_H / 2);
    return Math.log(2 * Math.PI * R_M * Math.cos(lat * Math.PI / 180) / (512 * mpp)) / Math.LN2;
  }
  function viewFor(lat, r, pitchRad) {
    var p = pitchRad == null ? PITCH : pitchRad;
    return { r: r, alt: r * Math.sin(-p), dist: r * Math.cos(-p), pitch: p };
  }

  // ---------------------------------------------------------------- parameters
  var startURL = String(P.startURL || location.href);
  function rawParams(href) {
    var o = {}, u;
    try { u = new URL(href, location.href); } catch (e) { return o; }
    var add = function (s) { new URLSearchParams(s).forEach(function (v, k) { if (!(k in o)) o[k] = v; }); };
    add(u.search); add(u.hash.replace(/^#/, ''));
    return o;
  }
  function num(v) { return v == null || String(v).trim() === '' ? NaN : +v; }
  function okLL(la, lo) { return isFinite(la) && isFinite(lo) && Math.abs(la) <= 85 && Math.abs(lo) <= 180; }
  function parseLayers(s) {   // contract names only ('all' or the seven); anything else is listed, never guessed
    if (s == null) return null;
    var on = {}, unknown = [];
    if (String(s).trim() === 'all') { LAYERS.forEach(function (k) { on[k] = true; }); return { on: on, unknown: unknown }; }
    String(s).split(',').forEach(function (t) { t = t.trim(); if (!t) return; if (LAYERS.indexOf(t) >= 0) on[t] = true; else unknown.push(t); });
    return { on: on, unknown: unknown };
  }
  function parse(href) {
    var o = rawParams(href || startURL), g = core(), d = g ? g.decodeParams(o) : null;
    var la = d ? d.lat : num(o.latitude), lo = d ? d.lon : num(o.longitude);
    var z = d ? d.zoom : num(o.zoom), al = num(o.alt);
    if (!d && !(z >= Z_MIN && z <= Z_MAX)) z = NaN;
    var at = la != null && okLL(la, lo) ? [la, lo] : null;
    return {
      at: at,
      zoom: z != null && isFinite(z) ? z : null,
      alt: al > 0 && al <= ALT_MAX ? al : null,   // only a written alt wins (decodeParams also derives one from zoom)
      bearing: isFinite(num(o.bearing)) ? ((+o.bearing % 360) + 360) % 360 : null,
      node: o.node ? String(o.node).replace(/[\u0000-\u001f\u007f]/g, '').slice(0, 200) || null : null,
      repd: o.repd_ref ? String(o.repd_ref).slice(0, 40) : null,
      layers: parseLayers(o.layers),
      highway: String(o.mode || '').toLowerCase() === 'highway',
      label: o.project ? String(o.project).slice(0, 120) : null,
      failures: d ? d.failures.slice() : []
    };
  }

  // the camera options the core start flight uses for a hand-off (pilot.js begin calls this)
  var hand = null;   // the hand-off view, so an untouched view hands back exactly the same zoom / alt
  function flyOpts(base) {
    var h = parse(); base = base || {};
    if (!h.at) return base;
    var r = h.alt != null ? h.alt : zoomToDist(h.zoom == null ? 12 : h.zoom, h.at[0]);
    var v = viewFor(h.at[0], r), o = {};
    for (var k in base) o[k] = base[k];
    o.alt = v.alt; o.dist = v.dist; o.pitch = v.pitch; o.hdg = h.bearing == null ? 0 : h.bearing;   // north-up, as the 2D map
    o.source = 'handoff'; o.label = h.label || h.node || '';
    if (o.alt > camMax()) { o.alt = camMax(); o.dist = o.alt / Math.tan(-v.pitch); }
    hand = { lat: h.at[0], lon: h.at[1], zoom: h.zoom, alt: h.alt };
    return o;
  }

  // ---------------------------------------------------------------- the view now -> GridAtlas URL
  function dist(a, b, c, d) { var g = P.estate && P.estate.geo; return g ? g.distM(a, b, c, d) : P.dist(a, b, c, d); }
  function dest(lat, lon, brg, m) {   // great-circle destination on the 6378.137 km sphere (as pilot.js)
    var R = Math.PI / 180, b = brg * R, dd = m / R_M, p1 = lat * R;
    var p2 = Math.asin(Math.sin(p1) * Math.cos(dd) + Math.cos(p1) * Math.sin(dd) * Math.cos(b));
    return [p2 / R, lon + Math.atan2(Math.sin(b) * Math.sin(dd) * Math.cos(p1), Math.cos(dd) - Math.sin(p1) * Math.sin(p2)) / R];
  }
  function viewState() {
    var c = P.camLL ? P.camLL() : null;
    if (!c || !isFinite(c.lat)) return null;
    var agl = Math.max(1, c.agl), p = Math.min(-0.05, c.pitch), ahead = agl / Math.tan(-p), r = agl / Math.sin(-p);
    if (ahead > 50 * agl || ahead > 200000) { ahead = 0; r = agl; }   // looking at the horizon: hand over the point below
    var ctr = ahead ? dest(c.lat, c.lon, c.hdg, ahead) : [c.lat, c.lon];
    var z = distToZoom(r, ctr[0]), alt = r;
    if (hand && dist(ctr[0], ctr[1], hand.lat, hand.lon) < 25) {   // untouched since the hand-off: hand back the same view
      if (hand.zoom != null) z = hand.zoom;
      alt = hand.alt != null ? hand.alt : (hand.zoom != null ? zoomToDist(hand.zoom, hand.lat) : r);
    }
    return { lat: ctr[0], lon: ctr[1], zoom: Math.max(Z_MIN, Math.min(Z_MAX, z)), alt: Math.min(ALT_MAX, alt), bearing: c.hdg };
  }
  function layerState() {
    var out = [], g = P.layer && P.layer('grid'), api = g && g._api, l;
    if (api && api.on) GRID_KEYS.forEach(function (k) { if (api.on[k]) out.push(k); });
    l = P.layer && P.layer('ukpn'); if (l && l.visible !== false) out.push('ukpn');
    l = P.layer && P.layer('repd'); if (l && l.visible !== false) out.push('repd');
    return out.length === LAYERS.length ? 'all' : out;
  }
  var hwyOn = null;   // from the Highway module's own 'highway:state'; null = no such module / not told yet
  P.on('highway:state', function (s) { if (s && 'on' in s) hwyOn = !!s.on; });
  function gaBase() {
    var b = (P.data && P.data.GA) || GA_HOME;
    return /^https:\/\//.test(b) ? b.replace(/\/?$/, '/') : GA_HOME;
  }
  function round(v, d) { var k = Math.pow(10, d); return Math.round(v * k) / k; }
  // gridatlasURL({lat, lon, zoom, alt, node, layers: [...] | 'all', highway}) -> https://gridatlas.globalgrid2050.com/?...
  // Same parameter order and rounding as GRIDNAV.handoffUrl('gridatlas', ...), which is used when it is loaded.
  function gridatlasURL(s) {
    s = s || {};
    var v = (s.lat == null || s.lon == null || s.zoom == null) ? viewState() : null;
    var lat = s.lat != null ? +s.lat : v && v.lat, lon = s.lon != null ? +s.lon : v && v.lon;
    if (!okLL(lat, lon)) return '';
    var st = { lat: lat, lon: lon, zoom: s.zoom != null ? +s.zoom : v ? v.zoom : null, alt: s.alt != null ? +s.alt : (s.zoom == null && v ? v.alt : null) };
    if (s.node && RE_ID.test(String(s.node))) st.node = String(s.node);
    var ls = s.layers || layerState();
    if (ls === 'all' || (ls && ls.length)) st.layers = ls;
    if (s.highway != null ? s.highway : hwyOn === true) st.mode = 'highway';
    var g = core();
    if (g && g.handoffUrl) { try { return g.handoffUrl('gridatlas', st, gaBase()); } catch (e) { /* own builder below */ } }
    var q = [], put = function (k, val) { q.push(encodeURIComponent(k) + '=' + encodeURIComponent(val)); };
    put('latitude', round(lat, 6)); put('longitude', round(lon, 6));
    if (st.zoom != null && isFinite(st.zoom)) put('zoom', round(Math.min(Z_MAX, Math.max(Z_MIN, st.zoom)), 2));
    if (st.alt != null && isFinite(st.alt) && st.alt > 0) put('alt', Math.round(Math.min(ALT_MAX, st.alt)));
    if (st.node) put('node', st.node);
    if (st.layers) put('layers', st.layers === 'all' ? 'all' : st.layers.join(','));
    if (st.mode) put('mode', 'highway');
    put('source_app', 'pilot');
    return gaBase() + '?' + q.join('&');
  }
  // the contract node id for a card (section 3.3), or '' when this app cannot name it honestly
  function slug(t) { var g = core(); return g && g.slug ? g.slug(t) : String(t || '').toLowerCase().replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 120); }
  function nodeIdOf(o) {
    if (o.id != null && RE_ID.test(String(o.id))) return String(o.id);
    var cap = String(o.cap || ''), t = String(o.title || '').trim();
    if (!t) return '';
    if (/UKPN/i.test(cap)) return RE_ID.test('ukpn:' + t) ? 'ukpn:' + t : '';
    if (/SUBSTATION/i.test(cap) && !/unnamed/i.test(t)) { var s = slug(t); return s ? 'sub:' + s : ''; }
    return '';
  }

  // ---------------------------------------------------------------- applying the hand-off (layers, mode, node)
  function setLayers(L) {
    if (!L) return;
    var g = {}; GRID_KEYS.forEach(function (k) { g[k] = !!L.on[k]; });
    P.emit('grid:set', { on: g, persist: false });
    P.emit('ukpn:set', { on: !!L.on.ukpn });
    P.emit('repd:set', { on: !!L.on.repd });
    if (L.unknown.length) P.note('GridAtlas layer' + (L.unknown.length > 1 ? 's' : '') + ' not in Drone View: ' + L.unknown.slice(0, 4).join(', ') + '.', 6000);
  }
  function hasModule(n) { try { return (P.modules() || []).some(function (m) { return m.name === n; }); } catch (e) { return false; } }
  function setHighway() {
    if (hasModule('highway')) { P.emit('highway:set', { on: true, source: 'handoff' }); return; }
    P.emit('dark:set', { on: true, ground: 'wire' });   // a build without the Highway module: the closest view it has
  }
  function localNode(h) {
    var n = h.node || '', m = /^repd:(.+)$/i.exec(n);
    if (h.repd || m) { P.emit('repd:show', { ref: h.repd || m[1], instant: true }); return; }
    if (h.at && n) {   // a node this build cannot resolve: say so at its coordinate, never invent its details
      P.card({ cap: 'FROM GRIDATLAS', title: n, lat: h.at[0], lon: h.at[1],
        html: '<p>Opened at the place GridAtlas sent. Node details are in GridAtlas. Illustrative network model from public data; not live.</p>' });
    }
  }
  function applyNode(h) {
    if (!h.node && !h.repd) return;
    var api = W.gridatlas && typeof W.gridatlas.navigate === 'function' ? W.gridatlas : null;
    var target = h.node || (h.repd ? 'repd:' + h.repd : null);
    if (api && target) {
      var p; try { p = api.navigate(target, { speed: 'hyper', source: 'handoff', updateUrl: true }); } catch (e) { p = Promise.reject(e); }
      Promise.resolve(p).catch(function (e) { if (!(e && e.code === 'ABORTED')) localNode(h); });   // the user took over: leave it
      return;
    }
    localNode(h);
  }
  var applied = false;
  function apply() {
    if (applied) return; applied = true;
    var h = parse();
    if (h.highway && !h.layers) h.layers = parseLayers('all');   // Highway default: all grid layers
    setLayers(h.layers);
    if (h.highway) setHighway();
    applyNode(h);
    P.emit('fuse:applied', { handoff: h });
  }
  // wait for the start flight to land at the hand-off place, so the node flight does not cut it short. Listening from
  // load time: under reduced motion the start flight lands at once, before the ready callbacks run.
  var landed = false, ready = false;
  var offArrive = P.on('arrive', function (info) {
    if (!info || info.source !== 'handoff') return;
    offArrive(); landed = true; if (ready) apply();
  });
  P.ready(function () {
    ready = true;
    var h = parse();
    if (!h.at && !h.node && !h.repd && !h.layers && !h.highway) return;
    if (h.at && !hand) return;   // the start used #at (the view moved on since the hand-off): that later state wins
    if (!h.at || landed) { apply(); return; }
    setTimeout(apply, 15000);    // landing never reported (a touch took over the flight): apply anyway
  });

  // ---------------------------------------------------------------- "Open in GridAtlas 2D": GO sheet and node cards
  var TXT = 'Open in GridAtlas 2D';
  function refresh(a) { var u = gridatlasURL(a.__node || {}); if (u) a.href = u; }
  function link(cls, kind) {
    var a = D.createElement('a'); a.className = cls; a.setAttribute('data-p-fuse', kind);
    a.href = gaBase();
    ['click', 'focus', 'pointerdown'].forEach(function (t) { a.addEventListener(t, function () { refresh(a); }); });
    return a;
  }
  function goRow() {
    var sec = D.querySelector('[aria-labelledby="p-sheet-h-go"]');
    if (!sec || sec.querySelector('[data-p-fuse="go"]')) return;
    var a = link('p-sheet-row p-fuse-row', 'go');
    a.innerHTML = '<span class="p-sheet-row-t">' + TXT + '<small>The same place, zoom and layers in GridAtlas</small></span><i aria-hidden="true">›</i>';
    sec.appendChild(a); refresh(a);
  }
  P.on('card:show', function (d) {
    if (!d || !d.el || !d.ext || !d.o) return;
    var o = d.o, la = +o.lat, lo = +o.lon;
    if (!okLL(la, lo) || d.el.querySelector('[data-p-fuse="card"]')) return;
    var v = viewState(), z = Math.max(13, v && v.zoom != null ? v.zoom : 14);
    var a = link('pbtn p-fuse-btn', 'card');
    a.__node = { lat: la, lon: lo, zoom: z, node: nodeIdOf(o) || null };
    a.textContent = TXT; refresh(a);
    d.el.appendChild(a);
  });
  P.ready(goRow);
  P.on('panel', function (p) { if (p && p.open) goRow(); });

  P.fuse = { parse: parse, flyOpts: flyOpts, viewFor: viewFor, zoomToDist: zoomToDist, distToZoom: distToZoom, viewState: viewState,
    gridatlasURL: gridatlasURL, nodeIdOf: nodeIdOf, parseLayers: parseLayers, LAYERS: LAYERS.slice(), GA_HOME: GA_HOME, apply: apply };
})();
