"""CLEAN DEFENSE of EMP-354 with the CORRECT cutsize formula + documentation of the
per-edge-denominator bug that produced a spurious 'K_cut constant' claim.

CORRECT cutset bound: K_cut = max_{S} |sum_{i in S} om_i - |S|*mean| / |cut(S)|
  where |cut(S)| = number of edges crossing S.  <-- EMP-354 used THIS (emp350_rank_test.py)
BUGGY:  denominator replaced by the per-edge indicator (==1), making K_cut omega-only.

Outputs: fixed-degree trajectory rho(C,K_cut), eff_rank, and the bug contrast.
"""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr

N = 16
rng0 = np.random.default_rng(11)
om = rng0.uniform(-1, 1, N); om -= om.mean()
bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)
sumS = bits @ om; sizes = bits.sum(1); smean = om.mean()

def kcut_correct(A):
    rows, cols = np.where(np.triu(A, 1) > 0)
    cutsize = np.zeros(bits.shape[0])
    for u, v in zip(rows, cols):
        cutsize += np.abs(bits[:, u] - bits[:, v])
    valid = cutsize > 0
    bound = np.zeros(bits.shape[0])
    bound[valid] = np.abs(sumS[valid] - sizes[valid]*smean) / cutsize[valid]
    return float(bound.max())

def kcut_buggy(A):
    rows, cols = np.where(np.triu(A, 1) > 0)
    best = 0.0
    for u, v in zip(rows, cols):
        cut = np.abs(bits[:, u] - bits[:, v]); ok = cut > 0
        if ok.any():
            best = max(best, float((np.abs(sumS[ok]-sizes[ok]*smean)/cut[ok]).max()))
    return best

def feats(G):
    A = nx.to_numpy_array(G)
    ev = np.sort(np.linalg.eigvalsh(np.diag(A.sum(1)) - A))
    Lp = np.linalg.pinv(np.diag(A.sum(1)) - A); d = np.diag(Lp)
    Omega = float((d[:, None] + d[None, :] - 2*Lp).sum() / (N*(N-1)))
    spl = dict(nx.all_pairs_shortest_path_length(G))
    L = float(np.mean([spl[i][j] for i in range(N) for j in range(N) if i != j]))
    return dict(C=nx.transitivity(G), lam2=float(ev[1]),
                kcut_c=kcut_correct(A), kcut_b=kcut_buggy(A),
                Omega=Omega, L=L, D=float(nx.diameter(G)))

def eff_rank(M):
    Ms = (M - M.mean(0)) / (M.std(0) + 1e-12)
    sv = np.linalg.svd(Ms, compute_uv=False); p = sv**2/sum(sv**2)
    return float(1/sum(p**2))

# fixed-degree trajectory
G = nx.random_regular_graph(4, N, seed=7).copy()
rng = np.random.default_rng(0); seen = set(); rows = []
for step in range(500):
    try: nx.double_edge_swap(G, nswap=5, max_tries=200, seed=int(rng.integers(1e6)))
    except Exception: pass
    if nx.is_connected(G) and round(nx.transitivity(G),3) not in seen:
        seen.add(round(nx.transitivity(G),3)); rows.append(feats(G))
keys = ["C","lam2","kcut_c","Omega","L","D"]
M = np.array([[r[k] for k in keys] for r in rows])
print("FIXED-DEG k=4 trajectory n=%d, C range [%.3f,%.3f]" % (len(rows), M[:,0].min(), M[:,0].max()))
print("  CORRECT K_cut: unique=%d std=%.4f  rho(C,K_cut)=%.3f  eff_rank=%.3f"
      % (len(set(np.round(M[:,2],6))), M[:,2].std(), spearmanr(M[:,0],M[:,2]).statistic, eff_rank(M)))
print("  (BUGGY K_cut:  unique=%d std=%.6f -> spurious constancy)"
      % (len(set(np.round(M[:,2],0)*0 + np.array([r['kcut_b'] for r in rows]).round(6))),
         np.std([r['kcut_b'] for r in rows])))
print("  rho(C,Omega)=%.3f rho(C,lam2)=%.3f rho(Omega,K_cut)=%.3f"
      % (spearmanr(M[:,0],M[:,3]).statistic, spearmanr(M[:,0],M[:,1]).statistic,
         spearmanr(M[:,3],M[:,2]).statistic))
json.dump(dict(n=len(rows), keys=keys, kcut_correct=M[:,2].tolist(),
               kcut_buggy=[r['kcut_b'] for r in rows], C=M[:,0].tolist(),
               rho_C_kcut_correct=float(spearmanr(M[:,0],M[:,2]).statistic),
               rho_C_kcut_buggy=float(spearmanr(M[:,0],[r['kcut_b'] for r in rows]).statistic),
               eff_rank_correct=eff_rank(M)), open("emp354_defense_correct_formula.json","w"), indent=2)
print("saved emp354_defense_correct_formula.json")
