# Finding: by name, postcode, project, typo (context page, kept by TF8)

Updated 00:25Z, 7 December 2026, machine clock (UTC). **Parked:** order VR-1 (owner addendum 59, 00:17Z) stops finding and search for tonight. This page records where finding stood, so that the work can restart without losing context. Nothing was built, committed or pushed by TF8.

## What works (measured)
T06's journey (pkg/T06 6e5b134, `headless/journeys/finding.mjs`), default six places, run headless by TF8 at 00:13 to 00:20Z with the place search stubbed:
- **train/5-pre 42d85f6:** "headless finding (T06): 4 FAILED". Find gives the exact name first for 6 of 6 places. GO gives it first for 3 of 6 (Knocknagael, Commercial Road, Thorpe Marsh). Postcode puts the place in Find's nearest list for 6 of 6. The REPD panel shows the project first for 5 of 6. All 9 flights end in a hover, median 3.6 s.
- **pkg/FX1 52bf0ca** (train/5-pre, plus landmarks restored and FX1's tap-and-find fix): "7 FAILED". GO now lists the right site first for **6 of 6** (it calls Find's matching over all sites, which closes B03's 1,277-site limit). T06 still scores 0 of 6, because GO's new rows carry neither a graph id nor coordinates and the journey cannot place them (distance null). This is a gap between the product and the test, not a worse product. Fix when finding resumes: end each row's `<small>` with "lat, lon", which the journey already reads. Do not change the journey.

## What is broken (open, owner of the fix in brackets)
- **GO says that a site is absent.** train/5-pre says "No substation of that name in the grid network either", and FX1 says "No substation or project of that name either". Unknown must never read as none. Suggested wording: "No substation of that name among the 5,800 GridAtlas lists. It may be there under another name, or not mapped." [finding package, parked]
- **Exact name below a near one.** In Find, Whitelee Wind Farm Extension Substation lists Whitelee Wind Farm first (T06, full run). FX1's draft fix is a hunk, untested against T06: /tmp/vk/build/FX1/HUNKS/t06-exact-names.diff. [FX1 draft, parked]
- **The REPD panel lists a Cleveland school above Cleve Hill Solar Project** (rank 2 on both trees). Covered by the same FX1 hunk (+2000 when the whole name matches). [parked]
- **A typing slip finds nothing:** 0 of 6 here, 0 of 30 in T06's full run, in both boxes. Not built. [parked]
- **GO cannot search REPD project names:** 0 of 6 (expected failure in T06). [parked]
- **Vicinity's same-name, same-point dedupe hides separate REPD projects,** for example Cleve Hill's 150 MW battery (REPD 7856). Found by T10; not built. [parked]
- **The nearest list at the whole country** is measured round the view centre over Herefordshire: none of T06's places in it on train/5-pre, one (Commercial Road) on FX1. [judgement, parked]

## Evidence
Logs and finding.json for both trees: SW/runs/TF8/t06-baseline-runs.tgz (source /tmp/vk/build/TF8/runs/).
Command: `PILOT_THEME=<tree>/tools/explore/theme nice -n 10 node <pkg/T06>/tools/explore/theme/headless/journeys/finding.mjs`
