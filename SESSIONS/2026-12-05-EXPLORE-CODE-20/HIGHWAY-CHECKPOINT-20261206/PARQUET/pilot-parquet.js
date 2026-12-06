/* Pilot module "parquet" (Grid Highway lane PARQUET, LEDGER-12): nationwide, procedural grid data for Drone View from
   Parquet through DuckDB-WASM, by viewport and level of detail.

   What it serves (all public data; illustrative network model, not live, not a connection study):
     - all 5,800 substations 33 kV+ (GridAtlas data release 202608291237, OpenStreetMap, ODbL)
     - 132 kV and 66 kV lines (same release; 6,227 + 1,171 features)
     - all UK Power Networks secondary substations (54,558 mapped sites, CC BY 4.0), the ~870 KB map Parquet GridAtlas reads
   Nothing is copied into cosmic (photon rule): the same pinned, sha-checked Parquet files GridAtlas uses are read from
   their published URLs; the engine is GridAtlas's own shared DuckDB-WASM broker (gridatlas-duckdb.js, verbatim).

   PILOT.parquet = {
     query(bbox, lod, opts)  Promise<result>. bbox {s,w,n,e} (or [w,s,e,n]); lod 0..5 as the core view (v.lod);
                             opts {near:{lat,lon}, radiusM (2500), kinds:['subs','secondaries','lines']}.
                             Tiers (TIERS below): 5 national / 4 regional = instanced points + aggregates + simplified lines;
                             3 county / 2 district = instanced points + simplified line geometry; 1 local / 0 street, or
                             opts.near at any height = full rows (names, operator, voltage, attributes) inside radiusM only.
                             result = {lod, tier, backend:'duckdb'|'fallback'|'mixed'|'none', status:'ok'|'partial'|'unknown'|'deferred',
                               subs, secondaries, lines (each null when unknown, never 0), rows {subs, secondaries, lines} (near only),
                               unknown:[{part, reason}], ms}
     substations()           Promise<[{i, id, name, lat, lon, kv, operator}]> all 5,800, for nationwide navigation (unknown kv = null)
     nearest(lat, lon, o)    Promise<[row]> nearest o.n (10) of o.kind 'subs' | 'secondaries', o.minKv
     search(text, o)         Promise<[row]> substation names containing text
     register(src)           add a source (one schema per kind; other DNOs' secondaries: kind 'secondary', schema 'secondary.v1')
     sources()               the registry with per-source state {state, rows, ms, error, backend, coverage}
     status()                {engine:'idle'|'waiting'|'loading'|'ready'|'failed', error, backend, startedAt, queries, cacheHits, held}
     ensure()                start the engine now if allowed (tests, the GO panel); same gates as query
   }
   Lazy start: DuckDB-WASM is never requested on boot, during a jump, or before the first frame after 'ready'; it starts
   on the first query that needs it once PILOT.budget.allow('parquet') says so, in an idle callback.
   Fallback: if WebAssembly, the module import, the worker, a file's sha or the engine fails (or times out), the same
   query runs on the existing JSON / ZIP paths (pilot-grid GeoJSON, pilot-ukpn ZIP). If that fails too, the part is null
   and listed in result.unknown: "unknown", never zero. A secondary count outside every registered DNO's area is unknown,
   not zero (only UKPN is registered so far).
   Offline: the Parquet files are offered to PILOT.offlinePack.add (group 'parquet'); they are read from Cache Storage
   first. The engine itself comes from jsDelivr (as GridAtlas) and is not part of the offline pack: offline without
   it, the fallback paths answer, and anything not downloaded is unknown.
   No globals besides window.PILOT. Licence: as the theme (Apache-2.0); data licences per source in the registry. */
