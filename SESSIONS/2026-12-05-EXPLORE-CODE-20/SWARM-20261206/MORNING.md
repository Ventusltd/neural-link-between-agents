# Good morning: Drone View and GridAtlas overnight

Drone View 5 is live at https://code.globalgrid2050.com/explore-code/pilot/, since 03:14 UTC. Lattice pylons with conductors are back along every mapped overhead line, marked on screen as estimated positions. A Pylons switch in GRID returns your stylised dark look exactly. You also get sharper satellite ground, project sizes shown as "not stated" instead of 0 MW, two extra views, a way to GridAtlas and back, and "Walk here", which opens Grid Explorer's walk at the same spot. A LiDAR relief from measured 1 m heights around Cleve Hill is included but not on by default.

How it is kept has changed too. Every release now has its own dated folder with a fingerprint of every file, and one small pointer file decides which you see. Last night's version is still published at https://code.globalgrid2050.com/explore-code/pilot-202612070045-05bac4e/. If anything is worse, one revert of commit 5e6c11a brings it back in about a minute instead of an eighteen-minute rebuild.

One honest caution. Automatic checks in Safari's engine, the one your iPhone uses, did not see the pylons stand, and found the picture much darker than in Chrome. Pylons on an iPhone are therefore unproven. Please tell us what your phone shows; finding the cause comes first today.

GridAtlas live is generation 202612062355, your V9.216 with the button that opens Drone View in 3D: https://gridatlas.globalgrid2050.com/atlas/. The coordinator made it live under your delegated authority. Please reply "accept" or "revert"; reverting is one commit, revert 1bccceba. Grid Explorer is at https://globalgrid2050.com/energy-transition-simulator/202612062324/overlay.html. A candidate with walk fixes is built and waits for a merge.

Not done: the LiDAR substation models (the pipeline is merged, but no build has produced one yet), the new ground to the horizon (its own check failed over the sharper ground), and the new grid engine, which is not yet in any release.

What we need from you: accept or revert GridAtlas, try Drone View 5 on your phone, and tap the permission prompts waiting on it so the agents can read the live site again. Next, the swarm works only on your three things: the near-VR grid over satellite pictures, LiDAR shaping pylons and substations, and walk mode inside Drone View.
