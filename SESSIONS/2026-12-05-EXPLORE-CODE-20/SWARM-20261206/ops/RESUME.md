# Resume note (2026-12-06 about 16:25): the session server restarted and stopped every agent mid-work.
1. You are resumed from your saved transcript; your last steps may be missing. Check your worktree (git status, git log), /tmp/vk/build/<ID>/ and any READY or HUNKS before redoing anything.
2. Background test runs through brun.sh may still be running or may have finished: check with pgrep and the logs in /tmp/vk/build/<ID>/runs/ before starting one again. Never run two browser suites.
3. origin/main is still dd15421 (live). Stage 2 is NOT pushed. Tag base/1 = 1c84d43 is local.
4. New binding owner rules since you started are at the end of /tmp/vk/scope/BRIEF.md: addenda 5 to 11. Read them now. Short form: (5) no overhead/underground claims, towers only where mapped, all GRID off means nothing drawn; (6,7,8) Street is gone, Map is CARTO only as GridAtlas, chrome always dark, GridAtlas is the colour reference, SAT as in the owner's screenshot is the confirmed default; (9) it must feel like a helicopter doing grid work; (10) over 50 miles by haversine: climb, supersonic cruise, descend to hover; (11) first person, "I am the drone".
5. Messages sent to you just before the restart may not have arrived; any coordinator instruction for you is repeated in the message that resumed you.
6. Finish to READY and SendMessage "main" a short summary. Keep working in small committed steps so a further restart loses little.

## Neural first (owner rule, 2026-12-06 16:24; binding)
All work exists in the Neural Link repository before it is actioned on this machine. Read /home/claude/neural-link-between-agents/SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206/NEURAL-FIRST.md (two minutes).
- Your order and your run record (runs/<ID>.json) are there. The brief paths under /tmp are links into that clone.
- When you begin: python3 /tmp/vk/build/bin/neural.py note <ID> "one line: what you are doing and what is left".
- At each milestone: commit your branch, then another note.
- When done: write your report to a file, then python3 /tmp/vk/build/bin/neural.py finish <ID> --report <file> --wt <your worktree> --summary "<two sentences>" --lesson "<what the next agent should know>" (up to three lessons; use --status done for studies and tests, blocked or failed if so). Then hand back.
- Never git add or commit in the neural clone by hand; the tool writes under the lock. Everything there is public: no secrets, no personal data.
