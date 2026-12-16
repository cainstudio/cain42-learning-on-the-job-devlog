"""META-1: CAIN evolves its own learning rule. Two improvers, same evaluations, same seeds:
 SELF  = each new rule is a mutation of the best rule found so far (the improvement is inherited)
 RANDOM = rules drawn at random from the same ranges (no inheritance)
Racing: every rule gets one run; a challenger replaces the champion only after beating it on the mean of 3 shared seeds.
Scores come from data/choose.txt. data/check.txt is never read here. usage: evolve.py SELF|RANDOM lineage steps evaluations out.jsonl"""
import sys; from lab import *
mode,L,T,N,out=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),open(sys.argv[5],'a')
g=random.Random(f'{mode}{L}'); S=[20000+100*L+i for i in range(3)]; memo={}; used=0; spent=0
def ev(c,k):
    global used,spent
    q=(json.dumps(c,sort_keys=True),k)
    if q not in memo: r=run(c,S[k],T,T); memo[q]=r['net']; used+=1; spent+=r['steps']; out.write(json.dumps(dict(mode=mode,L=L,n=used,k=k,c=c,**r))+'\n'); out.flush()
    return memo[q]
mean=lambda c,m:sum(ev(c,k) for k in range(m))/m
champ=BASE; mean(champ,3); log=[]
while used<N:
    c=mutate(champ,g) if mode=='SELF' else {k:rnd(k,g) for k in R}
    if all(ev(c,0)+(ev(c,1) if m else 0)>(ev(champ,0)+(ev(champ,1) if m else 0))*(.97 if not m else 1) for m in (0,1)) and mean(c,3)>mean(champ,3): champ=c; log.append((used,mean(c,3)))
out.write(json.dumps(dict(mode=mode,L=L,final=champ,score=mean(champ,3),base=mean(BASE,3),promotions=log,used=used,steps=spent))+'\n')
