# Builder start note (coordinator, wave 1)
Your full instructions are your entry in /tmp/vk/scope/PACKAGES.json (match your WP id): read its "prompt", "files" and "deps", then /tmp/vk/scope/MASTER-SCOPE.md.
- Cosmic builders: WP08 creates worktrees (/tmp/vk/build/wt/<WP>) and /tmp/vk/build/bin/brun.sh; WP01 cuts tag base/1. If they don't exist yet, poll for up to 10 minutes. If still missing, create your own worktree from cosmic origin/main (git -C /home/claude/cosmic worktree add /tmp/vk/build/wt/<WP> -b pkg/<WP> origin/main) and run browser tests under `flock /tmp/vk/build/locks/browser.lock timeout 600 ...`.
- Only WP01 pushes to cosmic. GridAtlas work is draft PRs only; the owner merges. Never touch GridAtlas production (atlas/current.json, STATE.md) outside a draft PR.
- The machine has 2 cores: one browser suite at a time, your own test only.
- Binding owner rules: /tmp/vk/hwy/BRIEF.md (addenda 1-4). Honesty: illustrative public data, not live; unknown, never zero; no religious terms in new wording; no owner first name.
- Commit messages end with the attribution lines from your system reminder.
- Finish with /tmp/vk/build/<WP>/READY (files changed, test command, result) and a short final report.
