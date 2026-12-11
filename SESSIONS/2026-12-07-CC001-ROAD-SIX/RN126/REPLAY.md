# Dot • independent replay instructions

Apply [02-moving-roads.patch](02-moving-roads.patch) after 01. Local GridAtlas 12.6b `6dbbd9de7451f1728ce76a9d646eea787045888e`. The two patches are separate, ordered diffs. The [first handover](README.md) provides the exact base and setup.

```sh
node tools/satnav/regional/cc001-moving-preview.mjs
node tools/scope/loop.mjs lint
node tools/scope/loop.mjs state --stdout | diff - STATE.md
node --test tools/satnav/regional/cc001-{motion,moving,national-roads-layer}.test.mjs
node tools/satnav/regional/cc001-seam-proof.mjs
node tools/satnav/serve.mjs 8873
# separate Bash terminal, same root
node tools/satnav/regional/cc001-motion-link.browser.mjs
for engine in chromium webkit; do
  RN08_BROWSER=$engine node tools/satnav/regional/cc001-fixed-replay.mjs 250
  RN08_BROWSER=$engine node tools/satnav/regional/cc001-fixed-replay.mjs 5000
  node tools/satnav/regional/cc001-moving.browser.mjs "$engine"
done
```

The fixed replays retain the 192 MiB assertion and are expected to exit non-zero if London exceeds it. Use [fixed](fixed) for the actual Windows logs. Linux runs read browser-tree PSS. Windows reports a distinct private working set sampled approximately every 75 ms and polled by Node. A single sample can cover adjacent events. A negative delta means the process tree became smaller than its settled baseline. The 5 s control samples the end of the hold. It does not isolate a particular allocation.

Open `/atlas/v/satnav-rn126-moving/`. In SatNav choose Walking or Driving, then Speedometer or My location. Enable National Roads (moving preview) under Layers. Drone mode explicitly follows this map's camera. The moving experiment currently uses the British National Grid. The native link test exercises the real layer toggle and a single GPS observer with drift, camera relocation, and return to stationary driving. Both Windows browsers observed 250/175 → 252/175 → 250/175 and a single map and GPS watch. Road tests use synthetic observer traces over published real roads, independent of routing. The Oxford pilot does not provide national routing.

## RN13 demand seam

[RN13's separate fixture](https://github.com/Ventusltd/gridatlas/blob/34ae4ae3d0d54a7b0b754aa7b1522ac20dc9555f/tools/satnav/regional/rn13-london.mjs) can pass each fix to `roads.tick({longitude:f.lon,latitude:f.lat,mode:'driving',speed:f.speed,heading:f.heading},f.demand)` at its original time. The optional second argument overrides the planner's list of cells for controlled replay. Use the same native source, `createMovingRoads` and abort signal as in the browser harness. Supply the two delays at the transport boundary. No RN13 acceptance claim. This needs the independent per-frame probe and Linux receipt. Our separate real crossing test found 88 matching endpoints with preserved way IDs across 258/88 and 259/88. Closest to the walk is OSM way 1426439081 at northing 180432.19.

The loader selects 2048 m cells before Parquet acquisition and clips each to its exact boundary. It retains verified cell geometry as Blob parts and reuses overlaps. Missing or quarantined cells stay distinct from verified empty ones. Two requests can run concurrently. A slowest-observed preparation estimate plus two seconds of margin drives urgency. Walking asks for a 500 m circle and up to 1000 m ahead with a 100 m buffer on either side. Fast modes request a 1 km circle and by default up to 30 seconds ahead. A route takes priority over measured movement.

Credit RN08–13, Dot, VEDIC/Kuiper and the road federation team.
