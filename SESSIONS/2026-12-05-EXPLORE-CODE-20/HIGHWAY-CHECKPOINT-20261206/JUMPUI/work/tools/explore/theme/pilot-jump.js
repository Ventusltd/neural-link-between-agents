/* Drone View "Jump to node" (Grid Highway lane JUMPUI). The GO sheet's one search field becomes a type-ahead over grid
   nodes: substation names and ids (the GridAtlas atlas-v9 substations file Find substations already reads), REPD sites
   (the REPD register, searched only once it is loaded or when asked), postcodes, coordinates and OS grid references.
   Picking a suggestion calls the shared developer API window.gridatlas.navigate(target, { speed: 'hyper' }) (Grid Highway
   brief: same contract in GridAtlas 2D and Drone View 3D). A short "Recent jumps" list lives in the same GO sheet.
   In Highway mode only, two see-through PREV / NEXT buttons join the right-hand thumb cluster (#p-stick-r) and step to
   the previous / next connected node along the network. No new permanent buttons: the bottom row stays GO | VIEW | SUBS
   | GRID | MORE, and the step buttons are hidden outside Highway mode.

   Hooks it reads (all feature-detected, fail soft):
   - window.gridatlas.navigate(target, opts) -> Promise(node record). Without it: PILOT.flyTo (fast arc) for a resolved
     point, PILOT.goto.search for a postcode, and a plain note that hyper jump is not loaded.
   - window.gridatlas.suggest(q, { limit }) -> Promise([record]) if the navigate lane offers one (merged first).
   - step: window.gridatlas.next/prev(opts), .step(dir, opts), .neighbour(dir, opts), or PILOT.hyperjump.next/prev/step.
   - Highway mode: body class p-highway / p-hwy / p-mode-highway, PILOT.highway.on (boolean or function), or the events
     'highway' / 'highway:mode' / 'mode' ({ on } or { mode: 'highway' }).
   - substations: PILOT.subfind.all() (memoised file read); REPD: the 'repd:find' event ({ q, n, load, reply }).
   - the sheet: P.sheet.mountSearch() gives the GO form; the 'sheet:go' event lets this module take a GO submit.
   Honesty: an illustrative network model from public data; not live, not a connection study. Voltage "unknown", never 0.
   Recent jumps stay in this browser only (localStorage). Apache-2.0. */
