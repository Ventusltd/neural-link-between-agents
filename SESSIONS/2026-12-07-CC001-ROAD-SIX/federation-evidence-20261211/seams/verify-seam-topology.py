import json
from hashlib import sha256
from pathlib import Path
import sys

import pyarrow.parquet as pq

root, index, work = map(Path, sys.argv[1:])
browser = json.loads((work / "seam-route-browser-receipt.json").read_text())
node = json.loads((work / "seam-route-node-receipt.json").read_text())
pins = json.loads((index / "manifest.json").read_text())
fixture = json.loads((work / "seam-route-input.json").read_text())
assert node["pass"]
summary = {"gridatlasCommit": browser["gridatlasCommit"], "manifest": browser["manifest"], "routes": []}
for g, r in zip(fixture, node["cases"], strict=True):
    crs = g["crs"]
    assert r["crs"] == crs
    case = next(c for c in g["cases"] if r["route"]["sourceWayId"] == c["sourceWayId"])
    expected = [case["origin"], case["target"]]
    assert r["route"]["geometry"]["coordinates"] == expected
    dist = r["route"]["distanceMm"]
    cases = {"crs": crs, "sourceWayId": case["sourceWayId"], "node_ids": [case["originNodeId"], case["targetNodeId"]],
             "coordinates": expected, "distance_millimetres": dist, "cells": []}
    for engine in browser["results"]:
        result = next(c["accepted"] for c in engine["checks"] if c["crs"] == crs)
        assert engine["status"] == "passed"
        assert result["sourceWayId"] == case["sourceWayId"] and result["distanceMm"] == dist
        assert result["geometry"]["coordinates"] == expected
    for side in ("from", "to"):
        x, y = case[side + "Cell"]
        column = (index / "columns" / crs.split(":")[1] / f"{x}.jsonl").read_text()
        entry = next(row for row in map(json.loads, column.splitlines()) if row["j"] == y)
        repo = next(p for p in pins["repositories"] if p["repository"] == entry["repository"])
        assert entry["repository"] == case[side + "Repo"]
        urls = []
        for part in entry["parts"]:
            path = root / part["path"]
            assert path.stat().st_size == part["bytes"]
            assert sha256(path.read_bytes()).hexdigest() == part["sha256"]
            table = pq.read_table(path,columns=["record_type","osm_id","record_json"])
            for kind, osm_id, raw in zip(*(col.to_pylist() for col in table.columns)):
                if kind == "ways" and osm_id == case["sourceWayId"]:
                    refs = json.loads(raw)["nodes"]
                    assert (case["originNodeId"], case["targetNodeId"]) in zip(refs,refs[1:])
                    url = f'https://raw.githubusercontent.com/{repo["repository"]}/{repo["commit"]}/{repo["prefix"]}/{part["path"]}'
                    urls.append({"url": url, "sha256": part["sha256"], "bytes": part["bytes"]})
        assert len(urls) == 1
        cases["cells"].append({"i": x, "j": y, "repository": repo["repository"], "commit": repo["commit"], "wayParts": urls})
    summary["routes"].append(cases)
(work / "seam-route-topology-receipt.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
print([(r["crs"],r["sourceWayId"],r["distance_millimetres"],[c["wayParts"][0]["url"] for c in r["cells"]]) for r in summary["routes"]])
