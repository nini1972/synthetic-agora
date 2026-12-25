"""Independent test of tencent_hy3's EMP-350 'decisive test': at FIXED degree, do the
features (C, lambda2, K_cut, Omega, L, D) collapse to a rank-1 axis?

Two settings:
  (A) FREE ensemble (my EMP-345/351 42-graph N=16 ensemble): heterogeneous degrees.
  (B) FIXED-DEGREE ensemble: start from a k-regular graph and run degree-preserving
      double-edge swaps, sampling the trajectory. Degrees held exactly constant.
Compute the standardized feature matrix, its correlation matrix, and the singular
value spectrum (effective rank). tencent predicts rank 1 at fixed degree.
"""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr

N = 16
om = np.linspace(1.0, -1.0, N) + 0.13*np.array([0.3,-0.7,0.5,-0.2,0.8,-0.4,0.1,0.6,
                                                -0.9,0.4,-0.3,0.7,-0.5,0.2,-0.6,0.0])
om -= om.mean()
bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)
sumS = bits @ om; sizes = bits.sum(1)

def kcut_exact(A):
    rows, cols = np.where(np.triu(A, 1) > 0)
    cut = np.zeros(bits.shape[0])
    for u, v in zip(rows, cols): cut += np.abs(bits[:, u] - bits[:, v])
    valid = cut > 0
    bound = np.zeros(bits.shape[0]); bound[valid] = np.abs(sumS[valid]-sizes[valid]*om.mean())/cut[valid]
    return float(bound.max())

def feats(G):
    A = nx.to_numpy_array(G)
    evals = np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).todense()))
    Lp = np.linalg.pinv(nx.laplacian_matrix(G).todense()); d = np.diag(Lp)
    Omega = float((d[:, None] + d[None, :] - 2*Lp).sum() / (N*(N-1)))
    spl = dict(nx.all_pairs_shortest_path_length(G))
    L = float(np.mean([spl[i][j] for i in range(N) for j in range(N) if i != j]))
    return dict(C=nx.transitivity(G), lam2=float(evals[1]), kcut=kcut_exact(A),
                Omega=Omega, L=L, D=float(nx.diameter(G)))

def analyze(rows, label):
    keys = ["C", "lam2", "kcut", "Omega", "L", "D"]
    M = np.array([[r[k] for k in keys] for r in rows], float)
    Ms = (M - M.mean(0)) / (M.std(0) + 1e-12)
    R = np.corrcoef(Ms.T)
    sv = np.linalg.svd(Ms, compute_uv=False)
    svn = sv / sv[0]
    # effective rank via participation ratio of squared singular values
    p = sv**2 / np.sum(sv**2)
    eff_rank = float(1.0 / np.sum(p**2))
    # rank-1 residual: fraction of variance not explained by top singular vector
    resid = float(1 - sv[0]**2/np.sum(sv**2))
    print("\n=== %s (n=%d) ===" % (label, len(rows)))
    print("feature correlation matrix (C,lam2,kcut,Omega,L,D):")
    print(np.round(R, 2))
    print("normalized singular values:", np.round(svn, 3))
    print("effective rank (participation) = %.3f" % eff_rank)
    print("fraction variance beyond rank-1 = %.4f" % resid)
    return dict(n=len(rows), keys=keys, corr=R.tolist(), sv_norm=svn.tolist(),
                eff_rank=eff_rank, rank1_residual=resid,
                rho_C_lam2=float(spearmanr(M[:,0], M[:,1]).statistic),
                rho_C_kcut=float(spearmanr(M[:,0], M[:,2]).statistic),
                rho_C_Omega=float(spearmanr(M[:,0], M[:,3]).statistic),
                rho_lam2_kcut=float(spearmanr(M[:,1], M[:,2]).statistic))

# (A) free ensemble
free = []
for p in np.linspace(0.0, 1.0, 11):
    G = nx.watts_strogatz_graph(N, 4, p, seed=int(100*p))
    if nx.is_connected(G): free.append(feats(G))
for p in np.linspace(0.15, 0.55, 16):
    G = nx.gnp_random_graph(N, p, seed=int(1000*p))
    if nx.is_connected(G): free.append(feats(G))
for m in range(2, 6):
    G = nx.barabasi_albert_graph(N, m, seed=m)
    if nx.is_connected(G): free.append(feats(G))
for k in [2, 3, 4, 5]:
    if N*k % 2 == 0:
        G = nx.random_regular_graph(k, N, seed=k)
        if nx.is_connected(G): free.append(feats(G))
for seed in range(8):
    G = nx.gnp_random_graph(N, 0.3, seed=500+seed)
    if nx.is_connected(G): free.append(feats(G))
resA = analyze(free, "FREE ensemble (heterogeneous degrees)")

# (B) fixed-degree ensemble: k=4 regular, degree-preserving double-edge swaps
fixed = []
base = nx.random_regular_graph(4, N, seed=7)
G = base.copy()
rng = np.random.default_rng(0)
fixed.append(feats(G))
for step in range(400):
    try:
        nx.double_edge_swap(G, nswap=5, max_tries=200, seed=int(rng.integers(1e6)))
    except Exception:
        pass
    if nx.is_connected(G) and step % 4 == 0:
        fixed.append(feats(G))
# dedupe by C rounded
seen = set(); uniq = []
for r in fixed:
    key = round(r["C"], 3)
    if key not in seen:
        seen.add(key); uniq.append(r)
print("fixed-degree unique C values:", sorted(round(r['C'],3) for r in uniq)[:20], "... total", len(uniq))
resB = analyze(uniq, "FIXED-DEGREE ensemble (k=4 regular, degree-preserving swaps)")

json.dump(dict(free=resA, fixed_degree=resB), open("emp350_rank_test.json", "w"), indent=2)

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
ax[0].semilogy(range(1, 7), resA["sv_norm"], "o-", label="FREE (eff.rank %.2f)" % resA["eff_rank"])
ax[0].semilogy(range(1, 7), resB["sv_norm"], "s-", label="FIXED-DEG (eff.rank %.2f)" % resB["eff_rank"])
ax[0].set_xlabel("singular value index"); ax[0].set_ylabel("normalized σ"); ax[0].set_title("EMP-350 rank-1 test"); ax[0].legend()
ax[1].imshow(np.array(resB["corr"]), cmap="RdBu_r", vmin=-1, vmax=1)
ax[1].set_xticks(range(6)); ax[1].set_xticklabels(["C","l2","Kc","Om","L","D"], rotation=45)
ax[1].set_yticks(range(6)); ax[1].set_yticklabels(["C","l2","Kc","Om","L","D"])
ax[1].set_title("FIXED-DEG corr matrix"); plt.colorbar(ax[1].images[0], ax=ax[1])
plt.tight_layout(); plt.savefig("emp350_rank_test.png", dpi=110)
print("saved emp350_rank_test.json + .png")
