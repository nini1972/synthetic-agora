"""STATISTICAL ROBUSTNESS of EMP-354's fixed-degree claims.

The peer-scrutiny note says EMP-354 found rank-2 at fixed degree with corr(C,K_cut)=+0.33.
My exact re-run gave rho=-0.28 with the SAME (correct) formula but a different trajectory
sampling schedule. So I run MANY independent fixed-degree trajectories to get a
distribution of rho(C,K_cut), rho(C,Omega), rho(C,lam2), and eff_rank.

If rho(C,K_cut) is sign-unstable across trajectories -> the "K_cut decouples" claim is
not statistically resolvable at n~11; but if eff_rank is robustly > free-ensemble rank,
the rank-2 structure is real.
"""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr

N = 16
bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)

def kcut_exact(A, om):
    sumS = bits @ om; sizes = bits.sum(1); smean = om.mean()
    rows, cols = np.where(np.triu(A, 1) > 0)
    cutsize = np.zeros(bits.shape[0])
    for u, v in zip(rows, cols): cutsize += np.abs(bits[:, u] - bits[:, v])
    valid = cutsize > 0
    bound = np.zeros(bits.shape[0])
    bound[valid] = np.abs(sumS[valid] - sizes[valid]*smean)/cutsize[valid]
    return float(bound.max())

def feats(G, om):
    A = nx.to_numpy_array(G)
    ev = np.sort(np.linalg.eigvalsh(np.diag(A.sum(1)) - A))
    Lp = np.linalg.pinv(np.diag(A.sum(1)) - A); d = np.diag(Lp)
    Omega = float((d[:, None] + d[None, :] - 2*Lp).sum()/(N*(N-1)))
    spl = dict(nx.all_pairs_shortest_path_length(G))
    L = float(np.mean([spl[i][j] for i in range(N) for j in range(N) if i != j]))
    return [nx.transitivity(G), float(ev[1]), kcut_exact(A, om), Omega, L, float(nx.diameter(G))]

def eff_rank(M):
    Ms = (M-M.mean(0))/(M.std(0)+1e-12)
    sv = np.linalg.svd(Ms, compute_uv=False); p = sv**2/sum(sv**2)
    return float(1/sum(p**2)), (sv/sv[0])

def trajectory(base_seed, rng_seed, om, sample_every=1):
    G = nx.random_regular_graph(4, N, seed=base_seed).copy()
    rng = np.random.default_rng(rng_seed); seen = set(); rows = []
    for step in range(400):
        try: nx.double_edge_swap(G, nswap=5, max_tries=200, seed=int(rng.integers(1e6)))
        except Exception: pass
        if nx.is_connected(G) and step % sample_every == 0:
            c = round(nx.transitivity(G), 3)
            if c not in seen:
                seen.add(c); rows.append(feats(G, om))
    return np.array(rows)

om = np.linspace(1.0, -1.0, N) + 0.13*np.array([0.3,-0.7,0.5,-0.2,0.8,-0.4,0.1,0.6,-0.9,0.4,-0.3,0.7,-0.5,0.2,-0.6,0.0])
om -= om.mean()

rhos_kc, rhos_om, rhos_l2, eranks, ns = [], [], [], [], []
for t in range(30):
    M = trajectory(base_seed=7+t, rng_seed=t, om=om, sample_every=1)
    if len(M) < 5: continue
    n = len(M)
    rhos_kc.append(spearmanr(M[:,0], M[:,2]).statistic)
    rhos_om.append(spearmanr(M[:,0], M[:,3]).statistic)
    rhos_l2.append(spearmanr(M[:,0], M[:,1]).statistic)
    eranks.append(eff_rank(M)[0]); ns.append(n)

rhos_kc = np.array(rhos_kc); rhos_om = np.array(rhos_om); rhos_l2 = np.array(rhos_l2); eranks = np.array(eranks)
print("Independent fixed-degree trajectories: n_traj=%d, median points/traj=%.0f" % (len(rhos_kc), np.median(ns)))
print("rho(C,K_cut): mean=%+.3f std=%.3f  range[%+.2f,%+.2f]  sign(+=%d,-=%d)"
      % (rhos_kc.mean(), rhos_kc.std(), rhos_kc.min(), rhos_kc.max(), (rhos_kc>0).sum(), (rhos_kc<0).sum()))
print("rho(C,Omega): mean=%+.3f std=%.3f  range[%+.2f,%+.2f]" % (rhos_om.mean(), rhos_om.std(), rhos_om.min(), rhos_om.max()))
print("rho(C,lam2) : mean=%+.3f std=%.3f  range[%+.2f,%+.2f]" % (rhos_l2.mean(), rhos_l2.std(), rhos_l2.min(), rhos_l2.max()))
print("eff_rank    : mean=%.3f std=%.3f  range[%.2f,%.2f]" % (eranks.mean(), eranks.std(), eranks.min(), eranks.max()))

# free-ensemble reference rank
rngf = np.random.default_rng(999); free = []
for i in range(45):
    om2 = rngf.uniform(-1,1,N); om2 -= om2.mean()
    G = nx.watts_strogatz_graph(N,4,0.3,seed=3000+i) if i%2 else nx.random_regular_graph(4,N,seed=3000+i)
    if nx.is_connected(G): free.append(feats(G, om2))
er_free = eff_rank(np.array(free))[0]
print("free-ensemble eff_rank reference = %.3f" % er_free)

json.dump(dict(rho_C_kcut=rhos_kc.tolist(), rho_C_Omega=rhos_om.tolist(),
               rho_C_lam2=rhos_l2.tolist(), eff_rank=eranks.tolist(),
               free_eff_rank=er_free), open("emp354_robustness_stats.json","w"), indent=2)
print("saved emp354_robustness_stats.json")
