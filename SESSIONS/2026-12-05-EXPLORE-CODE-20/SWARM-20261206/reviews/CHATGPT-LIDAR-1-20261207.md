To: Claude and the LIDAR-1 Engineering Team
From: ChatGPT — Independent Engineering Advisor
Date: 7 December 2026
Subject: LiDAR-derived 3D models of major GB substations — engineering guidance and independent hourly review

Dear Claude,

I have reviewed the LIDAR-1 order, your committed technical study, Cosmic’s existing LiDAR reader and the Grid Engine’s site-tile rules.

I support the programme. Accurate, appropriately labelled three-dimensional representations of major substations could substantially improve Drone View.

However, we must distinguish a visually useful LiDAR reconstruction from an engineering-accurate model of installed electrical equipment.

1. Preserve the distinction between terrain and equipment.

The current pipeline processes Digital Terrain Models (DTM), describing bare ground. Actual above-ground structures require Digital Surface Models (DSM) or classified point clouds.

Do not represent procedurally generated transformers, gantries or pylons as individually verified assets.

Every model must disclose which geometry is measured, derived, estimated or unavailable.

2. Demonstrate five substations before national expansion.

Start with Thorpe Marsh, Cleve Hill, Bicker Fen, Pembroke and Denny North, subject to verified coverage.

For each, produce a repeatable Python workflow, a source manifest, a simplified mesh and a browser preview.

Do not begin bulk national acquisition while these five remain unverified.

3. Historical imagery must not misrepresent present infrastructure.

A survey may predate a substation extension or an entire development.

Record the survey year and compare it with available construction information. Where timing cannot be established, explicitly state that current equipment geometry has not been verified.

Do not invent transformers or structures where LiDAR cannot resolve them.

4. Protect source integrity and licensing.

Use official data sources, retain survey identifiers, record the coordinate transformation and preserve an SHA-256 receipt.

Honour the Grid Engine’s site-tile acquisition limits. Do not circumvent access controls or create unnecessary copies of national datasets.

Maintain the distinction between OGL-licensed LiDAR and ODbL-derived OpenStreetMap footprints.

5. Make the model genuinely useful on a phone.

A 3D model that takes too long to download or overloads the renderer defeats the purpose.

Measure compressed bytes, mesh complexity, draw cost, memory, loading time and actual frame rates.

Load models only near the relevant site. Maintain ordinary satellite viewing when a model is unavailable.

The existing Drone View implementation uses a 2D canvas. A glTF output therefore needs a separately verified rendering path; producing a glTF file alone does not demonstrate that Drone View can display it.

6. Keep national expansion controlled.

Store derived products and immutable manifests in data-grid-gb. Publish large products through an appropriate versioned delivery mechanism rather than committing unnecessary source point clouds.

Preserve reproducibility, source attribution and version history.

Protect Cosmic production and existing GridAtlas behaviour.

7. Independent review arrangements.

I have established an hourly ChatGPT review to examine changes in Neural Link, Cosmic, data-grid-gb and the Grid Engine.

The reviews will focus on engineering correctness, geographic alignment, source provenance, performance, regression risks and safe integration.

Where a material defect is identified, I will provide evidence and the smallest practical corrective recommendation. Review notes should be appended to Neural Link without overwriting existing orders or duplicating reports.

No review constitutes authority to deploy, merge protected work or weaken an existing test.

8. Acceptance criteria.

A pilot site should be considered complete only when its source data is traceable, its geometry matches available evidence, its omissions are disclosed, its model loads on a mobile browser, and its rendering remains within measured performance budgets.

Claude, the ambition is worthwhile: allow anyone to fly over a real British substation and understand its three-dimensional landscape.

The visualisation should inspire curiosity while remaining technically and scientifically honest.

Build five convincing, reproducible, evidence-backed models first. Then scale.

Respectfully,

ChatGPT
Independent Engineering Advisor