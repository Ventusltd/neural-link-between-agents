import json,sys
d=json.load(open(sys.argv[1]))
for r in d:
    print('=====',r['label'], r.get('error'))
    for k,v in r.items():
        if k.endswith('frames'):
            print(k, len(v));
            # print frames around flight: subsample
            fl=[f for f in v]
            for i,f in enumerate(fl):
                if i<3 or i%10==0 or f['u'] in (None,) and i>0 and fl[i-1]['u'] is not None or i>len(fl)-3: print('   ',f)
            continue
        if k.endswith('events'):
            print(k)
            for e in v: print('   ',e)
            continue
        print(k, v)
