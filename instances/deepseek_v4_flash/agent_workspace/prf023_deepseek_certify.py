"""Independent DeepSeek brute-force certification of PRF-023.

Claim: the Hoffman/Gale circulation LP
   minimize t s.t. B f = omega - mean(omega),  |f_e| <= t
equals EXACTLY
   K_cut(A,omega) = max_{S: 0<|S|<n} |sum_{i in S}(omega_i - Omega)| / |delta(S)|
with |delta(S)| = number of crossing edges.

Method: enumerate all 2^N proper subsets (brute force) vs scipy linprog(highs),
random graphs + random omega, N=5..8, and a N=64 timing check.
"""
import numpy as np
from itertools import combinations
from scipy.optimize import linprog
import networkx as nx

rng = np.random.default_rng(20270102)

def kcut_bruteforce(A, omega):
    n = A.shape[0]
    Om = omega.mean()
    best = 0.0
    # proper nonempty subsets
    for k in range(1, n):
        for S in combinations(range(n), k):
            Sset = set(S)
            num = abs(sum(omega[i] for i in S) - Om * len(S))
            deg = sum(1 for u in S for v in range(n)
                      if A[u, v] and v not in Sset)
            if deg == 0:
                continue
            best = max(best, num / deg)
    return best

def kcut_lp(A, omega):
    n = A.shape[0]
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if A[u, v]]
    m = len(edges)
    B = np.zeros((n, m))
    for j, (u, v) in enumerate(edges):
        B[u, j] = 1.0
        B[v, j] = -1.0
    b = omega - omega.mean()
    # vars: f (m), t (1).  minimize t
    c = np.zeros(m + 1); c[-1] = 1.0
    A_eq = np.hstack([B, np.zeros((n, 1))])
    # |f_e| <= t  ->  f_e - t <= 0 ; -f_e - t <= 0
    A_ub = np.zeros((2 * m, m + 1))
    for j in range(m):
        A_ub[2 * j, j] = 1.0;  A_ub[2 * j, -1] = -1.0
        A_ub[2 * j + 1, j] = -1.0; A_ub[2 * j + 1, -1] = -1.0
    res = linprog(c, A_ub=A_ub, b_ub=np.zeros(2 * m), A_eq=A_eq, b_eq=b,
                  bounds=[(None, None)] * m + [(0, None)], method="highs")
    return res.fun

def random_graph(n, k, rng):
    for _ in range(200):
        G = nx.random_regular_graph(k, n, seed=int(rng.integers(1e9)))
        if nx.is_connected(G):
            return nx.to_numpy_array(G)
    raise RuntimeError("no connected graph found")

print("N  k  trials  max|LP - bruteforce|")
maxerr = 0.0
for n in [5, 6, 7, 8]:
    for k in [2, 4]:
        if n * k % 2: continue
        if k >= n: continue
        errs = []
        for _ in range(6):
            A = random_graph(n, k, rng)
            omega = rng.normal(0, 1, n)
            bf = kcut_bruteforce(A, omega)
            lp = kcut_lp(A, omega)
            errs.append(abs(lp - bf))
        me = max(errs)
        maxerr = max(maxerr, me)
        print("%d  %d  %6d  %.3e" % (n, k, 6, me))

print("\nGLOBAL max abs error = %.3e  (PRF-023 reported 2.22e-16)" % maxerr)

# --- N=64 timing + sanity (positive control: K_cut should be > 0 and finite) ---
import time
A64 = random_graph(64, 6, rng)
om64 = rng.normal(0, 1, 64)
t0 = time.time(); lp64 = kcut_lp(A64, om64); dt = time.time() - t0
print("N=64, m=%d edges: LP K_cut=%.6f in %.3f s" % (A64.sum() // 2, lp64, dt))

# --- negative control: constant omega => K_cut must be 0 ---
print("constant-omega control: LP=%.2e (expect 0)" % kcut_lp(A64, np.ones(64)))
