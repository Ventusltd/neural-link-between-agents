import json, math
from pathlib import Path
import pyarrow.parquet as pq
from pyproj import Transformer

root = Path("C:/Users/vikra/GridAtlas-CC-001-scratch/topology-work/result")
project = Transformer.from_crs(4326,27700,always_xy=True)
nodes,ways = {},{}
for i,j in [(220,100),(221,100),(220,101),(221,101)]:
    for part in (root/"gb"/str(i)/str(j)).glob("part-*.parquet"):
        for kind,obj in zip(*(column.to_pylist() for column in pq.read_table(part,columns=["record_type","record_json"]).columns)):
            r=json.loads(obj)
            if kind=="nodes": nodes[r["id"]]=r
            if kind=="ways": ways[r["id"]]=r
def good(way):
    return way["tags"].get("highway") in {"footway","path","pedestrian","residential","living_street"} and not any(
        key in way["tags"] for key in ("access","foot","oneway:foot","foot:conditional","access:conditional")
    )
def bearing(a,b):
    return math.degrees(math.atan2(b[0]-a[0],b[1]-a[1]))
def deviation(p,a,b):
    t=max(0,min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/math.dist(a,b)**2))
    return math.dist(p,(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
def at_junction(a,b,c):
    outgoing=set()
    for alternative in ways.values():
        if not good(alternative): continue
        for u,v in zip(alternative["nodes"],alternative["nodes"][1:]):
            if u==b and v!=a: outgoing.add(v)
            if v==b and u!=a: outgoing.add(u)
    return len(outgoing)>1
paths=[]
for way in ways.values():
    if not good(way): continue
    for a,b,c in zip(way["nodes"],way["nodes"][1:],way["nodes"][2:]):
        if not all(x in nodes and not nodes[x]["tags"].get("barrier") for x in (a,b,c)): continue
        points=[[nodes[x]["lon"],nodes[x]["lat"]] for x in (a,b,c)]
        pa,pb,pc=[project.transform(*p) for p in points]
        first,second = math.dist(pa,pb),math.dist(pb,pc)
        delta=(bearing(pb,pc)-bearing(pa,pb)+180)%360-180
        if 25 <= first <= 85 and 25 <= second <= 85 and 55 <= abs(delta) <= 125 and at_junction(a,b,c):
            paths.append(dict(sourceWayId=way["id"],nodeIds=[a,b,c],points=points,first=first,second=second,angle=delta))
paths.sort(key=lambda c: abs(c["first"]-30)+abs(c["second"]-30)+abs(abs(c["angle"])-90)/3)
def find_detours(case):
    a,b,c=map(lambda p:project.transform(*p),case["points"])
    # Nearby published graph points that are reasonably distant from the reference route.
    found={}
    for way in ways.values():
        if not good(way): continue
        for x in way["nodes"]:
            if x in found or x not in nodes or nodes[x]["tags"].get("barrier"): continue
            pos=[nodes[x]["lon"],nodes[x]["lat"]]
            p=project.transform(*pos)
            off=min(deviation(p,a,b),deviation(p,b,c))
            if off>=28 and math.dist(p,a)<85:
                found[x]=(math.dist(p,a),pos)
    return [pos for _,pos in sorted(found.values())[:12]]
for case in paths[:20]: case["detours"]=find_detours(case)
print(json.dumps(paths[:20],indent=2))
