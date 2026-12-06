#!/usr/bin/env bash
# A7: assemble the trees the headless checks and the frame-time run compare (scratch, never committed).
#   before    base/3 (train 3 as pushed; A7_BASE=<ref> for another)
#   b11alone  base/3 + pkg/B11's pilot-zoomout.js + B11's pilot-grid hunk + A7's lines diff on top of it (budget without the law)
#   after     pkg/A7's tree (the law) + the same + A7's marker, label, beacon and secondaries hunks
set -e; T=/tmp/vk/build/A7/themes; H=/tmp/vk/build/A7/HUNKS; cd /tmp/vk/build/wt/A7
rm -rf $T; mkdir -p $T/before $T/b11alone $T/after/tools/explore
git archive ${A7_BASE:-base/3} tools/explore/theme | tar -x -C $T/before
git archive ${A7_BASE:-base/3} tools/explore/theme | tar -x -C $T/b11alone
git -C /home/claude/cosmic show pkg/B11:tools/explore/theme/pilot-zoomout.js > $T/b11alone/tools/explore/theme/pilot-zoomout.js
(cd $T/b11alone && patch -s -p1 --no-backup-if-mismatch < /tmp/vk/build/B11/HUNKS/pilot-grid.js.diff && patch -s -p1 --no-backup-if-mismatch < $H/pilot-grid.js-lines-on-B11.diff)
git archive HEAD tools/explore/theme | tar -x -C $T/after
cp $T/b11alone/tools/explore/theme/pilot-zoomout.js $T/after/tools/explore/theme/pilot-zoomout.js
(cd $T/after && for d in /tmp/vk/build/B11/HUNKS/pilot-grid.js.diff $H/pilot-grid.js-lines-on-B11.diff $H/pilot-grid.js-markers.diff ${A7_LABELS:+$H/pilot-grid.js-labels.diff} $H/pilot-lines3d.js.diff $H/pilot-ukpn.js.diff $H/LICENSE-MANIFEST.md.diff; do patch -s -p1 --no-backup-if-mismatch < $d; done)
for d in before b11alone after; do for f in pilot-grid.js pilot-zoomout.js pilot-budget.js pilot-lines3d.js pilot-ukpn.js; do node --check $T/$d/tools/explore/theme/$f; done; done
echo "themes ready under $T (after: pkg/A7 $(git rev-parse --short HEAD)${A7_LABELS:+ with the label hunk})"