(function () {
  'use strict';
  var W = window, D = document, P = W.PILOT;
  if (!P) return;
  if (P.module) P.module('jump', { version: '1', owner: 'JUMPUI' });
  var esc = P.esc || function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  var RKEY = 'pilot.jump.recent.v1', RMAX = 6, LIMIT = 8, SUBS_MAX = 5, REPD_MAX = 3;
  var OPTS = { speed: 'hyper', via: 'arc' };

  // ------------------------------------------------------------ hooks
  function api() { var g = W.gridatlas; return g && typeof g.navigate === 'function' ? g : null; }
  function stepFn() {
    var g = W.gridatlas || {}, h = P.hyperjump || {};
    var gp = typeof g.previous === 'function' ? 'previous' : 'prev';
    if (typeof g.step === 'function') return function (d, o) { return g.step(d, o); };          // CONTRACT 2.2
    if (typeof g.next === 'function' && typeof g[gp] === 'function') return function (d, o) { return g[d > 0 ? 'next' : gp](o); };
    if (typeof g.neighbour === 'function') return function (d, o) { return g.neighbour(d, o); };
    var hp = typeof h.previous === 'function' ? 'previous' : 'prev';
    if (typeof h.next === 'function' && typeof h[hp] === 'function') return function (d, o) { return h[d > 0 ? 'next' : hp](o); };
    if (typeof h.step === 'function') return function (d, o) { return h.step(d, o); };
    return null;
  }
  var hwyEvt = null;   // last mode reported by an event (null = none heard)
  function highwayOn() {
    var b = D.body; if (!b) return false;
    if (b.classList.contains('p-highway') || b.classList.contains('p-hwy') || b.classList.contains('p-mode-highway')) return true;
    var h = P.highway;
    if (h) {
      try {
        if (typeof h.on === 'function' && h.on.length === 0) return !!h.on();
        if (typeof h.on === 'boolean') return h.on;
        if (typeof h.active === 'boolean') return h.active;
        if (typeof h.state === 'function') { var s = h.state(); if (s && typeof s.on === 'boolean') return s.on; }
      } catch (e) { /* fall through */ }
    }
    return hwyEvt === true;
  }

  // ------------------------------------------------------------ small helpers
  function okLL(la, lo) { return isFinite(la) && isFinite(lo) && Math.abs(la) <= 90 && Math.abs(lo) <= 180 && !(Math.abs(la) < 1e-9 && Math.abs(lo) < 1e-9); }
  function norm(s) { return String(s || '').normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9:.,-]+/g, ' ').trim(); }
  function kvText(kvs) {
    if (!kvs || !kvs.length) return 'kV unknown';
    return kvs.slice(0, 3).map(function (k) { return k >= 1 ? String(+k.toFixed(1)) : String(+k.toFixed(3)); }).join(' / ') + ' kV';
  }
  function fmtD(m) { return !isFinite(m) ? '' : m < 1000 ? Math.round(m) + ' m' : m < 10000 ? (m / 1000).toFixed(1) + ' km' : Math.round(m / 1000) + ' km'; }
  function here() { try { var c = P.camLL && P.camLL(); return c && okLL(c.lat, c.lon) ? c : null; } catch (e) { return null; } }
  function away(lat, lon) { var c = here(); return c && P.dist ? P.dist(c.lat, c.lon, lat, lon) : NaN; }
  function store(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { /* private mode */ } }
  function load(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }

  // ------------------------------------------------------------ sources
  var subs = null, subsP = null, subsState = 'idle';
  function loadSubs() {
    if (subs || subsP) return subsP || Promise.resolve(subs);
    if (!P.subfind || typeof P.subfind.all !== 'function') { subsState = 'missing'; return Promise.resolve(null); }
    subsState = 'loading';
    subsP = Promise.resolve().then(function () { return P.subfind.all(); }).then(function (list) {
      subs = (Array.isArray(list) ? list : []).filter(function (s) { return s && okLL(+s.lat, +s.lon); }).map(function (s) {
        return { s: s, n: norm(s.name), id: String(s.id || '').toLowerCase() };
      });
      subsState = 'ready'; subsP = null; return subs;
    }, function () { subsState = 'failed'; subsP = null; return null; });
    return subsP;
  }
  function subMatches(q) {
    if (!subs) return [];
    var n = norm(q); if (n.length < 2) return [];
    var idq = String(q).trim().toLowerCase(), out = [];
    for (var i = 0; i < subs.length; i++) {
      var x = subs[i], sc = 0;
      if (x.id && idq.length >= 4 && x.id.indexOf(idq) === 0) sc = 900;
      else if (!x.s.named) continue;
      else if (x.n === n) sc = 800;
      else if (x.n.indexOf(n) === 0) sc = 600;
      else if ((' ' + x.n).indexOf(' ' + n) >= 0) sc = 400;
      else if (n.length >= 3 && x.n.indexOf(n) >= 0) sc = 200;
      if (!sc) continue;
      sc += (x.s.kvs && x.s.kvs.length ? Math.min(400, x.s.kvs[0]) / 10 : 0);   // bigger nodes first among equals
      out.push({ sc: sc, s: x.s });
    }
    out.sort(function (a, b) { return b.sc - a.sc || String(a.s.name).localeCompare(String(b.s.name)); });
    return out.slice(0, SUBS_MAX).map(function (o) {
      var s = o.s, d = away(s.lat, s.lon);
      return { kind: 'substation', label: s.name, sub: ['Substation', kvText(s.kvs), s.operator, fmtD(d)].filter(Boolean).join(' · '),
        target: { name: s.name, kind: 'substation', lat: s.lat, lon: s.lon, ref: s.id }, key: 's:' + s.id };   // osm-sub ids are not CONTRACT 3.3 ids
    });
  }
  // the Highway network graph (PILOT.graph, CONTRACT 3.1 byName hook): records with navigate ids and neighbours
  var NODE_ID = /^(sub|ukpn|line|repd|pt):[A-Za-z0-9._\-~,+]{1,160}$/;
  function graphMatches(q) {
    var G = P.graph; if (!G || !G.ready || typeof G.byName !== 'function') return [];
    var t = String(q).trim(), out = [];
    try {
      if (NODE_ID.test(t) && G.byId) { var r0 = G.byId(t); if (r0) out.push(r0); }
      if (norm(t).length >= 2) out = out.concat(G.byName(t) || []);
    } catch (e) { return []; }
    return out.filter(function (r) { return r && r.id && okLL(+r.lat, +r.lon) && r.kind !== 'point'; }).slice(0, SUBS_MAX).map(function (r) {
      var links = r.neighbours == null ? 'links unknown' : r.neighbours.length + ' link' + (r.neighbours.length === 1 ? '' : 's');
      return { kind: 'substation', label: r.name || r.id, sub: ['Network node', r.kv ? r.kv + ' kV' : 'kV unknown', links, fmtD(away(+r.lat, +r.lon))].filter(Boolean).join(' · '),
        target: r.id, key: 'g:' + r.id, lat: +r.lat, lon: +r.lon };
    });
  }
  function subsAll(q) {   // graph nodes first; atlas-v9 substations not in the graph after them (same site deduped)
    var g = graphMatches(q), near = function (t) {   // the same site: within 300 m (names differ: "Barking" / "Barking 400kV")
      return g.some(function (x) { var d = P.dist ? P.dist(x.lat, x.lon, t.lat, t.lon) : Infinity; return d < 300; }); };
    return g.concat(subMatches(q).filter(function (x) { return !near(x.target); })).slice(0, SUBS_MAX);
  }
  var repdState = 'idle';
  function repdFind(q, loadIt) {
    return new Promise(function (resolve) {
      var got = [], meta = null, waiting = 0, sync = true, done = false;
      function fin() { if (!done) { done = true; resolve({ list: got, meta: meta }); } }
      P.emit('repd:find', { q: q, n: REPD_MAX, load: !!loadIt,
        pending: function () { waiting++; },          // the register is loading: a reply comes later
        reply: function (list, m) {
          if (Array.isArray(list)) got = got.concat(list);
          if (m && (!meta || m.loaded)) meta = m;
          if (!sync) { waiting--; if (waiting <= 0) fin(); }
        } });
      sync = false;
      if (!meta && !waiting) meta = { state: 'missing' };
      if (!waiting) return fin();
      setTimeout(fin, 95000);
    }).then(function (r) {
      repdState = r.meta ? r.meta.state || (r.meta.loaded ? 'ok' : 'notloaded') : 'missing';
      var seen = {};
      return r.list.filter(function (x) { if (!x) return false; var k = String(x.ref); if (seen[k] || !okLL(+x.lat, +x.lon)) return false; seen[k] = 1; return true; }).slice(0, REPD_MAX).map(function (x) {
        var mw = x.mw == null || !isFinite(x.mw) ? 'MW unknown' : (+x.mw).toFixed(x.mw < 10 ? 1 : 0) + ' MW';
        return { kind: 'repd', label: x.name || ('REPD ' + x.ref), sub: ['REPD site ' + x.ref, x.tech, mw, x.status, fmtD(away(+x.lat, +x.lon))].filter(Boolean).join(' · '),
          target: { id: 'repd:' + x.ref, name: x.name, kind: 'repd', lat: +x.lat, lon: +x.lon }, key: 'r:' + x.ref };
      });
    });
  }
  function direct(q) {
    var G = P.goto; if (!G || typeof G.classify !== 'function') return [];
    var k; try { k = G.classify(q); } catch (e) { return []; }
    if (!k || k.kind === 'empty' || k.kind === 'bad' || k.kind === 'place') return [];
    if (k.kind === 'postcode' || k.kind === 'outcode') {
      var pc = String(k.q).toUpperCase().replace(/\s+/g, '');
      if (k.kind === 'postcode' && pc.length > 4) pc = pc.slice(0, -3) + ' ' + pc.slice(-3);   // "SW1A1AA" -> "SW1A 1AA"
      return [{ kind: 'postcode', label: pc, sub: (k.kind === 'postcode' ? 'Postcode' : 'Postcode district') + ' · looked up on postcodes.io', target: pc, key: 'p:' + pc }];
    }
    var c = G.resolveCoord ? G.resolveCoord(k) : null;
    if (!c || c.error || !okLL(c.lat, c.lon)) return [];
    var isGr = k.kind === 'bng-ref' || k.kind === 'bng-en';
    return [{ kind: isGr ? 'gridref' : 'coord', label: c.label, sub: (isGr ? 'OS grid reference · ' + c.lat.toFixed(5) + ', ' + c.lon.toFixed(5) : 'Coordinate (WGS84)') + (fmtD(away(c.lat, c.lon)) ? ' · ' + fmtD(away(c.lat, c.lon)) : ''),
      target: { lat: c.lat, lon: c.lon, name: c.label, kind: isGr ? 'gridref' : 'coord' }, key: 'c:' + c.lat.toFixed(5) + ',' + c.lon.toFixed(5) }];
  }
  function external(q) {
    var g = W.gridatlas; if (!g || typeof g.suggest !== 'function') return Promise.resolve([]);
    return Promise.resolve().then(function () { return g.suggest(q, { limit: LIMIT }); }).then(function (list) {
      return (Array.isArray(list) ? list : []).filter(function (r) { return r && (r.id || okLL(+r.lat, +r.lon)); }).map(function (r) {
        return { kind: r.kind || 'node', label: r.name || r.label || String(r.id), sub: [r.kindLabel || r.kind || 'Node', r.kv ? r.kv + ' kV' : ''].filter(Boolean).join(' · '),
          target: r.id != null ? r.id : { lat: +r.lat, lon: +r.lon, name: r.name }, key: 'x:' + (r.id != null ? r.id : r.lat + ',' + r.lon) };
      });
    }, function () { return []; });
  }

  // ------------------------------------------------------------ recent jumps (this browser only)
  function recent() {
    var a; try { a = JSON.parse(load(RKEY) || '[]'); } catch (e) { a = []; }
    return (Array.isArray(a) ? a : []).filter(function (r) { return r && r.label && (r.target != null); }).slice(0, RMAX);
  }
  function remember(s, rec) {
    var label = (rec && (rec.name || rec.label)) || s.label, kind = (rec && rec.kind) || s.kind;
    var t = s.target;
    if (rec && okLL(+rec.lat, +rec.lon) && typeof t !== 'object' && !(typeof t === 'string' && NODE_ID.test(t))) t = { name: label, kind: kind, lat: +rec.lat, lon: +rec.lon };
    var item = { label: String(label), sub: s.sub || '', kind: kind, target: t, key: s.key || ('k:' + label), t: Date.now() };
    var a = recent().filter(function (r) { return r.key !== item.key; });
    a.unshift(item); store(RKEY, JSON.stringify(a.slice(0, RMAX)));
    renderRecent();
  }

  // ------------------------------------------------------------ jump (the one call)
  var busy = null;
  function say(t) { if (ui.status) { ui.status.textContent = t || ''; ui.status.hidden = !t; } }
  function fallback(s) {
    var t = s.target;
    if (t && typeof t === 'object' && okLL(+t.lat, +t.lon)) {
      return P.flyTo(+t.lat, +t.lon, { fast: true, label: t.name || s.label, source: 'jump', id: t.id == null ? null : t.id }).then(function () { return t; });
    }
    if (P.goto && P.goto.search) return P.goto.search(String(typeof t === 'object' ? (t && t.name) || s.label : t)).then(function (r) {
      var x = r && r.results && r.results[0]; if (!x) throw new Error(r && r.msg || 'no match');
      return P.flyTo(x.lat, x.lon, { fast: true, label: x.label, source: 'jump' }).then(function () { return { name: x.label, kind: x.kind, lat: x.lat, lon: x.lon }; });
    });
    return Promise.reject(new Error('no position'));
  }
  function jump(s) {
    if (!s) return Promise.resolve(null);
    var g = api(), n = ++jumpN;
    say('Jumping to ' + s.label + (g ? '' : ' (hyper jump not loaded here: normal fast flight)') + '…');
    P.emit('jump:start', { label: s.label, kind: s.kind, target: s.target });
    var p;
    try { p = g ? Promise.resolve(g.navigate(s.target, { speed: OPTS.speed, via: OPTS.via, source: 'jump' })) : fallback(s); }
    catch (e) { p = Promise.reject(e); }
    busy = p;
    return p.then(function (rec) {
      if (n !== jumpN) return rec;
      busy = null; remember(s, rec || null);
      var nm = (rec && (rec.name || rec.label)) || s.label;
      say('At ' + nm + '. Illustrative network model from public data; not live.');
      P.emit('jump:arrive', { label: nm, record: rec || null });
      return rec;
    }, function (e) {
      if (n !== jumpN) return null;
      busy = null;
      var why = String(e && e.message || e || '');
      say(/cancel|abort/i.test(why) ? 'Jump stopped.' : 'Could not jump to ' + s.label + (why ? ' (' + why + ')' : '') + '.');
      return null;
    });
  }
  var jumpN = 0;

  // ------------------------------------------------------------ GO sheet: combobox on the one search field
  var ui = {};
  function build() {
    if (ui.q) return true;
    var form = P.sheet && P.sheet.mountSearch ? P.sheet.mountSearch() : D.querySelector('[data-p-sheet-search]');
    var q = form && form.querySelector('input[type=search], input');
    if (!q) return false;
    ui.form = form; ui.q = q;
    var list = D.createElement('ul'); list.id = 'p-jump-list'; list.className = 'p-jump-list'; list.setAttribute('role', 'listbox');
    list.setAttribute('aria-label', 'Jump to a grid node'); list.hidden = true;
    var status = D.createElement('p'); status.className = 'p-jump-status'; status.setAttribute('role', 'status'); status.setAttribute('aria-live', 'polite'); status.hidden = true;
    var rec = D.createElement('div'); rec.className = 'p-jump-recent'; rec.setAttribute('role', 'group'); rec.setAttribute('aria-labelledby', 'p-jump-recent-h'); rec.hidden = true;
    rec.innerHTML = '<div class="p-jump-recent-hd"><h4 class="p-jump-h" id="p-jump-recent-h">Recent jumps</h4>' +
      '<button type="button" class="p-jump-clear" data-p-jump-clear aria-label="Clear recent jumps">Clear</button></div><ol class="p-jump-rl"></ol>';
    var row = form.querySelector('.p-sheet-search-row') || q.parentNode;
    var host = form.querySelector('[data-p-sheet-host="jump"]');
    row.parentNode.insertBefore(list, row.nextSibling);
    list.parentNode.insertBefore(status, list.nextSibling);
    (host || form).appendChild(rec);
    ui.list = list; ui.status = status; ui.rec = rec;
    q.setAttribute('role', 'combobox'); q.setAttribute('aria-autocomplete', 'list'); q.setAttribute('aria-expanded', 'false');
    q.setAttribute('aria-controls', 'p-jump-list'); q.setAttribute('autocomplete', 'off');
    q.addEventListener('focus', function () { if (P.graph && P.graph.load && !P.graph.ready) { try { P.graph.load().then(function () { if (D.activeElement === q && q.value.trim()) update(); }, function () {}); } catch (e) {} }
      loadSubs().then(function () { if (D.activeElement === q && q.value.trim()) update(); }); });
    q.addEventListener('input', function () { clearTimeout(tq); tq = setTimeout(update, 120); });
    q.addEventListener('keydown', onKey);
    q.addEventListener('blur', function () { setTimeout(function () { if (!ui.list.contains(D.activeElement)) closeList(); }, 150); });
    // Escape with the list open closes only the list (before the sheet's own Escape handler, which steps back)
    D.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && e.target === q && !ui.list.hidden) { e.preventDefault(); e.stopPropagation(); closeList(); }
    }, true);
    list.addEventListener('mousedown', function (e) { e.preventDefault(); });   // keep focus in the field
    list.addEventListener('click', function (e) {
      var li = e.target.closest ? e.target.closest('[role=option]') : null; if (!li) return;
      choose(+li.getAttribute('data-i'));
    });
    rec.addEventListener('click', function (e) {
      var c = e.target.closest ? e.target.closest('[data-p-jump-clear]') : null;
      if (c) { store(RKEY, null); renderRecent(); say(''); return; }
      var b = e.target.closest ? e.target.closest('[data-p-jump-r]') : null; if (!b) return;
      var r = recent()[+b.getAttribute('data-p-jump-r')]; if (r) jump({ label: r.label, sub: r.sub, kind: r.kind, target: r.target, key: r.key });
    });
    P.on('sheet:go', function (ev) {      // the GO button / Enter: a highlighted or exact suggestion jumps; else the old search
      if (!ev || ev.handled) return;
      var s = active >= 0 ? sugg[active] : pickExact(ev.q);
      if (s) { ev.handled = true; closeList(); jump(s); }
    });
    renderRecent();
    return true;
  }
  var tq = 0, sugg = [], active = -1, seq = 0, lastQ = '';
  function pickExact(t) {
    t = String(t || '').trim(); if (!t) return null;
    var d = direct(t); if (d.length) return d[0];
    if (t !== lastQ) return null;
    var n = norm(t);
    return sugg.filter(function (s) { return s.kind !== 'more' && norm(s.label) === n; })[0] || null;
  }
  function update() {
    var t = ui.q.value.trim(), my = ++seq; lastQ = t;
    if (t.length < 2) { sugg = []; draw(); return; }
    var first = direct(t).concat(subsAll(t));
    sugg = first; draw();
    Promise.all([external(t), repdFind(t, false)]).then(function (r) {
      if (my !== seq) return;
      var seen = {}, all = r[0].concat(first, r[1]).filter(function (s) { if (seen[s.key]) return false; seen[s.key] = 1; return true; }).slice(0, LIMIT);
      if (repdState === 'notloaded' && /[a-z]{3}/i.test(t)) all.push({ kind: 'more', label: 'Search REPD sites too', sub: 'Loads the REPD register once (about 11,000 sites)', key: 'more:repd' });
      if (subsState === 'loading') all.push({ kind: 'wait', label: 'Loading substations…', sub: '', key: 'wait:subs' });
      sugg = all; draw();
    });
  }
  function draw() {
    var L = ui.list; active = Math.min(active, sugg.length - 1);
    if (!sugg.length || (D.activeElement !== ui.q && !L.contains(D.activeElement))) { closeList(); return; }
    L.innerHTML = sugg.map(function (s, i) {
      return '<li role="option" id="p-jump-o' + i + '" data-i="' + i + '" data-kind="' + esc(s.kind) + '" class="p-jump-opt" aria-selected="' + (i === active) + '"' +
        (s.kind === 'wait' ? ' aria-disabled="true"' : '') + '><span class="p-jump-k" aria-hidden="true">' + esc(KIND[s.kind] || 'NODE') + '</span>' +
        '<span class="p-jump-t">' + esc(s.label) + (s.sub ? '<small>' + esc(s.sub) + '</small>' : '') + '</span></li>';
    }).join('');
    L.hidden = false; ui.q.setAttribute('aria-expanded', 'true');
    if (active >= 0) ui.q.setAttribute('aria-activedescendant', 'p-jump-o' + active); else ui.q.removeAttribute('aria-activedescendant');
  }
  var KIND = { substation: 'SUB', repd: 'REPD', postcode: 'PC', coord: 'LL', gridref: 'OS', node: 'NODE', more: '+', wait: '…' };
  function closeList() { if (!ui.list) return; ui.list.hidden = true; active = -1; ui.q.setAttribute('aria-expanded', 'false'); ui.q.removeAttribute('aria-activedescendant'); }
  function onKey(e) {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (!sugg.length) return;
      e.preventDefault();
      if (ui.list.hidden) draw();
      active = e.key === 'ArrowDown' ? (active + 1) % sugg.length : (active <= 0 ? sugg.length - 1 : active - 1);
      draw();
      var o = D.getElementById('p-jump-o' + active); if (o && o.scrollIntoView) o.scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter' && active >= 0 && !ui.list.hidden) {
      e.preventDefault(); choose(active);
    }
  }
  function choose(i) {
    var s = sugg[i]; if (!s || s.kind === 'wait') return;
    if (s.kind === 'more') {
      say('Loading the REPD register…');
      repdFind(ui.q.value.trim(), true).then(function (list) {
        say(list.length ? '' : (repdState === 'ok' ? 'No REPD site matches.' : 'The REPD register could not be loaded.'));
        sugg = sugg.filter(function (x) { return x.kind !== 'more'; }).concat(list).slice(0, LIMIT + REPD_MAX); active = -1; draw();
      });
      return;
    }
    closeList(); jump(s);
  }
  function renderRecent() {
    if (!ui.rec) return;
    var a = recent(), ol = ui.rec.querySelector('ol');
    ol.innerHTML = a.map(function (r, i) {
      return '<li><button type="button" class="p-jump-ritem" data-p-jump-r="' + i + '"><span class="p-jump-k" aria-hidden="true">' + esc(KIND[r.kind] || 'NODE') + '</span>' +
        '<span class="p-jump-t">' + esc(r.label) + '</span></button></li>';
    }).join('');
    ui.rec.hidden = !a.length;
  }

  // ------------------------------------------------------------ Highway mode: PREV / NEXT in the right-hand cluster
  var stepBox = null, stepBtns = {};
  function buildSteps() {
    var host = D.getElementById('p-stick-r'), fresh = !stepBox;
    if (!stepBox) {
      stepBox = D.createElement('div'); stepBox.className = 'p-stick-col p-jump-steps'; stepBox.setAttribute('role', 'group');
      stepBox.setAttribute('aria-label', 'Highway: step along the network'); stepBox.hidden = true;
      [['prev', -1, 'PREV', 'Previous connected node along the network'], ['next', 1, 'NEXT', 'Next connected node along the network']].forEach(function (r) {
        var b = D.createElement('button'); b.type = 'button'; b.id = 'p-jump-' + r[0]; b.className = 'p-stick-btn p-jump-step';
        b.setAttribute('data-dir', String(r[1])); b.setAttribute('data-label', r[2]); b.setAttribute('aria-label', r[3]); b.title = r[3];
        b.addEventListener('click', function () { step(r[1]); });
        stepBtns[r[0]] = b;
      });
      stepBox.appendChild(stepBtns.next); stepBox.appendChild(stepBtns.prev);   // NEXT on top, as forward sits above back
    }
    if (host) { if (stepBox.parentNode !== host) host.insertBefore(stepBox, host.firstChild); stepBox.classList.remove('p-jump-float'); }
    else if (fresh || !stepBox.parentNode) { stepBox.classList.add('p-jump-float'); D.body.appendChild(stepBox); }
    syncSteps();
  }
  function keyAria(re) {   // the step keys are the HYPERJUMP lane's (PILOT.key registry); show them on these buttons too
    try { return P.keys().filter(function (k) { return re.test(k.label); }).map(function (k) { return k.aria; }).join(' '); } catch (e) { return ''; }
  }
  function syncSteps() {
    if (!stepBox) return;
    if (!stepBox.parentNode || (stepBox.classList.contains('p-jump-float') && D.getElementById('p-stick-r'))) { buildSteps(); return; }
    var on = highwayOn() && !!stepFn();
    // one set of step controls: the HYPERJUMP lane's bottom-centre pill gives way to these (its keys and API stay)
    if (!D.body.classList.contains('p-jump-steps-on')) D.body.classList.add('p-jump-steps-on');   // guarded: a no-op add still fires the class observer
    if (stepBox.hidden === on) { stepBox.hidden = !on; D.body.classList.toggle('p-jump-hwy', on); }
    var h = P.hyperjump, trail = h && typeof h.trail === 'function' ? h.trail() : null;
    if (trail) setA(stepBtns.prev, 'aria-disabled', String(!trail.length)); else stepBtns.prev.removeAttribute('aria-disabled');
    var kn = keyAria(/^next node/i), kp = keyAria(/^previous node/i);
    if (kn) setA(stepBtns.next, 'aria-keyshortcuts', kn); if (kp) setA(stepBtns.prev, 'aria-keyshortcuts', kp);
  }
  function setA(el, k, v) { if (el.getAttribute(k) !== v) el.setAttribute(k, v); }
  P.on('arrive', function () { setTimeout(syncSteps, 0); });
  var stepping = false;
  function step(dir) {
    var f = stepFn(); if (!f || stepping) return Promise.resolve(null);
    if (dir < 0 && stepBtns.prev.getAttribute('aria-disabled') === 'true') { if (P.note) P.note('Nowhere to go back to yet.', 2500); return Promise.resolve(null); }
    stepping = true; stepBox.setAttribute('aria-busy', 'true');
    var p; try { p = Promise.resolve(f(dir, { speed: OPTS.speed, via: 'network', source: 'jump' })); } catch (e) { p = Promise.reject(e); }
    return p.then(function (rec) {
      if (rec && (rec.name || rec.label)) remember({ label: rec.name || rec.label, kind: rec.kind || 'node', target: rec.id != null && NODE_ID.test(String(rec.id)) ? rec.id : { lat: +rec.lat, lon: +rec.lon, name: rec.name }, key: 'x:' + (rec.id != null ? rec.id : rec.lat + ',' + rec.lon) }, rec);
      syncSteps();
      return rec;
    }, function (e) { if (P.note && !/cancel|abort/i.test(String(e && e.message || e))) P.note('No connected node that way (' + String(e && e.message || e) + ').', 3000); return null; })
      .then(function (r) { stepping = false; stepBox.removeAttribute('aria-busy'); return r; });
  }
  ['highway', 'highway:mode', 'mode'].forEach(function (ev) {
    P.on(ev, function (d) {
      if (d && typeof d.on === 'boolean') hwyEvt = d.on;
      else if (d && typeof d.mode === 'string') hwyEvt = d.mode === 'highway';
      syncSteps();
    });
  });
  if (W.MutationObserver) new MutationObserver(syncSteps).observe(D.body, { attributes: true, attributeFilter: ['class'] });

  // ------------------------------------------------------------ key: / opens GO with the field focused
  if (P.key) P.key('/', 'jump to node', function () {
    if (P.sheet && P.sheet.open) P.sheet.open('go');
    setTimeout(function () { if (ui.q) { try { ui.q.focus({ preventScroll: true }); } catch (e) { ui.q.focus(); } } }, 0);
  }, { owner: 'jump', caps: '/' });

  // ------------------------------------------------------------ boot (after the sheet and the stick have built)
  function boot() { build(); buildSteps(); }
  boot();
  if (P.ready) P.ready(function () { setTimeout(boot, 0); });
  W.addEventListener('load', function () { setTimeout(boot, 0); });

  P.jump = { version: '1', jump: jump, step: step, suggest: function (q) { ui.q && (ui.q.value = q); update(); return sugg; },
    recent: recent, remember: remember, highway: highwayOn, sync: syncSteps, opts: OPTS,
    state: function () { return { subs: subsState, repd: repdState, busy: !!busy, steps: !!stepBox && !stepBox.hidden, api: !!api(), stepApi: !!stepFn() }; } };
})();
