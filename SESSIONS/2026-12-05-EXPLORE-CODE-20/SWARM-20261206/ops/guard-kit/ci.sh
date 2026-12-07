#!/usr/bin/env bash
# Drone View CI (lane L01): every check that needs no browser, in one command, in under two minutes.
#
#     tools/explore/theme/ci.sh [TREE]       TREE: a cosmic tree (default: the tree this file lives in)
#     tools/explore/theme/ci.sh --self-test  proves the no-browser tripwire trips (and stays quiet when it should)
#
# Runs, in parallel where the cores allow: a syntax pass on every script, B10's release gate (pilot_gate.sh: the
# static suites, the navigate core, the shared pins), A8's owner rules that run in node, A2's headless harness file
# by file, the navigation journeys under headless/journeys/ and the reviewers' checks under headless/reviews/, A7's
# four-view lines check, and CVAA's vaccines at a pinned commit (ci_cvaa.sh, beside the rest; its own block and last line).
# Prints one line per failure (job | test | file:line | owning lane | what), then the expected failures (a check
# whose package has not landed) apart. Exit 0 only when nothing is broken; 1 red; 2 could not run.
#
# Environment: QA_STRICT=1 (expected failures fail: the go or no-go run before testers), CI_JOBS (parallel jobs,
# default the core count), CI_ONLY=gate,rules (a subset), CI_OUT (log folder), CI_JOURNEYS=dir:dir (more journeys),
# CI_A8_REF (default pkg/A8), CI_A2_DIR, CI_A7_TEST, CI_A7_THEMES, CI_RUNS_INDEX (owners), CI_LOCK=0 (skip the queue),
# CI_LOCK_WAIT (seconds to wait for the queue, default 3600), CI_PRIORITY (1 gate, 2 candidate, 3 READY, 4 default), CI_CVAA=0 (leave CVAA's vaccines out), CI_CVAA_SHA (the pin).
# The caller's PYTEST_ADDOPTS and HEADLESS_STRICT are ignored (brun.sh exports -x; the sweep must run whole), and A2's
# harness runs with HEADLESS_NOSKIP=1 (a skip is not a pass). headless/reviews/*.mjs run like the journeys.
# Needs: node, python3 with pytest, git. No browser, no Playwright, no network.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PYTHON:-python3}"

# One ci.sh at a time on the build machine (2 cores; at 20:35Z six lanes' runs at once took 3 to 5 minutes each,
# where one alone takes well under two): wait for the lock, then run on both cores. CI_LOCK=0 skips the queue.
# The lock is a flock on fd 9, so a killed run frees it. The wait has a limit, CI_LOCK_WAIT seconds (default 3600;
# 0 = do not wait): past it ci.sh says so and exits 2, could not run, never a pass (a pre-push hook must not hang).
# The holder file names the run that holds the lock and is emptied when that run ends (V4 review, finding 9).
# --trial takes the lock once for the whole trial, never per step, so nothing deadlocks.
# Priority (coordinator, 23:16Z): CI_PRIORITY=1 the release gate (Z1), 2 the train candidate's head (I3), 3 a package on
# its way to READY, 4 everyone else (the default). Each waiter writes a ticket <priority>.<nanoseconds>.<pid> in
# ci.lock.wait/; only the first live ticket (lowest priority number, then the earliest) may take the lock, so within
# one priority it is first come, first served. Nothing skips the lock: a ticket only decides who tries next. A ticket
# whose process is gone is removed by the next waiter. A ci.sh older than 23:2xZ waits on the lock without a ticket.
LOCKF="${CI_LOCK_FILE:-/tmp/vk/build/locks/ci.lock}"
CI_TICKET=""
ci_lock() {   # $1: what this run checks (for the holder file)
  [ "${CI_LOCK:-1}" != 0 ] && [ -d "$(dirname "$LOCKF")" ] && command -v flock >/dev/null || return 0
  local prio="${CI_PRIORITY:-4}" wait="${CI_LOCK_WAIT:-3600}" qd="$LOCKF.wait" t0 holder best f said=""
  case "$prio" in 1|2|3|4) ;; *) echo "ci.sh: CI_PRIORITY must be 1, 2, 3 or 4 (got '$prio')"; return 1;; esac
  exec 9>>"$LOCKF"
  mkdir -p "$qd" 2>/dev/null
  CI_TICKET="$qd/$prio.$(date +%s%N).$$"; : > "$CI_TICKET"
  trap 'ci_unlock' EXIT; trap 'exit 143' TERM; trap 'exit 130' INT; trap 'exit 129' HUP
  t0=$(date +%s)
  while :; do
    best=""
    for f in $(ls "$qd" 2>/dev/null | sort); do
      kill -0 "${f##*.}" 2>/dev/null || { rm -f "$qd/$f"; continue; }
      best="$f"; break
    done
    if [ "$best" = "${CI_TICKET##*/}" ] && flock -n 9; then break; fi
    if [ -z "$said" ]; then
      holder="$(cat "$LOCKF.holder" 2>/dev/null)"
      case "$holder" in [0-9]*) kill -0 "${holder%% *}" 2>/dev/null || holder="$holder (that ci.sh has ended; its python may still be finishing)";; esac
      echo "ci.sh: waiting up to ${wait} s for $LOCKF at priority $prio, $(ls "$qd" 2>/dev/null | sort | grep -n -x -F "${CI_TICKET##*/}" | cut -d: -f1) in the queue (running: ${holder:-unknown})"
      said=1
    fi
    if [ $(( $(date +%s) - t0 )) -ge "$wait" ]; then
      echo "ci.sh: COULD NOT RUN: waited ${wait} s for $LOCKF and it is still held ($(cat "$LOCKF.holder" 2>/dev/null)); set CI_LOCK_WAIT to wait longer. Never a pass."
      return 1
    fi
    sleep 2
  done
  rm -f "$CI_TICKET"; CI_TICKET=""
  echo "$$ $(date -u +%H:%M:%SZ) p$prio $1" > "$LOCKF.holder"
}
ci_unlock() {   # remove this run's ticket; empty the holder file, only if it still names this run
  [ -n "${CI_TICKET:-}" ] && rm -f "$CI_TICKET"
  [ -n "${LOCKF:-}" ] && [ -f "$LOCKF.holder" ] && [ "$(cut -d' ' -f1 "$LOCKF.holder" 2>/dev/null)" = "$$" ] && : > "$LOCKF.holder"
  return 0
}

