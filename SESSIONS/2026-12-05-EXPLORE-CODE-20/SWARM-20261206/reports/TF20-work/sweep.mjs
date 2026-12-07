// TF20 honesty sweep on A2's headless harness: every card, panel, toast, label and attribute text at Thorpe Marsh,
// Cleve Hill, Abham and the whole country, checked for unknown shown as 0, missing "not live" / estimate labels, and
// reward or praise wording (PO1's patterns). Run: PILOT_THEME=<tree>/tools/explore/theme node sweep.mjs <label>
import fs from 'node:fs';
const HL = process.env.PILOT_HEADLESS || '/tmp/vk/build/A2/headless';
const { openPage } = await import(HL + '/pilot-headless.mjs');
const LABEL = process.argv[2] || 'tree';
const SITES = [
  { key: 'thorpe', name: 'Thorpe Marsh Substation', lat: 53.5755438, lon: -1.0894264 },
  { key: 'cleve', name: 'Cleve Hill 400kV Substation', lat: 51.3381981, lon: 0.9404896 },
  { key: 'abham', name: 'Abham Substation', lat: 50.4716794, lon: -3.7303549 }];
const HEIGHTS = [2500, 500, 233, 100, 40];
const page = openPage({ mirror: '/home/claude/gridatlas', storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: true, subs: true } } });
page.run(4000);
const texts = [];   // { where, text }
function grab(where) {
  const t = page.eval(() => {
    var out = [document.body.textContent.replace(/\s+/g, ' ')];
    document.querySelectorAll('[aria-label],[title],[placeholder],[alt]').forEach(function (e) {
      ['aria-label', 'title', 'placeholder', 'alt'].forEach(function (a) { var v = e.getAttribute(a); if (v) out.push(v); }); });
    return out;
  });
  t.forEach(x => texts.push({ where, text: x }));
  const sh = page.shot();
  sh.texts().forEach(c => { if (c.text) texts.push({ where: where + ' [canvas ' + (c.layer || '?') + ']', text: String(c.text) }); });
  return sh;
}
function panels(where) {
  const ps = page.eval(() => PILOT.panels ? PILOT.panels().map(p => p.name) : []);
  for (const n of ps) { try { page.eval(n => PILOT.openPanel(n), n); page.run(300); grab(where + ' panel ' + n); } catch (e) { texts.push({ where: where + ' panel ' + n, text: 'PANEL ERROR ' + e.message }); } }
  try { page.eval(() => PILOT.openPanel && PILOT.openPanel(null)); } catch (e) {}
  return ps;
}
const report = { label: LABEL, panels: [], cards: {}, drew: {} };
grab('rest');
report.panels = panels('rest');
for (const s of SITES) {
  for (const h of HEIGHTS) {
    page.pose({ lat: s.lat - (h > 300 ? 0.004 : 0.001), lon: s.lon, agl: h, pitch: h > 300 ? -1.2 : -0.6 });
    page.run(2500);
    const sh = grab(`${s.key}@${h}`);
    report.drew[`${s.key}@${h}`] = Object.keys(sh.byLayer ? sh.byLayer() : {});
    const p = page.project(s.lat, s.lon);
    if (p && p.inside) {
      page.tap(p.x, p.y); page.run(800);
      const card = page.eval(() => { var c = document.getElementById('card'); return c ? c.textContent.replace(/\s+/g, ' ') : ''; });
      report.cards[`${s.key}@${h}`] = card.slice(0, 600);
      texts.push({ where: `${s.key}@${h} card`, text: card });
    }
  }
  panels(s.key);
}
try { page.eval(() => { if (PILOT.overview) PILOT.overview(); return 1; }); page.run(8000); grab('country'); panels('country');
  const sh = page.shot(); report.drew.country = Object.keys(sh.byLayer ? sh.byLayer() : {});
  // tap the three largest drawn labels' areas: the middle of the screen and a few points
  for (const [x, y] of [[195, 422], [150, 300], [250, 600], [200, 700]]) { page.tap(x, y); page.run(800);
    const card = page.eval(() => { var c = document.getElementById('card'); return c ? c.textContent.replace(/\s+/g, ' ') : ''; });
    texts.push({ where: `country tap ${x},${y} card`, text: card }); report.cards[`country ${x},${y}`] = card.slice(0, 400); }
} catch (e) { texts.push({ where: 'country', text: 'OVERVIEW ERROR ' + e.message }); }

