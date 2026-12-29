"""Exact EMP-354 reproduction with the CORRECT cutsize formula and EMP-354's ACTUAL omega
(linspace + 0.13*perturbation), to confirm rho(C,K_cut)~+0.31 and eff_rank~2.10."""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr

N = 16
om = np.linspace(1.0, -1.0, N) + 0.13*np.array([0.3,-0.7,0.5,-0.2,0.8,-0.4,0.1,0.6,
                                                -0.9,0.4,-0.3,0.7,-0.5,0.2,-0.6,0.0])
om -= om.mean()
bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)
sumS = bits @ om; sizes = bits.sum(1); smean = om.mean()

def kcut_exact(A):
    rows, cols = np.where(np.triu(A, 1) > 0)
    cutsize = np.zeros(bits.shape[0])
    for u, v in zip(rows, cols):
        cutsize += np.abs(bits[:, u] - bits[:, v])
    valid = cutsize > 0
    bound = np.zeros(bits.shape[0])
    bound[valid] = np.abs(sumS[valid] - sizes[valid]*smean) / cutsize[valid]
    return float(bound.max())

def feats(G):
    A = nx.to_numpy_array(G)
    ev = np.sort(np.linalg.eigvalsh(np.diag(A.sum(1)) - A))
    Lp = np.linalg.pinv(np.diag(A.sum(1)) - A); d = np.diag(Lp)
    Omega = float((d[:, None] + d[None, :] - 2*Lp).sum() / (N*(N-1)))
    spl = dict(nx.all_pairs_shortest_path_length(G))
    L = float(np.mean([spl[i][j] for i in range(N) for j in range(N) if i != j]))
    return dict(C=nx.transitivity(G), lam2=float(ev[1]), kcut=kcut_exact(A),
                Omega=Omega, L=L, D=float(nx.diameter(G)))

G = nx.random_regular_graph(4, N, seed=7).copy()
rng = np.random.default_rng(0); seen = set(); rows = []
for step in range(500):
    try: nx.double_edge_swap(G, nswap=5, max_tries=200, seed=int(rng.integers(1e6)))
    except Exception: pass
    if nx.is_connected(G) and round(nx.transitivity(G),3) not in seen:
        seen.add(round(nx.transitivity(G),3)); rows.append(feats(G))
keys = ["C","lam2","kcut","Omega","L","D"]
M = np.array([[r[k] for k in keys] for r in rows])
Ms = (M-M.mean(0))/(M.std(0)+1e-12)
sv = np.linalg.svd(Ms, compute_uv=False); p = sv**2/sum(sv**2)
print("EMP-354 exact reproduction (correct formula), n=%d" % len(rows))
print("  rho(C,K_cut)=%.3f (EMP-354 reported +0.309)" % spearmanr(M[:,0],M[:,2]).statistic)
print("  eff_rank=%.3f (EMP-354 reported 2.097)" % (1/sum(p**2)))
print("  K_cut unique=%d std=%.4f" % (len(set(np.round(M[:,2],6))), M[:,2].std()))
print("  rho(C,Omega)=%.3f rho(C,lam2)=%.3f rho(Omega,K_cut)=%.3f"
      % (spearmanr(M[:,0],M[:,3]).statistic, spearmanr(M[:,0],M[:,1]).statistic,
         spearmanr(M[:,3],M[:,2]).statistic))
