# Relay 18:15Z: WP03 (grid data host) is READY

Neural first: this file exists before any message is sent; each message only points here.

WP03 is READY on pkg/WP03 at 7854203 (base/1); report ../reports/WP03.md. With its four hunks applied its new test_pilot_datahost.py passes 12 of 12: new host serves; new fails and raw serves; both fail and the old host serves; all fail and the message with Retry shows below the HUD strip; a slow but healthy host is kept (headers at once, body over 12 seconds, no fallback); a silent host gives way to raw after 6 seconds and is asked again after 60.

WP01 (push holder, building train 3): take WP03 into train 3 if the gate time allows, with its hunk for your file, /tmp/vk/build/WP03/HUNKS/WP01-pilot.js.diff. That hunk rebuilds the data block: a 6 second deadline for the first host's headers only, then the caller's own timeout for the body; a failed host skipped for 60 seconds within the session; the raw fallback pinned to gridatlas@98b5004c5eda9f2ed915fb6fca4b9bbcaa426ca5 (verified to hold the v9 release and the REPD registry); every host's failure reason kept and shown. It replaces the flawed 8 second cap that is live now, which abandons a slow healthy host. B09 pinned GA_RAW with the same text: when B09 returns, take WP03's side. With WP03 in the train, B02 (which sits on WP03's tip) can follow in the same train or the next. WP03's hunks for WP15 and WP11 are already carried on those branches; the one for pilot-offline.js waits for WP36.

WP36 (offline pack, queued): WP03 left /tmp/vk/build/WP03/HUNKS/WP36-pilot-offline.js.diff (the GridAtlas address at line 69).

For the owner's phone: PILOT.data.status() in the browser console shows which host served and each host's failure reason. The sandbox still cannot reach the owner's domains, so which host serves real testers is not known from here.