(function () {
  'use strict';
  var W = window, D = document, P = W.PILOT;
  if (!P || P.parquet) return;
  if (P.module) P.module('parquet', { version: '1', owner: 'HWY-PARQUET' });

  // ------------------------------------------------------------------ the registry (one entry per published file)
  // GA_DATA is GridAtlas's DATA_BASE + 'data/' (streaming-parquet-bridge 202609241251); UKPN_DATA is GridAtlas's UKPN
  // module DATA (202612010912-ukpn-secondary-substations.js). Mirrors carry the same bytes (the sha is checked anyway).
  var GA_DATA = 'https://ventusltd.github.io/data-gridatlas/202608291237-data-gridatlas/data/';
  var GA_MIRROR = 'https://raw.githubusercontent.com/Ventusltd/data-gridatlas/8bf88da9e210ce9f61dc0398869d3369f3fa2445/202608291237-data-gridatlas/data/';
  var UKPN_DATA = 'https://raw.githubusercontent.com/Ventusltd/data-grid-gb/1fd3185a258f528768ca9137b721e6ec65ea3551/ukpn-secondary/202612010912/';
  var OSM = { licence: 'ODbL-1.0', attribution: 'Data © OpenStreetMap contributors (ODbL), via GridAtlas data release 202608291237',
              sourceUrl: 'https://www.openstreetmap.org/copyright', repo: 'Ventusltd/data-gridatlas', commit: '8bf88da9e210ce9f61dc0398869d3369f3fa2445',
              manifest: GA_DATA + 'manifest.json', manifestSha256: '3246dbdaa042ae8352ec9b7128cb6c2fe65e4f1aba0534302510661828df2526' };
  function osm(o) { for (var k in OSM) if (!(k in o)) o[k] = OSM[k]; return o; }
  var REGISTRY = [
    osm({ id: 'ga-substations', kind: 'substation', schema: 'v8-parity', file: 'partitions/grid_substations.parquet',
          urls: [GA_DATA + 'partitions/grid_substations.parquet', GA_MIRROR + 'partitions/grid_substations.parquet'],
          bytes: 748993, sha256: '1e2d2b6123d9070e866de66d0490c27f3a812f8e2536a1b6b86c792215e9c423', rows: 5800,
          blob: '78841a03c86b3748db939ed1ddaa5fa7d5f13275', fallback: 'grid:subs' }),
    osm({ id: 'ga-132kv', kind: 'line', kv: 132, schema: 'v8-parity', file: 'partitions/grid_132kv.parquet',
          urls: [GA_DATA + 'partitions/grid_132kv.parquet', GA_MIRROR + 'partitions/grid_132kv.parquet'],
          bytes: 1411851, sha256: '28b39f37bb7e009f30c4ad9f1626ca5d0351e5ebca8e0c59372ea4a658359e68', rows: 6227,
          blob: 'dee9454ad1cf0ae733d7a19352da7a896cce4ea9', fallback: 'grid:132' }),
    osm({ id: 'ga-66kv', kind: 'line', kv: 66, schema: 'v8-parity', file: 'partitions/grid_66kv.parquet',
          urls: [GA_DATA + 'partitions/grid_66kv.parquet', GA_MIRROR + 'partitions/grid_66kv.parquet'],
          bytes: 319120, sha256: '05573fba18b19ef61d69f8845256ee02390ed45f55a86ae51b542d199e29eb79', rows: 1171,
          blob: '9e506ded36bd16d3af5c47a986444050b601e820', fallback: 'grid:66' }),
    { id: 'ukpn-secondary', kind: 'secondary', dno: 'UKPN', dnoName: 'UK Power Networks (EPN, LPN, SPN)', schema: 'ukpn-map',
      file: 'grid_ukpn_secondary.parquet', urls: [UKPN_DATA + 'grid_ukpn_secondary.parquet'],
      bytes: 870439, sha256: '32cb071845049e6955421baa31d59799f5e4c8a24d07271cca01f3833f644991', rows: 54558,
      licence: 'CC-BY-4.0', attribution: 'UK Power Networks · 27 Nov 2025 · CC BY 4.0',
      sourceUrl: 'https://ukpowernetworks.opendatasoft.com/explore/assets/ukpn-secondary-site-transformers/',
      repo: 'Ventusltd/data-grid-gb', commit: '1fd3185a258f528768ca9137b721e6ec65ea3551', blob: 'c9b9e6cf4027ebe5e41525f3485aa4f5a75b85c4',
      manifest: UKPN_DATA + 'manifest.json', fallback: 'ukpn' }
  ];
  var KINDS = { substation: 1, line: 1, secondary: 1 };
  // Adapters map each published schema into the ONE normalised schema:
  //   pts(src, kind 0 substation | 1 secondary, dno, fidx, id, lat, lon, kv DOUBLE (NULL = unknown), props JSON text)
  //   lns(src, kv, fidx, a_lat, a_lon, b_lat, b_lon, min_x, min_y, max_x, max_y, props, geom)
  // A new DNO publishes 'secondary.v1': columns id VARCHAR, lat DOUBLE, lon DOUBLE, kv DOUBLE (nullable), props_json VARCHAR (nullable).
  var RE_XY = '\\[(-?[0-9.eE+-]+),\\s*(-?[0-9.eE+-]+)\\]';
  var KV_LIST = "list_max(list_transform(string_split(regexp_extract(properties_json, '\"voltage\":\"([^\"]*)\"', 1), ';'), x -> TRY_CAST(x AS DOUBLE))) / 1000";
  var ADAPTERS = {
    'v8-parity': function (s, f) {
      if (s.kind === 'substation')
        return "INSERT INTO pts SELECT " + q(s.id) + ", 0, NULL, feature_index, feature_id, min_y, min_x, " + KV_LIST + ", properties_json " +
               "FROM read_parquet(" + q(f) + ") WHERE geometry_type = 'Point'";
      return "INSERT INTO lns SELECT " + q(s.id) + ", " + num(s.kv) + ", feature_index, " +
             "TRY_CAST(regexp_extract(geometry_json, '" + RE_XY + "', 2) AS DOUBLE), TRY_CAST(regexp_extract(geometry_json, '" + RE_XY + "', 1) AS DOUBLE), " +
             "TRY_CAST(regexp_extract(list_extract(regexp_extract_all(geometry_json, '" + RE_XY + "'), -1), '" + RE_XY + "', 2) AS DOUBLE), " +
             "TRY_CAST(regexp_extract(list_extract(regexp_extract_all(geometry_json, '" + RE_XY + "'), -1), '" + RE_XY + "', 1) AS DOUBLE), " +
             "min_x, min_y, max_x, max_y, properties_json, geometry_json FROM read_parquet(" + q(f) + ") WHERE geometry_type IN ('LineString', 'MultiLineString')";
    },
    'ukpn-map': function (s, f) {
      return "INSERT INTO pts SELECT " + q(s.id) + ", 1, " + q(s.dno) + ", feature_index, feature_id, " +
             "TRY_CAST(regexp_extract(geometry_json, '" + RE_XY + "', 2) AS DOUBLE), TRY_CAST(regexp_extract(geometry_json, '" + RE_XY + "', 1) AS DOUBLE), " +
             "TRY_CAST(regexp_extract(properties_json, '\"voltage\":\"([0-9.]+) kV', 1) AS DOUBLE), properties_json FROM read_parquet(" + q(f) + ")";
    },
    'secondary.v1': function (s, f) {
      return "INSERT INTO pts SELECT " + q(s.id) + ", 1, " + q(s.dno) + ", row_number() OVER () - 1, id, lat, lon, kv, coalesce(props_json, '{}') FROM read_parquet(" + q(f) + ")";
    }
  };

  // ------------------------------------------------------------------ level of detail (core lodOf: 5 >= 150 km, 4 >= 25 km)
  // Owner addendum 3: UKPN secondaries are a dense regional point cloud (lod 4 and below), aggregated only nationally.
  var TIERS = [
    { lod: 0, name: 'street',   subs: 'rows',   sec: 'rows',   lines: 'rows' },
    { lod: 1, name: 'local',    subs: 'rows',   sec: 'rows',   lines: 'rows' },
    { lod: 2, name: 'district', subs: 'points', sec: 'points', lines: 'simplified', simplifyM: 150 },
    { lod: 3, name: 'county',   subs: 'points', sec: 'points', lines: 'simplified', simplifyM: 450 },
    { lod: 4, name: 'regional', subs: 'points', sec: 'points', lines: 'chords' },
    { lod: 5, name: 'national', subs: 'points', sec: 'cells',  lines: 'chords', cellDeg: 0.05 }
  ];
  var NEAR_M = 2500, ROW_CAP = 3000, LINE_CAP = 4000, CACHE_N = 24;
  // dots drawn per frame by the cloud layer [phone, desktop] (cheap 1-2 px squares, not node beacons)
  var CLOUD_CAP = { 2: [12000, 20000], 3: [16000, 30000], 4: [22000, 45000], 5: [9000, 14000] };
  var ENGINE_TIMEOUT_MS = 25000, FIRST_QUERY_DELAY_MS = 1600;
  var COL = { sub: '#f2f2f2', sec: '#35e6bb', 132: '#33e666', 66: '#ffab2e', unknown: '#8a93a6' };   // pilot-grid / pilot-ukpn (GridAtlas) values

  // ------------------------------------------------------------------ helpers
  function q(s) { return "'" + String(s).replace(/'/g, "''") + "'"; }
  function num(x) { x = +x; if (!isFinite(x)) throw Error('bad number'); return String(x); }
  function now() { return W.performance ? performance.now() : Date.now(); }
  function normBox(b) {
    if (Array.isArray(b)) b = { w: b[0], s: b[1], e: b[2], n: b[3] };
    b = b || {}; var o = { s: +b.s, w: +b.w, n: +b.n, e: +b.e };
    if (![o.s, o.w, o.n, o.e].every(isFinite)) throw Error('bbox needs finite s, w, n, e');
    if (o.s > o.n) { var t = o.s; o.s = o.n; o.n = t; }
    if (o.w > o.e) { t = o.w; o.w = o.e; o.e = t; }
    return o;
  }
  function boxAround(lat, lon, m) { var dl = m / 111320, dn = m / (111320 * Math.max(0.2, Math.cos(lat * Math.PI / 180))); return { s: lat - dl, n: lat + dl, w: lon - dn, e: lon + dn }; }
  function hits(a, b) { return a && b && a.w <= b.e && a.e >= b.w && a.s <= b.n && a.n >= b.s; }
  function dist(a, b, c, d) {
    if (P.dist) return P.dist(a, b, c, d);
    var R = 6378137, r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r; return Math.sqrt(x * x + y * y) * R;   // 6378.137 km, as grid-distance-maths
  }
  function parse(s) { try { return JSON.parse(String(s || '{}')) || {}; } catch (e) { return {}; } }
  function kvOf(v) {   // '132000;33000' -> 132 ; '' -> null (unknown, never 0)
    var m = String(v == null ? '' : v).split(';').map(function (x) { return parseFloat(x); }).filter(function (x) { return isFinite(x) && x > 0; });
    return m.length ? Math.max.apply(null, m) / 1000 : null;
  }
  function srcById(id) { for (var i = 0; i < REGISTRY.length; i++) if (REGISTRY[i].id === id) return REGISTRY[i]; return null; }
  function credit(src) { var s = srcById(src); return s ? s.attribution : null; }
  function isJumping() { return P.budget && P.budget.jumping ? !!P.budget.jumping() : S.jump; }
  function phone() { return Math.min(W.innerWidth, W.innerHeight) < 600; }
  function withTimeout(p, ms, what) {
    return new Promise(function (res, rej) {
      var t = setTimeout(function () { rej(Error(what + ' timed out after ' + Math.round(ms / 1000) + ' s')); }, ms);
      p.then(function (v) { clearTimeout(t); res(v); }, function (e) { clearTimeout(t); rej(e); });
    });
  }

  // ------------------------------------------------------------------ state
  var S = { engine: 'idle', error: '', startedAt: null, readyAt: null, ready: false, painted: false, jump: false, queries: 0, cacheHits: 0,
            db: null, conn: null, chain: Promise.resolve(), enginePromise: null, waiters: [], cache: [], fb: {}, log: [], requests: [] };
  REGISTRY.forEach(function (s) { s.state = 'idle'; });
  var me = D.currentScript && D.currentScript.src;   // .../pilot-parquet.js?v=...
  function brokerURL() {
    if (P.parquetBrokerURL) return P.parquetBrokerURL;
    try { return new URL('gridatlas-duckdb.js', me || location.href).href; } catch (e) { return 'gridatlas-duckdb.js'; }
  }

  // ------------------------------------------------------------------ gates (lazy start)
  function allowed() {
    if (!S.ready || !S.painted) return false;
    if (isJumping()) return false;
    if (P.budget && P.budget.allow && !P.budget.allow('parquet')) return false;
    return true;
  }
  function whenAllowed() {
    if (allowed()) return Promise.resolve();
    return new Promise(function (res) { S.waiters.push(res); poke(); });
  }
  var pokeT = 0;
  function poke() {
    clearTimeout(pokeT);
    if (!S.waiters.length) return;
    pokeT = setTimeout(function () {
      if (!allowed()) { poke(); return; }
      var go = S.waiters.splice(0);
      var run = function () { go.forEach(function (f) { f(); }); };
      if (W.requestIdleCallback) W.requestIdleCallback(run, { timeout: 1000 }); else run();
    }, 400);
  }

  // ------------------------------------------------------------------ the engine (GridAtlas broker, verbatim, lazily loaded)
  function loadBroker() {
    if (P._gaDuck) return Promise.resolve(P._gaDuck);
    return new Promise(function (res, rej) {
      var el = D.createElement('script'); el.src = brokerURL(); el.async = true;
      el.onload = function () { P._gaDuck ? res(P._gaDuck) : rej(Error('DuckDB broker did not load (old browser?)')); };
      el.onerror = function () { rej(Error('DuckDB broker script failed to load')); };
      D.head.appendChild(el);
    });
  }
  function engine() {
    if (S.enginePromise) return S.enginePromise;
    if (S.engine === 'failed') return Promise.reject(Error(S.error));
    S.engine = 'waiting';
    S.enginePromise = whenAllowed().then(function () {
      if (typeof W.WebAssembly !== 'object' || typeof W.Worker !== 'function') throw Error('WebAssembly or Web Workers unavailable in this browser');
      S.engine = 'loading'; S.startedAt = now(); S.log.push(['engine:start', Math.round(S.startedAt)]);
      if (P.emit) P.emit('parquet:engine', { state: 'loading' });
      return withTimeout(loadBroker().then(function (G) {
        return G.sharedDuckDBRuntime(P.parquetModuleURL || G.DUCKDB_MODULE);
      }).then(function (rt) {
        S.db = rt.database; return S.db.connect();
      }).then(function (c) {
        S.conn = c;
        return c.query('CREATE TABLE IF NOT EXISTS pts (src VARCHAR, kind TINYINT, dno VARCHAR, fidx INTEGER, id VARCHAR, lat DOUBLE, lon DOUBLE, kv DOUBLE, props VARCHAR)')
          .then(function () { return c.query('CREATE TABLE IF NOT EXISTS lns (src VARCHAR, kv DOUBLE, fidx INTEGER, a_lat DOUBLE, a_lon DOUBLE, b_lat DOUBLE, b_lon DOUBLE, min_x DOUBLE, min_y DOUBLE, max_x DOUBLE, max_y DOUBLE, props VARCHAR, geom VARCHAR)'); });
      }), ENGINE_TIMEOUT_MS, 'DuckDB-WASM start');
    }).then(function () {
      S.engine = 'ready'; S.readyAt = now(); S.log.push(['engine:ready', Math.round(S.readyAt - S.startedAt)]);
      if (P.emit) P.emit('parquet:engine', { state: 'ready', ms: Math.round(S.readyAt - S.startedAt) });
      return S.conn;
    }, function (e) {
      S.engine = 'failed'; S.error = String(e && e.message || e); S.log.push(['engine:failed', S.error]);
      if (P.emit) P.emit('parquet:engine', { state: 'failed', error: S.error });
      throw e;
    });
    return S.enginePromise;
  }
  // one connection, queries in order
  function sql(text) {
    var p = S.chain.then(function () { return S.conn.query(text); });
    S.chain = p.then(function () {}, function () {});
    return p;
  }
  function col(t, name) { var c = t.getChild(name); return c ? c.toArray() : []; }
  function rows(t) { var G = P._gaDuck; return t.toArray().map(function (r) { return G ? G.rowObject(r) : (r && r.toJSON ? r.toJSON() : r); }); }

  // pinned bytes: Cache Storage first (offline pack), then the network; size + sha-256 checked as GridAtlas registerPinned
  function cached(url) {
    if (!W.caches || !caches.match) return Promise.resolve(null);
    return caches.match(url).then(function (r) { return r && r.ok ? r.arrayBuffer() : null; }, function () { return null; });
  }
  function fetchPinned(s) {
    var G = P._gaDuck, i = 0;
    function tryNext(lastErr) {
      if (i >= s.urls.length) return Promise.reject(lastErr || Error('no URL for ' + s.id));
      var url = s.urls[i++];
      return cached(url).then(function (buf) {
        if (buf) return { buf: buf, from: 'cache' };
        if (P.offline) throw Error('offline: not fetching ' + url);
        S.requests.push(url);
        return fetch(url, { cache: 'force-cache', credentials: 'omit', redirect: 'follow' }).then(function (r) {
          if (!r.ok) throw Error('Parquet HTTP ' + r.status + ' ' + s.id);
          return r.arrayBuffer().then(function (b) { return { buf: b, from: 'network' }; });
        });
      }).then(function (got) {
        var bytes = new Uint8Array(got.buf);
        return G.sha256Hex(bytes).then(function (hex) {
          if (bytes.byteLength !== s.bytes || hex !== s.sha256) throw Error('Parquet integrity mismatch: ' + s.id);
          s.from = got.from; s.url = url; return bytes;
        });
      }).catch(function (e) { return tryNext(e); });
    }
    return tryNext(null);
  }
  function ingest(s) {
    if (s.p) return s.p;
    s.state = 'loading'; var t0 = now(), name = s.id + '.parquet';
    s.p = engine().then(function () { return fetchPinned(s); }).then(function (bytes) {
      return S.db.registerFileBuffer(name, bytes);
    }).then(function () {
      return sql(ADAPTERS[s.schema](s, name));
    }).then(function () {
      var t = s.kind === 'line' ? 'lns' : 'pts';
      return sql('SELECT count(*)::INTEGER AS n, min(' + (t === 'lns' ? 'min_y' : 'lat') + ') AS s, max(' + (t === 'lns' ? 'max_y' : 'lat') + ') AS n2, min(' +
                 (t === 'lns' ? 'min_x' : 'lon') + ') AS w, max(' + (t === 'lns' ? 'max_x' : 'lon') + ') AS e FROM ' + t + ' WHERE src = ' + q(s.id));
    }).then(function (t) {
      var r = rows(t)[0] || {};
      if (s.rows != null && r.n !== s.rows) throw Error('closure mismatch ' + s.id + ': ' + r.n + ' rows, expected ' + s.rows);
      s.loadedRows = r.n; s.coverage = { s: r.s, n: r.n2, w: r.w, e: r.e }; s.state = 'ready'; s.backend = 'duckdb'; s.ms = Math.round(now() - t0);
      return S.db.dropFile(name).then(function () { return s; }, function () { return s; });
    }).catch(function (e) {
      s.state = 'failed'; s.error = String(e && e.message || e); s.p = null; s.failedAt = Date.now();
      return sql('DELETE FROM ' + (s.kind === 'line' ? 'lns' : 'pts') + ' WHERE src = ' + q(s.id)).then(function () { throw e; }, function () { throw e; });
    });
    return s.p;
  }

  // ------------------------------------------------------------------ fallback: the existing JSON / ZIP paths, same shapes
  function gridApi() { var l = P.layer && P.layer('grid'); return l && l._api; }
  function fbPoints(kind) {   // kind 'subs' | 'secondaries' -> {lat, lon, kv, n, meta(i)}
    if (S.fb[kind]) return S.fb[kind];
    var p;
    if (kind === 'subs') {
      var g = gridApi();
      p = g ? g.load('subs').then(function () {
        var SB = g.subs(); if (!SB || !SB.n) throw Error('substations unavailable');
        var kv = new Float64Array(SB.n); for (var i = 0; i < SB.n; i++) { var k = kvOf(SB.volt[i]); kv[i] = k == null ? NaN : k; }
        return { n: SB.n, lat: SB.lat, lon: SB.lon, kv: kv, src: 'grid:subs',
                 meta: function (i) { return { name: SB.named[i] ? SB.name[i] : null, operator: SB.op[i] || null, voltage: SB.volt[i] || null }; } };
      }) : Promise.reject(Error('grid module absent'));
    } else {
      p = P.ukpn && P.ukpn.load ? P.ukpn.load().then(function () {
        var n = P.ukpn.count(), lat = new Float64Array(n), lon = new Float64Array(n), kv = new Float64Array(n);
        for (var i = 0; i < n; i++) { var s = P.ukpn.site(i); lat[i] = s.lat; lon[i] = s.lon; var m = /([0-9.]+) kV/.exec(s.voltage || ''); kv[i] = m ? +m[1] : NaN; }
        return { n: n, lat: lat, lon: lon, kv: kv, src: 'ukpn', meta: function (i) { var s = P.ukpn.site(i); return { id: s.id, dno: 'UKPN', network: s.network, voltage: s.voltage, transformer_count: s.transformers }; } };
      }) : Promise.reject(Error('UKPN module absent'));
    }
    p = withTimeout(p, 30000, 'fallback ' + kind);
    S.fb[kind] = p; p.catch(function () { if (S.fb[kind] === p) delete S.fb[kind]; });
    return p;
  }
  function fbLines(kv) {
    var key = 'l' + kv; if (S.fb[key]) return S.fb[key];
    var g = gridApi();
    var p = g ? withTimeout(g.load(String(kv)).then(function () { var L = g.lines(String(kv)); if (!L) throw Error(kv + ' kV lines unavailable'); return L; }), 30000, 'fallback ' + kv + ' kV')
              : Promise.reject(Error('grid module absent'));
    S.fb[key] = p; p.catch(function () { if (S.fb[key] === p) delete S.fb[key]; });
    return p;
  }

  // ------------------------------------------------------------------ query parts: DuckDB
  function bboxSQL(b, la, lo) { return la + ' BETWEEN ' + num(b.s) + ' AND ' + num(b.n) + ' AND ' + lo + ' BETWEEN ' + num(b.w) + ' AND ' + num(b.e); }
  function dPoints(kind, b) {
    return sql('SELECT lat, lon, coalesce(kv, \'NaN\'::DOUBLE) AS kv FROM pts WHERE kind = ' + kind + ' AND ' + bboxSQL(b, 'lat', 'lon')).then(function (t) {
      var la = col(t, 'lat'), lo = col(t, 'lon'), kv = col(t, 'kv'), n = la.length, out = new Float32Array(n * 3);
      for (var i = 0; i < n; i++) { out[i * 3] = la[i]; out[i * 3 + 1] = lo[i]; out[i * 3 + 2] = kv[i]; }
      return { mode: 'points', n: n, stride: 3, data: out };
    });
  }
  function dCells(kind, b, deg) {
    return sql('SELECT avg(lat) AS la, avg(lon) AS lo, count(*)::DOUBLE AS c FROM pts WHERE kind = ' + kind + ' AND ' + bboxSQL(b, 'lat', 'lon') +
               ' GROUP BY floor(lat / ' + num(deg) + '), floor(lon / ' + num(deg) + ')').then(function (t) {
      var la = col(t, 'la'), lo = col(t, 'lo'), c = col(t, 'c'), n = la.length, out = new Float32Array(n * 3), tot = 0;
      for (var i = 0; i < n; i++) { out[i * 3] = la[i]; out[i * 3 + 1] = lo[i]; out[i * 3 + 2] = c[i]; tot += c[i]; }
      return { mode: 'cells', n: n, total: tot, cellDeg: deg, stride: 3, data: out };
    });
  }
  function lineWhere(b) { return 'min_x <= ' + num(b.e) + ' AND max_x >= ' + num(b.w) + ' AND min_y <= ' + num(b.n) + ' AND max_y >= ' + num(b.s); }
  function dChords(b) {
    return sql('SELECT a_lat, a_lon, b_lat, b_lon, kv FROM lns WHERE ' + lineWhere(b) + ' ORDER BY kv DESC').then(function (t) {
      var a = col(t, 'a_lat'), c = col(t, 'a_lon'), d = col(t, 'b_lat'), e = col(t, 'b_lon'), k = col(t, 'kv'), n = a.length, out = new Float32Array(n * 5);
      for (var i = 0; i < n; i++) { out[i * 5] = a[i]; out[i * 5 + 1] = c[i]; out[i * 5 + 2] = d[i]; out[i * 5 + 3] = e[i]; out[i * 5 + 4] = k[i]; }
      return { mode: 'chords', n: n, stride: 5, data: out, note: 'end-to-end chords (simplified for height)' };
    });
  }
  function dGeoms(b, limit) {
    return sql('SELECT kv, geom, props, src, fidx FROM lns WHERE ' + lineWhere(b) + ' ORDER BY kv DESC LIMIT ' + (limit | 0)).then(rows);
  }
  function segsFromCoords(parts, kv, minM, out) {
    for (var p = 0; p < parts.length; p++) {
      var c = parts[p]; if (!c || c.length < 2) continue;
      var la = c[0][1], lo = c[0][0];
      for (var i = 1; i < c.length; i++) {
        var la2 = c[i][1], lo2 = c[i][0];
        if (i < c.length - 1 && minM && dist(la, lo, la2, lo2) < minM) continue;
        out.push(la, lo, la2, lo2, kv); la = la2; lo = lo2;
      }
    }
  }
  function geomParts(g) { g = typeof g === 'string' ? parse(g) : g; return !g ? [] : g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : []; }
  function dSimplified(b, minM) {
    return dGeoms(b, LINE_CAP).then(function (rs) {
      var out = []; rs.forEach(function (r) { segsFromCoords(geomParts(r.geom), r.kv, minM, out); });
      return { mode: 'simplified', n: out.length / 5, lines: rs.length, capped: rs.length >= LINE_CAP, stride: 5, data: new Float32Array(out), simplifyM: minM };
    });
  }
  function dRowsNear(kind, c, rM) {
    var b = boxAround(c.lat, c.lon, rM);
    return sql('SELECT src, dno, fidx, id, lat, lon, kv, props FROM pts WHERE kind = ' + kind + ' AND ' + bboxSQL(b, 'lat', 'lon') +
               ' ORDER BY (lat - ' + num(c.lat) + ') * (lat - ' + num(c.lat) + ') + (lon - ' + num(c.lon) + ') * (lon - ' + num(c.lon) + ') * ' +
               num(Math.pow(Math.cos(c.lat * Math.PI / 180), 2)) + ' LIMIT ' + ROW_CAP).then(function (t) {
      return rows(t).map(function (r) { return pointRow(kind, r, c); }).filter(function (r) { return r.d <= rM; });
    });
  }
  function pointRow(kind, r, c) {
    var p = parse(r.props), kv = r.kv == null || !isFinite(r.kv) ? null : +r.kv;
    var o = { kind: kind ? 'secondary' : 'substation', src: r.src, fidx: r.fidx, id: r.id || p.name || null, lat: +r.lat, lon: +r.lon, kv: kv,
              name: kind ? (p.name || r.id || null) : (p.name || null), operator: p.operator || null, voltage: p.voltage || null, credit: credit(r.src) };
    if (kind) { o.dno = r.dno || null; o.transformer_count = p.transformer_count != null ? p.transformer_count : null; o.type = p.type || null; }
    if (c) o.d = Math.round(dist(c.lat, c.lon, o.lat, o.lon));
    return o;
  }
  function dLineRowsNear(c, rM) {
    return dGeoms(boxAround(c.lat, c.lon, rM), ROW_CAP).then(function (rs) {
      return rs.map(function (r) { var p = parse(r.props); return { kind: 'line', src: r.src, fidx: r.fidx, kv: r.kv, name: p.name || null, operator: p.operator || null,
        voltage: p.voltage || null, parts: geomParts(r.geom).map(function (cs) { return cs.map(function (x) { return [x[1], x[0]]; }); }), credit: credit(r.src) }; });
    });
  }

  // ------------------------------------------------------------------ query parts: fallback (JS over typed arrays)
  function fPoints(F, b) {
    var out = []; for (var i = 0; i < F.n; i++) { var la = F.lat[i], lo = F.lon[i]; if (la >= b.s && la <= b.n && lo >= b.w && lo <= b.e) out.push(la, lo, F.kv[i]); }
    return { mode: 'points', n: out.length / 3, stride: 3, data: new Float32Array(out) };
  }
  function fCells(F, b, deg) {
    var m = new Map();
    for (var i = 0; i < F.n; i++) {
      var la = F.lat[i], lo = F.lon[i]; if (!(la >= b.s && la <= b.n && lo >= b.w && lo <= b.e)) continue;
      var k = Math.floor(la / deg) + ',' + Math.floor(lo / deg), c = m.get(k); if (!c) m.set(k, c = [0, 0, 0]); c[0] += la; c[1] += lo; c[2]++;
    }
    var out = new Float32Array(m.size * 3), j = 0, tot = 0;
    m.forEach(function (c) { out[j++] = c[0] / c[2]; out[j++] = c[1] / c[2]; out[j++] = c[2]; tot += c[2]; });
    return { mode: 'cells', n: m.size, total: tot, cellDeg: deg, stride: 3, data: out };
  }
  function fRowsNear(F, kind, c, rM) {
    var b = boxAround(c.lat, c.lon, rM), out = [];
    for (var i = 0; i < F.n && out.length < ROW_CAP; i++) {
      var la = F.lat[i], lo = F.lon[i]; if (!(la >= b.s && la <= b.n && lo >= b.w && lo <= b.e)) continue;
      var d = dist(c.lat, c.lon, la, lo); if (d > rM) continue;
      var m = F.meta(i), kv = isFinite(F.kv[i]) ? F.kv[i] : null;
      out.push({ kind: kind ? 'secondary' : 'substation', src: F.src, fidx: i, id: m.id || null, lat: la, lon: lo, kv: kv, name: m.name || m.id || null,
                 operator: m.operator || (kind ? 'UK Power Networks' : null), voltage: m.voltage || null, dno: m.dno || undefined,
                 transformer_count: m.transformer_count, d: Math.round(d), credit: kind ? credit('ukpn-secondary') : credit('ga-substations') });
    }
    return out.sort(function (a, b2) { return a.d - b2.d; });
  }
  function fLines(L, kv, b, mode, minM) {
    var out = [], ll = L.ll, ls = L.lines;
    for (var i = 0; i < ls.length; i++) {
      var Li = ls[i], s = Li.s, e = s + Li.n - 1, w = 180, ea = -180, so = 90, no = -90;
      for (var k = s; k <= e; k++) { var la = ll[k * 2], lo = ll[k * 2 + 1]; if (la < so) so = la; if (la > no) no = la; if (lo < w) w = lo; if (lo > ea) ea = lo; }
      if (!hits(b, { s: so, n: no, w: w, e: ea })) continue;
      if (mode === 'chords') { out.push(ll[s * 2], ll[s * 2 + 1], ll[e * 2], ll[e * 2 + 1], kv); continue; }
      var pla = ll[s * 2], plo = ll[s * 2 + 1];
      for (k = s + 1; k <= e; k++) { var a2 = ll[k * 2], o2 = ll[k * 2 + 1]; if (k < e && minM && dist(pla, plo, a2, o2) < minM) continue; out.push(pla, plo, a2, o2, kv); pla = a2; plo = o2; }
    }
    return { mode: mode, n: out.length / 5, stride: 5, data: new Float32Array(out) };
  }

  // ------------------------------------------------------------------ query
  function needed(kinds) {
    var want = { subs: kinds.indexOf('subs') >= 0, secondaries: kinds.indexOf('secondaries') >= 0, lines: kinds.indexOf('lines') >= 0 };
    return REGISTRY.filter(function (s) { return (s.kind === 'substation' && want.subs) || (s.kind === 'secondary' && want.secondaries) || (s.kind === 'line' && want.lines); });
  }
  function cacheKey(b, lod, o) {
    var g = lod >= 4 ? 0.25 : 0.01, r = function (x) { return Math.round(x / g); };
    return [lod, r(b.s), r(b.w), r(b.n), r(b.e), o.near ? Math.round(o.near.lat * 1e4) + ',' + Math.round(o.near.lon * 1e4) + ',' + (o.radiusM | 0) : '', o.kinds.join('')].join('|');
  }
  function fromCache(k) { for (var i = 0; i < S.cache.length; i++) if (S.cache[i].k === k) return S.cache[i].r; return null; }
  function toCache(k, r) { S.cache = S.cache.filter(function (x) { return x.k !== k; }); S.cache.unshift({ k: k, r: r }); if (S.cache.length > CACHE_N) S.cache.length = CACHE_N; }

  function query(bbox, lod, opts) {
    var t0 = now(), b, o = opts || {};
    try { b = normBox(bbox); } catch (e) { return Promise.reject(e); }
    lod = Math.max(0, Math.min(5, lod == null ? 3 : lod | 0));
    var T = TIERS[lod], kinds = (o.kinds || ['subs', 'secondaries', 'lines']).slice();
    var near = o.near && isFinite(o.near.lat) && isFinite(o.near.lon) ? { lat: +o.near.lat, lon: +o.near.lon } : (lod <= 1 ? { lat: (b.s + b.n) / 2, lon: (b.w + b.e) / 2 } : null);
    var rM = Math.max(50, Math.min(20000, +o.radiusM || NEAR_M));
    var key = cacheKey(b, lod, { near: near, radiusM: rM, kinds: kinds });
    S.queries++;
    var hit = fromCache(key); if (hit) { S.cacheHits++; return Promise.resolve(hit); }
    var res = { lod: lod, tier: T.name, bbox: b, backend: 'none', status: 'ok', subs: null, secondaries: null, lines: null, rows: null, unknown: [], ms: 0,
                honesty: 'Illustrative network model from public data; not live; not a connection study.' };
    if (isJumping() && S.engine !== 'ready' && !o.force) {   // never start anything mid-flight
      res.status = 'deferred'; res.unknown.push({ part: 'all', reason: 'deferred during a jump' }); return Promise.resolve(res);
    }
    var srcs = needed(kinds), used = {};
    // engine path (per source); a failed source or engine sends that part to the fallback
    var ready = srcs.map(function (s) {
      if (s.state === 'failed' && Date.now() - (s.failedAt || 0) < 60000) return Promise.resolve(false);
      return ingest(s).then(function () { return true; }, function () { return false; });
    });
    return Promise.all(ready).then(function (oks) {
      var ok = {}; srcs.forEach(function (s, i) { ok[s.kind] = (ok[s.kind] || false) || oks[i]; });
      var jobs = [];
      function part(name, kindOK, dFn, fFn) {
        jobs.push((kindOK ? dFn().then(function (v) { used.duckdb = 1; return v; }) : Promise.reject(Error('engine'))).catch(function (eD) {
          return fFn().then(function (v) { used.fallback = 1; return v; }, function (eF) {
            res.unknown.push({ part: name, reason: (kindOK ? String(eD && eD.message || eD) + '; ' : (S.error ? 'DuckDB: ' + S.error + '; ' : '')) + 'fallback: ' + String(eF && eF.message || eF) });
            return null;
          });
        }).then(function (v) { res[name] = v; }));
      }
      var cov = REGISTRY.filter(function (s) { return s.kind === 'secondary'; });
      if (kinds.indexOf('subs') >= 0 && T.subs === 'points')
        part('subs', ok.substation, function () { return dPoints(0, b); }, function () { return fbPoints('subs').then(function (F) { return fPoints(F, b); }); });
      if (kinds.indexOf('secondaries') >= 0 && T.sec !== 'rows') {
        var known = cov.filter(function (s) { return !s.coverage || hits(s.coverage, b); });
        if (!known.length) res.unknown.push({ part: 'secondaries', reason: 'no registered DNO source covers this area (registered: ' + cov.map(function (s) { return s.dno; }).join(', ') + ')' });
        else part('secondaries', ok.secondary,
          function () { return T.sec === 'cells' ? dCells(1, b, T.cellDeg) : dPoints(1, b); },
          function () { return fbPoints('secondaries').then(function (F) { return T.sec === 'cells' ? fCells(F, b, T.cellDeg) : fPoints(F, b); }); });
      }
      if (kinds.indexOf('lines') >= 0 && T.lines !== 'rows')
        part('lines', ok.line, function () { return T.lines === 'chords' ? dChords(b) : dSimplified(b, T.simplifyM); },
          function () { return Promise.all([fbLines(132), fbLines(66)]).then(function (Ls) {
            var a = fLines(Ls[0], 132, b, T.lines, T.simplifyM), c = fLines(Ls[1], 66, b, T.lines, T.simplifyM), d = new Float32Array(a.data.length + c.data.length);
            d.set(a.data); d.set(c.data, a.data.length); return { mode: T.lines, n: d.length / 5, stride: 5, data: d };
          }); });
      if (near) {
        res.rows = { near: near, radiusM: rM, subs: null, secondaries: null, lines: null };
        var rowPart = function (name, kindOK, dFn, fFn) {
          jobs.push((kindOK ? dFn().then(function (v) { used.duckdb = 1; return v; }) : Promise.reject(Error('engine'))).catch(function () {
            return fFn().then(function (v) { used.fallback = 1; return v; }, function (eF) { res.unknown.push({ part: 'rows.' + name, reason: String(eF && eF.message || eF) }); return null; });
          }).then(function (v) { res.rows[name] = v; }));
        };
        if (kinds.indexOf('subs') >= 0) rowPart('subs', ok.substation, function () { return dRowsNear(0, near, rM); }, function () { return fbPoints('subs').then(function (F) { return fRowsNear(F, 0, near, rM); }); });
        if (kinds.indexOf('secondaries') >= 0) {
          var nb = boxAround(near.lat, near.lon, rM);
          if (!cov.some(function (s) { return !s.coverage || hits(s.coverage, nb); })) res.unknown.push({ part: 'rows.secondaries', reason: 'no registered DNO source covers this area' });
          else rowPart('secondaries', ok.secondary, function () { return dRowsNear(1, near, rM); }, function () { return fbPoints('secondaries').then(function (F) { return fRowsNear(F, 1, near, rM); }); });
        }
        if (kinds.indexOf('lines') >= 0) rowPart('lines', ok.line, function () { return dLineRowsNear(near, rM); }, function () {
          return Promise.all([fbLines(132), fbLines(66)]).then(function (Ls) {
            var out = []; [[Ls[0], 132], [Ls[1], 66]].forEach(function (x) {
              var L = x[0], bb = boxAround(near.lat, near.lon, rM);
              L.lines.forEach(function (Li, i) {
                var pts = []; for (var k = Li.s; k < Li.s + Li.n; k++) pts.push([L.ll[k * 2], L.ll[k * 2 + 1]]);
                if (pts.some(function (p) { return p[0] >= bb.s && p[0] <= bb.n && p[1] >= bb.w && p[1] <= bb.e; }))
                  out.push({ kind: 'line', src: 'grid:' + x[1], fidx: i, kv: x[1], name: Li.name || null, operator: Li.op || null, voltage: Li.v || null, parts: [pts], credit: credit('ga-' + x[1] + 'kv') });
              });
            }); return out;
          });
        });
      }
      return Promise.all(jobs);
    }).then(function () {
      res.backend = used.duckdb && used.fallback ? 'mixed' : used.duckdb ? 'duckdb' : used.fallback ? 'fallback' : 'none';
      var parts = ['subs', 'secondaries', 'lines'].filter(function (k) { return kinds.indexOf(k) >= 0 && (TIERS[lod][k === 'subs' ? 'subs' : k === 'secondaries' ? 'sec' : 'lines'] !== 'rows'); });
      var missing = res.unknown.length;
      res.status = !missing ? 'ok' : (parts.every(function (k) { return res[k] == null; }) && (!res.rows || ['subs', 'secondaries', 'lines'].every(function (k) { return res.rows[k] == null; }))) ? 'unknown' : 'partial';
      res.sources = REGISTRY.filter(function (s) { return s.state === 'ready'; }).map(function (s) { return s.id; });
      res.ms = Math.round(now() - t0);
      if (res.status !== 'unknown') toCache(key, res);
      return res;
    });
  }

  // ------------------------------------------------------------------ navigation helpers (all ~5,800 substations nationwide)
  var GB = { s: 49.8, w: -8.7, n: 61.0, e: 1.9 };
  function substations() {
    if (S.allSubs) return S.allSubs;
    var src = srcById('ga-substations');
    S.allSubs = ingest(src).then(function () {
      return sql('SELECT fidx, id, lat, lon, kv, props FROM pts WHERE kind = 0 ORDER BY fidx').then(function (t) {
        return rows(t).map(function (r) { var p = parse(r.props); return { i: r.fidx, id: r.id || null, name: p.name || null, lat: +r.lat, lon: +r.lon, kv: r.kv == null || !isFinite(r.kv) ? null : +r.kv, operator: p.operator || null, voltage: p.voltage || null, src: 'ga-substations' }; });
      });
    }).catch(function () {
      return fbPoints('subs').then(function (F) { var out = []; for (var i = 0; i < F.n; i++) { var m = F.meta(i); out.push({ i: i, id: null, name: m.name, lat: F.lat[i], lon: F.lon[i], kv: isFinite(F.kv[i]) ? F.kv[i] : null, operator: m.operator, voltage: m.voltage, src: 'grid:subs' }); } return out; });
    });
    S.allSubs.catch(function () { S.allSubs = null; });
    return S.allSubs;
  }
  function nearest(lat, lon, o) {
    o = o || {}; var n = Math.max(1, Math.min(200, o.n || 10)), kind = o.kind === 'secondaries' ? 1 : 0, minKv = +o.minKv || 0;
    var src = kind ? srcById('ukpn-secondary') : srcById('ga-substations');
    return ingest(src).then(function () {
      return sql('SELECT src, dno, fidx, id, lat, lon, kv, props FROM pts WHERE kind = ' + kind + (minKv ? ' AND kv >= ' + num(minKv) : '') +
                 ' ORDER BY (lat - ' + num(lat) + ') * (lat - ' + num(lat) + ') + (lon - ' + num(lon) + ') * (lon - ' + num(lon) + ') * ' +
                 num(Math.pow(Math.cos(lat * Math.PI / 180), 2)) + ' LIMIT ' + n).then(function (t) { return rows(t).map(function (r) { return pointRow(kind, r, { lat: lat, lon: lon }); }); });
    }, function () {
      return fbPoints(kind ? 'secondaries' : 'subs').then(function (F) {
        var best = []; for (var i = 0; i < F.n; i++) { if (minKv && !(F.kv[i] >= minKv)) continue; best.push([dist(lat, lon, F.lat[i], F.lon[i]), i]); }
        best.sort(function (a, b) { return a[0] - b[0]; });
        return best.slice(0, n).map(function (x) { var m = F.meta(x[1]); return { kind: kind ? 'secondary' : 'substation', src: F.src, fidx: x[1], id: m.id || null, name: m.name || m.id || null, lat: F.lat[x[1]], lon: F.lon[x[1]], kv: isFinite(F.kv[x[1]]) ? F.kv[x[1]] : null, operator: m.operator || null, voltage: m.voltage || null, d: Math.round(x[0]) }; });
      });
    });
  }
  function search(text, o) {
    o = o || {}; var n = Math.max(1, Math.min(100, o.n || 20)), t = String(text || '').trim().toLowerCase();
    if (t.length < 2) return Promise.resolve([]);
    return substations().then(function (all) { return all.filter(function (s) { return s.name && s.name.toLowerCase().indexOf(t) >= 0; }).slice(0, n); });
  }

  // ------------------------------------------------------------------ registry API
  function register(src) {
    var s = src || {};
    ['id', 'kind', 'schema', 'urls', 'bytes', 'sha256', 'licence', 'attribution'].forEach(function (k) { if (s[k] == null) throw Error('parquet.register: ' + k + ' is required'); });
    if (!KINDS[s.kind]) throw Error('parquet.register: kind must be substation | line | secondary');
    if (!ADAPTERS[s.schema]) throw Error('parquet.register: unknown schema ' + s.schema);
    if (s.kind === 'secondary' && !s.dno) throw Error('parquet.register: a secondary source needs its dno');
    if (!/^[0-9a-f]{64}$/.test(s.sha256)) throw Error('parquet.register: sha256 must be 64 hex characters');
    if (!Array.isArray(s.urls) || !s.urls.length || !s.urls.every(function (u) { return /^https:\/\//.test(u) || /^(http:\/\/(localhost|127\.0\.0\.1)[:/])/.test(u); }))
      throw Error('parquet.register: urls must be https');
    if (srcById(s.id)) throw Error('parquet.register: ' + s.id + ' exists');
    s.state = 'idle'; REGISTRY.push(s); S.cache = []; offerOffline(s);
    if (P.credit && s.attribution) P.credit('parquet-' + s.id, s.attribution);
    return s.id;
  }
  function sources() {
    return REGISTRY.map(function (s) {
      return { id: s.id, kind: s.kind, dno: s.dno || null, kv: s.kv || null, schema: s.schema, url: s.urls[0], bytes: s.bytes, sha256: s.sha256, rows: s.rows,
               licence: s.licence, attribution: s.attribution, sourceUrl: s.sourceUrl || null, repo: s.repo || null, commit: s.commit || null,
               state: s.state, loadedRows: s.loadedRows == null ? null : s.loadedRows, ms: s.ms == null ? null : s.ms, from: s.from || null,
               error: s.error || null, coverage: s.coverage || null, backend: s.backend || null };
    });
  }

  // ------------------------------------------------------------------ offline pack
  var offered = {};
  function offerOffline(s) {
    if (!P.offlinePack || !P.offlinePack.add || offered[s.id]) return;
    offered[s.id] = 1; P.offlinePack.add({ group: 'parquet', url: s.urls[0], bytes: s.bytes });
  }

  // ------------------------------------------------------------------ the procedural cloud layer (draws query results)
  var L = { res: null, want: null, pendingKey: '', t: 0, lastQ: 0, drawn: { subs: 0, sec: 0, cells: 0, lines: 0 } };
  function viewBox(v) { return v.wide || v.bbox; }
  function needQuery(v) {
    var b = viewBox(v); if (!b) return null;
    var lod = v.lod | 0; if (lod <= 1) return null;   // close range: pilot-grid / pilot-ukpn own the detail
    var pad = function (x) { var dy = (x.n - x.s) * 0.25, dx = (x.e - x.w) * 0.25; return { s: x.s - dy, n: x.n + dy, w: x.w - dx, e: x.e + dx }; };
    var cur = L.res && L.res.lod === lod ? L.res.bbox : null;
    if (cur && b.s >= cur.s && b.n <= cur.n && b.w >= cur.w && b.e <= cur.e) return null;
    return { b: lod >= 5 ? GB : pad(b), lod: lod };
  }
  function layerOn(id, v) {   // would another layer draw this at this lod?
    var l = P.layer && P.layer(id); if (!l || l.visible === false) return false;
    return !(v.lod >= 4 && !l.wide && !l.coversGrid && !(l.maxLod >= v.lod));
  }
  var cloud = { id: 'parquet-cloud', title: 'Nationwide grid (Parquet): substations, UKPN secondaries, 132/66 kV', order: 47, visible: true, wide: true, maxLod: 5,
    credit: 'Substations, 132/66 kV: © OpenStreetMap contributors (ODbL) via GridAtlas · UKPN secondaries: UK Power Networks · 27 Nov 2025 · CC BY 4.0',
    draw: function (g, v, t) {
      var lod = v.lod | 0; L.drawn = { subs: 0, sec: 0, cells: 0, lines: 0 };
      if (lod <= 1 || !g) return;
      var nq = needQuery(v), tn = now();
      if (nq && !isJumping() && tn - L.lastQ > 350 && tn - S.bootAt > FIRST_QUERY_DELAY_MS) {
        var key = nq.lod + '|' + nq.b.s.toFixed(2) + nq.b.w.toFixed(2);
        if (key !== L.pendingKey) {
          L.pendingKey = key; L.lastQ = tn;
          query(nq.b, nq.lod, { kinds: ['subs', 'secondaries', 'lines'] }).then(function (r) { if (r.status !== 'deferred') L.res = r; L.pendingKey = ''; }, function () { L.pendingKey = ''; });
        }
      }
      var r = L.res; if (!r || Math.abs(r.lod - lod) > 1) return;
      var caps = P.budget && P.budget.caps ? P.budget.caps(v) : null, jump = isJumping();
      var cap = (CLOUD_CAP[Math.max(2, lod)] || [8000, 12000])[phone() ? 0 : 1];
      if (caps && caps.q >= 2) cap = Math.round(cap * (caps.q >= 3 ? 0.5 : 0.75));
      if (jump) cap = Math.min(cap, 3000);
      var alt0 = lod >= 4 ? 0 : null, w = v.w, h = v.h;
      // 132 / 66 kV: simplified lines from the shared segment pool, after 400 / 275 have taken theirs
      if (r.lines && r.lines.n && !(lod <= 3 && (layerOn('grid', v)) && P.layer('grid')._api && P.layer('grid')._api.on['132'])) {
        var Ld = r.lines.data, nL = r.lines.n, give = P.budget && P.budget.take ? P.budget.take('parquet-lines', jump ? 0 : nL) : Math.min(nL, 3000);
        g.lineWidth = lod >= 4 ? 0.8 : 1.1; g.globalAlpha = lod >= 4 ? 0.45 : 0.7;
        [132, 66].forEach(function (kv) {
          g.strokeStyle = COL[kv]; g.beginPath(); var k = 0;
          for (var i = 0; i < nL && L.drawn.lines < give; i++) {
            if (Ld[i * 5 + 4] !== kv) continue;
            var a = v.project(Ld[i * 5], Ld[i * 5 + 1], alt0), b2 = v.project(Ld[i * 5 + 2], Ld[i * 5 + 3], alt0); if (!a || !b2) continue;
            if ((a.x < 0 && b2.x < 0) || (a.y < 0 && b2.y < 0) || (a.x > w && b2.x > w) || (a.y > h && b2.y > h)) continue;
            g.moveTo(a.x, a.y); g.lineTo(b2.x, b2.y); k++; L.drawn.lines++;
          }
          if (k) g.stroke();
        });
      }
      // UKPN secondaries: dense regional cloud (points) or national density glow (cells)
      if (r.secondaries && !jump && !(lod <= 2 && layerOn('ukpn', v) && P.ukpn && P.ukpn.loaded && P.ukpn.loaded())) {
        var sd = r.secondaries.data, sn = r.secondaries.n;
        if (r.secondaries.mode === 'cells') {
          g.fillStyle = COL.sec;
          for (var c = 0; c < sn; c++) {
            var pc = v.project(sd[c * 3], sd[c * 3 + 1], 0); if (!pc || pc.x < -20 || pc.y < -20 || pc.x > w + 20 || pc.y > h + 20) continue;
            var cnt = sd[c * 3 + 2], rad = Math.min(7, 0.9 + Math.sqrt(cnt) * 0.22);
            g.globalAlpha = Math.min(0.85, 0.18 + cnt / 400); g.beginPath(); g.arc(pc.x, pc.y, rad, 0, 6.2832); g.fill(); L.drawn.cells++;
          }
        } else {
          var step = Math.max(1, Math.ceil(sn / cap)), sz = lod >= 4 ? 1.3 : 1.8; g.fillStyle = COL.sec; g.globalAlpha = lod >= 4 ? 0.55 : 0.75;
          for (var s2 = 0; s2 < sn; s2 += step) {
            var ps = v.project(sd[s2 * 3], sd[s2 * 3 + 1], alt0); if (!ps || ps.x < 0 || ps.y < 0 || ps.x > w || ps.y > h) continue;
            g.fillRect(ps.x - sz / 2, ps.y - sz / 2, sz, sz); L.drawn.sec++;
          }
        }
      }
      // substations: every one, nationwide (white, as GridAtlas SUBS), where pilot-grid's own layer does not draw them
      if (r.subs && !layerOn('grid-subs', v)) {
        var bd = r.subs.data, bn = r.subs.n, bstep = Math.max(1, Math.ceil(bn / cap)), bz = lod >= 4 ? 2 : 2.6;
        g.globalAlpha = 0.9;
        for (var j = 0; j < bn; j += bstep) {
          var pb = v.project(bd[j * 3], bd[j * 3 + 1], alt0); if (!pb || pb.x < 0 || pb.y < 0 || pb.x > w || pb.y > h) continue;
          var kvj = bd[j * 3 + 2]; g.fillStyle = kvj >= 400 ? '#9fc0ff' : kvj >= 275 ? '#ffb0b0' : COL.sub;
          g.fillRect(pb.x - bz / 2, pb.y - bz / 2, bz, bz); L.drawn.subs++;
        }
      }
      g.globalAlpha = 1;
    } };

  // ------------------------------------------------------------------ wire up
  S.bootAt = now();
  if (P.on) {
    P.on('ready', function () { S.ready = true; poke(); });
    P.on('frame', function () { if (S.ready && !S.painted) { S.painted = true; poke(); } });
    P.on('depart', function (info) { if (info && /hyper|jump|overview|navigate/.test(String(info.source || ''))) S.jump = true; });
    P.on('arrive', function () { S.jump = false; poke(); });
    P.on('steer:cancel', function () { S.jump = false; poke(); });
  }
  if (P.ready) P.ready(function () {
    S.ready = true; poke();
    REGISTRY.forEach(offerOffline);
  });
  if (P.addLayer) P.addLayer(cloud);

  P.parquet = {
    version: '1', TIERS: TIERS, CLOUD_CAP: CLOUD_CAP,
    query: query, substations: substations, nearest: nearest, search: search, register: register, sources: sources,
    ensure: function () { return engine().then(function () { return true; }); },
    status: function () {
      return { engine: S.engine, error: S.error || null, startedAt: S.startedAt, readyMs: S.readyAt && S.startedAt ? Math.round(S.readyAt - S.startedAt) : null,
               queries: S.queries, cacheHits: S.cacheHits, waiting: S.waiters.length, requests: S.requests.slice(), log: S.log.slice(-30),
               drawn: L.drawn, lastQuery: L.res ? { lod: L.res.lod, backend: L.res.backend, status: L.res.status, ms: L.res.ms } : null };
    },
    _test: { normBox: normBox, kvOf: kvOf, ADAPTERS: ADAPTERS, REGISTRY: REGISTRY, state: S, layer: cloud, reset: function () { S.cache = []; L.res = null; } }
  };
})();
