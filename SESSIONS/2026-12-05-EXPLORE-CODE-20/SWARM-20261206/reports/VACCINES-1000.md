# Making the swarm efficient: CVAA vaccines and the Neural repo

Written for the owner, 6 December 2026, about 1,000 words.

## The problem in one sentence

Today's swarm loses most of its time to mistakes it has already made once. An agent makes an error, the coordinator spots it, writes a relay, and the lesson lives in a note. Then a Fable agent hits its limit, an Opus agent takes over, or the conversation is compacted, and the lesson has to be found again. Memory is the weak point. Your CVAA repository was built for exactly this: "coding vaccines against AI or human memory or context loss or hostile amnesia".

## What CVAA gives us

In CVAA, a vaccine is a named failure mode together with the executable check that makes a repository immune to it. Each vaccine is one small file with five parts: the disease, the symptom, the antibody (a short check that returns findings), the dose and where it came from. One command, inoculate, runs every antibody against a repository. It fails closed: a malformed vaccine stops the run instead of being skipped, a vaccine not in the lock file is refused, and any finding fails the run. A repository subscribes by pinning CVAA at a reviewed commit, and is then protected on its next run without anyone needing to know why. The registry already holds 48 vaccines, several written for the Kuiper and GridAtlas work.

The rule in its README is the key to efficiency: when an AI or a human does something stupid, do not remember it. Write the vaccine, lock it, commit it.

## The split between Neural and CVAA

The two repositories do different jobs and should stay separate.

Neural holds what the swarm is doing: the owner's words, the orders, the run records, the reports, the index of decisions. It is the swarm's shared memory of intent and progress, and every agent reads it first.

CVAA holds what the swarm must never do again: the failures, each turned into a check a machine runs. A note in Neural can be missed. A vaccine cannot, because it runs on every change and fails the build.

So the loop becomes: a fault is found and recorded in Neural as a finding, cured in the product, then turned into a vaccine in CVAA, and Neural's index points to the vaccine instead of repeating the lesson. A new or replacement agent does not have to learn the lesson. It just runs the check.

## Today's diseases, ready to be vaccines

Each of these cost real time today, most of them more than once.

1. **A check that grades itself.** The owner-rules test decided "expected" from the same result it was checking, so a lost feature would have read as waiting. Antibody: every expected-failure verdict must come from a mark in the tree, never from the observed value.
2. **A wrapper's exit code taken as a result.** A browser run was reported clean because the script ended with an echo, when 1 test had failed. Antibody: a report that names a test run must quote the log's own summary line.
3. **A filter that starts a browser.** Three lanes ran a test with a filter that did not skip the browser, outside the queue. Antibody: no test command outside the queue may include a browser suite.
4. **Fixed sleeps in browser tests.** Twenty-three of 35 browser files wait a fixed time, which makes them fail on a busy machine and keeps them off any parallel lane. Antibody: new browser tests wait on a condition.
5. **Timings in frames.** A double tap passed by hand and failed in the script because it counted frames, at 15 frames a second. Antibody: gesture and timing code states milliseconds, and its tests run at slow and uneven frame rates.
6. **A relay overwritten.** One order file replaced another written in the same minute. Antibody: the ledger tool refuses to overwrite an existing order.
7. **Unknown shown as zero.** 1,126 projects read "0 MW", and a missing voltage became 33 kV. Antibody: a number derived from a missing value must be marked unknown.
8. **A tap grabbed from too far.** A landmark took a tap meant for the substation under the finger. Antibody: the nearest hit wins across layers.
9. **Hunks that no longer fit.** Lines, markers and arrival had to be cut again after another change landed first. Antibody: a package marked ready must apply cleanly on the candidate's current head, checked again by the queue before merge.
10. **"Exists" claimed for previews.** The writing called GridAtlas preview features live. Antibody: a document that says "live" must name the live generation it checked.

## How this makes the swarm faster

The checks run in seconds without a browser, so they belong in the one-command check that every lane already runs. A mistake caught there costs a minute. The same mistake caught by a reviewer costs an hour, and caught in the browser queue costs a 30-minute wait plus a failed run. Today more than two thirds of browser time went on failed runs. Most of those failures belong to the diseases above.

Vaccines also make takeovers cheap. When the Fable limit stopped eight lanes, each Opus replacement spent time re-reading. With vaccines in place, the replacement does not need the history to avoid the old mistakes, because the checks hold it.

Finally, they let the coordinator shrink. Much of my work tonight was spotting a repeated mistake and writing a relay about it. A vaccine replaces a relay that has to be read with a check that cannot be ignored.

## What to change, starting now

1. Five Opus agents each turn two of the ten diseases above into CVAA vaccines in the registry's own format, with a diseased example each antibody must catch, locked and committed by CVAA's rules.
2. Cosmic and the Neural repo subscribe to CVAA at a reviewed commit. For Cosmic that is a workflow file, which is yours to add. Until then the one-command check runs inoculate locally, so the protection starts tonight.
3. Every finding filed in Neural ends with one of two lines: "vaccine filed" with its name, or "not a vaccine" with the reason.
4. The swarm stays at about twelve agents while the machine is the bottleneck, with one owner per core file at a time.

The result is a swarm that gets faster as it works, because each mistake can happen only once.
