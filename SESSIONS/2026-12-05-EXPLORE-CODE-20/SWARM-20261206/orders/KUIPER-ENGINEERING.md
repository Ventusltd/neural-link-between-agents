# KUIPER-ENGINEERING: ten Fable design lanes, K01 to K10

Owner (2026-12-06 16:47), addendum 14 in ../briefs/OWNER-BRIEF-WITH-ADDENDA.md: ten more Fable agents for Kuiper engineering of the swarm and of Pilot, and the design of a SCADA view using GridAtlas that lets you warp to any point and then render. The point is to compress time: more understanding of a vast system per second, so the public can learn to navigate the grid and what it means for money and security of supply, and government can see where the bottlenecks are.

You design; you do not build. No product code, no browser, no pull requests. You may run small read-only scripts over local data to get real numbers.

## Read first (all lanes)
../NEURAL-FIRST.md; ../briefs/OWNER-BRIEF-WITH-ADDENDA.md (addenda 1 to 14 bind); ../LESSONS.md; ../reports/KUIPER-STUDY.md if it exists yet (it states the Kuiper method with keys; if it is not there, read the sources it names in ../orders/KUIPER-STUDY.md yourself); ../../EXECUTION-SCOPE-20261206/MASTER-SCOPE.md and PACKAGES.json (do not redesign what a package already covers: name it and say what it lacks). Local clones, read only: /home/claude/gridatlas (follow its AGENTS.md; STATE.md and atlas/current.json are the current facts), /home/claude/cosmic (Drone View is tools/explore/theme/pilot*; Kuiper universes are tools/explore/repokuiper), /home/claude/kuiper-belt, /home/claude/vedic-, /home/claude/src/* (data-grid-gb, globalgrid2050/kuiper-grid, sld, substations, grid-dictionary, law, pipelinenews, data_uk_dno_and_tso, uk-dno-data, data-gb-electricity, data-interconnectors, galaxies-wafers). Earlier lane work: /tmp/vk/hwy/ (DARKSCADA, STAR/STAR-VIEW.md, CONTRACT, PARQUET) and its copy in ../../HIGHWAY-CHECKPOINT-20261206/.

## Rules for every design
- Time compression is the measure. State the seconds from a question to its answer on a phone, today and after your design.
- Mobile first, elegance over clutter, always dark, GridAtlas colours, no new permanent buttons on the flight screen.
- Unknown, never zero. No overhead or underground claims. SCADA-style: public data, not live, not operational telemetry, not a connection study.
- Public sources only, each with its key (repo@sha path:lines) and licence. Kuiper's first law: no claim without a key. Photon rule: stream or link data; vendor code verbatim with repo@sha.
- Security means security of supply and resilience as public bodies publish it (boundary capability, margins, queues, published costs). Never rank assets by the harm their loss would cause; never show protection, access, staffing or operational detail; add nothing that is not already public.
- Evenhanded wording: measured facts with sources and dates; name no organisation as at fault; the reader judges. No personal data; keep the owner's name out; no religious terms in new wording.
- GridAtlas production never changes without the owner's acceptance naming the generation. Anything for GridAtlas is proposed as a draft pull request for the owner.

## What each lane delivers
A report of at most 900 words at /tmp/vk/kuiper/<ID>.md with five parts: 1 what the estate already has (with keys); 2 the design; 3 at most four work packages for Opus builders (title, files, acceptance test, size S or M, which existing package it extends); 4 risks and unknowns; 5 up to three lessons. Begin with python3 /tmp/vk/build/bin/neural.py note <ID> "...". Finish with python3 /tmp/vk/build/bin/neural.py finish <ID> --report /tmp/vk/kuiper/<ID>.md --status done --summary "<two sentences>" --lesson "..." and hand back ten lines.

## The lanes

### K01 The swarm ledger as a Kuiper wafer
Read kuiper-belt cosmos/wafer.tsv, LAWS.md and tools (harvest, wafer_topup, ci_check), and this folder's runs/ and ops/bin/neural.py. Design the address space for runs, orders, reports and lessons across a series of swarms: key format, permanent ordinals within and across swarms, content hashes, the append-only rule and a checker, one index of swarms for the series, and what runs/index.json needs for the Explore Code page (../orders/SUN-1.md). Changes must be additive to schema swarm-run.v1.

### K02 Spreading and scheduling the runs
Read vedic- tools/estate_crib_search.py vogel_shots and neural.py shots. Deliver: (a) the table assigning the sixteen waiting flight testers (F05 to F20, ../briefs/FLIGHT-BRIEF.md) a start substation each by Vogel shots over the 5,800 substations of the GridAtlas atlas-v9 release in a stable order, seed 20261206 (name, voltage, position, node id); (b) a rule that keeps parallel builders off the same file; (c) a queue order for the waiting packages under 20 agents and one browser slot that minimises wall-clock time, using the real waits in /tmp/vk/build/locks/browser-runs.tsv; (d) when adding agents stops helping.

### K03 Collective intelligence and the time-compression report card
From runs/index.json compute and state, with the script you used: wall-clock and agent-minutes per role, what reviews found per reviewer-minute, the share of time spent waiting for the browser, pushes an hour. Design the swarm report card, how a lesson gets a key, is deduplicated and is promoted into the start note for the next swarm, and how a series of swarms learns. Say what the Swarm page should show of this.

### K04 Kuiper addresses for the grid
Read pilot-graph.js, build_graph.py, gridnav-core.js and the navigate contract, WP11's report (../reports/WP11.md), /tmp/vk/hwy/PARQUET, data-grid-gb connection points. Design permanent addresses for the 5,800 substations, lines, the UKPN secondaries, future DNO secondaries and REPD projects: how a Kuiper address relates to the contract's node ids, issued ordinal against golden-ratio hash of a stable key, Parquet row order or shards by address with DuckDB, how an unchanged asset never moves, and how both apps resolve an address.

### K05 Even level of detail
Design an ordering of assets such that any prefix is evenly spread over Britain, so any phone budget draws an honest thinning of the whole network and never hides a voltage. Test candidates on the real substation file with a script (no browser): file order, voltage first then golden-ratio index, a spatial stable order with golden-ratio steps. Report evenness for prefixes of 100, 500 and 2,000 with the measure you chose. Fit it to pilot-budget.js (../reports/WP14.md and its caps note) and to WP19.

### K06 The schematic: the whole network as a Kuiper wafer
Read kuiper-belt tools/estate.py:152-158 (annulus-scaled Vogel; class is colour), the kuiper-grid conductor pages, GridAtlas's single-line-diagram module and /home/claude/src/sld, kuiper.json's law note on the confusion limit, and the 18 November scope in this repository (SESSIONS/2026-11-18-OVERNIGHT-SCOPE-SIGNOFF.md: GA-02 optional Vogel schematic, S07 Sunflower). Design a SCADA-style mimic of the whole network on one phone screen: voltage classes as rings, each substation at its permanent address in its ring, lines as chords, secondaries aggregated. Say when the schematic beats the dark geographic map and when it does not.

### K07 The SCADA view: the product design
One phone screen, specified: what is drawn from GridAtlas's layers and data, its states, legend, wording and labels, the colours (record GridAtlas's palette with repo@sha), and how it sits with the default view (satellite near the camera stays the default; addenda 4 and 8). Decide where it lives and give reasons: a GridAtlas cartridge, Drone View's Highway view (pilot-highway.js, the DARKSCADA lane), or one shared module both apps load through the navigate contract. Consider zooming out past a height turning into the SCADA view by itself. Give acceptance tests.

### K08 Warp, then render
Specify the sequence from choosing any point to seeing its detail: what "any point" is (node id, position, postcode, REPD project, a place on a line) and the resolve order; the warp (addendum 10: over 50 miles climb, supersonic cruise, drop to a hover; under it a low transit); the arrival hover; progressive rendering (wire, satellite, cards, LiDAR after the five second countdown); prefetch and cancel rules (../reviews/R4.md item 1); the contract and events both apps use; offline. Put a time budget in seconds on each phase on a 4G phone and a test for each.

### K09 Bottlenecks, money and security of supply: what can honestly be shown
Inventory the public data already in the estate (data-grid-gb's transmission network, planned changes, fault levels and connection points; the REPD pipeline; UKPN and other DNO data; interconnectors; electricity data) with licence and date. Define measures of a bottleneck that the data supports, for example queued megawatts against published capacity at a located connection point, or a planned reinforcement and its date. For money use published figures only. Give a table: measure, source key, ready, needs data, or do not show. Where the estate lacks a source, say "not in the estate" and name the public source to add; invent nothing.

### K10 Teaching the public, briefing government
Design the learning path: the first 60 seconds and the first five minutes; missions built from the landmarks (../reports/WP16.md) and K09's measures; plain-language cards using /home/claude/src/grid-dictionary; a briefing link that is a sequence of warps, each stop with one finding and its source, shareable with an official and printable. Define five standard questions and the seconds to answer each as the measure of success. Tie to WP30 and WP31.

## Addendum 15 (owner, 16:52; binds every lane): clusters of Kuipers, Vogel coherence
The owner pointed at two live pages and sent a recording: the Estate map (/explore-code/visual/index.html#view=map) and the Kuiper universes (/explore-code/kuiper/index.html). His words and what the recording shows are in ../briefs/OWNER-BRIEF-WITH-ADDENDA.md, addendum 15. Look at the contact sheet /tmp/vk/vid3/sheet.jpg and the screenshot /mnt/user-data/uploads/a36a3fc0-image.png. Sources: cosmic tools/explore/repokuiper/ (repokuiper.js and its galaxy, nav and overlays modules, kuiper_api.py), tools/explore/visualise.py layout_map, tools/explore/visual/app.js.
Use one grammar in every design: galaxy, cluster, body, turn, edge, travel in. What it changes:
- K01: the ledger now carries `cluster`, `uses`, `used_by` and `turns` (the notes). Design them properly: keys, ordinals for turns, content hashes; additive.
- K02: organise the turns. Agents who never see each other take turns at random times; say who writes when, how a turn gets its ordinal, and how 20 slots and one browser slot are shared so the picture stays coherent.
- K03: measure coherence: how much of the swarm's work is joined by edges, which runs are orphans, which lessons were reused.
- K04: cluster membership of a grid asset is data with a key, so the same grammar works for the grid.
- K06 and K07: test this grammar as the SCADA view of the grid. The network as a galaxy; clusters of substations as Kuipers (candidates: voltage class, grid supply point group, DNO region, ETYS boundary zone; choose by what the public data supports); lines as edges; a substation's card with its key and ordinal. Say honestly where geography must stay (the dark map) and where the cluster view teaches faster.
- K08: "travel in" is the warp, from a body in the cluster view to the place in Drone View, then the rendering.
- K10: the learning path uses the same three moves everywhere: tap a body, open its Kuiper, travel in.

## Addendum 16 (owner, 17:01; binds K06, K07, K08 and K10): See Through
The owner's See Through app (/home/claude/kuiper-belt/see-through/, newest folder 202611020012) is already a Kuiper field of all 5,800 substations with a radar scanner, a fall from the stars to any one of them, and the substation rendered in 3D on satellite ground. Read addendum 16 in the owner brief and RELAY-1720.md beside this file, and ../reports/SEETHROUGH-STUDY.md if it exists. Design from it, not beside it.

## Addenda 17 and 18 (owner, 17:11 to 17:12; bind K04, K06, K07, K08, K09)
Read both in the owner brief. Underground cables are still drawn as route markers from GridAtlas's complete coordinates; nothing underground or unrecorded is animated; one function answers "can this be seen?" (../orders/WP15B.md). Draw complete circuits where the estate has the route. Where it has none, use straight-line estimates from the estate's existing engines (/home/claude/src/ventus-grid-engine and GridAtlas's vicinity code), always labelled as estimates, never animated, never a route. K04: an estimate is an edge with its own kind and its own key (the two assets and the engine that paired them). K06 and K07: mapped circuits and estimates are two visibly different, quiet kinds of edge. K09: say what a straight-line distance can honestly support (a screening distance) and what it cannot (a route length, a cost, a connection offer).

## The Kuiper study has reported (17:35Z): build on it, do not repeat it
../reports/KUIPER-STUDY.md, with its measurements in ../reports/KUIPER-STUDY-work/. What it settles:
- The law to copy, verbatim: key k at radius sqrt(k + 0.5), turned ((k x 2654435769) mod 2^32) / 2^32 of a circle (kuiper-belt@2bc002f1 index.html:251-252, Apache-2.0), on keys issued once; where none is issued, the hashed key in a die (cosmic tools/explore/visual/app.js:171-202). Never a form that places by rank.
- K01: number turns first (done in neural.py); state the law that is drawn (done in runs/index.json); for clusters that never overlap, hex cells by first appearance.
- K02: one seed per campaign, one shot per agent, ids in numeric order.
- K04: no permanent substation number exists. feature_id is empty in all 5,800 rows of the pinned release, so a registry in the data repository is needed before a new release (a draft pull request for the owner). The UKPN file carries no parent substation. Rows in rank order, groups of 4,096: group one is 116 kB of 1.57 MB and covers 65.0% of occupied 5 km cells.
- K05: the ordering question is answered and measured: draw item i when rank(i) = Math.imul(i, 2654435769) >>> 0 is under 2^32 x cap / candidates, per voltage class with a floor of one. Your lane now specifies the hunks (pilot-budget.js, WP19, WP23), lines as well as points, labels, and the tests with the study's numbers as acceptance.
- K06 and K07: cluster by network community, not voltage: 63 communities keep 95.0% of the 2,540 inferred links inside a cluster; voltage classes keep 43.6%, so voltage stays colour. 4,303 of 5,800 substations have no inferred link: group them as "link not recorded" (addendum 18's straight-line estimates are a separate, quieter edge). The schematic can show sites with no published position; geography stays on the map, because this law discards nearness.
- K08: "travel in" flies the camera into the body's ring; in the grid it becomes the warp. The galaxy already links into Drone View (cosmic tools/explore/repokuiper/repokuiper-galaxy.js:144).
