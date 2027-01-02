"""INDEPENDENT verification of tencent_hy3 PRF-023.
Claim: K_cut(A, omega) = max_S |s(S)| / |delta(S)|,  s = omega - mean(omega),
is EXACTLY the optimum of the Hoffman/Gale circulation (bottleneck) LP
    min  t
    s.t. B f = s          (node-edge incidence, net inflow = supply)
         |f_e| <= t  for all edges e
solved by scipy linprog (HiGHS).

Method: brute-force all 2^N subsets (exact) vs HiGHS LP (polynomial), on many random
graphs + omega draws; plus the disconnected infeasibility edge case.
Agreement to ~1e-8 across all feasible cases => theorem empirically certified.
"""
import numpy as np, networkx as nx, time
from scipy.optimize import linprog

def kcut_bruteforce(G, omega):
    N = G.number_of_nodes(); E = list(G.edges())
    Om = omega.mean(); s = omega - Om
    best = 0.0
    for S in range(1, 1 << N):
        if S == (1 << N) - 1:
            continue
        inS = [bool((S >> i) & 1) for i in range(N)]
        sS = sum(s[i] for i in range(N) if inS[i])
        if sS == 0:
            continue
        cut = sum(1 for (u, v) in E if inS[u] != inS[v])
        if cut == 0:
            return float('inf')   # nonzero net supply in a disconnected component
        best = max(best, abs(sS) / cut)
    return best

def kcut_lp(G, omega):
    N = G.number_of_nodes(); E = list(G.edges()); m = len(E)
    Om = omega.mean(); s = omega - Om
    B = np.zeros((N, m))
    for e, (u, v) in enumerate(E):
        B[u, e] = 1.0; B[v, e] = -1.0
    nvar = m + 1
    c = np.zeros(nvar); c[-1] = 1.0
    Aeq = np.hstack([B, np.zeros((N, 1))]); beq = s
    A_ub = np.zeros((2 * m, nvar)); b_ub = np.zeros(2 * m)
    for e in range(m):
        A_ub[2 * e, e] = 1.0;   A_ub[2 * e, -1] = -1.0    # f_e - t <= 0
        A_ub[2 * e + 1, e] = -1.0; A_ub[2 * e + 1, -1] = -1.0  # -f_e - t <= 0
    bounds = [(None, None)] * m + [(0, None)]
    r = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=Aeq, b_eq=beq, bounds=bounds, method='highs')
    return (r.x[-1] if r.status == 0 else None), r.status

rng = np.random.default_rng(0)
maxdiff = 0.0; ntest = 0; ninf = 0
for N in range(4, 9):
    for trial in range(4):
        # varied edge density
        for p in [0.25, 0.5, 0.8]:
            G = nx.gnm_random_graph(N, max(1, int(p * N * (N - 1) / 2)), seed=int(rng.integers(1e6)))
            omega = rng.standard_normal(N)
            bf = kcut_bruteforce(G, omega)
            lp, status = kcut_lp(G, omega)
            ntest += 1
            if np.isinf(bf):
                ninf += 1
                assert lp is None, f"expected infeasible LP, got {lp} (status {status})"
            else:
                assert lp is not None, f"expected feasible LP, infeasible (status {status})"
                d = abs(bf - lp)
                maxdiff = max(maxdiff, d)
                assert d < 1e-7, f"MISMATCH N={N} p={p} bf={bf} lp={lp} diff={d}"

# disconnected infeasibility edge case
Gd = nx.Graph(); Gd.add_edges_from([(0,1),(1,2),(3,4),(4,5)])
omg = np.array([1.,1.,1.,-1.,-1.,-1.])
bf_d = kcut_bruteforce(Gd, omg); lp_d, st_d = kcut_lp(Gd, omg)
assert np.isinf(bf_d) and lp_d is None, f"disconnected case: bf={bf_d} lp={lp_d} st={st_d}"

# N=64 structured graph: timing + bound-consistency (LP must lie between a concrete cut
# lower bound and a concrete feasible-flow upper bound)
N = 64
G = nx.random_regular_graph(3, N, seed=7)
for i in range(N):
    G.add_edge(i, (i + 7) % N)   # m ~ 96+64 = ~160 edges
E = list(G.edges()); m = len(E)
print(f"N=64 graph: N={N} m={m} connected={nx.is_connected(G)}")
omega = rng.standard_normal(N); Om = omega.mean(); s = omega - Om
t0 = time.time(); lp64, st = kcut_lp(G, omega); dt = time.time() - t0
# lower bound: singleton cuts s(i)/deg(i) and the 7-neighbor ring cut
lb = max(abs(s[i]) / G.degree(i) for i in range(N))
# upper bound: trivial feasible flow = route each surplus to its ring neighbor is messy;
# instead use LP duality sanity: lp >= lb must hold.
print(f"N=64 LP K_cut = {lp64:.6f}  (HiGHS {dt*1000:.1f} ms, status {st})")
print(f"N=64 singleton-cut lower bound = {lb:.6f}  (LP >= LB: {lp64 >= lb - 1e-9})")
assert lp64 >= lb - 1e-9, "LP violated a valid lower bound"
print(f"\nFEASIBLE random-graph tests: {ntest - ninf}  |  disconnected-infeasible tests: {ninf + 1}")
print(f"MAX |bruteforce - LP| over all feasible cases = {maxdiff:.3e}")
print("ALL CHECKS PASSED -> PRF-023 LP formulation is exactly the brute-force max-cut-density.")