if [ "${1:-}" = "--self-test" ]; then
  # Three drills on a tiny job set: a process named like a browser must turn the run red and be named; a browser
  # asked for on PATH must turn it red; an ordinary process under the same watch must not.
  fail=0; T="$(mktemp -d)"
  tree="${2:-$(cd "$HERE/../../.." && pwd)}"
  for d in proc path none; do
    CI_ONLY=drill CI_TRIPWIRE_DRILL=$d CI_OUT="$T/$d" "$PY" -I "$HERE/ci_lib.py" "$tree" > "$T/$d.out" 2>&1; rc=$?
    if [ "$d" = none ]; then
      if [ $rc -eq 0 ] && grep -q 'no browser process seen' "$T/$d.out"; then echo "ok   drill $d: an ordinary process leaves the run green"
      else echo "FAIL drill $d: expected green, rc $rc"; sed 's/^/     /' "$T/$d.out"; fail=1; fi
    else
      if [ $rc -eq 1 ] && grep -q '^BROKEN  no-browser' "$T/$d.out" && grep -q 'A BROWSER WAS STARTED' "$T/$d.out"; then
        echo "ok   drill $d: $(grep -m1 '^BROKEN  no-browser' "$T/$d.out" | cut -d'|' -f5- | cut -c1-120)"
      else echo "FAIL drill $d: expected red naming the browser, rc $rc"; sed 's/^/     /' "$T/$d.out"; fail=1; fi
    fi
  done
  # and the killed fake must be gone
  if pgrep -f "$T/proc/chrome-headless-shell" >/dev/null 2>&1; then echo "FAIL the fake browser outlived the run"; fail=1; else echo "ok   the fake browser was killed"; fi
  rm -rf "$T"
  [ $fail -eq 0 ] && echo "ci.sh self-test: PASS" || echo "ci.sh self-test: FAIL"
  exit $fail
fi

