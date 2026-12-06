#!/usr/bin/env python3
"""K09 measurements: what the estate's public data can honestly say about bottlenecks, money and security of supply.

Read-only over local clones. Standard library only, no network, no browser. Run with: python3 -I measure.py <args>
Arguments (paths to pinned public data):
  1 data-grid-gb clone            (NESO ETYS 2025 appendices B and D, derived products)
  2 gridatlas clone               (release 202608300453-atlas-v9 substations; REPD registry; NESO connection sites)
  3 REPD pipeline edition folder  (globalgrid2050 uk_renewables_pipeline/<edition>, DESNZ REPD Q3 2026)
  4 data-gb-electricity clone     (Elexon system prices, derived rollup)
  5 output folder for one sample measures file (bytes are measured, the file is not a product)
A companion, measure_parquet.py, reads the Parquet files (it needs DuckDB); this file needs nothing installed.

Rules kept: unknown is never zero (a missing value is counted as missing); ratings are never summed; no asset is
ranked; no organisation is named; distances are straight lines by the shared haversine (R = 6378.137 km).
"""
import collections
import datetime
import glob
import gzip
import json
import math
import os
import re
import statistics
import sys

DGG, GA, REPD, GBE, OUT = [a.rstrip("/") for a in sys.argv[1:6]]
R_KM = 6378.137
RADIUS_KM = 10.0          # GridAtlas vicinity default radius (tools/vicinity/README.md: "radius defaults to 10 km")
LIVE = ("Application Submitted", "Awaiting Construction", "Under Construction")


def hav(la1, lo1, la2, lo2):
    a, b, c, d = map(math.radians, (la1, lo1, la2, lo2))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 2 * R_KM * math.asin(min(1.0, math.sqrt(h)))


