"""usage: run.py domain world seed learning_tasks test_tasks limit out.jsonl. One row per task and arm. Operation counts only; no decision uses time."""
import sys, json, random
from world import *
from v13_rsi_engine import *
d, w, s, nl, nt, B, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), open(sys.argv[7], 'a')
D, L, T, blocks = make(d, w, s, nl, nt); MAX = 40 * B // 3
def arm(n, alg, lib, inv, disc, lim):
    for i, t in enumerate(T):
        r = synthesize_task(D, t, op_budget=lim, alg=alg, lib=lib, evaluator=None, use_oe=True, use_inverses=inv)
        out.write(json.dumps(dict(d=d, w=w, s=s, arm=n, i=i, fam=t.family, st=r.status, ops=r.search_ops, disc=disc, lim=lim, prog=r.expanded_ast_str, ref=t.ref_program, cpu=round(r.search_cpu_s, 4)), separators=(',', ':')) + '\n')
    out.flush()
alg = discover_algebraic_laws(D); lib, _ = mine_improved_library(D, L, B, alg, evaluator=None, prefix='m', max_unary=5, max_binary=0, use_inverses=True)
g = random.Random(f'placebo{s}'); U = sorted(D.unary_ops); rl = MacroLibrary(**{**lib.__dict__})
def rnd(t): return '$0' if t == '$0' else (g.choice(U),) + tuple(rnd(x) for x in t[1:])
rl.unary_macros = {k: rnd(v) for k, v in lib.unary_macros.items()}; rl.unary_order = None; rl.unary_transitions = None
arm('FULL', alg, lib, True, alg.discovery_ops + lib.discovery_ops, B)          # laws + learned functions
arm('PLACEBO', alg, rl, True, alg.discovery_ops + lib.discovery_ops, B)        # same shapes, random contents
arm('LAWS', alg, None, True, alg.discovery_ops, MAX)                            # laws only; lower limits are read off this run
arm('LAWS_NOINV', alg, None, False, alg.discovery_ops, MAX)                     # laws, no backward search
def nest(c):
    v = '$0'
    for o in c: v = (o, v)
    return v
ol = MacroLibrary(unary_macros={f'm_o{i}': nest(b) for i, b in enumerate(blocks)}, binary_macros={})
arm('ORACLE', alg, ol, True, alg.discovery_ops, MAX)                            # ceiling: handed the true hidden blocks, not an achievable arm
arm('DEDUP', None, None, False, 0, MAX)                                         # nothing learned
out.write(json.dumps(dict(d=d, w=w, s=s, blocks=blocks, macros=[str(v) for v in lib.unary_macros.values()], trans=bool(lib.unary_transitions), law_ops=alg.discovery_ops, lib_ops=lib.discovery_ops)) + '\n')
