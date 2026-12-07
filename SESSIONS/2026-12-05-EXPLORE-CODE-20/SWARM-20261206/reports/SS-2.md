# SEE-3 SS-2: See Through's deep-link contract, so Drone View can link in without changing See Through

By SS-2, a study lane of SEE-3, 7 December 2026, written 10:40-11:20Z by the machine clock. Study only: nothing was built, committed in a code repository, or pushed outside Neural.

**Sources, pinned.** Ventusltd/kuiper-belt@55cd1ee (origin/main after `git fetch`).
- see-through/202611020012/: descent.js 5a81bceb, kuiper-law.js 180da0cc, index.html b069ce1d, model.js f4f93e96, pf.js 786a9caf.
- The stable pointer see-through/index.html is 3017bdeb, and cosmos/wafer-meta.json is 2053a8f6.

**Keys.** d = descent.js, k = kuiper-law.js, p = the pointer see-through/index.html, e = the edition's index.html.

**Method.** I ran the real descent.js, unchanged, in Node (scripts and outputs in school/SEE-3-SS-2-work/):
- harness.cjs gives the page a small fake DOM and a fake clock. It drives the page's own requestAnimationFrame loop, so `linkFields`, `readLink`, `linkKey`, `flyTo`, `frame`, `arrive`, `writeLink` and `setView` all run as shipped.
- MapLibre and see3d are stubs that only record calls. The map's `load` event is fired at 3 s unless a case says otherwise.
- Times are on that clock, counted from the moment the page reads the link. Real page load and downloads come before that and are not included.
- No browser was run.

## For STV-1, in seven lines

1. **The link.** `https://ventusltd.github.io/kuiper-belt/see-through/202611020012/#key=<k>&space=63340120796&sub=<sub>&view=3d`, where `k = Math.floor((j + 0.5) * 63340120796 / 20000)` for Drone View row j.
2. **sub must never be empty.** Use the row's name, `encodeURIComponent`-encoded. For an unnamed row (1,340 of 5,800, **including Thorpe Marsh 3458 and 3459**), use a placeholder such as `Substation 3458`. With `sub=` empty, See Through does not fly at all (section 6.1).
3. **Always send `space`.** The sky behind the keys grows about twice a day. With `space`, all 5,800 rows land on the right row whichever sky the page is on. Without it, 5,799 of 5,800 fall back to a name search, so the second Drax lands on the first (section 2).
4. **Send no other field.** Any field outside `sub`, `key`, `space`, `repo` and `view` shows "LINK FIELD <NAME> NOT UNDERSTOOD" during the descent.
5. **It never lands straight in 3D, and no link can skip the descent.** The descent is a fixed 10.0 s; 3D starts at 10.0 s if the map has loaded by then. The model then builds for 5.6 to 9.6 s more. The descent can start up to 4 s late if cosmos/wafer-meta.json is slow.
6. **History.** See Through only ever uses `replaceState`, on arrival and when cleared, so one back gesture returns to Drone View. Its X button never returns to Drone View: it goes to the Kuiper (cross-origin referrer, d:1005-1012).
7. **Edition.** The newest is 202611020012. see-through/ forwards to it with the hash, but that is a hand-moved pointer (p:12). Linking the dated folder freezes the contract.

## 1. The fields (d:907-929)

`linkFields` (d:907-915) does the following:
- It reads only `location.hash`; the query string is ignored.
- It splits the hash on `&` and each part at its first `=`. A `+` becomes a space, then the value goes through `decodeURIComponent`; if that throws, the raw text is kept.
- `sub`, `key`, `space`, `repo` and `view` are kept, case-sensitive. When a field appears twice, the last value wins. Any other name is collected as bad.

| field | what the page does | checks and messages |
|---|---|---|
| key | Identity. It puts an amber ring at the key's place. If the key is substation j's star, it fills the box with j's name and remembers j (d:930-945) | `/^\d{1,15}$/`, else "LINK FIELD KEY NOT UNDERSTOOD". If k ≥ SPACE: "KEY k IS BEYOND THIS SKY (SPACE S)". A key that is not a substation's star: "KEY k · A LINE OF CODE, NOT A SUBSTATION" |
| space | The sky the key was cut under. If it differs from the page's sky, the key is remapped (d:934-938) | `/^\d{1,15}$/`, else "LINK FIELD SPACE NOT UNDERSTOOD · " and space is ignored. 0 is silently ignored |
| sub | If key named a substation **and sub is non-empty**: fly to the key's row; the key wins over the name (d:925). Otherwise: type sub (cut to 80 characters) and press GO, which picks the first exact lower-case name, else the first name that contains it (d:414-425) | no match: "NO SUBSTATION NAME HERE CONTAINS THAT. TRY ANOTHER NAME" |
| view | `kuiper`, `map`, `sat` or `3d`. While a flight is running it is kept until arrival (d:927, d:899); with no flight it is applied at once | anything else: "LINK FIELD VIEW NOT UNDERSTOOD" |
| repo | Lights a repository's stars, using ../../cosmos/repos.tsv and wafer.tsv | irrelevant here: do not send |

