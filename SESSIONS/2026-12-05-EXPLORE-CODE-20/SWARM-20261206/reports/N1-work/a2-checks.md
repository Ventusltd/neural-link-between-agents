# N1 checks on A2's headless harness (RELAY-1916): the whole page, every module, no browser

6 December 2026. Scripts beside this file: a2_law.mjs (the owner's recordings) and a2_regress.mjs (five checks ported from
other suites that touch speed, FAST, the strip or the F key). Harness: /tmp/vk/build/A2/headless at the time of the run.

## a2_law.mjs on pkg/N1 at 12397e4
```
     stop 0.95 s
ok   A: 233 m, full stick 210 km/h, let go is HOVER, position and height held
ok   A: FAST tap latches nothing; held with the stick 419 km/h; no level; no climb
     small push 192 km/h; stop 1.30 s
ok   A: 27,815 m, a small push is small; a stop takes about a second
     stop 1.05 s, 47 m
ok   C: 321 m, 289 km/h, he can stop; a wobbling turn stays a hover
     a touch at 30757 km/h: hover 0.60 s and 114 m later
ok   E: rail alone at speed 0; a flight ends in a hover; W is the law; a touch cuts a fast flight short
5 scenarios passed on A2's headless harness (pkg/N1)
```

## a2_regress.mjs on the live build (cosmic base/2 = 1b975ca)
```
ok   zoomout: Ctrl+wheel climbs and leaves the speed alone; the plain wheel sets a speed
ok   hud: a FAST level shows as colour on the speed readout, never as the word
ok   dark: PILOT.setFast(3) and PILOT.setSpeed(2500) still fly fast enough to widen the focus
ok   keymap: F is the core's, on #p-fast, and the help line comes from the registry
ok   firstscreen: while the opening circles, the strip shows the real slow speed (80 to 130 km/h)
5 of 5 ported checks passed (base/2)
```

## a2_regress.mjs on pkg/N1 at 12397e4
```
ok   zoomout: Ctrl+wheel climbs and leaves the speed alone; the plain wheel sets a speed
ok   hud: a FAST level shows as colour on the speed readout, never as the word
ok   dark: PILOT.setFast(3) and PILOT.setSpeed(2500) still fly fast enough to widen the focus
ok   keymap: F is the core's, on #p-fast, and the help line comes from the registry
ok   firstscreen: while the opening circles, the strip shows the real slow speed (80 to 130 km/h)
5 of 5 ported checks passed (pkg/N1)
```
