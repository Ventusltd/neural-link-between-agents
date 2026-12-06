import json, math
def dist(a,b,c,d):
    R=6378137;p=math.pi/180;h=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2;return 2*R*math.asin(math.sqrt(h))
out=[]
for tag in ('before','after'):
    for r in json.load(open(f'/tmp/vk/hwy/FLYHERE/{tag}/trace.json')):
        out.append(f"== {tag} {r['label']}" + (f" ERROR {r['error'][-200:]}" if r.get('error') else ''))
        for ph,name in (('A','tap chip'),('B','Pick on map')):
            out.append(f" [{ph}] {name}")
            for e in r.get(ph+'_events',[]):
                if e['k']=='panel': continue
                body=e.get('d') or {k:v for k,v in e.items() if k not in('t','k','stack')}
                out.append(f"   t={e['t']:>5}ms {e['k']:<8} {json.dumps(body)[:140]}")
            fl=[f for f in r.get(ph+'_frames',[]) if f['u'] is not None]
            if fl:
                a,b=fl[0],fl[-1]
                out.append(f"   flight {len(fl)} frames: {a['lat']},{a['lon']} hdg {a['hdg']} agl {a['agl']} -> {b['lat']},{b['lon']} hdg {b['hdg']} agl {b['agl']}; peak {max(f['sp'] for f in fl)} m/s")
            else: out.append("   NO FLIGHT")
            for k in (ph+'_after_fly_click', ph+'_arrived'):
                s=r.get(k)
                if s: out.append(f"   {k[2:]}: chip={s['chip']} overlay={s['ovOpen']} sheet={s['sheet']} card={'off' if s['cardOff'] else ('min' if s['cardMin'] else 'open')}:{s['cardCap']} focus={s['focus'][:28]!r} flying={bool(s['flight'])}")
            if ph=='A' and r.get('A_tap'):
                c0,c1,t=r['A_cam0'],r['A_cam_end'],r['A_tap']['d']
                out.append(f"   distance to tapped point: {dist(c0['lat'],c0['lon'],t['lat'],t['lon']):.0f} m before -> {dist(c1['lat'],c1['lon'],t['lat'],t['lon']):.0f} m after")
open('/tmp/vk/hwy/FLYHERE/TIMELINE.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
