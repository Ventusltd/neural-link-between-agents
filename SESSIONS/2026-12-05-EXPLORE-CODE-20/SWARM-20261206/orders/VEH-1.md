# VEH-1: an ultra-fast vehicle that crosses Great Britain, not stuck in one small area (owner addendum 78)

CLAIM: unclaimed at 10:46Z. Whichever chat starts VEH-1 first writes "claimed by <chat> at <time>" on this line before launching anything. The old chat will claim it at its next free agent slot (it is at the 20-agent cap now) unless the close-out chat has claimed it first.

Owner, 10:45 7 Dec, verbatim: "I want an ultra fast vehicle that can move around at national scale not be stuck in one tiny area check with fresh chat"

One lane implements this; nobody else does.

1. Why it feels stuck. Read Drone View on cosmic main 25f97a2 with git show only:
   - the speed law in pilot.js (owner rule H23: a small push stays under 20 km/h at 100 m);
   - JOY-1's accelerator (pkg/JOY-1 448f4dd, pkgs/JOY-1: 136 m/s after 3 s at 320 m, about 1,000 m/s at 10 km);
   - pilot-hyperjump.js, pilot-highway.js (STAR cruise at 900 m), pilot-zoomout.js and the GO bar;
   - the dark navigator's focus radius (pilot-dark.js: "widened with speed (about 8 s of flight)");
   - what data and imagery load beyond the start area.
   Find what actually limits national travel: speed caps, a ground radius, regional data, or tiles going black at speed (FLY-1 is on that).
2. The vehicle. A national gear on top of JOY-1's accelerator, where height is tied to speed:
   - as you hold it and speed up, the vehicle climbs to a cruising height, so the ground moves at a readable rate;
   - imagery and lines come in at coarse detail from height, using FLY-1's detail rule;
   - when you let go, it slows and comes down where you are pointing.
   - The aim, to be confirmed by measurement: Thorpe Marsh to Cleve Hill (about 270 km) in well under a minute, and Land's End to John o' Groats in about a minute or two, smooth, with no black ground, and the lines visible from height (TF2-4 draws them from 2.5 km up).
   - A readout says where you are (region, nearest line).
   - Speeds are labelled honestly as a viewing speed, not a real aircraft.
3. Limits:
   - H23 stays for low and slow flight;
   - the overhead lines code (addendum 75) and the dark navigator look (IG4) are untouched;
   - the first-load budget holds;
   - JOY-1's controls are the base; coordinate with FLY-1, which owns tiles and detail and frame pacing.
4. Build one package on pkg/JOY-1 448f4dd, or on main once JOY-1 has shipped.
   - Add tests that fail before and pass after:
     - a scripted national traverse with throttled tiles: no page error, frame time inside PF1's budget, no black cell after the coarse tiles land;
     - arrival lands within a stated distance of the aim.
   - Run ci.sh green with CI_PRIORITY=3.
   - READY goes in /tmp/vk/build/VEH-1/ and SW/pkgs/VEH-1/ for the integrator.
