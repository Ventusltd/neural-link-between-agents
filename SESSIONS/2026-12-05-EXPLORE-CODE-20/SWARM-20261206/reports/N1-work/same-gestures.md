# N1 evidence: the owner's gestures on three builds, with no browser

How: live.mjs and cancel.mjs (beside this file) load each build's own pilot.js and pilot-stick.js into the stand-in page of
cosmic tools/explore/theme/test_pilot_law_page.mjs (dom.mjs here is the same code: elements, events, a clock, frames; no
layout, no pixels) and print what the HUD strip reads. Level ground (offline), so the height above ground is the height
asked for. 6 December 2026. The "recording" lines are the frames of the owner's recordings as the coordinator read them.

## Live build, cosmic base/2 = 1b975ca
```
A  push at 233 m, a frame every 2.44 s:   233 m 0 km/h | 233 m 307 km/h | 233 m 504 km/h | 233 m 504 km/h
   recording A:                           233 m 0 km/h | 233 m 65 | 231 m 369 | 234 m 504 km/h
   8.5 s after letting go:                233 m 504 km/h   (recording C: 504 km/h held from 48.5 s to 57 s)
A  FAST tapped, stick held, every 2.44 s:  582 m 1150 km/h F1 | 1046 m 2037 km/h F2 | 1994 m 3600 km/h F2 | 3658 m 7028 km/h F3 | 6254 m 11116 km/h F3 | 9883 m 17512 km/h F3 | 15580 m 27601 km/h F3 | 24556 m 43503 km/h F3 | 38704 m 68567 km/h F3 | 61003 m 108071 km/h F3 | 96150 m 170335 km/h F3 | 151546 m 268471 km/h F3
   recording A:                           647 m 1188 F1 | 905 m 1440 F1 | 1063 m 1943 F2 | 2086 m 3746 F3 | 4098 m 7883 | 6985 m 12531 | 11333 m 20338 | 18447 m 33105 | 29185 m 51192 | 42677 m 68669 | 51107 m 74587
   stick released, FAST still on:         181522 m 268471 km/h F3   (recording A: 31,601 km/h held)
A  FAST off at 26,636 km/h, every 2.44 s:  27815 m 26474 km/h | 27815 m 18590 km/h | 27815 m 10706 km/h | 27815 m 2838 km/h | 27815 m 350 km/h | 27815 m 216 km/h   (down to its 216 km/h after 10.2 s)
   recording A:                           27815 m 26636 | 18863 | 11395 | 3613 | 459 | 0
A  at 27,815 m: one second of full stick:  27815 m 12517 km/h;  1.5 s of a part push: 27815 m 10030 km/h   (recording A: a small push, 13,378 km/h)
B  a touch at 294 m, at 1.9 s, 3.9 s and 5 s after letting go: 294 m 239 km/h | 294 m 491 km/h | 294 m 491 km/h   (recording B: 228, then 470, held)
```

## pkg/WP28 at 5f7a767 alone (release means hover)
```
A  push at 233 m, a frame every 2.44 s:   233 m 0 km/h | 233 m 280 km/h | 233 m 504 km/h | 233 m 504 km/h
A  FAST tapped, stick held, every 2.44 s:  578 m 1144 km/h F1 | 946 m 1683 km/h F2 | 1771 m 3298 km/h F2 | 2779 m 5314 km/h F3 | 5130 m 9190 km/h F3 | 8158 m 14461 km/h F3 | 12864 m 22791 km/h F3 | 20276 m 35921 km/h F3 | 31959 m 56616 km/h F3 | 50371 m 89235 km/h F3 | 79392 m 140647 km/h F3 | 125133 m 221680 km/h F3
A  FAST off at 26,636 km/h, every 2.44 s:  27815 m 26474 km/h | 27815 m 0 km/h | 27815 m 0 km/h | 27815 m 0 km/h | 27815 m 0 km/h | 27815 m 0 km/h   (down to its 216 km/h after 1.2 s)
```

## pkg/N1 at 8d639b5 (the speed law on top; FAST is held)
```
A  push at 233 m, a frame every 2.44 s:   233 m HOVER | 233 m 210 km/h | 233 m 210 km/h | 233 m 210 km/h
A  FAST tapped, stick held, every 2.44 s:  233 m 133 km/h | 233 m 133 km/h | 233 m 133 km/h | 233 m 133 km/h | 233 m 133 km/h | 233 m 133 km/h | 233 m 133 km/h | 233 m 133 km/h | 233 m 133 km/h | 233 m 133 km/h | 233 m 133 km/h | 233 m 133 km/h
A  FAST off at 26,636 km/h, every 2.44 s:  27815 m 26474 km/h | 27815 m HOVER | 27815 m HOVER | 27815 m HOVER | 27815 m HOVER | 27815 m HOVER   (down to its 216 km/h after 1.2 s)
```

In the N1 run the FAST line is a tap on FAST, as the owner tapped it: nothing is switched on, and the stick at 0.86 of its
travel flies at 133 km/h at 233 m for as long as it is held. With FAST held and the stick full the strip reads 419 km/h.

## A touch on the stick in the middle of a fast flight (addendum 10: "leaves you hovering where you are")
```
live 1b975ca  touch at 40534 km/h, 7309 m: stopped 14.4 s later, 70.6 km further on, at 22167 m, strip "0 km/h"
WP28 5f7a767  touch at 40534 km/h, 7309 m: stopped 14.4 s later, 70.6 km further on, at 22167 m, strip "0 km/h"
N1            touch at 40534 km/h, 7309 m: stopped 0.6 s later, 0.2 km further on, at 7309 m, strip "HOVER"
```
