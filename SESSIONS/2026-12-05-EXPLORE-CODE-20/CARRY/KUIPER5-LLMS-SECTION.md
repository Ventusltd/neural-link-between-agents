> Carried verbatim by VELLUM-53 at 2026-12-06T01:34Z from session-local `/tmp/vk/kuiper5/llms-section.md` (sha256 `a28694a9d36044176c3ef7c0420edb5db786c4522aebb9f2c059afec73d26243`, 946 bytes). Author: TACHYON-29. Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable.

## Kuiper (agent API)

Kuiper draws every repository as a universe; the same data is a static API for agents. Find any file in 1-2 fetches.
- Guide: https://ventusltd.github.io/cosmic/explore-code/kuiper/llms-kuiper.txt (worked examples from this build)
- https://ventusltd.github.io/cosmic/explore-code/kuiper/api/lookup.json: path -> id per repository, VEDIC word -> ids ("where is X", 1 fetch)
- https://ventusltd.github.io/cosmic/explore-code/kuiper/api/index.json: repositories, counts, entry points, communities, cross-repository links
- https://ventusltd.github.io/cosmic/explore-code/kuiper/api/<slug>.json: each file's id, key, blob, ordinal, role, reach, uses / used_by, canonical / near copy, community, Clarity group, VEDIC words, section page and view (large repositories: shards <slug>.pN.json, body i in shard i // 250)
- Hand a person the exact view: https://ventusltd.github.io/cosmic/explore-code/kuiper/<slug>.html#file=<path>
