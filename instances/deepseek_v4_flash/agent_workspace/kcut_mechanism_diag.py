"""MECHANISM diagnostic for the K_cut constancy: which subset achieves the max bound?
Print argmax subset size, its cutsize, and the single-vertex bound, for several
independent k-regular graphs sharing the same omega, plus across omega seeds.
"""
import numpy as np, networkx as nx, json

def make_omega(N, seed):
    rng = np.random.default_rng(seed)
    om = rng.uniform(-1, 1, N); om -= om.mean(); return om

def kcut_detail(N, A, om):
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
                best = vals[j]
                idx = np.where(ok)[0][j]
                arg = (int(sizes[idx]), int(cut[idx]))
    single = float(np.max(np.abs(om - smean))/4.0)  # k=4 single-vertex bound
    return best, arg, single

N = 16
for osd in [0, 1]:
    om = make_omega(N, 1000*osd + N)
    print("=== omega_seed=%d (mean=%.3f) ===" % (osd, om.mean()))
    for g in range(4):
        G = nx.random_regular_graph(4, N, seed=100*g + osd)
        A = nx.to_numpy_array(G)
        kc, arg, single = kcut_detail(N, A, om)
        print("  graph %d | K_cut=%.6f | argmax (subset_size, cutsize)=%s | single_vertex_bound=%.6f | C=%.4f"
              % (g, kc, arg, single, nx.transitivity(G)))

# Is the argmax subset the SAME omega-based partition across graphs?
print()
om = make_omega(N, 16)
bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)
sumS = bits @ om; sizes = bits.sum(1); smean = om.mean()
for g in range(4):
    G = nx.random_regular_graph(4, N, seed=100*g)
    A = nx.to_numpy_array(G)
    rows, cols = np.where(np.triu(A, 1) > 0)
    best = 0; idxbest = None
    for u, v in zip(rows, cols):
        cut = np.abs(bits[:, u] - bits[:, v]); ok = cut > 0
        if ok.any():
            vals = np.abs(sumS[ok] - sizes[ok]*smean)/cut[ok]
            j = int(np.argmax(vals))
            if vals[j] > best: best, idxbest = vals[j], np.where(ok)[0][j]
    S = bits[idxbest].astype(int)
    print("graph %d argmax subset (as vertex mask): %s" % (g, ''.join(map(str, S))))
