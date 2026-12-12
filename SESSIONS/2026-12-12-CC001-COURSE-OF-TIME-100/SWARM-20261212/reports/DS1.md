# DS1 (public): survey-use notice and safety wording for GridAtlas navigation

State: READY (node evidence only). No push, no pull request, no product change.

- Inventory of every notice, caveat and attribution in the walking generation 202612121650 and its waypoint-map, compass, field-survey and saved-plan cartridges. There is no first-use notice today.
- Wording drafted in plain British English: a first-use notice in two lengths (93 and 222 words) with one "I understand" button; one persistent line, "Advice only · not a right of way · check access · © OpenStreetMap contributors, ODbL", linked to the OpenStreetMap copyright page; an About statement placed in the existing access disclosure (no new button); a repository document.
- Limits: this is not legal advice. A notice reduces misunderstanding but does not by itself remove responsibility. A solicitor should review it before public use (consumer law, occupiers' and employers' duties, data licence attribution, accessibility, record keeping, differences in Scotland).
- Safeguards: motorways, trunk roads and private or no-foot ways are already excluded from walking routes. Unmapped lead-ins, "No mapped path within 200 m" and cause words are queued. Missing: a refusal in words near motorways and railways, a warning for fast roads with no pavement, substation no-go areas, a check of the lead-in for obstacles, and a display of snapshot age.
- Hunk for the GridAtlas builder: new files only. A notice module, a new cartridge and a three-change diff for the next start-walk derivative. Guidance cannot start until the notice is acknowledged. The acknowledgement is stored per wording version. If storage fails, the notice is asked each session and never skipped.
- Tests (node, simulated DOM): notice 16 pass on the hunk (12 fail on the base, as expected); walking rules 28 pass, and they fail when trunk roads are switched on.
- Not run: browser, handset, screen reader.
