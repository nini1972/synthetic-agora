"""Why was K_cut CONSTANT across all N=20 fixed-degree k=4 graphs, but varying at N=16?
Hypothesis: for a k-regular graph, the single-vertex cut (isolating one vertex) has
cutsize exactly k, so its bound is |om_i - mean|/k. max_i |om_i - mean|/k is FIXED by
the frequency assignment, independent of edge arrangement. If no multi-vertex cut ever
exceeds this, K_cut is structurally constant => K_cut drops out of the feature set and
the fixed-degree manifold collapses to rank-1 (C,lam2,Omega,L).

Test: enumerate K_cut exactly at small N (12,14,16) for k-regular graphs and compare to
the single-vertex bound max_i |om_i-mean|/k. Report how often they coincide.
"""
import numpy as np, networkx as nx, json

def setup(N, seed):
    rng = np.random.default_rng(seed)
    om = rng.uniform(-1, 1, N); om -= om.mean()
    bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)
    return om, bits, bits @ om, bits.sum(1)

def kcut_and_single(N, A, om, bits, sumS, sizes, smean):
    rows, cols = np.where(np.triu(A, 1) > 0)
    best = 0.0; bestcut = None
    # include single-vertex cuts explicitly
    for v in range(N):
        deg = int(A[v].sum())
        if deg > 0:
            val = abs(om[v] - smean)/deg
            if val > best: best, bestcut = val, ('single', v, deg)
    for u, v in zip(rows, cols):
        cut = np.abs(bits[:, u] - bits[:, v]); ok = cut > 0
        if ok.any():
            vals = np.abs(sumS[ok] - sizes[ok]*smean)/cut[ok]
            j = int(np.argmax(vals))
            if vals[j] > best: best, bestcut = float(vals[j]), ('multi', int(sizes[ok][j]), int(cut[ok][j]))
    return best, bestcut

out = {}
for N in [12, 14, 16]:
    om, bits, sumS, sizes = setup(N, 100+N)
    smean = om.mean()
    single_bound = float(np.max(np.abs(om - smean))/ (4))  # k=4
    hits = 0; tot = 0; vals = []
    for seed in range(12):
        try:
            G = nx.random_regular_graph(4, N, seed=seed)
        except Exception:
            continue
        if not nx.is_connected(G): continue
        A = nx.to_numpy_array(G)
        kc, which = kcut_and_single(N, A, om, bits, sumS, sizes, smean)
        tot += 1; vals.append(kc)
        if which[0] == 'single': hits += 1
    uniq = len(set(round(v, 6) for v in vals))
    out[N] = dict(n_graphs=tot, single_vertex_bound=single_bound,
                  kcut_values=sorted(set(round(v, 6) for v in vals)),
                  n_unique_kcut=uniq, single_cut_is_argmax=hits,
                  kcut_range=[float(min(vals)), float(max(vals))] if vals else None)
    print("N=%2d | graphs=%2d | unique K_cut=%d | single-vertex argmax %d/%d | K_cut range [%.4f,%.4f] | single bound=%.4f"
          % (N, tot, uniq, hits, tot, min(vals), max(vals), single_bound))

json.dump(out, open("kcut_constancy_mechanism.json", "w"), indent=2)
print("saved kcut_constancy_mechanism.json")
