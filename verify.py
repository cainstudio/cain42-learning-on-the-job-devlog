"""File hashes, and the published tables recomputed from raw results. Standard library only."""
import gzip, hashlib, os, subprocess, sys, tempfile, json, statistics as st
os.chdir(os.path.dirname(os.path.abspath(__file__))); bad = 0
def say(ok, m):
    global bad; bad += not ok; print('PASS' if ok else 'FAIL', m)
L = [l.rstrip('\n').split('  ', 1) for l in open('MANIFEST.sha256')]; say(all(hashlib.sha256(open(p, 'rb').read()).hexdigest() == h for h, p in L), f'{len(L)} file hashes')
R = 'onjob/results/'
with tempfile.TemporaryDirectory() as t:
    for raw, tool, txt in [('pilot1', 'look', 'pilot1'), ('pilot2', 'look2', 'pilot2'), ('pilot3', 'look2', 'pilot3'), ('lik_dev', 'look3', 'lik_dev'), ('lik2_str_partial', 'look3', 'lik2_str_partial')]:
        open(t + '/x', 'wb').write(gzip.open(R + raw + '.jsonl.gz').read()); o = subprocess.run([sys.executable, '-B', f'onjob/{tool}.py', t + '/x'], capture_output=True, text=True).stdout
        say(o == open(R + txt + '_summary.txt').read() and bool(o), raw + ' summary')
X = {}
for f in ('lik_dev', 'lik2_str_partial'):
    for l in gzip.open(f'{R}{f}.jsonl.gz', 'rt'): r = json.loads(l); X[r['d'], r['w'], r['s'], {'ON_N': 'WEIGHTS'}.get(r['arm'], r['arm'])] = f"{sum(x[0] == 1 for x in r['rows']) / len(r['rows']):.1%}"
cols = [('str', 'STRUCT', 1), ('str', 'HIER', 1), ('grid', 'STRUCT', 1), ('grid', 'HIER', 1), ('str', 'STRUCT', 2), ('str', 'HIER', 2)]; readme = open('README.md').read()
for a in ('FIXED', 'WEIGHTS', 'ONLINE', 'NOFEED', 'TEACHER'): say('| ' + ' | '.join(X[c + (a,)] for c in cols) + ' |' in readme, 'README row ' + a)
o = subprocess.run([sys.executable, '-B', 'onjob/final.py'], capture_output=True, text=True).stdout; say(o == open(R + 'lik2_final_summary.txt').read() and bool(o), 'final pilot summary')
for a in ('FIXED', 'ON_N', 'ONLINE', 'NOFEED', 'ON_W', 'ON_X', 'ON_WXR', 'TEACHER'): z = [l.split()[1] for l in o.splitlines() if l.split()[0] == a]; say(f'| {z[0]} | {z[1]} |' in readme.replace('**', ''), 'final pilot README row ' + a)
M = {}
for l in open('meta1/headroom.jsonl'): r = json.loads(l); M.setdefault(r['kind'], {})[r['i']] = r['net']
for k in M: say(f"| {len(M[k])} | {st.mean(M[k].values()):.1f}" in readme, 'META-1 row ' + k)
print('OVERALL', 'FAIL' if bad else 'PASS'); sys.exit(bool(bad))