- **Reading order** (d:916-929): repo, then key, then sub, then view. Finally, if no other note is showing, the first bad field is named.
- **When it is read.** The link is read only once the names are loaded *and* the sky is settled (`S.linkWait = 2`, d:1205-1214). After that, it is read again on every `hashchange` whose hash differs from the page's own link (d:1213).

## 2. key, space and keyOfSub(j)

- **The formula.** `keyOfSub(j) = S.subKey[j]` (d:110). `cutStars` sets `subKey[p] = Math.floor((ki + 0.5) * SPACE / NRULE)` (d:972-983), with NRULE = 20000 (d:26) and ki = p for every p < 5,800 on phone and desktop alike. So **keyOfSub(j) = Math.floor((j + 0.5) * SPACE / 20000)**.
- **Measured.** That expression equals the page's own `subKey(j)` for all 5,800 rows under both skies, and phone (12,900 stars) gives the same keys as desktop (20,000 stars) (rows.txt).
- **SPACE is not fixed.** The page opens with the frozen `KuiperLaw.constants.SPACE` = 63,340,120,796 (k:40, d:1043). It then fetches ../../cosmos/wafer-meta.json (`cache: 'no-store'`, 4 s timeout, d:989-1002) and switches to that file's `address_space` if it arrives in time, before anything is chosen.
- **How the sky moves.** At 55cd1ee address_space is 123,012,491,777. It was 120,659,523,237 at a44a0af (20:41Z yesterday) and 120,091,346,134 at 371441c. The engine changes it about twice a day (08:00Z and 20:40Z commits). If the file is unreadable or later than 4 s, the page keeps the frozen sky.
- **What Drone View cannot know** is which of the two skies the page will settle on. `space` covers both: linkKey finds the star index j from (k, space) and recuts it under the page's sky (d:934-938).
  - Measured with the real page, every row j with `&sub=x` (remap.txt):
    - live page, frozen-sky link with space: 5,800 of 5,800 land on row j;
    - frozen page, live-sky link with space: 5,800 of 5,800;
    - same sky, with or without space: 5,800 of 5,800;
    - **other sky without space: 1 of 5,800.** The key no longer names a star, so the page searches sub instead ("x" lands on row 35). With sub=Drax for row 1368, it lands on row 1182.
  - With space present, the remap is silent: the "STAR KEY REMAPPED" note is cleared by the flight (d:925).
- **Recommendation.** Compute keys with the frozen 63340120796 (k:40) and always send `&space=63340120796`.
  - This needs no network and gives fixed test vectors forever.
  - The page rewrites the hash to its own sky on arrival.
  - Use exactly `Math.floor((j + 0.5) * space / 20000)` (multiply, then divide), so the doubles match bit for bit.
- **Names.** The page's names (grid-data.js) are identical strings to GridAtlas atlas-v9 grid_substations.geojson `name` for all 5,800 rows (names.cjs). So Drone View's own row name can go in sub.

## 3. Landing: descent first, then 3D, and how long it takes

Measured with the real frame loop, phone layout, for the vector links (vectors.txt):

| time after the link is read | what happens (code) |
|---|---|
| 0.02 s | `flyTo(j)`: the flight starts straight in phase `down`, because the page is at the stars (d:427-435). Caption "DOWN TO THE SUBSTATION" on a phone, "DOWN TO <NAME>" on desktop |
| 0-1 s | the stars hold |
| 1-3.3 s | the stars gather into the grid |
| 3.3-4 s | the fall to town level |
| 4-6 s | held at town level, labels showing |
| 6-8 s | the final fall (flightDepth, d:438-447) |
| 8.0 s | switches to SAT, the satellite view (d:550) |
| 10.0 s | `arrive()` (d:551, d:894-900): `replaceState` writes `#key=<k>&space=<S>&sub=<name>` (no view). Then `view=3d` calls `enter3d` and see3d starts. Measured: `SeeThrough3D.enter` at 10.03 s with rec i = j, for every vector |
| 10.0 s + 5.6 to 9.6 s | see3d builds the model. Its T timeline ends at 9.55 s (3446), 9.43 s (3458), 9.55 s (3459), 5.59 s (530), 9.19 s (1182) and 6.55 s (1368) (model.js unchanged, site-rows.json, osm = null). The clock is backdated up to 1.8 s once the data has arrived (FOR-ST3 section 7). Orbit starts at end + 0.6 s |

