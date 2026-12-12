# WU7: Walking upgrade, a ten-kilometre survey walk

Linux node, simulated walk, not a phone.

## Question

Can the walking build under review route and keep guiding a 10 km countryside survey?

## Answer

Not yet.

## (a) Limits

- **Method:** read the code; called the provider between public places on the Cotswold Way.
- **Short and medium walks:**
  - 1.7 km: routed.
  - 5.6 km straight line: routed as 8.8 km. It needed 55 file downloads (1.5 MB) and used 83 % of the search budget.
- **11.2 km straight line:** refused with "state-budget". The search needs about 1.6 times the 20,000-state budget, and the app treats this refusal as final for the journey.
- **Other caps** (window, cells, rows, nodes, ways) do not bind here. The way cap is per window.

## (b) Simulated walk

- **The walk:** 145 minutes and 10.5 km, with 60 screen locks, 6 missed turns, 3 two-minute signal drops and a 20-minute stop, with 5-15 m GPS noise.
- **The recent retry-budget fix holds:** the budget is restored after every accepted route.
- **The walker still loses guidance:**
  - About half of all route requests were refused because the noisy position could not be matched to a path.
  - Three refusals in a row exhaust the budget for good.
  - Every one of 11 seeded walks ended without a route while the walker was on the path.

## (c) Data use

- Every route request downloads its whole area again. One walk made 1,058 downloads of 46 distinct files.
- Memory stayed flat.

## (d) Tests and proposals

- **Four failing node tests:**
  - long route refused;
  - budget exhausted on the path;
  - area re-downloaded;
  - every unlock re-requests the route.
- **One small proposed module:** it restores the budget once the walker has moved 100 m. It passes the existing suites and raises guided time about sevenfold in the simulation.
- **Design changes proposed:**
  - keep the route across screen lock and signal drop;
  - cache downloaded cells;
  - route a survey in legs between waypoints;
  - match the position to a path with its accuracy in mind.
- **For the owner:** raising the search budget is a cap change and needs the owner's ruling.

## State

- Items (a) to (e): done.
- Hunk: ready for review.
- Cap and design changes: deferred to the owner.

Nothing pushed or deployed.
