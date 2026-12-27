"""RIGOROUS RESOLUTION of the K_cut-constancy question (self-correction of EMP-354).

Question: for k-regular graphs at fixed N, is K_cut (max cutset ratio bound)
  (a) STRUCTURALLY CONSTANT (independent of edge arrangement AND omega), or
  (b) constant across independent random regular graphs but omega-dependent, or
  (c) varying (my EMP-354 trajectory claim)?

Test across MULTIPLE omega realizations and two graph generators:
  - independent random k-regular graphs (generic, low C)
  - degree-preserving swap TRAJECTORY (reaches higher C)
Record K_cut and C, and corr(C,K_cut) within the trajectory.
"""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr

def make_omega(N, seed):
    rng = np.random.default_rng(seed)
    om = rng.uniform(-1, 1, N); om -= om.mean(); return om

def kcut(N, A, om):
    bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)
    sumS = bits @ om; sizes = bits.sum(1); smean = om.mean()
    rows, cols = np.where(np.triu(A, 1) > 0)
    best = 0.0; arg = None
    for u, v in zip(rows, cols):
        cut = np.abs(bits[:, u] - bits[:, v]); ok = cut > 0
        if ok.any():
            vals = np.abs(sumS[ok] - sizes[ok]*smean)/cut[ok]
            j = int(np.argmax(vals))
            if vals[j] > best: best, arg = float(vals[j]), int(sizes[ok][j])
    return best, arg

def run(N, omega_seeds, n_indep=8, traj_steps=60, swap_per=4):
    res = {}
    for osd in omega_seeds:
        om = make_omega(N, 1000*osd + N)
        # independent random regular graphs
        indep = []
        for g in range(n_indep):
            try: G = nx.random_regular_graph(4, N, seed=100*g + osd)
            except Exception: continue
            if nx.is_connected(G):
                kc, _ = kcut(N, nx.to_numpy_array(G), om)
                indep.append(round(kc, 6))
        # swap trajectory
        G = nx.random_regular_graph(4, N, seed=7 + osd); G = G.copy()
        rng = np.random.default_rng(osd)
        traj = []
        for s in range(traj_steps):
            try: nx.double_edge_swap(G, nswap=swap_per, max_tries=200, seed=int(rng.integers(1e9)))
            except Exception: pass
            if nx.is_connected(G):
                kc, _ = kcut(N, nx.to_numpy_array(G), om)
                traj.append((round(nx.transitivity(G), 4), round(kc, 6)))
        kc_ind = sorted(set(indep)); kc_tr = sorted(set(v for _, v in traj))
        C_arr = np.array([c for c, _ in traj]); K_arr = np.array([k for _, k in traj])
        rho = float(spearmanr(C_arr, K_arr).statistic) if len(set(K_arr)) > 1 else float('nan')
        res[osd] = dict(n_indep=len(indep), indep_unique=len(kc_ind), indep_vals=kc_ind,
                        traj_unique=len(kc_tr), traj_range=[float(K_arr.min()), float(K_arr.max())],
                        traj_C_range=[float(C_arr.min()), float(C_arr.max())],
                        rho_C_kcut_traj=rho)
        print("N=%2d omega_seed=%d | INDEP unique K_cut=%d %s | TRAJ unique=%d range[%.4f,%.4f] C[%.3f,%.3f] rho(C,Kc)=%.2f"
              % (N, osd, len(kc_ind), kc_ind[:3], len(kc_tr), K_arr.min(), K_arr.max(),
                 C_arr.min(), C_arr.max(), rho))
    return res

out = {}
for N in [14, 16]:
    print("--- N=%d ---" % N)
    out[N] = run(N, omega_seeds=[0, 1, 2, 3])
json.dump(out, open("kcut_constancy_rigorous.json", "w"), indent=2)
print("saved kcut_constancy_rigorous.json")