- **The total.** About 10 s of descent, then roughly 6 to 10 s of build. Before all of that come page load, grid-data.js (587 KB) and the wafer-meta answer; their phone cost is SS-7's.
- **If the map is not ready at 10.0 s, the page stays in SAT for good.** `enter3d` says "MAP LOADING" and returns (d:375). The link's view is used up at arrival and the automatic retry is one-shot too (d:551, d:567).
  - Measured with the map ready at 12 s: the caption is "MAP LOADING" at 10.03 s and the view is still `sat` at 16 s, in3d false.
  - Offline (map never ready): the same, measured. By the code, the page's own note "REAL MAP NEEDS THE INTERNET" also appears 9 s after the map was created (d:341, d:844-852).
  - The visitor can still press 3D (or the 4 key) once the map is in.
- **If wafer-meta.json hangs**, the link is read at the 4 s timeout: the flight runs 4.02 to 14.03 s, on the frozen sky (measured).
- **Without `view`**, arrival enters 3D in the same frame anyway: `arrive` sets auto3d, then d:551 sets it to now (measured: in3d at 10.03 s). So `view=3d` matches the default. It also forces 3D if the visitor touched a view during the flight. Keep it, as SEE-2 says.
- **Quirk: `view=sat` does not stop in 2D.** At 10 s the view is already `sat`, so `setView('sat')` returns before marking the view as chosen (d:357). Auto-3D then follows (measured: in3d true). `view=map` would stop in 2D.

## 4. Can a link skip the descent? No

