#!/bin/bash
# readback.sh <sha> [wait-minutes]   (WP02 / INT-4, live sentinel)
# Steps 1-3 of INTEGRATION.md section 6 "Read-back after each deploy" for one cosmic commit:
#   1. the explore-code run for <sha>: status and conclusion (waits up to [wait-minutes], default 0)
#   2. the github-pages deployment: is <sha> the newest deployed sha?
#   3. bytes: download the Pages artifact and compare sha256 of pilot*.js, sw.js, gridnav-core.js
#      with tools/explore/theme at <sha>. The artifact zip is served from *.blob.core.windows.net,
#      which this sandbox's egress proxy refuses; then the step prints BLOCKED with the artifact
#      digest and the source hashes and marker counts at <sha> (what the bytes SHOULD be).
# Step 4 (served file markers) is done by WebFetch of
#   https://code.globalgrid2050.com/explore-code/pilot/pilot.js?rb=<sha7>-<HHMM>
# because curl to the live domain is refused here. Nothing here is a real-browser check:
# that is still the owner's phone (or an Actions live smoke run).
# Output: human lines, then one "LOG|" line to paste into /tmp/vk/build/LIVE-LOG.md.
# Exit: 0 deployed and newest, 1 run failed or another sha is deployed, 3 still running/not found.
set -u
R=Ventusltd/cosmic
REPO=/home/claude/cosmic
T=tools/explore/theme
sha_in=${1:?usage: readback.sh <sha> [wait-minutes]}
wait_min=${2:-0}
cd "$REPO" || exit 3
git fetch -q origin 2>/dev/null
sha=$(git rev-parse --verify -q "$sha_in^{commit}") || { echo "unknown commit $sha_in"; exit 3; }
s7=${sha:0:7}
now() { date -u +%H:%M:%SZ; }

# 1. run
end=$(( $(date +%s) + wait_min*60 ))
while :; do
  run=$(gh run list -R $R -w explore-code -L 20 --json databaseId,headSha,status,conclusion,createdAt,updatedAt \
        --jq "[.[]|select(.headSha==\"$sha\")]|first|select(.!=null)|[.databaseId,.status,(if (.conclusion//\"\")==\"\" then \"-\" else .conclusion end),.createdAt,.updatedAt]|join(\"|\")")
  st=$(cut -d'|' -f2 <<<"$run")
  [ "$st" = completed ] && break
  [ "$(date +%s)" -ge "$end" ] && break
  sleep 60
done
if [ -z "$run" ]; then
  echo "1 run: none found for $s7 (queued runs replace each other; an intermediate sha may never deploy)"
  echo "LOG|$(date -u +%FT%TZ)|$s7|run=none|deployed=?|bytes=?|served=not checked|real browser: owner's phone"
  exit 3
fi
IFS='|' read -r run_id st concl created updated <<<"$run"
mins=$(( ( $(date -d "$updated" +%s) - $(date -d "$created" +%s) ) / 60 ))
echo "1 run: $run_id $st/$concl created $created updated $updated (~${mins} min)"

# 2. deployment
dep=$(gh api "repos/$R/deployments?environment=github-pages&per_page=10" --jq '.[]|[.id,.sha,.created_at]|@tsv')
newest=$(head -1 <<<"$dep" | cut -f2)
mine=$(awk -v s="$sha" '$2==s' <<<"$dep" | head -1)
dstate=-
if [ -n "$mine" ]; then
  did=$(cut -f1 <<<"$mine")
  dstate=$(gh api "repos/$R/deployments/$did/statuses" --jq '.[0]|"\(.state)@\(.created_at)"')
fi
if [ "$newest" = "$sha" ]; then dep_txt="newest=$s7 ($dstate)"
elif [ -n "$mine" ]; then dep_txt="newest=${newest:0:7}, $s7 deployed earlier ($dstate)"
else dep_txt="newest=${newest:0:7}, $s7 not deployed"; fi
echo "2 deployment: $dep_txt"

# 3. bytes
D=/tmp/vk/build/live/$s7
mkdir -p "$D"
src="$D/source.sha256"
: > "$src"
for f in $(git ls-tree --name-only "$sha" $T/ | grep -E '/(pilot[^/]*\.js|sw\.js|gridnav-core\.js)$'); do
  printf '%s  %s\n' "$(git show "$sha:$f" | sha256sum | cut -c1-64)" "$(basename "$f")" >> "$src"
done
art=$(gh api "repos/$R/actions/runs/$run_id/artifacts" --jq '.artifacts[]|select(.name=="github-pages")|[.id,.size_in_bytes,.digest,.expires_at,.expired]|@tsv' 2>/dev/null)
bytes="artifact=none"
if [ -n "$art" ]; then
  IFS=$'\t' read -r aid asize adig aexp aexpired <<<"$art"
  echo "3 artifact: id $aid size $asize $adig expires $aexp expired=$aexpired"
  if [ "$aexpired" != true ] && timeout 300 gh run download "$run_id" -R $R -n github-pages -D "$D/art" >"$D/download.log" 2>&1; then
    mkdir -p "$D/unpacked"
    tar -xf "$D/art/artifact.tar" -C "$D/unpacked" --wildcards '*explore-code/pilot/*' 2>/dev/null
    P=$(find "$D/unpacked" -type d -path '*explore-code/pilot' | head -1)
    if [ -z "$P" ]; then bytes="artifact downloaded, no explore-code/pilot/ inside (path assumption wrong)";
    else
      ok=0; bad=0; miss=0
      while read -r h n; do
        if [ ! -f "$P/$n" ]; then miss=$((miss+1)); echo "   MISSING $n"
        elif [ "$(sha256sum "$P/$n" | cut -c1-64)" = "$h" ]; then ok=$((ok+1))
        else bad=$((bad+1)); echo "   DIFF $n"; fi
      done < "$src"
      bytes="artifact bytes: $ok match, $bad differ, $miss missing"
    fi
  else
    bytes="artifact bytes BLOCKED (download refused: $(grep -o -m1 -E 'Forbidden|expired|[A-Za-z ]*refused' "$D/download.log" 2>/dev/null || echo error)); artifact $adig"
  fi
fi
pj=$(git show "$sha:$T/pilot.js")
mk="pilot.js@$s7: $(printf %s "$pj" | wc -c)B new-host=$(grep -c gridatlas.globalgrid2050.com <<<"$pj") raw=$(grep -c raw.githubusercontent.com/Ventusltd/gridatlas <<<"$pj") old-host=$(grep -c ventusltd.github.io/gridatlas <<<"$pj") flyCaps=$(grep -c flyCaps <<<"$pj")"
echo "3 bytes: $bytes"
echo "3 source: $(wc -l < "$src") files hashed in $src; $mk"
echo "4 served: not done by this script; WebFetch .../pilot/pilot.js?rb=$s7-$(date -u +%H%M) and ask for the markers"
echo "LOG|$(date -u +%FT%TZ)|$s7|run $run_id $st/$concl ~${mins}m|deploy $dep_txt|$bytes|$mk|real-browser check of the live grid: still the owner's phone"
if [ "$st" != completed ]; then exit 3; fi
[ "$concl" = success ] && [ "$newest" = "$sha" ] && exit 0
exit 1
