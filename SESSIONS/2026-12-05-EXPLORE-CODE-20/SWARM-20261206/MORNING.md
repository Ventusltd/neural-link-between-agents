# Good morning: Drone View and GridAtlas overnight

Drone View 5 is live at https://code.globalgrid2050.com/explore-code/pilot/, since 03:14 UTC. Lattice pylons with conductors are back along mapped overhead lines, marked on screen as estimated positions, and a Pylons switch in GRID returns your stylised dark look. It also brings sharper satellite ground, "not stated" instead of 0 MW, two extra views, a way to GridAtlas and back, and "Walk here" into Grid Explorer's walk. Each release now has its own dated folder with a fingerprint of every file, and a small pointer decides which one you see. Last night's version is still at https://code.globalgrid2050.com/explore-code/pilot-202612070045-05bac4e/. One revert of commit 5e6c11a brings it back in about a minute.

GitHub's phone browsers opened the live page at 03:19 in Chrome's engine and in Safari's, which your iPhone uses. Both loaded the satellite pictures, bright and without errors. But a test in Safari's engine did not see the pylons stand, so pylons on an iPhone are unproven. Please tell us what you see.

Walk mode had two rounds of fixes, published as dated Grid Explorer builds 202612070054 and 202612070220. You no longer drift on after lifting your thumb, the eye stays at 1.7 m, pylon legs and fences are solid, and the nearest pylon or substation is shown under the cross by voltage, distance and direction. The main Grid Explorer link and Drone View's "Walk here" still open 202612062324 until you choose to move them. A trial also found clear satellite pictures from 3 December at Little Crow and 23 November at Cleve Hill, newer than the 2025 basemap; they are not in Drone View yet.

GridAtlas live is generation 202612062355, your V9.216 with the button that opens Drone View in 3D, at https://gridatlas.globalgrid2050.com/atlas/. The coordinator made it live under your delegated authority. Please reply "accept" or "revert"; reverting is one commit, revert 1bccceba.

For you to decide: the session's safety check stopped an agent pushing a search-data package to the drone-view repository. It holds 4.8 MB of tables, a query module and 16 passing tests. If you want it, push branch data-1/search-plane-20261207 yourself or approve it.

Not done: LiDAR substation models (none built yet), the ground to the horizon, and the new grid engine.

Please also tap the permission prompts waiting on your phone, so the agents can read the live site again. Next, only your three things: the near-VR grid, LiDAR shaping it, and walk mode inside Drone View.
