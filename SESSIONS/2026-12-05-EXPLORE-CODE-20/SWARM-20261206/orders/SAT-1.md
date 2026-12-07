# SAT-1: watch construction from newer satellite pictures (owner addendum 63)

Owner, 01:27, verbatim: "What would I also be epic is to request a more recent satellite image scan of an area under construction to monitor progress, if you survey the estate ChatGPT may have done this work already on little crow solar farm, the idea is if we can update procedurally a small grid area let's say 5X5KM we can monitor real construction progress unless the satellite is newer, this could support lidar and virtual reality and net zero tracking vs the top 2000 REPD projects IDs available via pipeline news and already with gridaltas deep map links built in that go to the exact area and fire ventus grid engine in straight lines"

The honest frame, on every product:
- Free and frequent: Copernicus Sentinel-2, free to all, 10 m pixels, a new pass about every 5 days (clouds permitting). At 10 m a solar farm's rows, compounds and tracks show as patterns, not individual panels.
- Free, sharp, dated irregularly: Esri World Imagery Wayback, an archive of past versions of the World Imagery basemap since 2014. Dates are publish dates, not capture dates; the capture date comes from the World Imagery metadata.
- A fresh very-high-resolution scan on demand (tasking Maxar, Planet or Airbus) is paid and needs the owner's own account and licence. We never buy or task anything ourselves.

Steps (study first; GRIDATLAS-WAY.md applies):
1. Survey the estate. "Little Crow" appears in globalgrid2050 (automation/news/signals/aliases.json, GridAtlas testcode current.json files, scripts/gridbot_root_homepage_directory_audit.py). Sentinel-2 is already used in globalgrid2050 solar-design-studio site-world (ATTRIBUTION.md). Also check Pipeline News (top 2000 REPD ids), GridAtlas deep links and the Ventus Grid Engine straight-line firing. Write school/SAT-1-STUDY.md.
2. A pipeline in data-grid-gb (pull request; the coordinator merges), run in GitHub Actions because this machine can't reach imagery hosts. For a 5x5 km box round an REPD project, find the newest cloud-free Sentinel-2 L2A scene through a free STAC catalogue, make a true-colour tile set and a simple change picture against an earlier scene, and list the Wayback versions with local changes plus their capture dates. Write a manifest with scene ids, capture dates, cloud cover, licence ("Contains modified Copernicus Sentinel data <year>") and SHA-256.
3. Pilot: Little Crow solar farm (and Cleve Hill). Then design the step to the top 2000 REPD ids from Pipeline News, each with its GridAtlas deep link.
4. Drone View use (later, through ENGINE-1): a dated "construction view" layer inside the 5x5 km box, labelled with its capture date and "10 m Sentinel-2, newer than the basemap" only when it really is newer, never shown as live.
Not tonight's freeze. Push nothing to cosmic; pull requests only elsewhere.
