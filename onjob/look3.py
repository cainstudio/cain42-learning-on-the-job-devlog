import json,sys,collections
X=collections.defaultdict(dict)
for l in open(sys.argv[1]): r=json.loads(l); X[r['d'],r['w'],r['L']][r['s'],r['arm']]=r
for k in sorted(X):
    A=X[k]; S=sorted({s for s,a in A if (s,'TEACHER') in A}); print('==',*k,'seeds',S)
    for a in sorted({a for _,a in A},key=lambda a:(a!='FIXED',a=='TEACHER',a)):
        R=[A[s,a] for s in S if (s,a) in A]
        if not R: continue
        n=sum(len(r['rows']) for r in R); q=lambda i,j:sum(x[0]==1 for r in R for x in r['rows'][len(r['rows'])*i//4:len(r['rows'])*j//4])/(n*(j-i)/4)
        print(f"  {a:8s} all {q(0,4):6.1%}  quarters {q(0,1):.0%} {q(1,2):.0%} {q(2,3):.0%} {q(3,4):.0%}  wrong {sum(x[0]==-1 for r in R for x in r['rows'])/n:.1%}  units/task {(sum(x[1] for r in R for x in r['rows'])+sum(r.get('extra',0) for r in R))//n}  functions {[len(r['parts']) for r in R]}")