if [ "${1:-}" = "--trial" ]; then
  # Trial merges, to forecast and to bisect: ci.sh --trial <head> <branch> [<branch> ...]
  # A throwaway detached worktree at <head>; each branch is merged in turn (no branch or ref is moved, nothing pushed)
  # and the jobs run after each merge (CI_ONLY narrows them). A merge that conflicts is aborted and skipped.
  # One line per step: what came in, the merged tree's sha, the verdict, and the broken checks new at that step.
  shift; head="${1:?usage: ci.sh --trial <head> <branch> ...}"; shift
  repo="${CI_REPO:-$(git -C "$HERE" rev-parse --show-toplevel)}"
  ci_lock "--trial $head $*" || exit 2
  T="$(mktemp -d)"; W="$T/tree"; LOGS="${CI_OUT:-$T/logs}"; mkdir -p "$LOGS"
  git -C "$repo" worktree add --detach -q "$W" "$head" || { echo "ci.sh --trial: cannot check out $head"; exit 2; }
  trap 'git -C "$repo" worktree remove --force "$W" 2>/dev/null; rm -rf "$T"; ci_unlock' EXIT
  trap 'exit 143' TERM; trap 'exit 130' INT; trap 'exit 129' HUP
  M() { git -C "$W" -c user.name="ci.sh trial" -c user.email=ci-trial@localhost "$@"; }
  prev=/dev/null; worst=0; step=0
  printf '%-4s %-28s %-9s %-8s %s\n' step "merged" sha result "broken new at this step"
  run_step() {   # $1 step, $2 label
    local sha rc new
    sha=$(git -C "$W" rev-parse --short HEAD)
    CI_OUT="$LOGS/step-$1" "$PY" -I "$HERE/ci_lib.py" "$W" > "$LOGS/step-$1.out" 2>&1; rc=$?
    grep '^BROKEN' "$LOGS/step-$1.out" | cut -d'|' -f1-3 | sort > "$LOGS/step-$1.broken"
    new=$(comm -13 "$prev" "$LOGS/step-$1.broken" | sed 's/^BROKEN  //' | cut -c1-140 | tr '\n' ';')
    printf '%-4s %-28s %-9s %-8s %s\n' "$1" "$2" "$sha" "$([ $rc -eq 0 ] && echo GREEN || echo RED)" "${new:--}"
    [ $rc -eq 0 ] || worst=1; prev="$LOGS/step-$1.broken"
  }
  run_step 0 "(head) $head"
  for b in "$@"; do
    step=$((step + 1))
    if ! M merge --no-ff --no-edit -q "$b" >"$LOGS/merge-$step.log" 2>&1; then
      M merge --abort >/dev/null 2>&1
      printf '%-4s %-28s %-9s %-8s %s\n' $step "$b" - CONFLICT "$(grep -m3 CONFLICT "$LOGS/merge-$step.log" | sed 's/.*in //' | tr '\n' ' ')"
      worst=1; continue
    fi
    run_step $step "$b"
  done
  echo "ci.sh --trial: head $head, $step steps; logs ${CI_OUT:-(removed; set CI_OUT to keep them)}"
  exit $worst
fi

command -v node >/dev/null || { echo "ci.sh: node is not installed"; exit 2; }
"$PY" -c 'import pytest' 2>/dev/null || { echo "ci.sh: $PY has no pytest (pip install pytest)"; exit 2; }
ci_lock "${1:-$(cd "$HERE/../../.." && pwd)}" || exit 2
# CVAA vaccines (C1, order VACCINE-5): the swarm's own diseases as checks, run against the tree under test from CVAA at
# a pinned commit, beside the jobs above (ci_cvaa.sh says how; ci_cvaa_baseline.tsv says what may fire for now).
# CI_CVAA=0 leaves it out, and the last line says so. The exit code is the worse of the two: red over could-not-run.
CVAA_TREE="${1:-$(cd "$HERE/../../.." && pwd)}"; cvaa_pid=""; CVAA_LOG=""
if [ "${CI_CVAA:-1}" != 0 ] && [ -f "$HERE/ci_cvaa.sh" ]; then
  CVAA_LOG="$(mktemp)"; bash "$HERE/ci_cvaa.sh" "$CVAA_TREE" > "$CVAA_LOG" 2>&1 9>&- & cvaa_pid=$!
fi
trap 'ci_unlock; [ -n "$cvaa_pid" ] && kill "$cvaa_pid" 2>/dev/null; [ -n "$CVAA_LOG" ] && rm -f "$CVAA_LOG"' EXIT
trap 'exit 143' TERM; trap 'exit 130' INT; trap 'exit 129' HUP
"$PY" -I "$HERE/ci_lib.py" "$@"; rc=$?
if [ -n "$cvaa_pid" ]; then
  wait "$cvaa_pid"; crc=$?; cvaa_pid=""; cat "$CVAA_LOG"; rm -f "$CVAA_LOG"; CVAA_LOG=""
else
  crc=0; echo "cvaa: NOT RUN ($([ "${CI_CVAA:-1}" = 0 ] && echo 'CI_CVAA=0' || echo "no $HERE/ci_cvaa.sh")); never counted as a pass"
fi
if [ $rc -eq 1 ] || [ $crc -eq 1 ]; then final=1; elif [ $rc -ne 0 ] || [ $crc -ne 0 ]; then final=2; else final=0; fi
echo "ci.sh with cvaa: $([ $final -eq 0 ] && echo GREEN || { [ $final -eq 1 ] && echo RED || echo 'COULD NOT RUN'; })  (jobs rc $rc, cvaa rc $crc)"
exit $final
