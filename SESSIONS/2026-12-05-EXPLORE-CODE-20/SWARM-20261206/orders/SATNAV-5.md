# SATNAV-5: five Opus lanes study the SatNav app and build a steering compass (owner, 21:42)

Owner, verbatim: "Then ask another 5 agents to study the satnav app and advise which code can be adopted in drone view if any to help us navigate better and more easily and if a direction compass can help or not? A steering compass is a new app that we need to develop for drone view for example if we want to manually fly somewhere it should point in that direction"

Sources: the SatNav repo (Ventusltd/satnav, clone /home/claude/src/satnav), GridAtlas's SATNAV (preview generations), Drone View's own pilot-compass.js, pilot-goto.js, pilot-subfind.js, pilot-hyperjump.js (cosmic). Photon rule: adopt by vendoring verbatim with repo@sha or by linking, never by copying and editing.
S1 SatNav's search and routing: what finds a place, how it ranks names, how it gives directions; what Drone View should adopt.
S2 SatNav's screen: how it shows where you are, where you are going and how far; what fits Drone View's top strip without a new button.
S3 Does a direction compass help? Evidence from the owner's recordings, the testers (T01, F1 to F5) and the controls rule (V1): when a person flies by hand toward a target, what goes wrong, and would a pointer fix it.
S4 Build the steering compass: when a target is set (a tapped card, a name found, Thorpe Marsh), a small pointer in the existing compass shows the direction to the target relative to the heading, with distance in words; it never steers by itself; one hand; no new permanent button; loads after first paint; honest (straight-line distance, labelled so).
S5 Integrate and test: S4's compass with SatNav's adopted pieces, a no-browser journey (fly by hand to Thorpe Marsh following the pointer), the size limit (B14), and the next-version order.
