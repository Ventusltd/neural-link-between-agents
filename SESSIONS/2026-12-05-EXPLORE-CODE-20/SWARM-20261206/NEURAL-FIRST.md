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

Placement (Vogel). Key k sits at radius sqrt(k + 0.5), turned ((k x 2654435769) mod 2^32) / 2^32 of a circle (kuiper-belt@2bc002f1 index.html:251-252; sources README.md:161-171; H. Vogel, 1979, "A better way to construct the sunflower head"). Identity is position and class is colour: a place depends only on the item's own permanent key, nothing is stored, and an unchanged item cannot move (kuiper-belt tools/estate.py:11,152-155; cosmic@dd154210 tools/explore/visualise.py:886-889 and visual/app.js:138-202). Never use a form that places by rank among n: in the estate's own test such forms moved 97.8% of unchanged items after a 5% turnover, and issued or hashed keys moved none (cosmic tools/explore/lab/REPORT.md:314-317).

Addressing (the mod method). Multiply the key by 2654435769, which is 2^32 divided by the golden ratio, rounded down (D. E. Knuth, The Art of Computer Programming, volume 3, section 6.4, Fibonacci hashing), or by 0x9E3779B97F4A7C15 for 64 bits, and keep the low 32 or 64 bits. That remainder is the angle in placement and the step in sampling; shots then scale to the size of the space by multiply and shift. The 32-bit form is golden to about 65 million keys and repeats every 2^32, so a larger space needs the 64-bit form.

Here:

- A run's issued key is `seq`, issued once in order of first writing and never changed; the placement law above applies to it directly. In a Kuiper universe the engine keys a body by the first 32 bits of sha256 of its key, so the page (orders/SUN-1.md) feeds each run to the engine that way (`k` in runs/index.json) and states the law it draws. A turn (a note) is numbered when it is written and never renumbered. Nothing is arranged by hand.
- When parallel runs must be spread over a space of work (places to fly, files to review, cases to test), they are drawn by Vogel shots: a seeded rotation plus golden-ratio increments modulo 2^64, scaled to the size of the space, over the ids in numeric order (sorting ids as text changes the sample). One seed per campaign and one shot per agent: shots never collide inside one draw, but two seeds can coincide. Key: vedic-@1c95ee78 tools/estate_crib_search.py:273-291. `neural.py shots` uses the same arithmetic and gives the same sample for the same seed (checked: 8 shots over 5,800 with seed 20261206 give 4842, 2626, 411, 3996, 1780, 5365, 3149, 934 in both). Measured on the ground: 20 shots beat 94% of random draws for spread, 8 beat 71%. The seed is written in the order.

The study order orders/KUIPER-STUDY.md checks these statements against the estate and says how the method applies inside Drone View. The page order orders/SUN-1.md draws this ledger in Explore Code.

Corrected at 17:35Z from reports/KUIPER-STUDY.md, section D: the first version of this section cited the Estate map (a rank sunflower, computed in Python and stored) for "never stored, never moves", said the remainder was taken modulo the address space, and claimed evenness at any size of space. All three were wrong as written and are fixed above.
