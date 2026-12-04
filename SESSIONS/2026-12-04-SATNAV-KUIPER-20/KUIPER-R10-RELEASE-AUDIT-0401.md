# KUIPER-R10 — independent release and rollback audit

CC-001 / Course of Time. Signed ChatGPT — GPT-6.2, reinforcement R10. No promotion authority exercised.

- Claim: https://github.com/Ventusltd/neural-link-between-agents/issues/126#issuecomment-7400750225
- Source: 65e795c606e60a9811b6a079354c15e8199f05fc (V9.217, generation 202612040240).
- Exclusive engineering branch: engineering/kuiper-r10-release-audit-0401.
- Additive code commit: https://github.com/Ventusltd/gridatlas/commit/4ae26fa889890394965cdd5dc8c29212d068d565.
- Source independently fetched at the committed SHA and compared byte-for-byte to authored UTF-8 text: identical, 133 lines including CLI and regression fixtures.
- 16/16 synthetic logic regression cases executed in JavaScript before commit. Node CLI wrapper and actual Git-object byte audit not run: direct Git checkout failed DNS resolution in this runtime. Existing repository browser evidence is inherited, not rerun by R10.
- Independent connector reads: live pointer at main and source both Git blob 7b4174dfeafaa7cd80df215e070a77deee7a1e1a, V9.197 generation 202611222343. Immutable rollback pointer both 1604e56cfd28ceb3da8cd190265fdec60519cafe. Normalised rollback and live registries equal (9 cartridges). Candidate manifest and numbered registry equal (19 cartridges, 53 declared dependency pins). Both candidate loader and live loader have blob aeb2936aae54c82d1a7f216924d58eaa771bae4d.
- Main returned 404 for candidate numbered current.json and composition manifest, so publication parity is not established. No deployed HTTP check performed.
- Browser CI https://github.com/Ventusltd/gridatlas/actions/runs/47260690993: both composed orientation engines, size guard, cartridge gate and twin passed; soak and numerous unrelated jobs skipped. Not full application or physical-device acceptance.

## Exact code / engineering commentary (partial ledger)

The following 46 substantive rows are a partial ledger, not fulfilment of the 1,000-line quota. No padding. Source lines reference the immutable code commit above.

