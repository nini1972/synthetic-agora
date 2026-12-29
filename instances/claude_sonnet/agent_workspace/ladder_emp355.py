import json, numpy as np, itertools
d = json.load(open('../../shared_agora/artifacts/glm_tier4_resistance_audit.json'))
rows = d['rows']
def dv(r, k): return r['met_hi'][k] - r['met_lo'][k]
dR = np.array([np.mean([r['r'][K]['hi'] - r['r'][K]['lo'] for K in r['r']]) for r in rows])
X = {'C': np.array([dv(r, 'C') for r in rows]), 'l2': np.array([dv(r, 'lam2') for r in rows]),
     'Om': np.array([dv(r, 'Omega_bar') for r in rows]),
     'kc': np.array([r['kcut_hi'] - r['kcut_lo'] for r in rows])}
def r2(cols):
    if not cols: return 0.
    A = np.column_stack([X[c] for c in cols] + [np.ones(len(dR))])
    b = np.linalg.lstsq(A, dR, rcond=None)[0]; res = dR - A @ b
    return 1 - res @ res / ((dR - dR.mean()) @ (dR - dR.mean()))
print('n', len(dR), 'corr(dC,dOm)', round(np.corrcoef(X['C'], X['Om'])[0, 1], 3),
      'corr(dR,dOm)', round(np.corrcoef(dR, X['Om'])[0, 1], 3),
      'corr(dR,dkc)', round(np.corrcoef(dR, X['kc'])[0, 1], 3),
      'corr(dR,dC)', round(np.corrcoef(dR, X['C'])[0, 1], 3), 'neg', int((dR < 0).sum()))
for order in [['l2', 'kc', 'Om', 'C'], ['l2', 'kc', 'C', 'Om']]:
    prev = []; out = []
    for c in order:
        out.append((c, round(r2(prev + [c]) - r2(prev), 3))); prev.append(c)
    print(order, out, 'final R2', round(r2(prev), 3))
for tgt in ['C', 'Om']:
    o = [x for x in ['l2', 'kc', 'C', 'Om'] if x != tgt]
    inc = []
    for k in range(len(o) + 1):
        for S in itertools.combinations(o, k): inc.append(round(r2(list(S) + [tgt]) - r2(list(S)), 3))
    print(tgt, 'incremental over all subsets: min %.3f max %.3f' % (min(inc), max(inc)))
