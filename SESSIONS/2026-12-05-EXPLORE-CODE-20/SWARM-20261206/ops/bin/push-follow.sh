#!/bin/bash
# push-follow.sh: see push2proof.py (L02, CICD-18). Usage: push-follow.sh <sha> [options]
exec python3 /home/claude/neural-link-between-agents/SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206/ops/bin/push2proof.py follow "$@"
