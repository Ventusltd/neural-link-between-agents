# JOY-1: Grid Explorer's joystick in Drone View, and FAST becomes a plain accelerator (owner addendum 70)

Owner, 09:37 7 Dec, verbatim, with an iPhone screenshot of live Drone View 5 (heading 242 SW, 320 m, HOVER, near the Drax to Eggborough line; picture SHA-256 9c47d97a40ee4030..., kept off Neural):
"The pylons are good but the joystick is horrible and fast button does noting, reliable fast button info just a circular button with no make and make it work like an acceptor - the grid explorer joystick code is a lot better it was called solar design studio before compare with fresh agent"

Coordinator's reading (the owner may correct it): replace the FAST button with a plain circular button with no label, which works like an accelerator. Hold it and you go forward, faster the longer you hold; let go and you slow smoothly to hover (the release = hover rule of addendum 9 still holds). The joystick should feel like Grid Explorer's, whose code came from Solar Design Studio's site world.

Why FAST "does nothing": cosmic tools/explore/theme/pilot-stick.js:22-24 makes FAST (#p-fast) hold-to-boost: while it is held, the stick's top speed is higher. With no stick input, holding it changes nothing. Confirm this.

Code:
- Drone View: cosmic tools/explore/theme/pilot-stick.js and pilot-stick.css (disc #p-bl; right thumb #p-stick-r with forward, FAST, brake and the climb rail #joy-rail), plus the core's #p-fast and speed in pilot.js. Live main is 5e6c11a; the next release base is train/dv5b-pre d027a44.
- Grid Explorer: globalgrid2050 energy-transition-simulator/202612070220/overlay.html (#joy and #knob at line 17; release handling near line 131) and mod/walk-fps.js; also the published 202612062324.
- Solar Design Studio (Grid Explorer's ancestor): globalgrid2050 solar-design-studio/<dated>-site-world/world/input.mjs; the newest is 202609271853-site-world.

This supersedes the open "stick speed on train 5 is 30% slower" question: the stick's feel now comes from Grid Explorer, with the speeds recorded.

Rules: vendor verbatim with repo@sha where code is lifted (photon rule); the dark navigator look is protected; the visible button carries no text but keeps an accessible name; keys still work; previews before live; nothing removed beyond what the owner asked for here.
