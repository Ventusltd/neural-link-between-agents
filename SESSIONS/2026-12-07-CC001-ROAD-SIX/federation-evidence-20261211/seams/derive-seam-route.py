import json
import math
from pathlib import Path
import sys

import pyarrow.parquet as pq
from pyproj import Transformer

root, index, out_path = map(Path, sys.argv[1:])
config = [("EPSG:27700", "gb", 441344, 188416), ("EPSG:2157", "itm", 733751, 874084)]
out = []
for crs, folder, e, n in config:
    i, j = int(e // 2048), int(n // 2048)
    nodes, ways, columns = {}, {}, {}
    for x in range(i-2, i+3):
        path = index / "columns" / crs.split(":")[1] / f"{x}.jsonl"
        if not path.exists():
            continue
        columns[x] = {row["j"]: row["repository"] for row in map(json.loads, path.read_text().splitlines())}
        for y in range(j-2, j+3):
            for part in (root / folder / str(x) / str(y)).glob("part-*.parquet"):
                table = pq.read_table(part, columns=["record_type", "record_json"])
                for kind, obj in zip(*(column.to_pylist() for column in table.columns)):
                    if kind in ("nodes", "ways"):
                        data = json.loads(obj)
                        (nodes if kind == "nodes" else ways).setdefault(data["id"], data)
    project = Transformer.from_crs(4326, crs, always_xy=True)
    records = []
    for way in ways.values():
        tags = way["tags"]
        if tags.get("highway") not in ("footway", "path", "pedestrian") or any(tags.get(key) for key in ("access", "foot", "oneway:foot")):
            continue
        for a, b in zip(way["nodes"], way["nodes"][1:]):
            p, q = nodes.get(a), nodes.get(b)
            if not p or not q or any(v["tags"].get("barrier") for v in (p, q)):
                continue
            start, end = [p["lon"], p["lat"]], [q["lon"], q["lat"]]
            axy, bxy = project.transform(*start), project.transform(*end)
            distance = math.dist(axy, bxy)
            if not 25 < distance < 130:
                continue
            a_cell, b_cell = tuple(math.floor(v/2048) for v in axy), tuple(math.floor(v/2048) for v in bxy)
            a_repo, b_repo = [columns.get(x, {}).get(y) for x, y in (a_cell, b_cell)]
            if not a_repo or not b_repo or a_cell == b_cell or (crs == "EPSG:27700" and a_repo == b_repo):
                continue
            # Keep the committed endpoints away from a projection-rounding tie.
            if any(min(v % 2048, 2048 - v % 2048) < 2 for v in (*axy, *bxy)):
                continue
            records.append({"sourceWayId": way["id"], "originNodeId": a, "targetNodeId": b, "origin": start,
                            "target": end, "distance": distance, "fromCell": a_cell, "fromRepo": a_repo,
                            "toCell": b_cell, "toRepo": b_repo})
    records.sort(key=lambda row: abs(row["distance"] - 65))
    out.append({"crs": crs, "cases": records[:16]})
    print(crs, len(records), records[:1])
out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
