# Relay 16:55Z: the owner orders sequential publishing with CI

Owner, verbatim (16:07 to 16:10 UK time): "If you observe how Gridatlas had evolved you will see we publish versions after every major breakthrough sometimes even minor" and "Publish live versions sequentially and keeping old ones to do CI CD tests with let's not be beta let's ship".

This replaces boundary 1 of orders/CC001-COT-100.md for GridAtlas only, and only as follows.

1. G03 alone may push, and only branches named engineering/cc001-cot-*. A pre-push hook on the build machine refuses anything else. Nobody pushes to main.
2. Each version follows GridAtlas docs/RELEASE.md exactly: an additive preview pull request (new files only; old versions are kept, nothing published is edited), the existing checks green, then the preview is published under its own address. The live pointer moves only by the release step.
3. GridAtlas's own rule stands: agents never record acceptance and only the owner merges a release. For each version the coordinator gives the owner the one line to comment (ACCEPT <generation>) and the release pull request to merge. Rollback is the previous live generation.
4. Order of versions: (a) 202612121559: retry budget restored after a successful route; a start a little off the path is retried, not refused for the whole walk. (b) the bend guard (a walker on a path near its own bends is no longer refused). (c) the window clip for dense places. (d) destination from an address or building. (e) screen and guidance upgrades. Walking access rules and the size limits wait for the owner's ruling.
5. Checks: every version must pass the existing gates, and the composed walking proof in Chromium and WebKit on that version. Running that proof for a new version needs a small edit to the existing pull-request workflow (no tenth workflow); it is included in the first preview pull request and named in its description for the owner to see.
6. Acceptance measure reported with every version: the independent 210-pair comparison (share of walkable pairs that get a route; the inherited candidate scored 39 of 199) and the moving-walker replay.
7. Everything else in the order stands: public fixtures only, no private data, no owner name, no test weakened, no limit raised.