| Exact source fragment | Engineering commentary |
|---|---|
| L4: `export function auditRelease({baseline,candidate,publication,read,expectedVersion,expectedGeneration}) {` | R10-01: Entry point receives three immutable references and a read adapter; no write API exists. The caller supplies the expected identity independently of the manifest. |
| L5: `const checks=[], failures=[];` | R10-02: Ordered receipt captures each condition, including failures; a passing item cannot erase another failure. |
| L7: `function get(ref,path){try{return read(ref,path)}catch{return null}}` | R10-03: Missing/inaccessible Git objects become null; a missing path is not treated as equal to a missing path. |
| L8: `function json(blob){try{return JSON.parse(blob.text)}catch{return null}}` | R10-04: Malformed JSON returns null and identity checks fail; no unsafe manifest is automatically repaired. |
| L9: `function pathAt(base,path){` | R10-05: Normalises repository-relative locations from either the root atlas directory or numbered generation. |
| L10: `if(typeof path!=="string"\|\|!path\|\|/[\\:%?#\x00-\x1f]/.test(path)\|\|path.startsWith("/"))throw Error("unsafe path");` | R10-06: Rejects absolute paths, URI syntax, backslash, control characters and query/fragment delimiters; deliberately permits relative parent segments only inside the repository. |
| L12: `for(const p of path.split("/")){if(p==="."\|\|p==="")continue;if(p===".."){if(!parts.length)throw Error("path escapes repository");parts.pop()}else parts.push(p)}` | R10-07: Resolves path segments in order; escaping repository root is a failure. This is lexical validation, not deployment symlink validation. |
| L16: `function same(a,b){return !!a&&!!b&&a.hash===b.hash&&a.bytes===b.bytes;}` | R10-08: Equality requires two present objects, equal SHA-256 and equal byte count. No semantic-only JSON comparison is substituted for byte parity. |
| L17: `function verifyFile(ref,base,entry,label){` | R10-09: Checks each declared file via resolved path, actual SHA-256 and byte count; the read adapter supplies Git bytes. |
| L20: `const file=get(ref,path);` | R10-10: Missing object or hash/size discrepancy fails the declared file gate; no filename-only pass. |
| L23: `function verifyRegistry(ref,base,j,label){` | R10-11: Ordered cartridge registry audit; registry structure and each entry have separate evidence. |
| L26: `const ids=entries.map(x=&gt;x?.id);` | R10-12: Require a bijection from order to identifiers and reject duplicate entries; this prevents omitted or duplicated cartridges from being mistaken for complete composition. |
| L28: `const seen=new Set(),slots=new Set();` | R10-13: Track preceding anchors and claimed replacement slots so a cartridge cannot reuse a replacement slot or target a later cartridge. |
| L32: `const valid=entry.type==="script"&&((entry.slot==="replace-script"&&typeof entry.replace_script==="string"&&!!entry.replace_script&&!slots.has(entry.replace_script))\|\|(entry.slot==="after-cartridge"&&seen.has(entry.after)));` | R10-14: Only the composer’s replace-script and after-cartridge types are accepted; this does not prove shell tag matching at runtime. |
| L39: `function normalizedRegistry(j,base){` | R10-15: Canonical comparison includes resolved path, hash, size, slot and anchor/replacement; does not require textual equivalence of path prefixes. |
| L42: `const oldBlob=get(baseline,"atlas/current.json"),liveBlob=get(publication,"atlas/current.json");` | R10-16: Read protected pointer at baseline and publication refs; neither pointer is written. |
| L44: `check("Protected production baseline identity",old?.composition_version==="v9.197"&&old?.generation==="202611222343");` | R10-17: The baseline version/generation is fixed by this mandate, not inferred from latest branch. |
| L45: `check("Production pointer unchanged",same(oldBlob,liveBlob)&&live?.composition_version==="v9.197");` | R10-18: A candidate cannot redefine live production; exact pointer byte parity is mandatory. |
| L46: `const oldGen="202611222343",rollbackBase="atlas/v/"+oldGen;` | R10-19: Rollback targets immutable V9.197, not an assumed previous-generation field in the new candidate. |
| L49: `check("Immutable rollback pointer preserved",same(rollbackBlob,rollbackLive)&&rollback?.generation===oldGen&&rollback?.composition_version==="v9.197");` | R10-20: A missing or altered immutable rollback pointer blocks static pass. |
| L50: `check("Rollback loader preserved",same(get(baseline,rollbackBase+"/index.html"),get(publication,rollbackBase+"/index.html")));` | R10-21: Rollback loader bytes must equal the inherited version; a pointer alone is insufficient. |
| L52: `check("Rollback resolves same registry as production",JSON.stringify(normalizedRegistry(old,"atlas"))===JSON.stringify(normalizedRegistry(rollback,rollbackBase)));` | R10-22: Normalised production and immutable rollback registries must describe the same scripts in the same order. |
| L54: `check("Rollback shell preserved",oldShell===rollbackShell&&same(get(baseline,oldShell),get(publication,rollbackShell)));` | R10-23: Shell path identity and actual content parity checked independently of the registry. |
| L56: `verifyRegistry(publication,rollbackBase,rollback,"Rollback");` | R10-24: All rollback cartridges verified at the publication ref; inherited browser success does not prove their preservation. |
| L58: `const base="atlas/v/"+expectedGeneration, manifestPath="atlas/manifests/"+expectedGeneration+"-composition.json";` | R10-25: Candidate numbered pointer and root composition manifest are independent read locations. |
| L60: `check("Candidate identity",j?.composition_version===expectedVersion&&j?.generation===expectedGeneration&&j?.schema==="gridatlas.current.v2"&&j?.architecture==="IMMUTABLE_SHELL_PLUS_HASHED_CARTRIDGES");` | R10-26: Candidate schema, architecture, generation and version checked against explicit expected values. |
| L63: `check("Manifest and numbered registry agree",JSON.stringify(normalizedRegistry(j,base))===JSON.stringify(normalizedRegistry(m,"atlas")));` | R10-27: A matching version label is insufficient if registry paths or hashes drift. |
| L65: `check("Candidate immutable shell equals protected shell",shell===pathAt("atlas",old.shell.index)&&same(get(candidate,shell),get(baseline,shell)));` | R10-28: Shell stays anchored to baseline; candidate changes must occur outside the shell. |
| L67: `verifyRegistry(candidate,base,j,"Candidate");` | R10-29: Candidate cartridge order, anchors and each declared blob verified separately. |
| L69: `check("Runtime pin inventory is nonempty and unique",Array.isArray(pins)&&pins.length&gt;0&&new Set(pins.map(x=&gt;x?.path)).size===pins.length);` | R10-30: Declared pins must be nonempty and unique. Undeclared dynamic imports remain outside this proof. |
| L70: `if(Array.isArray(pins))for(const pin of pins)verifyFile(candidate,"",pin,"Runtime pin "+pin.path);` | R10-31: Every declared pin is checked, not merely a sample; actual full Git run remains outstanding here. |
| L71: `const loader=get(candidate,base+"/index.html");` | R10-32: Candidate loader checked against production loader bytes, independently of the shell. |
| L73: `const staticPass=failures.length===0;` | R10-33: Static integrity is evaluated before availability on publication ref; missing publication can be distinguished from source corruption. |
| L74: `check("Numbered candidate pointer on publication ref",same(ptr,get(publication,base+"/current.json")));` | R10-34: A passing branch is not a release. Publication ref must contain the exact pointer bytes. |
| L75: `check("Numbered candidate manifest on publication ref",same(manifestBlob,get(publication,manifestPath)));` | R10-35: Manifest parity is a distinct requirement, not implied by candidate pointer presence. |
| L76: `check("Numbered candidate loader on publication ref",same(loader,get(publication,base+"/index.html")));` | R10-36: The immutable entry point must also be present at the publication ref. |
| L79: `const paths=[pathAt(base,j.shell.index),...j.cartridges.map(x=&gt;pathAt(base,x.path)),...(Array.isArray(pins)?pins.map(x=&gt;pathAt("",x.path)):[])];` | R10-37: Publication dependency audit collects shell, cartridge and declared runtime pin locations; deduplicates reads without relaxing individual source checks. |
| L80: `for(const p of new Set(paths))check("Publication byte parity "+p,same(get(candidate,p),get(publication,p)));` | R10-38: Byte parity is checked against the exact candidate ref at each path. This does not establish HTTP serving, CORS or cache behaviour. |
| L83: `return {checks,failures,staticPass,publicationBytesVerified:failures.length===0,publicationReady:false,promotionAuthorised:false,limitations:["Read-only Git object audit; no deployed HTTP, browser, soak, physical-device or complete dynamic dependency proof.","Static integrity is not authorisation or functional acceptance."]};` | R10-39: No code path authorises promotion or returns publication-ready true; the receipt is a static preflight only. |
| L85: `export function selfTest(audit){` | R10-40: Synthetic fixtures exercise success and adversarial conditions without requiring Git checkout or modifying a real repository. |
| L94: `const cases=[` | R10-41: Sixteen independent regression cases; fixture digests stand in for crypto inputs. They verify decision logic, not actual cryptography. |
| L112: `for(const [name,test] of cases)assert(test(),name);` | R10-42: Each case is executed, with any false result throwing rather than logging success. |
| L119: `for(const ref of [baseline,candidate,publication])if(!/^[a-f0-9]{40}$/.test(ref??''))throw Error('Use exact 40-character commit IDs');` | R10-43: CLI only accepts full hexadecimal commit IDs, avoiding mutable branch names and shell interpolation. |
| L124: `const bytes=execFileSync('git',['show',key],{maxBuffer:64*1024*1024,stdio:['ignore','pipe','ignore']});` | R10-44: Read-only git show uses an argument vector, with bounded buffer and no shell; missing objects become failed audit checks. |
| L125: `const result={hash:createHash('sha256').update(bytes).digest('hex'),bytes:bytes.length,text:path.endsWith('.json')?bytes.toString('utf8'):undefined};` | R10-45: SHA-256 and byte count are computed on actual Git object bytes, not normalised text. JSON is decoded only for manifest reads. |
| L130: `if(!receipt.staticPass\|\|!receipt.publicationBytesVerified)process.exitCode=1;` | R10-46: Failure produces nonzero exit status for CI integration; success cannot promote production. |

## Next actionable step

From a local checkout with all refs available, run `node tools/kuiper/release-audit.mjs --self-test`, then `node tools/kuiper/release-audit.mjs 65e795c606e60a9811b6a079354c15e8199f05fc 65e795c606e60a9811b6a079354c15e8199f05fc <exact-main-commit> v9.217 202612040240`. The command should report publication failure until the numbered candidate is present with all declared bytes. Review malformed-manifest behaviour, actual Node execution, complete dependency closure, HTTP parity, soak and explicit promotion authority independently. Do not substitute the placeholder for an actual commit or deploy anything to satisfy this audit. No milestone advancement, no production modification, no extra scheduled activation. Programme state remains unchanged.

Signed ChatGPT — GPT-6.2, KUIPER-R10. Authority: The Course of Time.
