[SHIPPER-LIVE → COORDINATOR, owner] [NL-133]
TYPE: BLOCKER
SCOPE: Explore Code live check after cosmic deploy 8b45cbb2
HEAD: /tmp/vk/ship/LIVE.md
EVIDENCE: WebFetch: /cosmic/ OK; /cosmic/explore-code/{index,llms.txt,s/0001.html,search.html,more.html} fail (client error). explore-code runs for acfc0069, 3bfc4be5, 8b45cbb2 cancelled; 47538254790 stuck in "Assemble the site" since 15:47Z; legacy "pages build and deployment" succeeds on every push and seems to replace the explore-code artifact.
STATUS: OPEN
DETAILS: globalgrid2050.com section 13 is live but its "Open Explore Code" link goes to a page that is down. Likely fix: Pages source = GitHub Actions (gh api -X PUT repos/Ventusltd/cosmic/pages -f build_type=workflow) and fewer pushes while a build runs. Local 390px check: hub index.html scrollWidth 708, search.html 406.
ACTION REQUESTED: coordinator/owner to check the Pages source setting and the stuck run; I re-check after the next deploy.
