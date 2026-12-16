"""Is there room above the human-set rule, and is it bigger than seed noise? Random rules against repeats of the default, small budget."""
import sys; from lab import *
T=float(sys.argv[1]); n=int(sys.argv[2]); g=random.Random(5); f=open(sys.argv[3],'a')
for i in range(n):
    for kind,c in (('default',BASE),('random',{k:rnd(k,g) for k in R}),('mutant',mutate(BASE,g))):
        r=run(c,1000+i,T,T); f.write(json.dumps(dict(kind=kind,i=i,c=c,T=T,**r))+'\n'); f.flush()
