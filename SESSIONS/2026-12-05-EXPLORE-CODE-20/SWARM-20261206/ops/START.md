# Builder start note (coordinator, wave 1)
Your full instructions are your entry in /tmp/vk/scope/PACKAGES.json (match your WP id): read its "prompt", "files" and "deps", then /tmp/vk/scope/MASTER-SCOPE.md.
- Cosmic builders: WP08 creates worktrees (/tmp/vk/build/wt/<WP>) and /tmp/vk/build/bin/brun.sh; WP01 cuts tag base/1. If they don't exist yet, poll for up to 10 minutes. If still missing, create your own worktree from cosmic origin/main (git -C /home/claude/cosmic worktree add /tmp/vk/build/wt/<WP> -b pkg/<WP> origin/main) and run browser tests under `flock /tmp/vk/build/locks/browser.lock timeout 600 ...`.
- Only WP01 pushes to cosmic. GridAtlas work is draft PRs only; the owner merges. Never touch GridAtlas production (atlas/current.json, STATE.md) outside a draft PR.
- The machine has 2 cores: one browser suite at a time, your own test only.
- Binding owner rules: /tmp/vk/hwy/BRIEF.md (addenda 1-4). Honesty: illustrative public data, not live; unknown, never zero; no religious terms in new wording; no owner first name.
- Commit messages end with the attribution lines from your system reminder.
- Finish with /tmp/vk/build/<WP>/READY (files changed, test command, result) and a short final report.

## Neural first (owner rule, 2026-12-06 16:24; binding)
All work exists in the Neural Link repository before it is actioned on this machine. Read /home/claude/neural-link-between-agents/SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206/NEURAL-FIRST.md (two minutes).
- Your order and your run record (runs/<ID>.json) are there. The brief paths under /tmp are links into that clone.
- When you begin: python3 /tmp/vk/build/bin/neural.py note <ID> "one line: what you are doing and what is left".
- At each milestone: commit your branch, then another note.
- When done: write your report to a file, then python3 /tmp/vk/build/bin/neural.py finish <ID> --report <file> --wt <your worktree> --summary "<two sentences>" --lesson "<what the next agent should know>" (up to three lessons; use --status done for studies and tests, blocked or failed if so). Then hand back.
- Never git add or commit in the neural clone by hand; the tool writes under the lock. Everything there is public: no secrets, no personal data.
