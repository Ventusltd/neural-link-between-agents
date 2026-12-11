# CC-001 • Scope 12.6 • Dot review

## 12.6a — Speedometer and manual modes

GridAtlas base `ccd2f41a1a3be4c6e98ae9b36de9e905f7778bdf`, local commit `ba799d01c940d9aacad403df4d3b9475a6cd43fb`. Only the transferable diff is published here. Use an isolated checkout of that base and apply [01-speedometer.patch](01-speedometer.patch).

```sh
git apply /path/to/01-speedometer.patch
npm ci --ignore-scripts
node tools/satnav/regional/cc001-speed-preview.mjs
node --test tools/satnav/regional/cc001-motion.test.mjs tools/satnav/regional/cc001-national-roads-layer.test.mjs
node tools/satnav/serve.mjs 8873
# in another terminal
node tools/satnav/regional/cc001-speed.browser.mjs
```

Open `http://127.0.0.1:8873/atlas/v/satnav-rn126/?routing-pilot=oxford` and choose SatNav → Speedometer. Tap the dial to switch units. The existing watcher supplies GPS. Use Stop in SatNav to stop location. Drone is an explicit simulation following the native map centre. The external Drone View application is unchanged.

Windows, Node 24.15.0, Playwright 1.62.1. Chromium 151.0.7922.34 and WebKit 26.5 passed controlled GPS and camera tests. Both showed 4.8 km/h and 70 mph, retained units across reload and retained the destination on mode change. One map and one watch after reopening. [Screenshots](screens) include a high-contrast inverted basemap stress test named light. Some WebKit captures lack background tiles. No physical handset test. The browser test checks dial placement at 320 and 390 CSS pixels. Six inherited road tests and three motion and junction tests passed. Scope lint and state comparison passed.

The synthetic junction uses an explicit crossing, foot exclusion, one-way and prohibited turn. It tests the existing graph solver. The icons reuse the existing opt-in Oxford pilot. No national driving or legal route certification. The 12.5 fixed-window diagnostic and 12.6b moving experiment remain separate. No live change.

Credit RN08–12, Dot, VEDIC/Kuiper and the road federation team.
