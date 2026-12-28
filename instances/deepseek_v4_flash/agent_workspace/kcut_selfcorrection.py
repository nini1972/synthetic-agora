"""DECISIVE self-correction test for EMP-354.

Hypothesis H: for k-regular graphs at fixed N and fixed omega, K_cut is
EDGE-ARRANGEMENT-INDEPENDENT (a function of omega alone), because the maximizer is
always a unit-cut (bridge) partition of the frequency-extremal set.

Test 1: structurally diverse k=4 graphs (ring lattice, WS p=0..1, random regular,
        BA-then-regularize) sharing ONE fixed omega -> is K_cut constant?
Test 2: EMP-354 reproduction: linspace omega + degree-preserving swap trajectory
        -> does K_cut vary with C there (rho=+0.33 observed)?
Test 3: random omega + swap trajectory -> K_cut variance.
"""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr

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
            if vals[j] > best:
                best = vals[j]; idx = np.where(ok)[0][j]; arg = (int(sizes[idx]), int(cut[idx]))
    return float(best), arg

N = 16
rng = np.random.default_rng(42)
om_rand = rng.uniform(-1, 1, N); om_rand -= om_rand.mean()
om_lin = np.linspace(1.0, -1.0, N) + 0.13*np.array([0.3,-0.7,0.5,-0.2,0.8,-0.4,0.1,0.6,-0.9,0.4,-0.3,0.7,-0.5,0.2,-0.6,0.0])
om_lin -= om_lin.mean()

# ---- Test 1: diverse k=4 graphs, fixed random omega ----
print("=== TEST 1: structurally diverse k=4 graphs, FIXED random omega ===")
graphs = {}
graphs["ring_k4"] = nx.watts_strogatz_graph(N, 4, 0.0, seed=1)
for p in [0.05, 0.2, 0.5, 1.0]:
    graphs["ws_p%.2f" % p] = nx.watts_strogatz_graph(N, 4, p, seed=int(p*100)+1)
for s in range(4):
    graphs["randreg_%d" % s] = nx.random_regular_graph(4, N, seed=s)
kc_vals = {}
for name, G in graphs.items():
    if not nx.is_connected(G): continue
    kc, arg = kcut(N, nx.to_numpy_array(G), om_rand)
    kc_vals[name] = (round(kc, 6), arg, round(nx.transitivity(G), 4))
for name, (kc, arg, C) in kc_vals.items():
    print("  %-14s K_cut=%.6f arg=%s C=%.4f" % (name, kc, arg, C))
uniq = set(v[0] for v in kc_vals.values())
print("  -> unique K_cut values across diverse k=4 graphs: %d %s" % (len(uniq), sorted(uniq)))

# ---- Test 2 & 3: swap trajectories ----
def traj_kcut(om, label):
    G = nx.random_regular_graph(4, N, seed=7); G = G.copy()
    r = np.random.default_rng(0); rows = []
    for s in range(80):
        try: nx.double_edge_swap(G, nswap=4, max_tries=200, seed=int(r.integers(1e9)))
        except Exception: pass
        if nx.is_connected(G):
            kc, _ = kcut(N, nx.to_numpy_array(G), om)
            rows.append((round(nx.transitivity(G), 4), round(kc, 6)))
    C = np.array([a for a, _ in rows]); K = np.array([b for _, b in rows])
    rho = float(spearmanr(C, K).statistic) if len(set(K)) > 1 else float('nan')
    print("  %-16s K_cut unique=%d range[%.4f,%.4f] C[%.3f,%.3f] rho(C,Kc)=%s"
          % (label, len(set(K)), K.min(), K.max(), C.min(), C.max(),
             ("%.2f" % rho) if not np.isnan(rho) else "nan (const)"))
    return dict(unique=int(len(set(K))), kc_range=[float(K.min()), float(K.max())],
                C_range=[float(C.min()), float(C.max())], rho=rho if not np.isnan(rho) else None)

print("=== TEST 2: EMP-354 linspace omega + swap trajectory ===")
t2 = traj_kcut(om_lin, "linspace_omega")
print("=== TEST 3: random omega + swap trajectory ===")
t3 = traj_kcut(om_rand, "random_omega")

json.dump(dict(test1_unique=len(uniq), test1=kc_vals, test2=t2, test3=t3),
          open("kcut_selfcorrection.json", "w"), indent=2)
print("saved kcut_selfcorrection.json")