- **No field skips it.** The grammar has none, and an extra field only adds a "NOT UNDERSTOOD" note. `view=3d` waits for the flight (d:927).
- **Without a flight, 3D refuses.** A key alone gives no flight, and then `view=3d` gets "CHOOSE A SUBSTATION FIRST" (d:374).
- **The flight is driven by absolute time** (d:546-552) and there is no reduced-motion path.
- **The visitor can cut it short**, by wheel, pinch, ▲▼ or the arrow, Home and End keys (d:1094, d:1120, d:1144, d:1158-1161). But that cancels the flight: `arrive()` never runs, so there is no auto-3D and no link written.
- **Inside 3D**, a tap or the space key skips see3d's build-up (FOR-ST3 section 7). That is a See Through gesture, not a link field.
- The debug hooks on `window.__descent` (`jumpD`, `fly`, `view`) cannot be reached from another origin.
- A skip would need a new dated See Through edition (SS-9's lane).

## 5. History and back

- **See Through never adds history entries.** There is no pushState; there are two replaceStates:
  - on arrival, writeLink (d:906, called at d:898);
  - when the X clears the chosen substation, which writes the path with no hash (d:459).
- **The pointer adds none either.** see-through/ uses `location.replace` (p:12), so it leaves no entry of its own.
- **So with Drone View opening See Through in place** (assign or href, never `location.replace`), history is [Drone View #at=..., See Through]. **One back gesture returns to Drone View** from the descent, from 3D, or after arrival.
  - Exception: links followed inside See Through do push entries. These are the "STAR KEY <k> · OPEN IT ON THE KUIPER" row (`../../editions/#key=<k>`) and the X at the stars.
- **What the X (and Escape, d:1151-1153) does** (`back`, d:448-460):
  - in 3D: to SAT;
  - with a substation chosen: back to the stars, hash cleared;
  - at the stars with nothing chosen: `goHome()`.
- **goHome** calls `history.back()` only for a same-origin referrer that is not See Through. Drone View is code.globalgrid2050.com and See Through is ventusltd.github.io, so it always runs `location.href = '../../editions/'`, the Kuiper, as a new entry (d:1005-1012). **The X never returns to Drone View; only back does.** Making it return would need a new edition (SEE-2 item 3).
- **After arrival the URL holds the page's own link**, on the live sky and without view. A reload replays the descent, then auto-3D.
- **bfcache.** Nothing in descent.js or see3d.js listens for unload, beforeunload, pagehide or pageshow. Restoring Drone View is SS-4's lane.

## 6. Bad or unknown links: what the page shows

Each case below was run in a fresh page (vectors.txt). The page never errors: it stays among the stars with a note under the box, or it flies.

| link | result |
|---|---|
| `#key=<k>&space=..&sub=&view=3d` (unnamed row 3458, exactly as See Through writes it) | **no flight.** Note "STAR KEY REMAPPED · SKY 63,340,120,796 → 123,012,491,777 · THE STAR THAT LANDS ON SUBSTATION 3458 (NO NAME IN THE PUBLIC FILE). PRESS GO". Caption "CHOOSE A SUBSTATION FIRST". The box is empty, so GO gives "TYPE A SUBSTATION NAME, THEN GO" (by the code, d:419-421) |
| `#key=<k of 1368>&space=..&view=3d` (key only) | **no flight.** Note "... THE STAR THAT LANDS ON DRAX. PRESS GO" and "CHOOSE A SUBSTATION FIRST". GO then searches the name (d:1070, d:419), so it would land on Drax 1182, not 1368 |
| `#key=abc&sub=Drax&view=3d` | the key note is overwritten by the search, which flies to 1182 silently |
| `#key=-5&space=..&view=3d` | "LINK FIELD KEY NOT UNDERSTOOD", stays at the stars |
| `#key=999999999999&space=..` | "KEY 999,999,999,999 IS BEYOND THIS SKY (SPACE 123,012,491,777)" |
| `#key=12345&space=..` | ring only, "KEY 12,345 · A LINE OF CODE, NOT A SUBSTATION" |
| `#key=<k>&space=x&sub=Drax` | space ignored, so the key is read on the page's sky and does not resolve; the name search lands on 1182 |
| `#sub=Nowhere%20At%20All&view=3d` | "NO SUBSTATION NAME HERE CONTAINS THAT. TRY ANOTHER NAME", stays at the stars |
| `#sub=Drax` | 1182, the first exact match. 1368 cannot be reached by name |
| `#sub=thorpe` | 353 "Thorpe Grid", the first name containing it. Not Thorpe Marsh |
| `...&view=vr` | flies; "LINK FIELD VIEW NOT UNDERSTOOD"; auto-3D anyway |
| `...&view=3d&from=drone` | flies to the right row; "LINK FIELD FROM NOT UNDERSTOOD" shows during the descent |
| `#Key=...&sub=Drax` | Key counts as a bad field: "LINK FIELD KEY NOT UNDERSTOOD", and the name search goes to 1182 |
| empty hash | the stars, caption "SEE THROUGH" |
| name with `&` (row 3103 "Broadoak Primary & Switching Station") | lands on 3103 and round-trips (`%26`). A literal `+` must be sent as `%2B` (d:911); encodeURIComponent does this |

### 6.1 The unnamed-row trap (the one point that matters most here)

- **The rows.** 1,340 of the 5,800 rows have no name. Two of them are at Thorpe Marsh:
  - **3458** (275 kV, 142 m from the owner's pose at bearing 300.8, dead ahead and nearer than 3446);
  - **3459** (400 kV, 333 m away, bearing 279.8).
  - For comparison, 3446 "Thorpe Marsh" (66 kV) is 243 m away at bearing 300.8, and 530 (400 kV) is 463 m away at bearing 232.2.
- **Why they fail.** See Through's own link for such a row ends `&sub=`. `readLink` flies by key only when sub is truthy (d:925), so that link does not fly.
- **The fix, on Drone View's side:** send any non-empty sub. The key still wins. The box shows the sub text (d:925, `D0.names[i] || sub`), so make it honest, such as `Substation 3458`.
  - If the key ever failed to resolve, that text matches no name and the page says so, instead of landing somewhere else.
  - Measured: 3458 and 3459 land correctly with it on both skies.
- On arrival the page rewrites `&sub=`, so a reload inside See Through would not fly. That is See Through's own limitation and does not affect Drone View.

## 7. The newest edition, and whether see-through/ always serves it

- **Editions.** 202610050356, 202610050513 and 202610050609 have no hash reading at all (no hashchange, readLink or location.hash). 202611020012 (b556e48, "pointer moved") added the links and is the newest; its folder is unchanged since b556e48.
- **The pointer** (p:7, p:12) stores the referrer in sessionStorage, then runs `location.replace('202611020012/' + location.search + location.hash)`.
  - Its no-script fallback, `<meta http-equiv="refresh" content="0; url=202611020012/">`, drops the hash. See Through needs script anyway.
  - It "always serves the newest" only because it is moved by hand with each edition (README: "The stable link above always opens the newest dated folder").
  - Dated folders are kept unchanged.
- **Advice.** Link the dated folder 202611020012/:
  - its contract is frozen;
  - it saves one hop;
  - a future edition cannot change what Drone View's link means.
  - Moving to a newer edition is then a deliberate Drone View change, with its own vectors. If the owner prefers the stable link, the same hash works through it today.
- **Live check.** GitHub's deployments API shows github-pages deployed 55cd1ee at 08:29:28Z today, and the "pages build and deployment" run for 55cd1ee concluded success. So the live site should match what is read here.
- I could not fetch the live pages. Two tools refused, word for word:
  - curl to ventusltd.github.io: `HTTP/1.1 403 Forbidden (agent proxy: no rule or network setting allows this host)` and `curl: (56) CONNECT tunnel failed, response 403`.
  - `gh api repos/Ventusltd/kuiper-belt/pages/builds/latest`: `{"message":"Access to this GitHub API path is not permitted through this proxy.","documentation_url":"https://docs.anthropic.com/en/docs/claude-code/github-actions"}gh: Access to this GitHub API path is not permitted through this proxy. (HTTP 403)`.

## 8. Test vectors (row, then expected link)

BASE = `https://ventusltd.github.io/kuiper-belt/see-through/202611020012/`; frozen sky 63340120796. Each link was run in the real page on the live sky (123,012,491,777) and on the frozen sky (wafer-meta unreadable). Each landed on its own row and entered 3D at 10.03 s.

| row | name, kV | expected link (BASE +) | arrival hash written by See Through at 55cd1ee (live sky; changes about twice a day) |
|---|---|---|---|
| 3446 | Thorpe Marsh, 66 | `#key=10915086316&space=63340120796&sub=Thorpe%20Marsh&view=3d` | `#key=21198127645&space=123012491777&sub=Thorpe%20Marsh` |
| 3458 | (no name), 275 | `#key=10953090388&space=63340120796&sub=Substation%203458&view=3d` | `#key=21271935140&space=123012491777&sub=` |
| 3459 | (no name), 400 | `#key=10956257394&space=63340120796&sub=Substation%203459&view=3d` | `#key=21278085765&space=123012491777&sub=` |
| 530 | Thorpe Marsh Substation, 400 | `#key=1680096704&space=63340120796&sub=Thorpe%20Marsh%20Substation&view=3d` | `#key=3262906344&space=123012491777&sub=Thorpe%20Marsh%20Substation` |
| 1368 | Drax, 132 (the second Drax) | `#key=4334047765&space=63340120796&sub=Drax&view=3d` | `#key=8417129749&space=123012491777&sub=Drax` |
| 1182 | Drax, 400 (the first Drax; `#sub=Drax` lands here) | `#key=3744984642&space=63340120796&sub=Drax&view=3d` | `#key=7273113576&space=123012491777&sub=Drax` |

For 3458 and 3459 the placeholder text is a proposal: any non-empty text works. SS-3 and SS-5 may prefer other wording.

## 9. Checks STV-1 can hold (for SS-8 and SS-10)

1. A data check on the vectors above: the key formula, `space=63340120796` present, sub non-empty, and no field outside `key`, `space`, `sub` and `view`.
2. In Chromium and WebKit, open each vector and wait about 12 s. Then expect the hash to be the arrival hash for that row, and see3d's caption to show the row (or `__descent.state().T === row`, which is readable only from the See Through page itself, not from Drone View).
3. A back step returns to Drone View's `#at=` (SS-4).

Not changing See Through: nothing above needs a See Through change. These are proposals for a future dated edition (SS-9):
- fly on key alone, or with an empty sub;
- make `view=sat` stick;
- retry 3D when the map arrives late;
- add a skip-descent field;
- send the X back to a cross-origin opener.

## What was done, and what was not

- **Done.**
  - Read descent.js (the link, flight, arrival, back and sky code), kuiper-law.js, both index.html files and both READMEs.
  - Ran descent.js unchanged in Node, in over 50 fresh pages plus 46,400 hashchange re-reads; ran model.js for the six vector rows; compared all 5,800 names with atlas-v9.
- **Not done.**
  - No browser, so there is no real network, MapLibre or WebGL timing. The map was assumed ready at 3 s.
  - The see3d build ends are model.js figures without Overpass detail; the live page asks Overpass for these sites.
  - No live fetch: refused, as quoted in section 7.