// ---- checks
const uniq = new Map(); texts.forEach(t => { if (!uniq.has(t.text)) uniq.set(t.text, t.where); });
const ZERO = /(^|[^\d.,\w])0(\.0+)?\s?(MW|MWp|MWh|kV|GW|acres?|ha|km²)\b/g;
const JUNK = /\b(NaN|undefined|null|Infinity)\b/g;
const ZERO_M = /(GROUND|ground|above ground|above sea level|elevation|height)[^.·]{0,20}\b0 m\b/g;
const src = fs.readFileSync('/tmp/vk/build/TF20/po1_reward.py', 'utf8');
const pats = [...src.matchAll(/\(r'(.+?)', '([^']+)'\)/g)].map(m => [m[1], m[2]]);   // single-line patterns only
const praise = /\b(well done|great job|good job|nice work|nice one|awesome|amazing|congratulations|congrats|you did it|keep it up|keep going|bravo|hooray|nailed it|badge|streak|points earned|unlocked|achievement|leaderboard|come back tomorrow|days in a row|reward)/gi;
const found = { zero: [], junk: [], zeroGround: [], praise: [] };
for (const [text, where] of uniq) {
  for (const [k, rx] of [['zero', ZERO], ['junk', JUNK], ['zeroGround', ZERO_M], ['praise', praise]]) {
    for (const m of text.matchAll(rx)) { const i = m.index; found[k].push(`${where}: …${text.slice(Math.max(0, i - 70), i + 50)}…`); }
  }
}
const all = [...uniq.keys()].join(' \n ');
report.notLive = /not live/i.test(all); report.notLiveAtRest = texts.filter(t => t.where === 'rest').some(t => /not live/i.test(t.text));
report.connStudy = /not a connection study/i.test(all); report.connStudyAtRest = texts.filter(t => t.where === 'rest').some(t => /not a connection study/i.test(t.text));
report.estimated = /estimat/i.test(all);
report.pylonsDrawn = Object.entries(report.drew).filter(([k, v]) => v.some(l => /pylon/i.test(l))).map(([k]) => k);
report.pylonTextsEstimated = texts.filter(t => /pylon/i.test(t.text)).every(t => /estimat/i.test(t.text));
report.pylonTextsWithoutEstimate = [...new Set(texts.filter(t => /pylon/i.test(t.text) && !/estimat/i.test(t.text)).map(t => t.where + ': ' + t.text.slice(0, 160)))].slice(0, 20);
report.found = Object.fromEntries(Object.entries(found).map(([k, v]) => [k, [...new Set(v)].slice(0, 60)]));
report.counts = Object.fromEntries(Object.entries(found).map(([k, v]) => [k, new Set(v).size]));
report.errors = page.errors().slice(0, 10).map(e => e.message || String(e));
report.nTexts = uniq.size;
fs.writeFileSync(`/tmp/vk/build/TF20/probe/sweep-${LABEL}.json`, JSON.stringify(report, null, 1));
fs.writeFileSync(`/tmp/vk/build/TF20/probe/texts-${LABEL}.txt`, [...uniq].map(([t, w]) => `## ${w}\n${t}`).join('\n'));
console.log(LABEL, JSON.stringify({ counts: report.counts, notLive: report.notLive, notLiveAtRest: report.notLiveAtRest, connStudy: report.connStudy, connStudyAtRest: report.connStudyAtRest, pylonsDrawn: report.pylonsDrawn.length, pylonTextsWithoutEstimate: report.pylonTextsWithoutEstimate.length, errors: report.errors.length, nTexts: report.nTexts }));
