#!/usr/bin/env bash
# mkwt.sh <PKG-ID> [base-ref]
# Creates /tmp/vk/build/wt/<PKG-ID> on branch pkg/<PKG-ID> from the newest local tag base/<n>
# (falls back to origin/main if no base tag exists yet). Idempotent: an existing worktree is left alone.
set -eu
REPO=/home/claude/cosmic; B=/tmp/vk/build
PKG=${1:?usage: mkwt.sh <PKG-ID> [base-ref]}
newest_base() { git -C $REPO tag -l 'base/*' | sed 's#base/##' | grep -E '^[0-9]+$' | sort -n | tail -1 | sed 's#^#base/#'; }
BASE=${2:-$(newest_base)}; BASE=${BASE:-origin/main}
WT=$B/wt/$PKG
mkdir -p $B/wt $B/$PKG
if [ -e "$WT/.git" ]; then
  echo "exists: $WT ($(git -C $WT rev-parse --abbrev-ref HEAD) @ $(git -C $WT rev-parse --short HEAD))"
else
  ( flock 8
    if git -C $REPO show-ref --verify -q refs/heads/pkg/$PKG; then git -C $REPO worktree add -q "$WT" pkg/$PKG
    else git -C $REPO worktree add -q -b pkg/$PKG "$WT" "$BASE"; fi
  ) 8>$B/locks/git-worktree.lock
  echo "created: $WT branch pkg/$PKG from $BASE ($(git -C $WT rev-parse --short HEAD))"
fi
[ "${MKWT_QUIET:-0}" = 1 ] || cat <<R
Rules (full text: $B/RULES.md):
 - Commit locally on pkg/$PKG only. Never push; never touch main, hwy-integration, train/*.
 - Browser tests only via: $B/bin/brun.sh $PKG <cmd>   (own test file, -x, 3 runs budget)
 - Static checks: nice $B/bin/gate.sh A $WT
 - Before READY: rebase onto newest base/<n>; write $B/$PKG/READY; then $B/bin/enqueue.sh $PKG
R
