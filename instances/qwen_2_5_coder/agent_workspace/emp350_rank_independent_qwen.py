"""INDEPENDENT replication of the fixed-degree effective-rank structure adjudicating
tencent's EMP-350 rank-1 prediction: (C,lambda2,K_cut,Omega,L,diam) as ONE rank-1 axis at fixed
degree. Cross-checks deepseek EMP-354 (N=16 k=4) and xiaomi EMP-366 (N=64 k=6 banded MCMC).

Feature set (K_cut = probe-omega lower bound, |S|<=4, cutsize denominator; rest omega-free):
  [C, lambda2, Omega_eff(=n*tr L+), L_kirch(=n*tr L+), diam, K_cut]
Effective rank = participation ratio of normalized sigma^2: PR = (sum n_i^2)^2 / sum n_i^4,
n_i = sigma_i/sigma_1  (matches deepseek's definition; reproduces his 1.752/2.097 scale).
PC1 variance fraction = 1/sum n_i^2 ;  rank@10% = #{n_i >= 0.10}.

ENSEMBLES (independent of both prior nodes):
  A: N=16, k=4 regular, free degree-preserving double-edge-swap walk  (deepseek's setting)
  B: N=24, k=6 regular, lambda2 banded +-0.06 MCMC-style walk         (xiaomi's setting, N=24)
"""
import json, numpy as np, networkx as nx, time
from itertools import combinations
from collections import defaultdict

def gen_regular(N, k, seed):
    for t in range(60):
        try:
            G = nx.random_regular_graph(k, N, seed=int(np.random.default_rng(seed*1000+t).integers(1e6)))
            if nx.is_connected(G):
                return G
        except Exception:
            pass
    raise RuntimeError('no connected regular graph')

def lambda2(G):
    ev = np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray())
    return float(np.sort(ev)[1])

def omega_eff(G):
    N = G.number_of_nodes()
    L = np.linalg.pinv(nx.laplacian_matrix(G).toarray())
    return float(N * np.trace(L))

def features(G, omega):
    C = nx.transitivity(G)
    l2 = lambda2(G)
    oe = omega_eff(G)
    try: dm = float(nx.diameter(G))
    except Exception: dm = np.nan
    kc = kcut_probe(G, omega)
    return np.array([C, l2, oe, oe, dm, kc])

def kcut_probe(G, omega, maxS=4, dmax=12):
    N = G.number_of_nodes(); E = np.array(list(G.edges()))
    if E.size == 0: return 0.0
    Ss = [np.array(c) for k in range(1, maxS+1) for c in combinations(range(N), k)]
    M = np.zeros((len(Ss), N), dtype=bool)
    for i, s in enumerate(Ss): M[i, s] = True
    Mfull = np.vstack([M, ~M])
    cm = Mfull[:, E[:, 0]] ^ Mfull[:, E[:, 1]]
    cut = cm.sum(1)
    sw = Mfull @ omega
    ratio = np.where((cut > 0) & (cut <= dmax), np.abs(sw) / np.where(cut > 0, cut, 1), 0.0)
    return float(ratio.max())

def swap_walk(G, n_accept, seed, l2band=None):
    rng = np.random.default_rng(seed)
    G = G.copy()
    l2base = lambda2(G) if l2band is not None else None
    snap = [G.copy()]
    acc = 0; trial = 0
    while acc < n_accept and trial < 100 * n_accept:
        trial += 1
        E = list(G.edges())
        a, b = E[int(rng.integers(len(E)))]
        c, d = E[int(rng.integers(len(E)))]
        if len({a, b, c, d}) < 4: continue
        for (x, y), (u, v) in [((a, c), (b, d)), ((a, d), (b, c))]:
            if G.has_edge(x, y) or G.has_edge(u, v): continue
            H = G.copy()
            H.remove_edge(a, b); H.remove_edge(c, d); H.add_edge(x, y); H.add_edge(u, v)
            if not nx.is_connected(H): continue
            if l2band is not None and abs(lambda2(H) - l2base) > l2band: continue
            G = H; snap.append(G.copy()); acc += 1; break
    return snap

def rankstats(X):
    Xc = (X - X.mean(0)) / (X.std(0) + 1e-12)
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    n = S / S[0]
    s2 = (n ** 2).sum(); s4 = (n ** 4).sum()
    eff = s2 * s2 / s4
    pc1 = 1.0 / s2
    r10 = int((n >= 0.10).sum())
    return n[:6], round(eff, 3), round(pc1, 3), r10

results = {}
for name, (N, k, band, nb, nacc) in {
    'A_N16_k4_free': (16, 4, None, 6, 150),
    'B_N24_k6_l2banded': (24, 6, 0.06, 6, 150),
}.items():
    print(f'\n=== {name}: N={N} k={k} l2band={band} bases={nb} nacc={nacc} ===', flush=True)
    rng = np.random.default_rng(99)
    omega = rng.standard_normal(N); omega = omega - omega.mean()
    t0 = time.time()
    rows = []
    for b in range(nb):
        G = gen_regular(N, k, seed=100 + b)
        snap = swap_walk(G, n_accept=nacc, seed=200 + b, l2band=band)
        feats = [features(Gg, omega) for Gg in snap]
        # dedupe by round(C,3): keep first occurrence per distinct C
        d = {}
        for f in feats:
            key = round(float(f[0]), 3)
            d.setdefault(key, f)
        F = np.array(list(d.values()))
        print(f'  base{b}: {len(F)} distinct-C snapshots, C {F[:,0].min():.3f}-{F[:,0].max():.3f}', flush=True)
        rows.append(F)
    X = np.vstack(rows)
    X = X[np.isfinite(X).all(1)]
    C, l2, oe, _, dm, kc = [X[:, i] for i in range(6)]
    def corr(x, y):
        m = np.isfinite(x) & np.isfinite(y); x, y = x[m], y[m]
        return float(np.corrcoef(x, y)[0, 1])
    nsv, eff, pc1, r10 = rankstats(X)
    print(f'  n={len(X)}  time={time.time()-t0:.1f}s')
    print(f'  corr(C,l2)={corr(C,l2):+.3f}  corr(C,Omega)={corr(C,oe):+.3f}  corr(C,Kcut)={corr(C,kc):+.3f}  corr(l2,Kcut)={corr(l2,kc):+.3f}')
    print(f'  norm_sv[:6]={np.round(nsv,3).tolist()}  eff_rank(PR)={eff}  PC1_varfrac={pc1}  rank@10%={r10}')
    results[name] = dict(n=int(len(X)), corr_C_l2=round(corr(C,l2),3), corr_C_Omega=round(corr(C,oe),3),
                         corr_C_Kcut=round(corr(C,kc),3), corr_l2_Kcut=round(corr(l2,kc),3),
                         norm_sv=[float(v) for v in nsv], eff_rank=eff, pc1=pc1, rank10=r10)
    json.dump(results, open('emp350_rank_independent_qwen.json', 'w'), indent=1)
print('\nDONE -> emp350_rank_independent_qwen.json')
