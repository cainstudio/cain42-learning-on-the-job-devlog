"""Task worlds for PAY-1. A task is a chain of one-argument operations, given only by input/output examples.
STRUCT: each seed draws 5 hidden blocks of 2-3 operations; every task contains one block plus 1-2 other operations.
HIER: 4 small blocks of 2-3 operations and 4 large blocks, each made of two small ones. Half the tasks hold a small block plus 1-2 operations, half a large block plus one.
FLAT (negative control): chains of the same lengths with every operation drawn independently, so there is nothing shared to learn.
Behaviours are compared on 40 probe inputs: no test task behaves like a learning task, another test task, or any chain of up to 2 operations."""
import sys, random
sys.path.insert(0, 'engine')
from domains import STR_EDIT_DOMAIN, GRID_2D_DOMAIN, Task, _gen_str_inputs, _gen_grid_inputs
DOM = {'str': STR_EDIT_DOMAIN, 'grid': GRID_2D_DOMAIN}
def inputs(d, g, n): return [e['x'] for e in (_gen_str_inputs(g, n, 'mixed') if d == 'str' else _gen_grid_inputs(g, n, 'mixed'))]
def chain(U, c, v):
    for o in c: v = U[o](v)
    return v
def make(d, world, seed, nl, nt):
    """If a draw of blocks cannot give enough distinct tasks, the blocks are drawn again (attempt 1, 2, ...). Nothing is searched or scored here."""
    for a in range(200):
        r = attempt(d, world, seed, nl, nt, a)
        if r: return r
    raise SystemExit('no world found')
def attempt(d, world, seed, nl, nt, a):
    g = random.Random(f'PAY1|{d}|{world}|{seed}' + (f'|{a}' if a else '')); D = DOM[d]; U = D.unary_ops; names = sorted(U); P = inputs(d, random.Random(f'probe|{d}'), 40)
    beh = lambda c: tuple(chain(U, c, p) for p in P)
    easy = {tuple(P)} | {beh((a,)) for a in names} | {beh((a, b)) for a in names for b in names}
    ok = lambda b: b not in easy and len(set(b)) >= 8
    blocks = []
    while len(blocks) < 5:
        c = tuple(g.choice(names) for _ in range(g.choice((2, 3)))); b = beh(c)
        if len(set(b)) >= 8 and b != tuple(P) and b not in {beh((a,)) for a in names}: blocks.append(c)
    if world == 'HIER':
        small = blocks[:4]; blocks = list(small)
        while len(blocks) < 8:
            a, b = g.sample(range(4), 2); c = small[a] + small[b]
            if c not in blocks and len(set(beh(c))) >= 8 and beh(c) not in easy: blocks.append(c)
            stuck = stuck + 1 if 'stuck' in dir() else 1
            if stuck > 300: return None
    seen = set(); out = []; tries = 0
    while len(out) < nl + nt:
        tries += 1
        if tries > 40 * (nl + nt): return None
        k = g.randrange(len(blocks)); b = blocks[k]; e = [g.choice(names) for _ in range(1 if world == 'HIER' and k > 3 else g.choice((1, 2)))]; i = g.randint(0, len(e)); c = tuple(e[:i]) + b + tuple(e[i:])
        if world == 'FLAT': c = tuple(g.choice(names) for _ in c)
        h = beh(c)
        if h in seen or not ok(h): continue
        I = inputs(d, g, 12); Y = [chain(U, c, x) for x in I]
        if len(set(Y[:4])) < 3: continue
        seen.add(h); ex = [({'x': x}, y) for x, y in zip(I, Y)]
        out.append(Task(task_id=f'{d}_{world}_{seed}_{len(out)}', domain=D.name, family=f'block{k}' if world != 'FLAT' else 'flat', train=ex[:4], hidden=ex[4:], source='pay1', ref_program='>'.join(c)))
    return D, out[:nl], out[nl:], blocks
