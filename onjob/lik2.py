"""Likelihood-ordered search that learns on the job. All arms share this engine; they differ only in what they may learn from.
Programs are chains of one-argument operations. Candidates are tried in order of learned likelihood, evaluated only when reached, and a value
already seen is never expanded twice. Cost = one unit per operation per example, so a function of 3 operations costs 3 units per example.
Arms: FIXED (all operations equally likely, learns nothing) | ONLINE (learns from its own finds: the recursive loop) | NOFEED (learns equally
often from FIXED's finds: no feedback) | ONCE (learns once after the first block) | WEIGHTS (ONLINE without functions) |
SHUFFLED (ONLINE's knowledge with operation names permuted: negative control) | TEACHER (learns from the true programs of past tasks: ceiling)
usage: lik.py domain world seed tasks block limit out.jsonl [arms]"""
import sys, json, random, math, heapq, collections
from world import *
from v13_rsi_engine import discover_algebraic_laws
class Know:
    """parts: name -> tuple of primitive operations. cost(prev, part) in nats."""
    def __init__(s, names, chains=(), functions=True, kmax=24, w=None, temper=1.):
        s.parts = {n: (n,) for n in names}; s.names = names; C = [tuple(c) for c in chains]; s.work = 0; s.w = w or [1.] * len(C); s.temper = temper
        if functions:
            dl = s.length(C, s.parts)
            while len(s.parts) - len(names) < kmax:
                cnt = collections.Counter()
                for c in C:
                    cnt.update({c[i:i + n] for n in (2, 3) for i in range(len(c) - n + 1)}); s.work += 2 * len(c)
                have = set(s.parts.values()); best = None; nm = f'#{len(s.parts) - len(names)}'
                for t, m in sorted(cnt.items(), key=lambda z: (-z[1] * (len(z[0]) - 1), z[0]))[:25]:
                    e = sum((s.parts[x] for x in t), ())
                    if m < 2 or e in have: continue
                    N = [rew(c, t, nm) for c in C]; s.work += sum(map(len, C)); v = s.length(N, {**s.parts, nm: e})
                    if best is None or v < best[0]: best = (v, e, N)
                if best is None or best[0] >= dl: break
                dl, s.parts[nm], C = best
        s.fit(C)
    def count(s, C):
        f = collections.Counter()
        for c, w in zip(C, s.w):
            for x in c: f[x] += w
        return f
    def length(s, C, parts):  # description length: programs under their own fitted frequencies, plus writing each function down once
        f = s.count(C); n = sum(f.values()); V = len(parts)
        return -sum(k * math.log((k + 1) / (n + V)) for k in f.values()) + math.log(len(s.names)) * sum(len(p) for p in parts.values() if len(p) > 1)
    def fit(s, C, b=4.):
        f = s.count(C); n = sum(f.values()); V = len(s.parts); p = {x: (f[x] + 1) / (n + V) for x in s.parts}
        z0 = sum(v ** s.temper for v in p.values()); p = {x: v ** s.temper / z0 for x, v in p.items()}
        bi = collections.defaultdict(collections.Counter)
        for c, w in zip(C, s.w):
            for a, z in zip(('^',) + c, c): bi[a][z] += w
        s.next = {}
        for a in ['^', *s.parts]:
            t = sum(bi[a].values()); s.next[a] = sorted((-math.log((bi[a][x] + b * p[x]) / (t + b)), x) for x in s.parts)
def rew(c, t, name):
    r = []; i = 0
    while i < len(c):
        if c[i:i + len(t)] == t: r.append(name); i += len(t)
        else: r.append(c[i]); i += 1
    return tuple(r)
def solve(U, inv, K, xs, ys, limit):
    """Returns (chain or None, units spent)."""
    n = len(xs); units = 0; goal = {tuple(ys): ()}
    for f, g in inv.items():
        try: v = tuple(U[g](y) for y in ys)
        except Exception: continue
        units += n
        if tuple(U[f](z) for z in v) == tuple(ys): goal.setdefault(v, (f,))
        units += n
    s0 = tuple(xs); seen = {s0}; nx = K.next['^']; h = [(nx[0][0], 0, 0., s0, (), '^', 0)]; tick = 0
    while h:
        c, _, base, v, prog, prev, j = heapq.heappop(h); nx = K.next[prev]
        if j + 1 < len(nx): tick += 1; heapq.heappush(h, (base + nx[j + 1][0], tick, base, v, prog, prev, j + 1))
        part = nx[j][1]; P = K.parts[part]
        if units + n * len(P) > limit: return None, units
        w = v
        for o in P: f = U[o]; w = tuple(f(z) for z in w)
        units += n * len(P)
        if w in seen: continue
        seen.add(w); q = prog + P
        if w in goal: return q + goal[w], units
        b = base + nx[j][0]; tick += 1; heapq.heappush(h, (b + K.next[part][0][0], tick, b, w, q, part, 0))
    return None, units
