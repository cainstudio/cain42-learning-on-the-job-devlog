"""Final pilot summary from raw results. usage: final.py (run anywhere)"""
import gzip, json, collections, os
P = os.path.dirname(os.path.abspath(__file__)) + '/results/'; X = collections.defaultdict(dict)
for d in ('str', 'grid'):
    for l in gzip.open(f'{P}lik2_{d}_final.jsonl.gz', 'rt'): r = json.loads(l); X[r['d'], r['w'], r['s']][r['arm']] = sum(x[0] == 1 for x in r['rows']) / len(r['rows']) * 100
for n, W in (('shared structure', ('STRUCT', 'HIER')), ('nothing shared', ('FLAT',))):
    c = [v for k, v in X.items() if k[1] in W]; print(n, len(c), 'worlds')
    for a in c[0]: print(f"  {a:8s} {sum(v[a] for v in c)/len(c):5.1f}%  vs FIXED {sum(v[a]-v['FIXED'] for v in c)/len(c):+5.1f} (better in {sum(v[a] > v['FIXED'] for v in c)})  vs NOFEED {sum(v[a]-v['NOFEED'] for v in c)/len(c):+5.1f}")
