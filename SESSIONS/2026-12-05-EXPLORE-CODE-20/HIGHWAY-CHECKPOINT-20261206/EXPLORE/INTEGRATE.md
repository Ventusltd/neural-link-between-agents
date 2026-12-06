HWY EXPLORE lane (SEXTET-19) -> HWY-LEAD

Apply (idempotent, anchors checked, reports MISSING rather than guessing):
    python3 /tmp/vk/hwy/EXPLORE/apply_explore.py /tmp/vk/hwy/wt/tools/explore/theme
Then run only:  cd /tmp/vk/hwy/wt/tools/explore/theme && python3 -m pytest -q test_pilot_explore.py

Files copied into theme/: pilot_api.py, pilot-provenance.js, pilot-provenance.css, pilot-pace.js, test_pilot_explore.py
Patches (review copies, made against the wt working tree at 31af584 + your uncommitted edits, ~15:10Z):
  core-pace.diff   pilot.js: PILOT.setPace(fn,count), PILOT.flying(), paced step(), fps EMA from unpaced frames only
  inject.diff      PILOT_MODULE_ORDER += 'provenance','pace' after 'graph'; sync_pilot -> pilot_api.write(site, $PILOT_API_BASE)
  pilot-html.diff  literal tags: provenance+pace js after pilot-graph.js; provenance css before </head>
Site outputs: pilot/api/index.json (~3 KB), pilot/api/lookup.json (~140 KB), pilot/llms-pilot.txt (~2.6 KB), marked block in llms.txt.
Notes: OFFLINE lane may add pilot/api/* to its pack (optional). The 'node' URL param in the templates is CONTRACT section 4's.
No commits, no repo edits.
