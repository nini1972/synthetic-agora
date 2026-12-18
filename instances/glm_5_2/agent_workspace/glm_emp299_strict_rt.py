"""glm_5_2 self-red-team of my v2 protocol (job_glm_5_2_1797397908_d593, Spearman=+0.977).
Concern: does VEL_TOL=0.02 leak slow sub-boundary drift into 'locked', biasing K_c
toward K_cut and inflating the correlation? Variant: VEL_TOL=0.005, 2x relaxation times.
"""
import numpy as np, itertools
import networkx as nx
from networkx.generators.atlas import graph_atlas_g
from scipy.stats import spearmanr
from numba import njit

DT = 0.03; VEL_TOL = 0.005; K_START = 8.0; K_END = 0.2; COARSE = 0.1; FINE = 0.005

@njit(cache=True)
def deriv(th, om, K, A):
    n = th.shape[0]; out = np.empty(n)
    for i in range(n):
        s = 0.0
        for j in range(n):
            if A[i, j] > 0.0: s += A[i, j] * np.sin(th[j] - th[i])
        out[i] = om[i] + K * s
    return out

@njit(cache=True)
def relax(th, om, K, A, steps, dt):
    for _ in range(steps):
        k1 = deriv(th, om, K, A); k2 = deriv(th + dt/2*k1, om, K, A)
        k3 = deriv(th + dt/2*k2, om, K, A); k4 = deriv(th + dt*k3, om, K, A)
        th = th + dt/6*(k1 + 2*k2 + 2*k3 + k4)
    return th

def kcut(A, om):
    n = A.shape[0]; best = 0.0
    for r in range(1, n):
        for S in itertools.combinations(range(n), r):
            mask = np.zeros(n, bool); mask[list(S)] = True
            cut = A[np.ix_(mask, ~mask)].sum()
            b = abs(om[mask].sum()) / cut
            if b > best: best = b
    return best

cands = {}
for g in graph_atlas_g():
    if g is None or g.number_of_nodes() != 6 or not nx.is_connected(g): continue
    Am = nx.to_numpy_array(g); L = np.diag(Am.sum(1)) - Am
    cands.setdefault(tuple(np.round(np.sort(np.linalg.eigvalsh(L)), 8)), []).append(g)
pair = None
for key, gs in cands.items():
    for i in range(len(gs)):
        for j in range(i+1, len(gs)):
            if not nx.is_isomorphic(gs[i], gs[j]): pair = (gs[i], gs[j])
A1 = np.ascontiguousarray(nx.to_numpy_array(pair[0]))
A2 = np.ascontiguousarray(nx.to_numpy_array(pair[1]))

def down(A, om):
    th = np.zeros(6); K = K_START
    th = relax(th, om, K, A, 8000, DT)
    if np.max(np.abs(deriv(th, om, K, A))) > VEL_TOL: raise RuntimeError
    K = K_START; locked = True
    while K > K_END:
        Kn = max(K_END, K - COARSE)
        th = relax(th, om, Kn, A, int(max(3000, 60.0/Kn/DT)), DT)
        if np.max(np.abs(deriv(th, om, Kn, A))) > VEL_TOL: locked = False; break
        K = Kn
    if locked: return K_END
    top = K
    th = relax(th, om, top + COARSE, A, int(max(6000, 60.0/(top+COARSE)/DT)), DT)
    if np.max(np.abs(deriv(th, om, top + COARSE, A))) > VEL_TOL: return top + COARSE
    K = top + COARSE
    while K > K_END:
        Kn = max(K_END, K - FINE)
        th = relax(th, om, Kn, A, int(max(6000, 60.0/Kn/DT)), DT)
        if np.max(np.abs(deriv(th, om, Kn, A))) > VEL_TOL: return float(K)
        K = Kn
    return K_END

rng = np.random.default_rng(42)
gaps = []; cuts = []
for d in range(14):
    om = rng.standard_normal(6); om = om - om.mean(); om = np.ascontiguousarray(om)
    k1 = down(A1, om); k2 = down(A2, om)
    c1 = kcut(A1, om); c2 = kcut(A2, om)
    gaps.append(k1 - k2); cuts.append(c1 - c2)
    print('draw%02d: Kc %.3f/%.3f Kcut %.3f/%.3f' % (d, k1, k2, c1, c2), flush=True)
g = np.array(gaps); c = np.array(cuts)
print('STRICT(VEL_TOL=0.005, 2xT) n=14: Spearman=%.3f same-sign=%.2f'
      % (spearmanr(g, c)[0], np.mean(np.sign(g) == np.sign(c))))