def pct(v, q):
    v = sorted(v)
    if not v:
        return None
    k = (len(v) - 1) * q
    f = math.floor(k)
    c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def jload(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def day(s):
    try:
        return datetime.date.fromisoformat(s)
    except (TypeError, ValueError):
        return None


class Grid:
    """Points in 0.25 degree cells, for radius and nearest queries."""

    def __init__(self, pts, cell=0.25):
        self.cell = cell
        self.pts = pts
        self.g = collections.defaultdict(list)
        for i, p in enumerate(pts):
            self.g[(int(p[0] // cell), int(p[1] // cell))].append(i)

    def within(self, la, lo, km):
        dla = km / 111.0
        dlo = km / (111.0 * max(0.2, math.cos(math.radians(la))))
        out = []
        for gx in range(int((la - dla) // self.cell), int((la + dla) // self.cell) + 1):
            for gy in range(int((lo - dlo) // self.cell), int((lo + dlo) // self.cell) + 1):
                for i in self.g.get((gx, gy), ()):
                    d = hav(la, lo, self.pts[i][0], self.pts[i][1])
                    if d <= km:
                        out.append((d, i))
        return out

    def nearest(self, la, lo, ok=None):
        best = (1e9, None)
        for i, p in enumerate(self.pts):
            if ok is not None and not ok(i):
                continue
            d = hav(la, lo, p[0], p[1])
            if d < best[0]:
                best = (d, i)
        return best


# ---------------------------------------------------------------- A. inventory
print("A. INVENTORY (counts as found in the pinned files)")
net = jload(DGG + "/derived/gb-transmission-network.v1.json")
cpv = jload(DGG + "/derived/connection-points.v3.json")
cps = cpv["connection_points"]
print("  NESO ETYS 2025 network product: %s" % json.dumps(net["counts"], sort_keys=True))
pc = net["planned_changes"]
print("  planned changes by year: %s" % dict(sorted(collections.Counter(p["year"] for p in pc).items())))
print("  planned changes by asset and status: %s" % dict(sorted(collections.Counter("%s %s" % (p["asset"], p["status"]) for p in pc).items())))
loc = [c for c in cps if c.get("location")]
print("  connection points %d; located %d; not located %d (published without coordinates, never dropped)" % (len(cps), len(loc), len(cps) - len(loc)))
print("  with planned changes %d (located %d); with published fault current %d (located %d)" % (
    sum(1 for c in cps if c.get("planned_changes")), sum(1 for c in loc if c.get("planned_changes")),
    sum(1 for c in cps if c.get("fault_current")), sum(1 for c in loc if c.get("fault_current"))))
keys = set(k for c in cps for k in c)
print("  fields per connection point: %s" % sorted(keys))
print("  fields that would state a queue, a contracted capacity, a headroom or a switchgear rating: %s" % (
    sorted(k for k in keys if re.search("queue|contract|headroom|switchgear|tec", k)) or "none"))

print("  connection points by transmission owner (the one membership appendix B gives for all of them): %s" % dict(
    collections.Counter(c["transmission_owner"] for c in cps).most_common()))
_site = {n["node"]: n["site_code"] for n in net["nodes"]}
_at = set(c["site_code"] for c in loc)
_ends = [(_site.get(c["node_1"]), _site.get(c["node_2"])) for c in net["circuits"]]
print("  published circuits %d; joining two different sites %d; joining two different located sites %d (a published length exists for each)" % (
    len(_ends), sum(1 for a, b in _ends if a and b and a != b), sum(1 for a, b in _ends if a and b and a != b and a in _at and b in _at)))
print("  circuit kinds as published: %s" % dict(collections.Counter(c.get("circuit_type") for c in net["circuits"]).most_common(4)))

subs = jload(GA + "/atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson")["features"]
print("  GridAtlas release substations: %d" % len(subs))
um = jload(glob.glob(DGG + "/ukpn-secondary/*/manifest.json")[-1])
print("  UKPN secondary transformers: source updated %s, licence %s; %d rows, %d sites, %d on the map, %d not placed" % (
    um["source_updated"], um["licence"], um["source_rows"], um["distinct_sites"], um["map_rows"], um["unplaced_sites"]))
sm = jload(glob.glob(DGG + "/ssen-substations/*/manifest.json")[-1])
sf = [f["id"] for f in sm["source_fields"]]
print("  SSEN substation register: source modified %s, licence %s; %d rows; fields %s" % (
    sm["source_metadata"]["last_modified"][:10], sm["licence"], sm["source_rows"], sf))
print("    fields that describe access or protection (not to be shown): %s" % [f for f in sf if re.search("fence|lock|access|alarm|security", f)])

rows = []
for f in sorted(glob.glob(REPD + "/data/v9.1/projects/part-*.json")):
    rows += jload(f)["projects"]
man = jload(REPD + "/data/v9.1/build_manifest.json")
print("  REPD pipeline: %s; %d projects of %d source records; scope %s" % (
    man["source_dataset"], len(rows), man["source_record_count"], json.dumps(man["scope"], sort_keys=True)))
ref_day = max(d for d in (day(r.get("repd_record_updated")) for r in rows) if d)
print("  newest REPD record update in the file: %s (used below as the reference day)" % ref_day)
st = collections.Counter(r["status"] for r in rows)
mw = collections.defaultdict(float)
for r in rows:
    mw[r["status"]] += r["capacity_mw"]
for s in LIVE + ("Operational",):
    print("    %-22s %5d projects %10.1f MW" % (s, st[s], mw[s]))
print("    capacity missing: %d; coordinates missing: %d" % (
    sum(1 for r in rows if r.get("capacity_mw") is None), sum(1 for r in rows if r.get("latitude") is None)))

ncs = jload(GA + "/atlas/data/neso-connection-sites.json")
rec = ncs["records"]
print("  NESO register join in GridAtlas (generated %s): %s" % (ncs["generated_utc"], json.dumps(ncs["counts"], sort_keys=True)))
print("    by register: %s" % dict(collections.Counter(str(r.get("register")) for r in rec)))
print("    by match: %s" % dict(collections.Counter("%s/%s" % (r.get("match_method"), r.get("match_confidence")) for r in rec)))
print("    fields: %s" % sorted(set(k for r in rec for k in r)))
print("    a contracted connection date field: %s" % (sorted(k for k in set(k for r in rec for k in r) if re.search("date|effective|year", k)) or "none"))
names = collections.Counter(r.get("neso_project_name") for r in rec)
print("    distinct NESO project names %d for %d rows; names bound to more than one REPD row: %d (so megawatts cannot be summed per site from this file)" % (
    len(names), len(rec), sum(1 for n, c in names.items() if c > 1)))


def fam(text):
    """Kinds of plant named in a REPD technology or a NESO plant type (a NESO row may name several)."""
    t = (text or "").lower()
    out = set()
    if "offshore" in t:
        out.add("wind_offshore")
    if "onshore" in t:
        out.add("wind_onshore")
    if "pv" in t or "solar" in t:
        out.add("solar")
    if "storage" in t or t == "bess":
        out.add("bess")
    if "hydro" in t or "pump" in t:
        out.add("hydro")
    if "biomass" in t or "waste" in t or t == "act":
        out.add("thermal")
    return out


def kind_agrees(r):
    a, b = fam(r.get("technology")), fam(r.get("plant_type"))
    if not a or not r.get("plant_type"):
        return None
    return bool(a & b)


for conf in ("HIGH", "MEDIUM"):
    sel = [r for r in rec if r.get("match_confidence") == conf]
    c = collections.Counter(kind_agrees(r) for r in sel)
    print("    %s matches %d: the NESO plant type includes the REPD kind of plant for %d (%.0f%%); differs for %d; not comparable %d" % (
        conf, len(sel), c[True], 100.0 * c[True] / len(sel), c[False], c[None]))

# ---------------------------------------------------------------- B. planned changes
print("B. PLANNED CHANGES AT CONNECTION POINTS (rows NESO publishes for a future year; not commitments, not delivery dates)")
first = collections.Counter()
for c in loc:
    ys = c.get("planned_change_years") or []
    if ys:
        first[min(ys)] += 1
print("  located points whose earliest published change year is: %s; located with none published: %d" % (
    dict(sorted(first.items())), sum(1 for c in loc if not c.get("planned_changes"))))
unl = [c for c in cps if not c.get("location")]
print("  the whole: %d = with planned changes, located %d + not located %d; none published, located %d + not located %d" % (
    len(cps), sum(1 for c in loc if c.get("planned_changes")), sum(1 for c in unl if c.get("planned_changes")),
    sum(1 for c in loc if not c.get("planned_changes")), sum(1 for c in unl if not c.get("planned_changes"))))
print("  not located: %d, of which with planned changes: %d (held as a count, shown in a cluster view, never on the map)" % (
    len(unl), sum(1 for c in unl if c.get("planned_changes"))))
hv = [i for i in net["interconnectors"]]
print("  HVDC links in appendix B: %d; existing %d; planned from %s" % (
    len(hv), sum(1 for i in hv if i["existing"] == "Yes"),
    dict(sorted(collections.Counter(i["planned_from_year"] for i in hv if i["existing"] != "Yes").items()))))

# ---------------------------------------------------------------- C. REPD ages
print("C. REPD PIPELINE BY AGE (reference day %s; REPD records no reason for a wait)" % ref_day)


def bands(sel, key):
    b = collections.OrderedDict((k, [0, 0.0]) for k in ("under 1 y", "1 to 3 y", "3 to 5 y", "over 5 y", "date not recorded"))
    ages = []
    for r in sel:
        d = day(r.get(key))
        if d is None or d > ref_day:
            k = "date not recorded"
        else:
            a = (ref_day - d).days / 365.25
            ages.append(a)
            k = "under 1 y" if a < 1 else "1 to 3 y" if a < 3 else "3 to 5 y" if a < 5 else "over 5 y"
        b[k][0] += 1
        b[k][1] += r["capacity_mw"]
    return b, ages


for status, key, word in (("Awaiting Construction", "planning_permission_granted", "since permission"),
                          ("Application Submitted", "planning_application_submitted", "since submission")):
    sel = [r for r in rows if r["status"] == status]
    b, ages = bands(sel, key)
    print("  %s: %d projects, %.0f MW; median %.1f years %s" % (status, len(sel), sum(r["capacity_mw"] for r in sel), statistics.median(ages), word))
    print("    " + "; ".join("%s: %d projects, %.0f MW" % (k, v[0], v[1]) for k, v in b.items()))
    for t in ("solar", "bess", "wind_onshore", "wind_offshore"):
        s2 = [r for r in sel if r["technology"] == t]
        _, a2 = bands(s2, key)
        print("    %-13s %4d projects %9.0f MW; median %.1f years" % (t, len(s2), sum(r["capacity_mw"] for r in s2), statistics.median(a2) if a2 else float("nan")))
done = [r for r in rows if r["status"] == "Operational" and day(r.get("operational")) and day(r["operational"]).year >= 2021 and day(r.get("planning_permission_granted"))]
for t in ("solar", "bess", "wind_onshore", "wind_offshore"):
    v = [(day(r["operational"]) - day(r["planning_permission_granted"])).days / 365.25 for r in done if r["technology"] == t]
    v = [x for x in v if x >= 0]
    if v:
        print("  operational since 2021, %-13s %4d projects: permission to operation median %.1f years (10th to 90th centile %.1f to %.1f)" % (
            t, len(v), statistics.median(v), pct(v, 0.1), pct(v, 0.9)))

_live = [r for r in rows if r["status"] in LIVE]
_dev = collections.defaultdict(list)
for r in _live:
    _dev[r.get("gg_development_id")].append(r)
_multi = [v for v in _dev.values() if len(v) > 1]
print("  megawatts are sums of register rows: %d live rows in %d developments; %d developments hold more than one live row (%d rows, %.0f MW), "
      "for example solar and storage on one site, so a sum counts rows, not sites" % (
          len(_live), len(_dev), len(_multi), sum(len(v) for v in _multi), sum(r["capacity_mw"] for v in _multi for r in v)))

# ---------------------------------------------------------------- D. pipeline near located connection points
print("D. PIPELINE WITHIN %.0f km STRAIGHT LINE OF A LOCATED CONNECTION POINT (a screening count; where a project connects is not recorded in REPD)" % RADIUS_KM)
live = [r for r in rows if r["status"] in LIVE and r.get("latitude") is not None]
pg = Grid([(r["latitude"], r["longitude"]) for r in live])
per_site = []
seen = set()
for c in loc:
    hits = pg.within(c["location"]["lat"], c["location"]["lon"], RADIUS_KM)
    agg = collections.defaultdict(lambda: [0, 0.0])
    for d, i in hits:
        seen.add(i)
        agg[live[i]["status"]][0] += 1
        agg[live[i]["status"]][1] += live[i]["capacity_mw"]
    per_site.append((c, agg, sum(v[1] for v in agg.values())))
tot = [p[2] for p in per_site]
print("  located points %d; with at least one live REPD project inside: %d; megawatts inside, median %.0f, 90th centile %.0f" % (
    len(per_site), sum(1 for t in tot if t > 0), statistics.median(tot), pct(tot, 0.9)))
print("  live REPD projects (submitted, awaiting or under construction) with coordinates: %d; inside the radius of at least one located point: %d (%.0f%%); of none: %d" % (
    len(live), len(seen), 100.0 * len(seen) / len(live), len(live) - len(seen)))
cg = Grid([(c["location"]["lat"], c["location"]["lon"]) for c in loc])
nd = [cg.nearest(r["latitude"], r["longitude"])[0] for r in live]
print("  nearest located connection point to a live project: median %.1f km; within 10 km %.0f%%; within 25 km %.0f%%; beyond 50 km %.0f%%" % (
    statistics.median(nd), 100.0 * sum(1 for d in nd if d <= 10) / len(nd), 100.0 * sum(1 for d in nd if d <= 25) / len(nd),
    100.0 * sum(1 for d in nd if d > 50) / len(nd)))

# ---------------------------------------------------------------- E. register against nearest


def cls_of(v):
    mx = 0.0
    for t in str(v or "").replace(",", ";").replace(":", ";").split(";"):
        try:
            mx = max(mx, float(t))
        except ValueError:
            pass
    return 400 if mx >= 350000 else 275 if mx >= 200000 else 132 if mx >= 100000 else 66 if mx >= 50000 else 33 if mx > 0 else None


def site_key(value):
    """Port of siteKey in gridatlas atlas/modules/202611222130-sld-without-layout.js (same replacements, same order)."""
    s = str(value or "").lower()
    s = re.sub(r"\d+\s*/?\s*\d*\s*kv", " ", s)
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(r"\b(substation|substations|gsp|grid supply point|node|platform|offshores?|the)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def rep_point(g):
    t = g["type"]
    c = g["coordinates"]
    if t == "Point":
        return c[1], c[0]
    pts = c if t in ("LineString", "MultiPoint") else c[0] if t == "Polygon" else c[0][0] if t == "MultiPolygon" else None
    if not pts:
        return None
    return sum(p[1] for p in pts) / len(pts), sum(p[0] for p in pts) / len(pts)


S = []
for f in subs:
    p = rep_point(f["geometry"])
    if p:
        S.append((p[0], p[1], cls_of(f["properties"].get("voltage")), (f["properties"].get("name") or "").strip()))
by_key = collections.defaultdict(list)
for i, s in enumerate(S):
    k = site_key(s[3])
    if k:
        by_key[k].append(i)
reg = jload(GA + "/data/repd_browser_registry_202611132345.json")["records"]
where = {str(r["repd_ref"]): (r["latitude"], r["longitude"], r["technology"]) for r in reg if r.get("latitude") is not None}
print("E. THE REGISTER'S CONNECTION SITE AGAINST THE NEAREST SUBSTATION (straight lines; HIGH confidence matches with one named site)")
res = collections.defaultdict(list)
skipped = collections.Counter()
for r in rec:
    if r.get("match_confidence") != "HIGH":
        skipped["not HIGH confidence"] += 1
        continue
    sites = r.get("connection_sites") or []
    if len(sites) != 1:
        skipped["no single named site"] += 1
        continue
    cand = by_key.get(site_key(sites[0]))
    if not cand:
        skipped["site name not on the map"] += 1
        continue
    w = where.get(str(r["repd_ref"]))
    if not w:
        skipped["project has no coordinates in the registry"] += 1
        continue
    j = max(cand, key=lambda i: S[i][2] or 0)
    dk = hav(w[0], w[1], S[j][0], S[j][1])
    floor = S[j][2] or 0
    order = sorted(hav(w[0], w[1], s[0], s[1]) for s in S if (s[2] or 0) >= floor)
    rank = 1 + sum(1 for d in order if d < dk - 1e-9)
    res["offshore wind" if w[2] == "wind_offshore" else "onshore"].append((dk, order[0], rank))
hi1 = [r for r in rec if r.get("match_confidence") == "HIGH" and len(r.get("connection_sites") or []) == 1]
print("  HIGH confidence rows %d; with one named site %d; of those the file marks the site as on the map for %d and not on the map for %d" % (
    sum(1 for r in rec if r.get("match_confidence") == "HIGH"), len(hi1),
    sum(1 for r in hi1 if r["connection_site_placeable"][0]), sum(1 for r in hi1 if not r["connection_site_placeable"][0])))
print("  of those %d on the map, the kind of plant agrees for %d (the rows a declared-connection edge can honestly use today)" % (
    sum(1 for r in hi1 if r["connection_site_placeable"][0]),
    sum(1 for r in hi1 if r["connection_site_placeable"][0] and kind_agrees(r))))
print("  not compared: %s" % dict(skipped))
for k, v in sorted(res.items()):
    print("  %-13s %3d projects: the named site is the nearest mapped substation of its class or above for %d (%.0f%%); among the nearest three for %d; "
          "median straight line to the named site %.1f km, to the nearest %.1f km" % (
              k, len(v), sum(1 for x in v if x[2] == 1), 100.0 * sum(1 for x in v if x[2] == 1) / len(v),
              sum(1 for x in v if x[2] <= 3), statistics.median(x[0] for x in v), statistics.median(x[1] for x in v)))

# ---------------------------------------------------------------- F. straight line against published length
print("F. STRAIGHT LINE AGAINST PUBLISHED CIRCUIT LENGTH (appendix B lengths; both ends at different located connection points)")
site_of = {n["node"]: n["site_code"] for n in net["nodes"]}
at = {c["site_code"]: (c["location"]["lat"], c["location"]["lon"]) for c in loc}
grp = collections.defaultdict(list)
under = collections.Counter()
for c in net["circuits"]:
    a, b = site_of.get(c["node_1"]), site_of.get(c["node_2"])
    if not a or not b or a == b or a not in at or b not in at:
        continue
    length = (c.get("ohl_km") or 0) + (c.get("cable_km") or 0)
    straight = hav(at[a][0], at[a][1], at[b][0], at[b][1])
    kind = c.get("circuit_type")
    if kind not in ("OHL", "Cable", "Composite") or length <= 0:
        continue
    if straight < 1.0:          # the estate's engine refuses under 1 km (corridor-estimate.js MINIMUM_KM)
        under[kind] += 1
        continue
    grp[kind].append((length, straight, tuple(sorted((a, b)))))
all_pairs = {}
for kind, factor in (("Cable", 1.245), ("OHL", 1.13), ("Composite", None)):
    v = grp[kind]
    ratios = [x[0] / x[1] for x in v]
    pairs = {}
    for length, straight, pair in v:
        pairs.setdefault(pair, []).append(length / straight)
        all_pairs.setdefault(pair, []).append(length / straight)
    line = "  %-9s %4d circuits over %3d site pairs (%d under 1 km left out): published length over straight line, median %.3f, 10th to 90th centile %.2f to %.2f" % (
        kind, len(v), len(pairs), under[kind], statistics.median(ratios), pct(ratios, 0.1), pct(ratios, 0.9))
    print(line)
    short = [(x[0] - x[1]) / x[0] for x in v]
    print("            the bare straight line is shorter than the published length by a median %.1f%%, and by more than 25%% for %.0f%% of circuits" % (
        100 * statistics.median(short), 100.0 * sum(1 for e in short if e > 0.25) / len(short)))
    if factor:
        err = [abs(factor * x[1] - x[0]) / x[0] for x in v]
        print("            with the estate's factor %.3f: median absolute error %.2f%%, %.0f%% of circuits within 15%%" % (
            factor, 100 * statistics.median(err), 100.0 * sum(1 for e in err if e <= 0.15) / len(err)))
print("  site pairs whose published length is shorter than their straight line (a sign of a wrong or coarse location): %d of %d" % (
    sum(1 for r in all_pairs.values() if statistics.median(r) < 1.0), len(all_pairs)))

# ---------------------------------------------------------------- G. a measures file for a phone
print("G. ONE MEASURES FILE FOR A PHONE (sample built to measure bytes; not a product)")
by_site = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.Counter()))
for p in pc:
    for node in (p.get("node_1"), p.get("node_2")):
        s = site_of.get(node) or (node or "")[:4]
        by_site[s][p["year"]][p["status"]] += 1
sample = []
for c, agg, total in per_site:
    sample.append({
        "site": c["site_code"],
        "at": [round(c["location"]["lon"], 5), round(c["location"]["lat"], 5)],
        "planned": {y: dict(v) for y, v in sorted(by_site.get(c["site_code"], {}).items())} or None,
        "fault_published": bool(c.get("fault_current")),
        "pipeline_10km": {s: [v[0], round(v[1], 1)] for s, v in sorted(agg.items())} or None,
    })
for c in unl:
    sample.append({"site": c["site_code"], "at": None,
                   "planned": {y: dict(v) for y, v in sorted(by_site.get(c["site_code"], {}).items())} or None,
                   "fault_published": bool(c.get("fault_current")), "pipeline_10km": None})
os.makedirs(OUT, exist_ok=True)
raw = json.dumps({"schema": "sample", "radius_km": RADIUS_KM, "sites": sample}, separators=(",", ":"), sort_keys=True).encode()
with open(OUT + "/measures-sample.json", "wb") as f:
    f.write(raw)
gz = gzip.compress(raw, 9)
print("  %d sites (%d located, %d not located): %d bytes, %d bytes gzipped" % (len(sample), len(loc), len(unl), len(raw), len(gz)))
for name, path in (("connection-points.v3.json", DGG + "/derived/connection-points.v3.json"),
                   ("gb-transmission-network.v1.json", DGG + "/derived/gb-transmission-network.v1.json")):
    with open(path, "rb") as f:
        b = f.read()
    print("  for comparison %s: %d bytes, %d gzipped" % (name, len(b), len(gzip.compress(b, 6))))
for mbps in (1.6, 9.0):
    print("  transfer of the gzipped sample at %.1f Mbit/s: %.2f s; of connection-points.v3 gzipped: %.2f s" % (
        mbps, len(gz) * 8 / (mbps * 1e6), len(gzip.compress(open(DGG + "/derived/connection-points.v3.json", "rb").read(), 6)) * 8 / (mbps * 1e6)))

# ---------------------------------------------------------------- H. money
print("H. MONEY: PUBLISHED FIGURES HELD (national; not locational; not a forecast)")
pr = jload(GBE + "/derived/price-decade-rollup.json")["price"]
print("  GB system sell price %s to %s: mean %.2f GBP/MWh; lowest period %.2f on %s; highest %.2f on %s; days with a negative period %d (%.2f%%)" % (
    pr["span"][0], pr["span"][1], pr["decade_mean"], pr["lowest_settlement_period"]["value"], pr["lowest_settlement_period"]["date"],
    pr["highest_settlement_period"]["value"], pr["highest_settlement_period"]["date"],
    pr["days_with_a_negative_settlement_period"], pr["negative_period_day_share_pct"]))
for y in pr["by_year"][-3:]:
    print("    %s: mean %.2f GBP/MWh over %d days (%s); days with a negative period %d" % (
        y["year"], y["mean_gbp_per_mwh"], y["days_included"], y["calendar_date_coverage"], y["days_with_a_negative_settlement_period"]))
ie = jload(GA + "/atlas/data/interconnector-endpoints.json")
print("  interconnector flows file generated %s: %d links; with both ends located %d" % (ie["generated_utc"], ie["links"], ie["drawable"]))
print("    imports %.1f TWh, exports %.1f TWh over the years stated per link (%s)" % (
    sum(e["import_mwh"] or 0 for e in ie["endpoints"]) / 1e6, -sum(e["export_mwh"] or 0 for e in ie["endpoints"]) / 1e6,
    sorted(set(e["flow_years"] for e in ie["endpoints"] if e.get("flow_years")))))
