# WP15B (the WP15 builder, resumed): tower markers where the source says overhead line

Owner addendum 5: "you focus on drawing the markers and animations (for example where you see pylons or exposed subs)". Addendum 16 clarifies it. WP15's v2 shows no towers at all, because the release file has no tags. But WP15's own index (pilot_lines3d_place.py, built from the OpenStreetMap tags in GridAtlas's v7 data) knows which sections are lines and which are cables, and See Through states the estate's rule: "towers only on a published overhead circuit" (kuiper-belt@2bc002f1 see-through/202611020012/descent.js:786).

## Build, on top of pkg/WP15
- A tower marker at each mapped point of a section that the index matches to a source way tagged as an overhead line, and nowhere else. If the v7 data carries mapped tower points themselves (power=tower or pole), use those points and say so; if the release geometry was simplified so that its points are no longer the source way's own nodes, count how many and draw none for those sections.
- None on a cable, none on an unmatched or untagged section, no infill between points, no sag, no height claim beyond the class glyph.
- Markers follow the per-voltage GRID switches (all off draws nothing), the phone budget (WP14's caps; off during a jump) and reduced motion (no rise animation).
- Card wording: "Overhead line (as tagged in OpenStreetMap). Tower markers at the line's mapped points." or "Overhead or underground: not recorded."
- Report, per voltage, how many sections and how many points get markers.

## Addendum 17 (owner, 17:11) widens this package
- Cables stay drawn. Every cable section keeps its route marker in its voltage colour wherever GridAtlas has coordinates; check that no cable in the release is dropped, and that the tour-place layer in pilot.js uses the same complete GridAtlas data rather than its own partial extract where the two overlap.
- Nothing underground is animated. Provide one function, `PILOT.seen(asset)`, returning 'seen', 'hidden' or 'not recorded', and use it for the tower markers here. Rule: a section is seen only when the source tags it as an overhead line. A substation is seen only when a tag says outdoor, or when at least one section tagged as an overhead line arrives at it and nothing tags it underground, indoor or as a building. Everything else gets a still marker.
- Report how many sections per voltage and how many of the 5,800 substations come out seen, hidden and not recorded, and list the ten best-known substations that come out hidden or not recorded (for example those in central London) so the owner can check the rule against what he sees on the satellite.
- Tests: a cable still draws its route with all else equal; `PILOT.seen` gives 'hidden' for a cable and for a substation fed only by cables, 'seen' for a tagged line and a substation it reaches, 'not recorded' where the source is silent; no animation runs for anything not 'seen'.
- Tell the arrival, landmark and jump builders (WP20, WP32, WP12, and whoever lifts See Through's model) through your report that `PILOT.seen` exists and that they must ask it before animating.

## Tests
A cable section draws zero towers; the tunnel circuits over central London draw zero; a tagged line draws exactly its mapped points; all GRID off draws zero; reduced motion draws no animation; the wording test still passes (no claim of a tower that is not mapped).

## Finish
python3 /tmp/vk/build/bin/neural.py note WP15B "..." when you begin; neural.py finish WP15B --report <file> --wt /tmp/vk/build/wt/WP15 --lesson "..."; then hand back.
