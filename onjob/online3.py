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
def learn(finds, names, k=10, need=3):
    """finds = (program, operations spent finding it). Cost model fitted to those finds: log(ops) = a + size * log(b). One more function
    multiplies b by (V+1)/V. A function is admitted only if, summed over the finds, the predicted saving from shorter programs beats the
    predicted slowdown of every search. Chosen functions become parts, so later ones can contain earlier ones.
    Returns (library, expanded functions, work in operations). No searching is done here."""
    C = []; Y = []
    for p, y in finds:
        c = toks(p)
        if c: C.append(tuple(c)); Y.append(math.log(max(2, y)))
    f0 = collections.Counter(o for c in C for o in c); work = 0; full = {}; V0 = len(names)
    ex = lambda t: sum((ex(full[x]) if x in full else (x,) for x in t), ())
    def rew(c, t, name):
        r = []; i = 0
        while i < len(c):
            if c[i:i + len(t)] == t: r.append(name); i += len(t)
            else: r.append(c[i]); i += 1
        return tuple(r)
    if len(C) >= need:
        # slope of log(ops) on size, kept between log 2 and log V0 because small samples can give nonsense
        S = [len(c) for c in C]; mx = sum(S) / len(S); my = sum(Y) / len(Y); sx = sum((x - mx) ** 2 for x in S)
        lb = sum((x - mx) * (y - my) for x, y in zip(S, Y)) / sx if sx else math.log(V0) / 2
        lb = min(math.log(V0), max(math.log(2), lb)); cost = lambda CC, K: sum(math.exp(lb * len(c)) * ((V0 + K) / V0) ** len(c) for c in CC)
        now = cost(C, 0)
        while len(full) < k:
            cnt = collections.Counter()
            for c in C:
                s = set()
                for n in (2, 3):
                    for i in range(len(c) - n + 1): s.add(c[i:i + n]); work += 1
                cnt.update(s)
            have = {ex((m,)) for m in full}; best = None; name = f'#{len(full)}'
            for t, m in sorted(cnt.items(), key=lambda z: (-z[1] * (len(z[0]) - 1), z[0]))[:30]:
                if m < need or ex(t) in have: continue
                N = [rew(c, t, name) for c in C]; work += sum(map(len, C)); v = cost(N, len(full) + 1)
                if best is None or v < best[0]: best = (v, t, N)
            if best is None or best[0] > .98 * now: break
            now, t, C = best; full[name] = t
    P = [ex((m,)) for m in full]
    return MacroLibrary(unary_macros={f'm_{i}': nest(t) for i, t in enumerate(P)}, binary_macros={}, unary_order=sorted(names, key=lambda o: (-f0[o], o))), P, work
if __name__ == '__main__':
    d, w, s, N, K, B, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), open(sys.argv[7], 'a')
    D, _, T, blocks = make(d, w, s, 0, N); names = sorted(D.unary_ops); alg = discover_algebraic_laws(D); g = random.Random(f'random{s}'); finds = {}; shapes = []
    def stream(arm, lim=B):
        mine = []; lib = None; work = 0; hist = []
        if arm == 'ORACLE': lib = MacroLibrary(unary_macros={f'm_{i}': nest(b) for i, b in enumerate(blocks)}, binary_macros={})
        for i, t in enumerate(T):
            if i and i % K == 0:
                j = i // K - 1
                if arm == 'ONLINE' or (arm == 'ONCE' and j == 0): lib, p, x = learn([q for q in mine if q[0]], names); work += x; hist.append(p)
                if arm == 'NOFEED': lib, p, x = learn([q for q in finds['LAWS'][:i] if q[0]], names); work += x; hist.append(p)
                if arm == 'RANDOM': lib = MacroLibrary(unary_macros={f'm_{n}': nest([g.choice(names) for _ in c]) for n, c in enumerate(shapes[j])}, binary_macros={})
            r = synthesize_task(D, t, op_budget=lim, alg=alg, lib=lib, evaluator=None, use_oe=True, use_inverses=True); mine.append((r.expanded_ast_str, r.search_ops))
            out.write(json.dumps(dict(d=d, w=w, s=s, arm=arm, i=i, fam=t.family, st=r.status, ops=r.search_ops, lim=lim, prog=r.expanded_ast_str, ref=t.ref_program), separators=(',', ':')) + '\n')
        finds[arm] = mine; out.write(json.dumps(dict(d=d, w=w, s=s, meta=arm, work=work, law_ops=alg.discovery_ops, hist=hist, blocks=blocks)) + '\n'); out.flush(); return hist
    stream('LAWS'); shapes = stream('ONLINE')
    for a in ('NOFEED', 'ONCE', 'RANDOM', 'ORACLE'): stream(a)
