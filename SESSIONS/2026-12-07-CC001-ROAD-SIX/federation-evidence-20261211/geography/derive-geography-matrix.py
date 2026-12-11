from collections import defaultdict
import json
import math
from pathlib import Path
import sys

import pyarrow.parquet as pq
from pyproj import Transformer

root, index, output = map(Path, sys.argv[1:])
regions = [
    ("central-london", "EPSG:27700", "gb", -0.1642, 51.5075),
    ("suburban-london", "EPSG:27700", "gb", -0.3030, 51.5130),
    ("rural-cotswolds", "EPSG:27700", "gb", -1.8738, 51.8658),
    ("scotland-edinburgh", "EPSG:27700", "gb", -3.1906, 55.9408),
    ("wales-cardiff", "EPSG:27700", "gb", -3.1862, 51.4868),
    ("northern-ireland-belfast", "EPSG:2157", "itm", -5.9301, 54.5973),
]
walk = {"residential", "living_street", "service", "unclassified", "tertiary", "secondary", "primary", "footway", "path", "pedestrian", "steps", "track"}
pedestrian = {"footway", "path", "pedestrian"}
allowed = {"yes", "designated", "permissive"}

def point(node):
    return [node["lon"], node["lat"]]

def restriction(tags):
    return tags.get("foot", tags.get("access"))

def walk_way(tags):
    access = restriction(tags)
    return tags.get("highway") in walk and (access is None or access in allowed) and tags.get("area") != "yes" and "construction" not in tags

def cell(xy):
    return tuple(math.floor(v / 2048) for v in xy)

groups, negatives = [], []
for name, crs, folder, longitude, latitude in regions:
    project = Transformer.from_crs(4326, crs, always_xy=True)
    center = project.transform(longitude, latitude)
    i, j = cell(center)
    nodes, ways, owners = {}, {}, {}
    for x in range(i - 1, i + 2):
        col = index / "columns" / crs.split(":")[1] / f"{x}.jsonl"
        if not col.exists():
            continue
        for row in map(json.loads, col.read_text(encoding="utf-8").splitlines()):
            owners[x, row["j"]] = row["repository"]
        for y in range(j - 1, j + 2):
            for part in sorted((root / folder / str(x) / str(y)).glob("part-*.parquet")):
                table = pq.read_table(part, columns=["record_type", "record_json"])
                for kind, raw in zip(*(col.to_pylist() for col in table.columns)):
                    if kind in ("nodes", "ways"):
                        data = json.loads(raw)
                        (nodes if kind == "nodes" else ways).setdefault(data["id"], data)
    xy = {id: project.transform(*point(n)) for id, n in nodes.items()}
    nearby = defaultdict(list)
    allowed_node_ids = {id for w in ways.values() if walk_way(w["tags"]) for id in w["nodes"]}
    for id in allowed_node_ids & xy.keys():
        x, y = xy[id]
        nearby[math.floor(x/15), math.floor(y/15)].append(xy[id])

    def away_from_public(xy_point):
        x, y = [math.floor(v/15) for v in xy_point]
        nearest = (math.dist(xy_point, node)
                   for i in range(x-1,x+2) for j in range(y-1,y+2) for node in nearby[i,j])
        return min(nearest, default=math.inf) > 12

    candidates, denied = [], []
    for way in ways.values():
        tags = way["tags"]
        if "oneway:foot" in tags or tags.get("highway") not in pedestrian | {"service"}:
            continue
        access = restriction(tags)
        if access is not None and access not in allowed | {"private", "no"}:
            continue
        for a, b in zip(way["nodes"], way["nodes"][1:]):
            left, right = nodes.get(a), nodes.get(b)
            if not left or not right or any(v["tags"].get("barrier") for v in (left,right)):
                continue
            pa, pb = xy[a], xy[b]
            distance = math.dist(pa, pb)
            closeness = max(math.dist(center, pa), math.dist(center, pb))
            a_cell, b_cell = cell(pa), cell(pb)
            if not 35 < distance < 110 or closeness > 1950 or a_cell != b_cell or a_cell not in owners:
                continue
            edge_distance = min(min(v % 2048, 2048 - v % 2048) for v in (*pa, *pb))
            if edge_distance < 165:
                continue
            row = {"sourceWayId": way["id"], "node_ids": [a,b], "origin": point(left), "target": point(right),
                   "distance_m": distance, "fromCell": a_cell, "toCell": b_cell, "repository": owners[a_cell],
                   "highway": tags["highway"]}
            score = closeness / 28 + abs(distance - 64)
            if access in {"private", "no"} and away_from_public(pa) and away_from_public(pb):
                denied.append((score, {**row, "source_access": {"foot": tags.get("foot"), "access": tags.get("access")}}))
            elif access is None and tags["highway"] in pedestrian:
                candidates.append((score, row))
    rank = lambda candidate: (candidate[0], candidate[1]["sourceWayId"], *candidate[1]["node_ids"])
    cases = sorted(candidates, key=rank)[:15]
    deny_cases = sorted(denied, key=rank)[:4]
    group = {"name": name, "crs": crs, "cases": [row for _, row in cases]}
    print(name, "public", len(candidates), "denied", len(denied), group["cases"][:1])
    groups.append(group)
    if deny_cases:
        negatives.append({"name": name, "crs": crs, "cases": [row for _, row in deny_cases]})
output.write_text(json.dumps({"positive": groups, "restricted": negatives},indent=2) + "\n",encoding="utf-8", newline="\n")
