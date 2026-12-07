// V2-D: re-cut IG4's owner-approved dark view look reference for ONE ruled change (owner addendum 68, item 5).
// Only poses.<pose>.layers.darkfx is replaced, by the record of the fixed tree; everything else stays as IG4 measured it
// on live cosmic 05bac4e. Refuses unless: (1) the base tree's darkfx equals the reference's (the reference held on the
// base), (2) every other layer and every label is identical on the base and the fixed tree (the fix changed nothing
// else), (3) darkfx keeps the same colours and calls (only line segment counts change).
// Run: node recut_look.mjs <ig4-ref.json> <base-print.json> <fix-print.json> <fix-commit> <fix-theme-tree> <out.json>
import fs from 'node:fs';
const [REF, BASE, FIX, COMMIT, TREE, OUT] = process.argv.slice(2);
const ref = JSON.parse(fs.readFileSync(REF, 'utf8')), base = JSON.parse(fs.readFileSync(BASE, 'utf8')), fix = JSON.parse(fs.readFileSync(FIX, 'utf8'));
const S = JSON.stringify, die = m => { console.error('recut_look: REFUSED: ' + m); process.exit(1); };
const before = {}, after = {};
for (const [name, r] of Object.entries(ref.poses)) {
  const b = base.poses[name], f = fix.poses[name];
  if (!b || !f) die(`pose ${name} not measured`);
  if (!b.stable || !f.stable) die(`pose ${name} did not settle`);
  if (S(b.layers.darkfx) !== S(r.layers.darkfx)) die(`pose ${name}: the base's darkfx is not the reference's`);
  for (const L of new Set([...Object.keys(b.layers), ...Object.keys(f.layers)])) if (L !== 'darkfx' && S(b.layers[L]) !== S(f.layers[L])) die(`pose ${name}: layer ${L} changed with the fix`);
  if (S(b.labels) !== S(f.labels)) die(`pose ${name}: labels changed with the fix`);
  const kb = Object.keys(b.layers.darkfx), kf = Object.keys(f.layers.darkfx);
  if (S(kb) !== S(kf)) die(`pose ${name}: darkfx colours changed: ${S(kb)} -> ${S(kf)}`);
  for (const k of kb) if (b.layers.darkfx[k].calls !== f.layers.darkfx[k].calls) die(`pose ${name}: darkfx ${k} calls changed`);
  before[name] = Object.fromEntries(kb.map(k => [k, b.layers.darkfx[k].segs]));
  after[name] = Object.fromEntries(kb.map(k => [k, f.layers.darkfx[k].segs]));
}
const poses = {};
for (const [name, r] of Object.entries(ref.poses)) poses[name] = { ...r, layers: { ...r.layers, darkfx: fix.poses[name].layers.darkfx } };
const doc = {
  schema: ref.schema,
  owner: ref.owner + '. Re-recorded once under owner addendum 68, item 5 (09:28, 7 December 2026, verbatim "Don\'t connected unrelated paths"): the dark effects draw no straight line between line segments that do not touch',
  rulings: [
    { addendum: 61, what: 'the dark view navigator look the owner approved; the whole record measured on live cosmic 05bac4e (measured_on)' },
    { addendum: 68, item: 5, words: 'Don\'t connected unrelated paths', at: '2026-12-07T09:28Z',
      what: 'pilot-darkfx.js no longer joins separate segments with straight lines (D7\'s gap fix only; the colours stay, 66 kV keeps stroke:255,171,46). Only poses.*.layers.darkfx was re-measured, and in it only the line segment counts changed (the joining lines gone); every colour, call, other layer and label is as approved under addendum 61.',
      measured_on: { commit: COMMIT, theme_tree: TREE, harness: ref.measured_on.harness, by: 'V2-D, /tmp/vk/build/V2-D/scripts/recut_look.mjs' },
      darkfx_segments_before: before, darkfx_segments_after: after }
  ],
  measured_on: ref.measured_on,
  rule: ref.rule,
  look_layers: ref.look_layers,
  compare: ref.compare,
  poses
};
const extra = Object.keys(ref).filter(k => !(k in doc));
if (extra.length) die('reference fields not carried: ' + extra.join(', '));
fs.writeFileSync(OUT, JSON.stringify(doc, null, 1) + '\n');
console.log(`recut_look: wrote ${OUT}; darkfx segments before ${S(before)}; after ${S(after)}`);
