/* Pilot module "provenance" (Grid Highway lane EXPLORE, SEXTET-19): "no claim without a key" on node cards.

   Technique lifted from Explore Code's Kuiper first law (tools/explore/repokuiper/kuiper_api.py: every row carries its
   key repo@commit path, and a column without a source is null, never guessed). Here: a card about a grid substation
   gets one quiet line with the key of the record it shows,
       gridatlas@<commit> atlas/releases/<release>/data/grid_substations.geojson#<feature>
   taken from PILOT.graph.src (written by build_graph.py with the sha256 of every input), so anyone can check the fact
   at the source. The same key template is published for agents in pilot/api/index.json (pilot_api.py).

   PILOT.provenance = {
     key(idOrNode)    key string for a graph node (graph id 's<N>', navigate id 'sub:...', or a node record), or null
                      (junctions are inferred, so they have no source feature; an unloaded graph gives null)
     forCard(o)       {key, url} for a PILOT.card object, or null. o.key (string) wins; else o.id resolves through
                      PILOT.graph.get; else a card whose title equals a graph node's name within 150 m. Never by
                      proximity alone: a UKPN secondary or a REPD site beside a substation is a different record.
     html(k)          the card line for {key, url}
   }
   Wraps PILOT.card once: the line is appended to o.html (o.noKey: true skips). Nothing else changes; the record
   returned by PILOT.graph.record is untouched (CONTRACT 3.2 key order). No globals besides window.PILOT. */
(function () {
  'use strict';
  if (!window.PILOT) return;
  var P = window.PILOT;
  if (P.provenance) return;
  if (P.module) P.module('provenance', { version: '1', owner: 'HWY-EXPLORE' });
  var NAME_M = 0.15;   // km: a same-named graph node this close is the card's record

  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function G() { return P.graph && P.graph.ready ? P.graph : null; }
  function src() { var g = P.graph, s = g && g.src; return s && s.gridatlas_commit && s.release ? s : null; }
  function repoUrl(s) {
    var m = /^https:\/\/([a-z0-9-]+)\.github\.io\/([A-Za-z0-9._-]+)\/?/i.exec(s.base || '');
    return m ? 'https://github.com/' + m[1] + '/' + m[2] : null;
  }
  function node(x) {
    var g = G(); if (!g || x == null) return null;
    if (typeof x === 'object') return x.id && g.get(x.id) === x ? x : (x.graphId ? g.get(x.graphId) : null);
    return g.get(String(x));
  }
  function key(x) {
    var n = node(x), s = src();
    if (!n || !s || !/^s\d+$/.test(n.id || '')) return null;
    return 'gridatlas@' + s.gridatlas_commit + ' atlas/releases/' + s.release + '/data/grid_substations.geojson#' + n.id.slice(1);
  }
  function url(x) {
    var n = node(x), s = src(), r = s && repoUrl(s);
    return n && r && /^s\d+$/.test(n.id || '') ? r + '/blob/' + s.gridatlas_commit + '/atlas/releases/' + s.release + '/data/grid_substations.geojson' : null;
  }
  function forCard(o) {
    if (!o || typeof o !== 'object' || o.noKey) return null;
    if (typeof o.key === 'string' && o.key) return { key: o.key, url: o.keyUrl || null };
    var g = G(); if (!g) return null;
    var n = o.id != null ? node(o.id) : null;
    if (!n && o.title && o.lat != null && o.lon != null && isFinite(o.lat) && isFinite(o.lon) && g.nearest) {
      var t = String(o.title).trim().toLowerCase(), hit = null;
      try { hit = g.nearest(+o.lat, +o.lon, { n: 3 }); } catch (e) { hit = null; }
      (Array.isArray(hit) ? hit : hit ? [hit] : []).some(function (h) {
        if (h && h.node && h.km <= NAME_M && h.node.name && h.node.name.trim().toLowerCase() === t) { n = h.node; return true; }
        return false;
      });
    }
    var k = n ? key(n) : null;
    return k ? { key: k, url: url(n) } : null;
  }
  function html(k) {
    if (!k || !k.key) return '';
    var sh = k.key.replace(/@([0-9a-f]{7})[0-9a-f]{33}\b/, '@$1');
    return '<p class="p-key" data-key="' + esc(k.key) + '"><span class="p-key-l">key</span> <code title="' + esc(k.key) + '">' + esc(sh) + '</code>'
      + (k.url ? ' <a href="' + esc(k.url) + '" target="_blank" rel="noopener">source</a>' : '') + '</p>';
  }
  P.provenance = { key: key, url: url, forCard: forCard, html: html };

  var orig = P.card;
  if (typeof orig === 'function') {
    P.card = function (o) {
      if (o && typeof o === 'object') {
        var k = forCard(o);
        if (k && String(o.html || '').indexOf(k.key) < 0) {
          var c = {}; for (var p in o) if (Object.prototype.hasOwnProperty.call(o, p)) c[p] = o[p];
          c.html = (o.html || '') + html(k); o = c;
        }
      }
      return orig.apply(this, arguments.length ? [o].concat([].slice.call(arguments, 1)) : arguments);
    };
  }
})();
