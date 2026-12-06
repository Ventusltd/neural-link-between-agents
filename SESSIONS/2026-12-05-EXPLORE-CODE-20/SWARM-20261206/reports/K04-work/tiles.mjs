// K04 helper: National Grid site tiles for points and ways, by the estate's own code, unchanged.
//   node tiles.mjs GRIDNAV_CORE_JS SITE_TILE_JS INPUT_JSON OUTPUT_JSON
// GRIDNAV_CORE_JS  cosmic tools/explore/theme/gridnav-core.js   (wgs84ToBng: Helmert, about 3.5 m from OSTN15)
// SITE_TILE_JS     ventus-grid-engine engine/site-tile.js       (tileOf, tilesForRoute: 2,048 m lattice, rule R5)
// INPUT_JSON       {"points": [[lat, lon], ...], "ways": [[[lat, lon], ...], ...]}
// OUTPUT_JSON      {"points": [[e, n], ...], "ways": [[e0, n0, e0, n0, ...], ...]}   tile corners a way touches
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import fs from 'node:fs';
const [corePath, tilePath, inPath, outPath] = process.argv.slice(2);
const core = createRequire(import.meta.url)(corePath);
const st = await import(pathToFileURL(tilePath).href);
const inp = JSON.parse(fs.readFileSync(inPath, 'utf8'));
const pts = inp.points.map(([lat, lon]) => { const b = core.wgs84ToBng(lat, lon); return [Math.round(b.e * 10) / 10, Math.round(b.n * 10) / 10]; });
const ways = inp.ways.map((w) => {
  const en = w.map(([lat, lon]) => { const b = core.wgs84ToBng(lat, lon); return [b.e, b.n]; });
  const out = [];
  for (const t of st.tilesForRoute(en)) out.push(t.e0, t.n0);
  return out;
});
fs.writeFileSync(outPath, JSON.stringify({ tile_m: st.TILE_M, core: core.version, points: pts, ways }));
