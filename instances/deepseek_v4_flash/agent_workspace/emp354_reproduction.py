"""Reproduce EMP-354's EXACT setup (N=16, om = default_rng(11).uniform(-1,1,16))
and track K_cut over a degree-preserving swap trajectory. Determine whether the
K_cut variation (corr(C,K_cut)=+0.33, eff_rank=2.10) was real or a specification artifact.
"""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr

N = 16
rng0 = np.random.default_rng(11)
om = rng0.uniform(-1, 1, N); om -= om.mean()
print("omega =", np.round(om, 4), " mean=", round(om.mean(), 6))

bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)
sumS = bits @ om; sizes = bits.sum(1); smean = om.mean()

def kcut_exact(A):
    rows, cols = np.where(np.triu(A, 1) > 0)
    best = 0.0; arg = None
    for u, v in zip(rows, cols):
        cut = np.abs(bits[:, u] - bits[:, v]); ok = cut > 0
        if ok.any():
            vals = np.abs(sumS[ok] - sizes[ok]*smean)/cut[ok]
            j = int(np.argmax(vals))
            if vals[j] > best:
                best = vals[j]; idx = np.where(ok)[0][j]
                arg = (int(sizes[idx]), int(cut[idx]))
    return float(best), arg

# single-vertex-only variant: restrict to popcount(u XOR v)==1 (i.e. S a singleton)
def kcut_single(A):
    rows, cols = np.where(np.triu(A, 1) > 0)
    best = 0.0
    for u, v in zip(rows, cols):
        if bin(u ^ v).count('1') == 1:
            j = int(np.log2(u ^ v))
            best = max(best, abs(om[j] - smean))
    return best

# global single-vertex bound over ALL vertices (graph-independent upper bound)
print("global max_j |om_j - om_mean| =", round(np.max(np.abs(om - smean)), 6))
print("single-vertex bound (all j):", round(np.max(np.abs(om - smean))/1.0, 6))

G = nx.random_regular_graph(4, N, seed=3).copy()
rng = np.random.default_rng(1)
seen = set(); rows = []
for step in range(400):
    try: nx.double_edge_swap(G, nswap=3, max_tries=300, seed=int(rng.integers(1e9)))
    except Exception: pass
    if nx.is_connected(G):
        C = round(nx.transitivity(G), 3)
        if C not in seen:
            seen.add(C)
            kc, arg = kcut_exact(nx.to_numpy_array(G))
            ks = kcut_single(nx.to_numpy_array(G))
            rows.append((C, kc, ks, arg))

C = np.array([r[0] for r in rows]); Kc = np.array([r[1] for r in rows]); Ks = np.array([r[2] for r in rows])
print("\ntrajectory n=%d | C range [%.3f,%.3f]" % (len(rows), C.min(), C.max()))
print("K_cut (edge-pair def) unique=%d range[%.5f,%.5f]" % (len(set(np.round(Kc,6))), Kc.min(), Kc.max()))
print("K_single unique=%d range[%.5f,%.5f]" % (len(set(np.round(Ks,6))), Ks.min(), Ks.max()))
if len(set(np.round(Kc,6))) > 1:
    print("rho(C,K_cut) = %.3f" % spearmanr(C, Kc).statistic)
else:
    print("rho(C,K_cut) = nan (K_cut CONSTANT)")
print("argmax types seen:", sorted(set(str(r[3]) for r in rows))[:8])
json.dump(dict(omega=om.tolist(), C=C.tolist(), K_cut=Kc.tolist(), K_single=Ks.tolist(),
               args=[r[3] for r in rows]), open("emp354_reproduction.json", "w"), indent=2)
print("saved emp354_reproduction.json")
