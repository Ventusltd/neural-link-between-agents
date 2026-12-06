#!/usr/bin/env python3
"""K09 companion measurements over Parquet (read-only; needs DuckDB). Run with: python3 -I measure_parquet.py <args>

Arguments:
  1 data-gb-electricity clone   (Elexon settled half-hourly generation by fuel, FUELHH)
  2 data-grid-gb clone          (UK Power Networks secondary site transformers, CC BY 4.0)

What it prints: the span of the settled generation record and net imports by year, and the fields UK Power Networks
publishes per secondary transformer (to show that a rating is held and a headroom is not).
"""
import collections
import glob
import json
import sys

import duckdb

GBE, DGG = [a.rstrip("/") for a in sys.argv[1:3]]
con = duckdb.connect(":memory:")

print("I. SETTLED GENERATION RECORD (Elexon FUELHH, half-hourly, by fuel bucket; embedded generation such as most solar is not in it)")
g = GBE + "/generation/dataset=fuelhh/*/*/*.parquet"
lo, hi, n = con.execute("select min(time), max(time), count(*) from read_parquet(?, hive_partitioning=true)", [g]).fetchone()
print("  rows %d; first period %s; last period %s" % (n, lo.isoformat(), hi.isoformat()))
rows = con.execute(
    "select year(cast(time as timestamp)) y, technology, sum(generationMW) * 0.5 / 1e6 twh, count(*) n "
    "from read_parquet(?, hive_partitioning=true) group by 1, 2 order by 1, 2", [g]).fetchall()
by = collections.defaultdict(dict)
for y, t, twh, cnt in rows:
    by[y][t] = (twh, cnt)
for y in sorted(by)[-4:]:
    tot = sum(v[0] for v in by[y].values())
    imp = by[y].get("Imports & Exports", (0.0, 0))
    print("  %d: record total %.1f TWh; net imports %.2f TWh (%.1f%% of the record); half-hours in the imports bucket %d" % (
        y, tot, imp[0], 100.0 * imp[0] / tot if tot else float("nan"), imp[1]))

print("J. WHAT UK POWER NETWORKS PUBLISHES PER SECONDARY TRANSFORMER")
p = sorted(glob.glob(DGG + "/ukpn-secondary/*/ukpn_transformers.parquet"))[-1]
keys = collections.Counter()
for (fj,) in con.execute("select feature_json from read_parquet(?)", [p]).fetchall():
    for k, v in (json.loads(fj).get("properties") or {}).items():
        if v not in (None, ""):
            keys[k] += 1
print("  fields with a value: %s" % dict(sorted(keys.items())))
print("  fields that state a load, a utilisation or a headroom: %s" % ([k for k in keys if any(w in k.lower() for w in ("load", "util", "headroom", "demand"))] or "none"))
