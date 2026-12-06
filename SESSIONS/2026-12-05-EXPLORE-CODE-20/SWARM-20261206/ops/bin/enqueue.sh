#!/usr/bin/env bash
# enqueue.sh <PKG-ID> [note]  - append one line to /tmp/vk/build/QUEUE.tsv (append only, never edit).
# Columns: utc_time  pkg  branch  sha  base_tag  ready_file  note
# Refuses if READY is missing, the worktree is dirty, or the branch is not on the newest base/<n>.
set -eu
B=/tmp/vk/build; REPO=/home/claude/cosmic
PKG=${1:?usage: enqueue.sh <PKG-ID> [note]}; NOTE=${2:-}
READY=$B/$PKG/READY; WT=$B/wt/$PKG
[ -s "$READY" ] || { echo "enqueue: REFUSED - write $READY first (branch sha, files changed, test command, result, hunks wanted)" >&2; exit 1; }
BR=-; SHA=-; BASE=-
if [ -e "$WT/.git" ]; then
  [ -z "$(git -C "$WT" status --porcelain --untracked-files=no)" ] || { echo "enqueue: REFUSED - $WT has uncommitted tracked changes" >&2; exit 1; }
  BR=$(git -C "$WT" rev-parse --abbrev-ref HEAD); SHA=$(git -C "$WT" rev-parse --short HEAD)
  BASE=$(git -C $REPO tag -l 'base/*' | sed 's#base/##' | grep -E '^[0-9]+$' | sort -n | tail -1 | sed 's#^#base/#')
  if [ -n "$BASE" ] && ! git -C "$WT" merge-base --is-ancestor "$BASE" HEAD; then
    [ "${ENQUEUE_ALLOW_OLD_BASE:-0}" = 1 ] || { echo "enqueue: REFUSED - $BR is not rebased on $BASE (git -C $WT rebase $BASE)" >&2; exit 1; }
  fi
fi
NOTE=$(printf %s "$NOTE" | tr '\t\n' '  ')
( flock 7; printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$PKG" "$BR" "$SHA" "${BASE:--}" "$READY" "$NOTE" >> $B/QUEUE.tsv ) 7>$B/locks/queue.lock
echo "enqueued: $PKG $BR $SHA on ${BASE:--}"; tail -1 $B/QUEUE.tsv
