"""Development summary. For each arm: solved at the plain limit, and solved when its TOTAL operations (learning included) match FULL's."""
import json,sys,collections
X=collections.defaultdict(list); M={}
for l in open(sys.argv[1]):
    r=json.loads(l)
    if 'arm' in r: X[r['d'],r['w'],r['s'],r['arm']].append(r)
    else: M[r['d'],r['w'],r['s']]=r
B=3000
def matched(R,total):
    lo,hi=0,R[0]['lim']; t=total-R[0]['disc']
    while lo<hi:
        m=(lo+hi+1)//2
        if sum(min(r['ops'],m) for r in R)<=t: lo=m
        else: hi=m-1
    return sum(r['st']==1 and r['ops']<=lo for r in R),lo
for d in ('str','grid'):
    for w in ('STRUCT','FLAT'):
        S=[k[2] for k in M if k[:2]==(d,w)]
        if not S: continue
        print(f'== {d} {w} seeds {S} macros {[len(M[d,w,s]["macros"]) for s in S]} library cost {[M[d,w,s]["lib_ops"] for s in S]} laws {[M[d,w,s]["law_ops"] for s in S]}')
        for a in ('FULL','PLACEBO','LAWS','LAWS_NOINV','ORACLE','DEDUP'):
            v=[sum(r['st']==1 and r['ops']<=B for r in X[d,w,s,a]) for s in S]; n=sum(len(X[d,w,s,a]) for s in S); o=''
            if a not in('FULL','PLACEBO'):
                q=[matched(X[d,w,s,a],sum(r['ops'] for r in X[d,w,s,'FULL'])+X[d,w,s,'FULL'][0]['disc']) for s in S]; o=f'| same total as FULL {sum(x for x,_ in q)/n:.1%} {[x for x,_ in q]} limits {[l for _,l in q]}'
            print(f'  {a:10s} limit 3000: {sum(v)/n:.1%} {v} {o}')
