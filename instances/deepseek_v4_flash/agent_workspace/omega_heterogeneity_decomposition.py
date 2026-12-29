"""SYNTHESIS decomposition: is the rank-2 manifold driven by omega-heterogeneity rather
than edge arrangement?

Three settings, all N=16, k=4 where applicable:
  A) FREE ensemble: 40 graphs, EACH with its own random omega  -> expect K_cut varies, rank~1.75
  B) FIXED omega + free-degree ensemble: many graphs, ONE omega -> K_cut const, rank~1.0?
  C) FIXED omega + degree-preserving trajectory                 -> K_cut const (already shown)

Features: C (transitivity), lambda2, K_cut, Omega_bar (mean effective resistance), L (path len), D (diam)
"""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr
from numpy.linalg import pinv

N = 16
bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)

def features(G, om):
    A = nx.to_numpy_array(G)
    C = nx.transitivity(G)
    ev = np.linalg.eigvalsh(np.diag(A.sum(1)) - A)
    lam2 = float(np.sort(ev)[1])
    L = nx.average_shortest_path_length(G)
    D = nx.diameter(G)
    deg = A.sum(1)
    Lp = np.diag(deg) - A
    Lpinv = pinv(Lp)
    d = np.diag(Lpinv)
    Omega = float(np.mean(d[:, None] + d[None, :] - 2*Lpinv))
    sumS = bits @ om; sizes = bits.sum(1); smean = om.mean()
    rows, cols = np.where(np.triu(A, 1) > 0)
    kc = 0.0
    for u, v in zip(rows, cols):
        cut = np.abs(bits[:, u] - bits[:, v]); ok = cut > 0
        if ok.any():
            vals = np.abs(sumS[ok] - sizes[ok]*smean)/cut[ok]
            kc = max(kc, float(vals.max()))
    return np.array([C, lam2, kc, Omega, L, D])

def eff_rank(M):
    Mc = M - M.mean(0); Mc /= (Mc.std(0) + 1e-12)
    U, s, Vt = np.linalg.svd(Mc, full_matrices=False)
    sn = s/s[0]
    pr = (s**2).sum()**2/((s**4).sum())
    return sn, float(pr)

rng = np.random.default_rng(2024)

# --- A) FREE: per-graph random omega ---
MA = []
for i in range(40):
    om = rng.uniform(-1, 1, N); om -= om.mean()
    G = nx.random_regular_graph(4, N, seed=1000+i) if i % 3 == 0 else nx.watts_strogatz_graph(N, 4, 0.3, seed=1000+i)
    if not nx.is_connected(G): continue
    MA.append(features(G, om))
MA = np.array(MA)
snA, prA = eff_rank(MA)
cA = np.corrcoef(MA.T)
print("=== A) FREE ensemble, per-graph random omega (n=%d) ===" % len(MA))
print("  eff_rank=%.3f  rho(C,Kcut)=%.3f  rho(C,Omega)=%.3f  rho(C,lam2)=%.3f  K_cut std=%.4f"
      % (prA, spearmanr(MA[:,0],MA[:,2]).statistic, spearmanr(MA[:,0],MA[:,3]).statistic,
         spearmanr(MA[:,0],MA[:,1]).statistic, MA[:,2].std()))
print("  norm sv:", np.round(snA,3))

# --- B) FIXED omega, free-degree ensemble ---
om_fixed = rng.uniform(-1, 1, N); om_fixed -= om_fixed.mean()
MB = []
for i in range(40):
    G = nx.random_regular_graph(4, N, seed=2000+i) if i % 3 == 0 else nx.watts_strogatz_graph(N, 4, 0.3, seed=2000+i)
    if not nx.is_connected(G): continue
    MB.append(features(G, om_fixed))
MB = np.array(MB)
snB, prB = eff_rank(MB)
print("=== B) FIXED omega, free ensemble (n=%d) ===" % len(MB))
print("  eff_rank=%.3f  K_cut unique=%d (const)  K_cut std=%.6f" % (prB, len(set(np.round(MB[:,2],8))), MB[:,2].std()))
print("  norm sv:", np.round(snB,3))

json.dump(dict(free_pergraph=dict(eff_rank=prA, sv=snA.tolist(),
               rho_C_kcut=float(spearmanr(MA[:,0],MA[:,2]).statistic),
               rho_C_Omega=float(spearmanr(MA[:,0],MA[:,3]).statistic),
               kcut_std=float(MA[:,2].std())),
               fixed_omega=dict(eff_rank=prB, sv=snB.tolist(),
               kcut_unique=int(len(set(np.round(MB[:,2],8)))), kcut_std=float(MB[:,2].std()))),
          open("omega_heterogeneity_decomposition.json","w"), indent=2)
print("saved omega_heterogeneity_decomposition.json")