ARMS = ['FIXED', 'ONLINE', 'NOFEED', 'ONCE', 'WEIGHTS', 'SHUFFLED', 'TEACHER']
if __name__ == '__main__':
    d, w, s, N, B, L, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), open(sys.argv[7], 'a')
    D, _, T, blocks = make(d, w, s, 0, N); U = D.unary_ops; names = sorted(U); random.Random(f'order{s}').shuffle(names)
    alg = discover_algebraic_laws(D); inv = alg.exact_inverses; finds = {}; perm = dict(zip(names, random.Random(f'perm{s}').sample(names, len(names)))); true = [tuple(t.ref_program.split('>')) for t in T]
    xy = [([e['x'] for e, _ in t.train], [y for _, y in t.train]) for t in T]; K0 = Know(names)
    def variant(arm):
        # ON plus letters: W weight finds by cost, X half the limit goes to the unlearned search, T tempered frequencies, R retry old failures
        # (retry effort is charged to the arm); N = no functions; F = learn from FIXED's finds instead of its own
        o = arm[3:]; K = K0; F = []; cost = []; work = extra = 0; rows = []; tried = collections.Counter()
        for i, t in enumerate(T):
            if i and i % B == 0:
                for rep in range(2 if 'R' in o else 1):
                    S = finds['FIXED'][:i] if 'F' in o else F; Y = fcost[:i] if 'F' in o else cost
                    z = [(c, y) for c, y in zip(S, Y) if c]; m = sum(y for _, y in z) / len(z) if z else 1
                    K = Know(names, [c for c, _ in z], 'N' not in o, w=[min(5., y / m) for _, y in z] if 'W' in o else None, temper=.5 if 'T' in o else 1.); work += K.work
                    if rep == 0 and 'R' in o:
                        for q in [q for q in range(i) if F[q] is None and tried[q] < 2][-B:]:
                            p, u = solve(U, inv, K, *xy[q], L); tried[q] += 1; extra += u
                            if p: F[q] = p; cost[q] += u
            if 'X' in o and i >= B:
                p, u = solve(U, inv, K, *xy[i], L // 2)
                if p is None: p, v = solve(U, inv, K0, *xy[i], L - u); u += v
            else: p, u = solve(U, inv, K, *xy[i], L)
            F.append(p); cost.append(u); ok = 0 if p is None else (1 if all(chain(U, p, e['x']) == y for e, y in t.hidden) else -1); rows.append([ok, u, '>'.join(p) if p else None])
        out.write(json.dumps(dict(d=d, w=w, s=s, arm=arm, L=L, B=B, rows=rows, work=work, extra=extra, parts=['>'.join(v) for k, v in K.parts.items() if k[0] == '#']), separators=(',', ':')) + '\n'); out.flush()
    for arm in (sys.argv[8].split(',') if len(sys.argv) > 8 else ARMS):
        if arm.startswith('ON_'): variant(arm); continue
        K = Know(names); F = []; work = 0; rows = []
        for i, t in enumerate(T):
            if i and i % B == 0 and arm != 'FIXED' and (arm != 'ONCE' or i == B):
                src = finds['FIXED'][:i] if arm == 'NOFEED' else finds['ONLINE'][:i] if arm == 'SHUFFLED' else true[:i] if arm == 'TEACHER' else F
                C = [c for c in src if c]
                if arm == 'SHUFFLED': C = [tuple(perm[o] for o in c) for c in C]
                K = Know(names, C, arm != 'WEIGHTS'); work += K.work
            p, u = solve(U, inv, K, [e['x'] for e, _ in t.train], [y for _, y in t.train], L); F.append(p)
            ok = 0 if p is None else (1 if all(chain(U, p, e['x']) == y for e, y in t.hidden) else -1)
            rows.append([ok, u, '>'.join(p) if p else None])
        finds[arm] = F
        if arm == 'FIXED': fcost = [r[1] for r in rows]
        out.write(json.dumps(dict(d=d, w=w, s=s, arm=arm, L=L, B=B, rows=rows, work=work, parts=['>'.join(v) for k, v in K.parts.items() if k[0] == '#'], law_ops=alg.discovery_ops, ref=[t.ref_program for t in T] if arm == 'FIXED' else None, fam=[t.family for t in T] if arm == 'FIXED' else None, blocks=blocks if arm == 'FIXED' else None), separators=(',', ':')) + '\n'); out.flush()
