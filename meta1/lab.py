"""Runs one learning rule (a set of seqrec options) and returns its score. Score = correct - wrong on sequences it did not train on."""
import json,subprocess,random,math
BASE=dict(rounds=8,alpha=5.,eps=.01,leaf=.6,cap=1500,lib=32,verify=1) # SEQREC-1's human-set rule (arm D7)
R=dict(rounds=(2,40,'i'),alpha=(.3,60,'f'),eps=(.0005,.3,'f'),cap=(150,8000,'i'),lib=(0,64,'l'),leaf=(.35,.85,'u'),verify=(0,1,'b'))
def rnd(k,g):
    a,b,t=R[k]
    if t=='b': return g.randint(0,1)
    if t=='l': return g.choice([0,8,16,32,48,64])
    if t=='u': return round(g.uniform(a,b),3)
    v=math.exp(g.uniform(math.log(a),math.log(b))); return round(v) if t=='i' else round(v,5)
def mutate(c,g,s=.5):
    c=dict(c)
    for k in g.sample(list(R),g.choice([1,1,2,3])):
        a,b,t=R[k]
        if t in 'if': v=min(b,max(a,c[k]*math.exp(g.gauss(0,s*1.4)))); c[k]=max(a,round(v)) if t=='i' else round(v,5)
        elif t=='u': c[k]=round(min(b,max(a,c[k]+g.gauss(0,.1))),3)
        else: c[k]=rnd(k,g)
    return c
def run(c,seed,train,evals,split='choose'):
    a=['nice','-n','19','./seqrec_fast','name=m',f'seed={seed}','practice=data/train.txt',f'test=data/{split}.txt','gate=1',f'train={train:.0f}',f'eval={evals:.0f}']+[f'{k}={v}' for k,v in c.items()]
    j=json.loads(subprocess.run(a,capture_output=True,text=True,check=True).stdout); return dict(net=j['ok'][0]-j['wrong'][0],ok=j['ok'][0],wrong=j['wrong'][0],cpu=j['cpu'],steps=j['train_steps']+j['eval_steps'],found=j['rounds'][-1]['found'])
