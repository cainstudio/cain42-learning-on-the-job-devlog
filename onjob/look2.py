import json,sys,collections
X=collections.defaultdict(list); M={}
for l in open(sys.argv[1]):
    r=json.loads(l)
    if 'arm' in r: X[r['d'],r['w'],r['s'],r['arm']].append(r)
    else: M[r['d'],r['w'],r['s'],r['meta']]=r
for d,w in sorted({k[:2] for k in X}):
    S=sorted({k[2] for k in M if k[:2]==(d,w) and k[3]=='ORACLE'}); print('==',d,w,'seeds',S)
    if not S: continue
    for a in('LAWS','ONLINE','NOFEED','ONCE','RANDOM','ORACLE'):
        R=[X[d,w,s,a] for s in S]; n=sum(map(len,R)); h=[[r for r in q if r['i']>=len(q)//2] for q in R]
        big=[r for q in R for r in q if r['fam'] in('block4','block5','block6','block7') and w=='HIER']
        print(f"  {a:7s} all {sum(r['st']==1 for q in R for r in q)/n:6.1%}  second half {sum(r['st']==1 for q in h for r in q)/sum(map(len,h)):6.1%}  per seed {[sum(r['st']==1 for r in q) for q in R]}  ops/task {sum(r['ops'] for q in R for r in q)//n}"+(f"  large-block tasks {sum(r['st']==1 for r in big)/len(big):.1%}" if big else '')+(f"  functions {[[len(h) for h in M[d,w,s,a]['hist']] for s in S]}" if a in('ONLINE','NOFEED') else ''))
