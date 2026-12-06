import json, math, sys
D='/home/claude/gridatlas/atlas/releases/202608300453-atlas-v9/data/'
R=6378137.0
def xy(lo,la,lat0=54.0): return (math.radians(lo)*R*math.cos(math.radians(lat0)), math.radians(la)*R)
def dp(pts,tol):
    if len(pts)<3: return pts
    keep=[0,len(pts)-1]; st=[(0,len(pts)-1)]
    while st:
        a,b=st.pop(); ax,ay=pts[a]; bx,by=pts[b]; dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy) or 1e-9; best=-1; bi=-1
        for i in range(a+1,b):
            px,py=pts[i]; d=abs(dy*(px-ax)-dx*(py-ay))/L
            if d>best: best,bi=d,i
        if best>tol: keep.append(bi); st+= [(a,bi),(bi,b)]
    return [pts[i] for i in sorted(keep)]
for k in ('400','275','132','66'):
    gj=json.load(open(D+f'grid_{k}kv.geojson'))
    lines=[]
    for f in gj['features']:
        g=f['geometry']; cs=[g['coordinates']] if g['type']=='LineString' else g['coordinates'] if g['type']=='MultiLineString' else []
        for c in cs: lines.append([xy(p[0],p[1]) for p in c])
    raw=sum(len(l)-1 for l in lines); km=sum(math.hypot(l[i+1][0]-l[i][0],l[i+1][1]-l[i][1]) for l in lines for i in range(len(l)-1))/1000
    out=[k,len(lines),raw,round(km)]
    for tol in (100,500,2000):
        s=[dp(l,tol) for l in lines]; segs=sum(len(x)-1 for x in s)
        # drop lines shorter than 2*tol entirely (sub-pixel at that zoom)
        s2=[x for x,l in zip(s,lines) if sum(math.hypot(l[i+1][0]-l[i][0],l[i+1][1]-l[i][1]) for i in range(len(l)-1))>=2*tol]
        out+= [tol,segs,sum(len(x)-1 for x in s2)]
    print(out)
print('snap')
for k in ('400','275','132','66'):
    gj=json.load(open(D+f'grid_{k}kv.geojson'))
    res=[k]
    for tol in (250,1000,2500,5000):
        S=set()
        for f in gj['features']:
            g=f['geometry']; cs=[g['coordinates']] if g['type']=='LineString' else g['coordinates'] if g['type']=='MultiLineString' else []
            for c in cs:
                prev=None
                for p in c:
                    x,y=xy(p[0],p[1]); q=(round(x/tol),round(y/tol))
                    if prev is not None and q!=prev: S.add((min(prev,q),max(prev,q)))
                    prev=q
        res+=[tol,len(S)]
    print(res)
