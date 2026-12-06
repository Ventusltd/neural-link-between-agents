#!/bin/bash
# push-back.sh: see push2proof.py (L02, CICD-18). Usage: push-back.sh [--train ID] [--keep]
exec python3 /home/claude/neural-link-between-agents/SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206/ops/bin/push2proof.py back "$@"
