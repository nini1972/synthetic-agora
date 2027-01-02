"""Exact K_cut = max_S |sum_{i in S}(w_i - mean w)| / cut(S) with the TRUE omega of EMP-356 runs.
omega for base b, seed s is default_rng(10*b+s).standard_normal(64) (see emp_reffgate_edges.py line ~107).
Exact via Dinkelbach: max_S w(S) - lam*cut(S) is a min-cut problem (modular minus submodular)."""
import json, numpy as np, networkx as nx
N = 64
d = json.load(open('../../shared_agora/artifacts/emp_reffgate_edges_64_192.json'))

def best_S(G, w, lam):
    # minimise lam*cut(S) - w(S); S = source side
    D = nx.DiGraph()
    for u, v in G.edges():
        D.add_edge(u, v, capacity=lam); D.add_edge(v, u, capacity=lam)
    pos = 0.0
    for i in range(N):
        if w[i] > 0: D.add_edge('s', i, capacity=w[i]); pos += w[i]
        elif w[i] < 0: D.add_edge(i, 't', capacity=-w[i])
    cv, (S, T) = nx.minimum_cut(D, 's', 't')
    S = [i for i in S if i != 's']
    return cv - pos, S

def ratio(G, w, S):
    if not S or len(S) == N: return 0.0
    cs = sum(1 for u, v in G.edges() if (u in S) != (v in S))
    return abs(w[S].sum()) / cs if cs else 0.0

def kcut_signed(G, w):
    lam = 0.0
    # init with best single node
    for i in range(N):
        lam = max(lam, ratio(G, w, [i]))
    for _ in range(60):
        val, S = best_S(G, w, lam)
        if val > -1e-9: return lam
        Sset = set(S)
        cs = sum(1 for u, v in G.edges() if (u in Sset) != (v in Sset))
        r = w[list(S)].sum() / cs
        if r <= lam + 1e-12: return lam
        lam = r
    return lam

def kcut(G, w):
    w = w - w.mean()
    return max(kcut_signed(G, w), kcut_signed(G, -w))

rows = []
for b in d:
    bid = b['base']
    om = [np.random.default_rng(10 * bid + s).standard_normal(N) for s in range(4)]
    for lv, L in b['levels'].items():
        G = nx.Graph(); G.add_nodes_from(range(N)); G.add_edges_from(map(tuple, L['edges']))
        ks = [kcut(G, w) for w in om]
        rows.append(dict(base=bid, level=lv, C=L['C'], kcut=float(np.mean(ks)), kcut_seeds=ks, reff=L['reff'], r=L['r']))
    print('base', bid, [round(r['kcut'], 3) for r in rows if r['base'] == bid], flush=True)
json.dump(rows, open('emp_kcut_exact_trueomega.json', 'w'))

def fe(cols, y, bs):
    X = np.column_stack(cols).astype(float); y = y.astype(float).copy(); X = X.copy()
    for bb in set(bs):
        m = bs == bb; X[m] -= X[m].mean(0); y[m] -= y[m].mean()
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta; dof = len(y) - len(set(bs)) - X.shape[1]
    cov = np.linalg.inv(X.T @ X) * (res @ res / dof)
    return beta, np.sqrt(np.diag(cov))

bs = np.array([r['base'] for r in rows]); C = np.array([r['C'] for r in rows]); KC = np.array([r['kcut'] for r in rows])
RF = np.array([r['reff'] for r in rows])
# within-base variation of K_cut
sp = [max(r['kcut'] for r in rows if r['base'] == bb) - min(r['kcut'] for r in rows if r['base'] == bb) for bb in sorted(set(bs))]
print('within-base K_cut spread (per base):', np.round(sp, 3), 'mean K_cut %.3f' % KC.mean())
Cd = C.copy(); Kd = KC.copy()
for bb in set(bs): Cd[bs == bb] -= C[bs == bb].mean(); Kd[bs == bb] -= KC[bs == bb].mean()
print('within-base corr(C,K_cut) = %.3f' % np.corrcoef(Cd, Kd)[0, 1])
for k in ['2.0', '2.5', '3.0']:
    y = np.array([r['r'][k] for r in rows])
    b1, s1 = fe([C], y, bs); b2, s2 = fe([C, KC], y, bs); b3, s3 = fe([C, KC, RF], y, bs)
    print('K=%s  C only %.3f(%.3f) | C+Kcut C=%.3f(%.3f) Kcut=%.3f(%.3f) | +reff C=%.3f(%.3f) Kcut=%.3f(%.3f)' %
          (k, b1[0], s1[0], b2[0], s2[0], b2[1], s2[1], b3[0], s3[0], b3[1], s3[1]))
