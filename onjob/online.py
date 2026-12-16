"""Learning on the job. CAIN works through a stream of tasks; after every block of tasks it rebuilds its function library from programs IT ALREADY FOUND.
No extra searching is done to learn. Programs count as found when they fit the 4 given examples; hidden examples are never used for learning.
Arms, same tasks, same per-task limit:
 LAWS     discovered laws only, never learns from the stream
 ONLINE   library rebuilt from its own finds (its better solver feeds the next library: the recursive loop)
 NOFEED   library rebuilt equally often from the LAWS arm's finds (same data growth, no feedback)
 ONCE     one rebuild after the first block, then frozen
 RANDOM   ONLINE's library shapes with random contents
 ORACLE   handed the true hidden blocks (ceiling)
usage: online.py domain world seed tasks block limit out.jsonl"""
import sys, json, random, math, collections
from world import *
from v13_rsi_engine import *
def toks(p):  # expanded one-argument chain, innermost operation first; None if it is not a chain
    a = parse_ast_str(p); c = []
    while isinstance(a, tuple):
        if len(a) != 2: return None
        c.append(a[0]); a = a[1]
    return c[::-1]
def nest(c):
    v = '$0'
    for o in c: v = (o, v)
    return v
def learn(programs, names, k=5, need=3):
    """Greedy: the run of 2-3 operations that occurs far more often than its operations' frequencies predict. Returns (library, work in operations)."""
    C = [c for c in map(toks, programs) if c]; work = 0; picked = []
    f = collections.Counter(o for c in C for o in c); tot = sum(f.values()) or 1; pr = {o: (f[o] + 1) / (tot + len(names)) for o in names}
    live = [[c] for c in C]
    while len(picked) < k:
        cnt = collections.Counter(); pos = collections.Counter()
        for segs in live:
            S = set()
            for c in segs:
                for n in (2, 3):
                    pos[n] += max(0, len(c) - n + 1)
                    for i in range(len(c) - n + 1): S.add(tuple(c[i:i + n])); work += 1
            cnt.update(S)
        best = None
        for t, m in sorted(cnt.items()):
            if m < need: continue
            e = pos[len(t)] * math.prod(pr[o] for o in t); s = m * math.log(m / e) * (len(t) - 1) if m > e else 0
            if s > 0 and m > 2 * e and (best is None or s > best[0]): best = (s, t)
        if not best: break
        t = best[1]; picked.append(t)
        for segs in live:
            new = []
            for c in segs:
                i = j = 0
                while i <= len(c) - len(t):
                    if tuple(c[i:i + len(t)]) == t: new.append(c[j:i]); i += len(t); j = i
                    else: i += 1
                new.append(c[j:])
            segs[:] = [c for c in new if c]
    order = sorted(names, key=lambda o: (-f[o], o))
    return MacroLibrary(unary_macros={f'm_{i}': nest(t) for i, t in enumerate(picked)}, binary_macros={}, unary_order=order), picked, work
if __name__ == '__main__':
    d, w, s, N, K, B, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), open(sys.argv[7], 'a')
    D, _, T, blocks = make(d, w, s, 0, N); names = sorted(D.unary_ops); alg = discover_algebraic_laws(D); g = random.Random(f'random{s}'); finds = {}; shapes = []
    def stream(arm, lim=B):
        mine = []; lib = None; work = 0; hist = []
        if arm == 'ORACLE': lib = MacroLibrary(unary_macros={f'm_{i}': nest(b) for i, b in enumerate(blocks)}, binary_macros={})
        for i, t in enumerate(T):
            if i and i % K == 0:
                j = i // K - 1
                if arm == 'ONLINE' or (arm == 'ONCE' and j == 0): lib, p, x = learn([q for q in mine if q], names); work += x; hist.append(p)
                if arm == 'NOFEED': lib, p, x = learn([q for q in finds['LAWS'][:i] if q], names); work += x; hist.append(p)
                if arm == 'RANDOM': lib = MacroLibrary(unary_macros={f'm_{n}': nest([g.choice(names) for _ in c]) for n, c in enumerate(shapes[j])}, binary_macros={})
            r = synthesize_task(D, t, op_budget=lim, alg=alg, lib=lib, evaluator=None, use_oe=True, use_inverses=True); mine.append(r.expanded_ast_str)
            out.write(json.dumps(dict(d=d, w=w, s=s, arm=arm, i=i, fam=t.family, st=r.status, ops=r.search_ops, lim=lim, prog=r.expanded_ast_str, ref=t.ref_program), separators=(',', ':')) + '\n')
        finds[arm] = mine; out.write(json.dumps(dict(d=d, w=w, s=s, meta=arm, work=work, law_ops=alg.discovery_ops, hist=hist, blocks=blocks)) + '\n'); out.flush(); return hist
    stream('LAWS'); shapes = stream('ONLINE')
    for a in ('NOFEED', 'ONCE', 'RANDOM', 'ORACLE'): stream(a)
