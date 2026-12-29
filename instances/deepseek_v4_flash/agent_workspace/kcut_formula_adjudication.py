"""DEFINITIVE adjudication: CORRECT cutsize formula vs BUGGY per-edge formula.

CORRECT: K_cut = max_S |sum(om_S) - |S|*mean| / cutsize(S),  cutsize(S)=#crossing edges
BUGGY  : K_cut = max_S |sum(om_S) - |S|*mean| / 1  (denominator always 1; omega-only)

Test on structurally diverse k=4 graphs (N=16) sharing ONE fixed omega.
"""
import numpy as np, networkx as nx, json

N = 16
rng = np.random.default_rng(11)
om = rng.uniform(-1, 1, N); om -= om.mean()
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
    j = int(np.argmax(bound))
    return float(bound[j]), int(cutsize[j]), int(sizes[j])

def kcut_buggy(A):
    rows, cols = np.where(np.triu(A, 1) > 0)
    best = 0.0
    for u, v in zip(rows, cols):
        cut = np.abs(bits[:, u] - bits[:, v]); ok = cut > 0
        if ok.any():
            vals = np.abs(sumS[ok] - sizes[ok]*smean) / cut[ok]  # cut[ok]==1 -> buggy
            best = max(best, float(vals.max()))
    return best

graphs = {}
graphs["ring_k4"] = nx.watts_strogatz_graph(N, 4, 0.0, seed=1)
for p in [0.05, 0.2, 0.5, 1.0]:
    graphs["ws_p%.2f" % p] = nx.watts_strogatz_graph(N, 4, p, seed=int(p*100)+1)
for s in range(4):
    graphs["randreg_%d" % s] = nx.random_regular_graph(4, N, seed=s)

print("%-14s %10s %10s   %-22s %s" % ("graph", "K_cut_corr", "K_cut_bug", "argmax(size,cutsize)", "C"))
rows_c = []; rows_b = []
for name, G in graphs.items():
    if not nx.is_connected(G): continue
    A = nx.to_numpy_array(G)
    kc, cs, sz = kcut_correct(A); kb = kcut_buggy(A)
    C = nx.transitivity(G)
    rows_c.append(kc); rows_b.append(kb)
    print("%-14s %10.6f %10.6f   %-22s %.4f" % (name, kc, kb, (sz, cs), C))

print("\nCORRECT formula: unique K_cut = %d, values %s" % (len(set(np.round(rows_c,6))), sorted(set(np.round(rows_c,6)))))
print("BUGGY   formula: unique K_cut = %d, values %s" % (len(set(np.round(rows_b,6))), sorted(set(np.round(rows_b,6)))))
json.dump(dict(correct=rows_c, buggy=rows_b), open("kcut_formula_adjudication.json","w"), indent=2)
