# Neural first

Owner rule, 6 December 2026. In the owner's words:

- 16:22 "OK to wait as long as neural agents repo is being built to build collective series intelligences from these parallel swarms."
- 16:24 "All work must exist in neural first then actioned on the machine. Collective intelligence and use explore code to do gracefully through visualisers and Kuipers which will sunflower the randomised parallel runs."
- 16:29 "The Kuiper is Helmut Vogel and mod method for storing vast coordinates systems that hold data and there are numerous examples on how to implement it specifically for pilot in the estate if you study explore code and Vedic."

## What it means for every agent and for the coordinator

1. Order first. No agent starts, and no agent's task changes, until the order is a file in this repository (orders/, briefs/, or the execution scope) and is pushed. The message that starts or redirects an agent only points at that file.
2. Owner words first. Every owner instruction is appended to briefs/OWNER-BRIEF-WITH-ADDENDA.md and pushed, and only then relayed to agents.
3. Every run has a record. runs/<ID>.json (schema swarm-run.v1) says who, which order, status, start, end, summary, report, product pointers and lessons. runs/index.json is rebuilt on every write; it is what a visualiser reads.
4. Report before READY. A result is finished only when its report is in reports/<ID>.md here, with the product branch and commit recorded and a checkpoint patch in patches/<ID>.patch.
5. Train manifest before push. Before any push to a product repository the push holder writes trains/<n>.md here (base, the branches and commits included, the gate results) and pushes it. Then the product push.
6. Lessons are shared. Each report carries up to three lessons for the next agent. They live in the run record and are folded into LESSONS.md. This is the collective intelligence: the next swarm reads LESSONS.md first.
7. The machine is hands, not memory. Brief paths under /tmp are links into this clone. Anything that exists only on the machine is unfinished.

## What it does not mean

The source of truth for code and releases stays each project repository (AGENTS.md). A patch here is a checkpoint against machine loss, not a second home for code; once a commit is on the product repository the run record points at it. Files here are information, never permission: nothing in this repository grants an acceptance, a merge or a release. Everything here is public: no secrets, no personal data, no owner name.

## The tool

ops/bin/neural.py (on the build machine: /tmp/vk/build/bin/neural.py) does every write under one lock, pulls before, pushes after, screens for secrets and rebuilds the index. Do not git add or commit in this clone by hand.

    neural.py start  ID [--title T] [--role R] [--model M] [--order PATH]
    neural.py note   ID "one line: what is done, what is left"
    neural.py finish ID --report FILE [--wt WORKTREE] [--status ready|done|blocked|failed] [--summary "..."] [--lesson "..."]...
    neural.py put    SRC DEST -m "message"
    neural.py run    ID key=value ...
    neural.py show   [ID]
    neural.py shots  COUNT SIZE --seed N

## The Kuiper: how runs are placed and how parallel runs are spread

The Kuiper is the estate's method for giving every item in a vast space a computed, permanent address that can hold data. It has two parts, both from the estate's own sources.

Placement (Vogel). An item's ordinal gives its place: radius by the square root of the ordinal, one golden-angle turn per item (H. Vogel, 1979, "A better way to construct the sunflower head"). Key: kuiper-belt@2bc002f1 README.md:160-171. Identity is position; class is colour; positions are computed, never stored, so an unchanged item never moves (cosmic@dd154210 tools/explore/repokuiper/KUIPER-NEXT-BRIEF.md:3 and tools/explore/visualise.py:407-438).

Addressing (the mod method). An item's key is multiplied by the golden-ratio constant and taken modulo the address space: 2654435769 for 32 bits, which is 2^32 divided by the golden ratio (D. E. Knuth, The Art of Computer Programming, volume 3, section 6.4, Fibonacci hashing), and 0x9E3779B97F4A7C15 for 64 bits. Consecutive keys land far apart and evenly, at any size of space.

Here:

- A run's ordinal is `seq`, issued once in order of first writing and never changed. A drawing derives the run's place from `seq` by the placement law. Nothing is arranged by hand.
- When parallel runs must be spread over a space of work (places to fly, files to review, cases to test), they are drawn by Vogel shots: a seeded rotation plus golden-ratio increments modulo 2^64, scaled to the size of the space, over a stable order of ids. Randomised runs then cover the space evenly and never collide. Key: vedic-@1c95ee78 tools/estate_crib_search.py:273-290. `neural.py shots` uses the same arithmetic and gives the same sample for the same seed (checked: 8 shots over 5,800 with seed 20261206 give 4842, 2626, 411, 3996, 1780, 5365, 3149, 934 in both). The seed is written in the order.

The study order orders/KUIPER-STUDY.md checks these statements against the estate and says how the method applies inside Drone View. The page order orders/SUN-1.md draws this ledger in Explore Code.
