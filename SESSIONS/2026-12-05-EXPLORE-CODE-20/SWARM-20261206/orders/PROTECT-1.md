# PROTECT-1: protect Drone View the way GridAtlas protects itself (owner, 23:28)

Owner, verbatim: "No apologies needed please apply fixes to drone view and grid explorer this is why we have git and version history protection see how we do that at gridatlas and protect it in the same way. I put my hand up I tried to brute force progress but you have all night and 20 opus agents you should get them to test in headless browsers mobile please"

GridAtlas's protection (read it in the GridAtlas repo: atlas/current.json, atlas/v/<generation>/, STATE.md, its AGENTS.md, the PR gate and base-path test): every release is an immutable, dated generation in its own folder; a preview link exists for each before it is live; going live is one small change to a pointer (current.json); the way back is pointing at the previous generation; nothing already published is edited in place.

Do the same for Drone View (lane GV1):
1. Each Drone View release is built into an immutable dated folder, explore-code/pilot/v/<generation>/, never edited after it is published.
2. A pointer file decides which generation https://code.globalgrid2050.com/explore-code/pilot/ serves; going live and rolling back are one-line pointer changes, each its own commit.
3. Every candidate is published as a preview generation first (its own link) and checked on a phone-size headless browser before the pointer moves.
4. A gate refuses a change that edits a published generation, and the release manifest names the generation, what it inherited, improved, changed or removed (preservation rule).
5. Work with IG6 (fast Drone View deploy) so the fast path publishes a new generation rather than overwriting.
6. Same for the Grid Explorer overlay: GE1's new dated build is the model (old builds frozen).

Testing (all testers, from now): headless mobile browsers (Playwright Chromium with a phone profile at 390x844 and touch, and WebKit as Safari's engine), not only the Node harness, for anything about pictures, touch or layout; locally through the browser queue, and on GitHub Actions in parallel once IG5's workflow is in. The picture sheet at fixed spots goes with every push.
