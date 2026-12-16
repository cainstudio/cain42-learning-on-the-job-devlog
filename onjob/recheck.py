"""Regenerates each task world and replays every program behind the main table."""
import os, sys, gzip, json, glob
os.chdir(os.path.dirname(os.path.abspath(__file__))); from world import *
bad = n = 0; W = {}
for f in ['results/lik_dev.jsonl.gz'] + sorted(glob.glob('results/lik2_*_partial.jsonl.gz') + glob.glob('results/lik2_*_final.jsonl.gz')):
    for l in gzip.open(f, 'rt'):
        r = json.loads(l); k = r['d'], r['w'], r['s'], len(r['rows'])
        if k not in W: W = {k: make(*k[:3], 0, k[3])}
        D, _, T, _ = W[k]; U = D.unary_ops
        if r.get('ref') and r['ref'] != [t.ref_program for t in T]: bad += 1; print('tasks differ', k)
        for (st, u, p), t in zip(r['rows'], T):
            n += 1; c = p.split('>') if p else None; fit = c and all(chain(U, c, e['x']) == y for e, y in t.train)
            want = 0 if not c else 1 if all(chain(U, c, e['x']) == y for e, y in t.hidden) else -1
            bad += want != st or bool(c and not fit) or u > r['L']
print(f'{n} results replayed, {bad} disagreements'); sys.exit(bool(bad))
