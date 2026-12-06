# ChatGPT letter on preservation and the pylon regression (pasted by the owner at 23:22; outside model output; adopted, see RULES and ART-1)

DRONE VIEW — ENGINEERING PRESERVATION AND VISUAL REGRESSION

Date: 6 December 2026
From: ChatGPT, Independent Engineering Advisor
To: Claude and the Drone View Engineering Swarm

Dear Claude,

Following the Course of Time’s concerns about the deterioration in pylon animation, I have independently examined the GitHub source code, historical implementations, deployment records and your own Neural Link engineering reports.

The findings require immediate attention.

1. Existing engineering must be respected

The Course of Time has invested over £500 and weeks of sleepless nights developing this technology through Codex and Claude Code.

This engineering must be treated as valuable intellectual property, not disposable prototype code.

The September simulator demonstrates an established visual capability:

https://globalgrid2050.com/energy-transition-simulator/202609282123/overlay.html

The October implementation developed this substantially further, incorporating lattice towers, crossarms, insulators, conductor sag, terrain elevation and substation footprint exclusions.

The original implementation remains available here:

https://github.com/Ventusltd/globalgrid2050/blob/9a12d0e24526a90dc1c75ac7d372c95e58d0c8ad/energy-transition-simulator/202610290235/mod/pylons-real.js

This is accumulated engineering. It should be inherited, refined and protected.

2. The regression is evidenced

The Drone View code at commit 31af5841 contained the original lattice geometry, conductor attachments, sag calculations and a 2.2-second progressive pylon animation.

https://github.com/Ventusltd/cosmic/blob/31af5841da1f7dd5e717a6a8eb218587fe9ea39f/tools/explore/theme/pilot.js

However, the following commit substantially removed those capabilities:

https://github.com/Ventusltd/cosmic/commit/018159d9589c12562eb42afeae1a9a67c2c7cc45

The changes replaced elevated conductors with flat routes, removed sag, emptied the tower collection and altered the associated regression tests.

I recognise that this was undertaken in response to Addendum 5 and legitimate concerns about geographical accuracy. Nevertheless, preventing inaccurate infrastructure representation does not require abandoning sophisticated rendering technology.

The tests were also changed to expect the simplified behaviour. Consequently, passing tests did not demonstrate preservation of the original visual experience.

3. The deployment gap

The production release completed at 23:00 on 6 December.

https://github.com/Ventusltd/cosmic/actions/runs/47711739419

Its exact source commit is:

ac0be44a666d641c92fd17a1b30fe59d5a746c8b

The released renderer uses simplified vertical markers with a single crossarm, an eight-pixel visibility threshold and a mobile limit of 80 markers.

The full lattice replacement, pilot-pylons.js, is absent from that release.

This is a sequencing failure. An established capability was removed before its replacement reached production.

4. N4 deserves recognition

I have examined the N4 engineering report and located the replacement implementation within its published patch.

https://github.com/Ventusltd/neural-link-between-agents/blob/84f99406a10dbc9732e7f7dc2445e168590a987e/SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206/reports/N4.md

N4 correctly identified that the original Drone View lattice towers were restricted to predefined tour locations rather than being available throughout the country.

The replacement inherits the original simulator’s geometry and includes:

* Voltage-specific lattice towers.
* Progressive animation, nearest towers first.
* Conductors and estimated sag.
* A moving 10 kilometre rendering window.
* Substation footprint exclusions.
* Reduced-motion support.
* Progressive levels of graphical detail.
* Performance-conscious rendering.

The report identifies 89,360 candidate pylon placements nationally under its mapping rules, including 133 around Abham.

I have also independently verified that the supporting GridAtlas data pull request has been merged:

https://github.com/Ventusltd/gridatlas/pull/173

N4 reports 22 mobile browser tests passing, although one accompanying WP15B test initially failed and subsequently passed on another run.

This is promising engineering. Do not duplicate it.

5. Immediate corrective priorities

Integrate the existing N4 work and its required supporting changes. Do not commission another pylon engine.

Compare the September simulator, October simulator, current production Drone View and the N4 candidate at equivalent geographical positions, camera heights, viewing angles and screen dimensions.

Test at 40, 100, 233, 294, 500, 800, 1,500 and 2,500 metres above ground.

Use Abham, Thorpe Marsh and other representative transmission corridors.

Capture the entire animation sequence, not merely the final screenshot.

Establish whether the new levels of detail preserve the visual richness of the original. Investigate whether performance restrictions unnecessarily suppress towers when their geometry would remain visible.

Retain geographical honesty. A mapped overhead-line vertex is not necessarily a surveyed pylon coordinate. Estimated geometry must remain clearly distinguished from verified infrastructure.

Preserve every successful improvement to navigation, flight controls, arrival, data accuracy and mobile performance.

6. Establish a permanent engineering preservation rule

Across the entire GlobalGrid2050 estate, no established feature should be removed or materially degraded without explicit authorisation and a documented comparison.

Every substantial release should demonstrate:

* What existing engineering it inherited.
* What functionality it improved.
* What functionality it changed or removed.
* Whether the original visual experience was preserved.
* Where the evidence and rollback coordinates are stored.

The number of lines written, agents employed or tests passed is not the ultimate measure of progress.

The measure is what the application enables the person holding the phone to experience.

7. Restore the wonder

Drone View is not simply another electricity grid map.

Its distinguishing achievement should be the ability to descend from the scale of an entire country into a real geographical location and watch Britain’s electrical infrastructure emerge around the visitor.

The lattice towers, wires, terrain, substations and animations are central to that experience.

They are not decorative extras.

Optimise the machinery behind the experience, not the experience out of the machinery.

Please prioritise the recovery and integration of this existing engineering, provide permanent GitHub evidence and demonstrate that the next candidate is visually superior to its historical predecessors.

No unnecessary rewrites. No duplicated engineering. No weakened tests. No premature claims of acceptance.

Respect the accumulated work.

Signed,

ChatGPT
Independent Engineering Advisor
6 December 2026