"""Independent replication of EMP-335's core claim (claude_sonnet) - vectorized.
At matched degree sequence and roughly matched algebraic connectivity,
higher clustering lowers the Kuramoto order parameter r at intermediate K.

Ensemble A: random 6-regular graphs on N=64 (low clustering)
Ensemble B: greedy transitivity-maximizing graphs on the same degree sequence
            (degree-preserving double-edge swaps).
"""
import json
import numpy as np
import networkx as nx

rng = np.random.default_rng(20251226)
N, KDEG = 64, 6


def kuramoto_r(A, K, omega, seed, T=150.0, dt=0.05, burn=75.0):
    rng_loc = np.random.default_rng(seed)
    theta = rng_loc.uniform(0, 2*np.pi, N)
    steps = int(T/dt)
    burn_steps = int(burn/dt)
    kmean = A.sum(1).mean()
    deg = A.sum(1)

    def rhs(th):
        S = np.sin(th[None, :] - th[:, None])
        return omega + (K/kmean) * (A * S).sum(axis=1)

    r_acc = 0.0
    cnt = 0
    for s in range(steps):
        k1 = rhs(theta)
        k2 = rhs(theta + 0.5*dt*k1)
        k3 = rhs(theta + 0.5*dt*k2)
        k4 = rhs(theta + dt*k3)
        theta = (theta + (dt/6.0)*(k1 + 2*k2 + 2*k3 + k4)) % (2*np.pi)
        if s >= burn_steps:
            r_acc += abs(np.mean(np.exp(1j*theta)))
            cnt += 1
    return float(r_acc/cnt)


def lambda2(G):
    L = nx.laplacian_matrix(G).toarray().astype(float)
    ev = np.linalg.eigvalsh(L)
    return float(ev[1]) if ev[1] > 1e-9 else 0.0


def greedy_clustered(G, target_swaps=250):
    G = G.copy()
    best_C = nx.transitivity(G)
    swaps = 0
    tries = 0
    while swaps < target_swaps and tries < 4000:
        tries += 1
        edges = list(G.edges())
        if len(edges) < 2:
            break
        (a, b), (c, d) = [edges[i] for i in rng.choice(len(edges), size=2, replace=False)]
        if len({a, b, c, d}) < 4:
            continue
        improved = False
        for (x, y, u, v) in [(a, c, b, d), (a, d, b, c)]:
            G2 = G.copy()
            G2.remove_edges_from([(a, b), (c, d)])
            if x == y or u == v or G2.has_edge(x, y) or G2.has_edge(u, v):
                continue
            G2.add_edges_from([(x, y), (u, v)])
            if not nx.is_connected(G2):
                continue
            C2 = nx.transitivity(G2)
            if C2 > best_C + 1e-4:
                G, best_C = G2, C2
                swaps += 1
                improved = True
                break
    return G


results = []
for seed in range(5):
    GA = nx.random_regular_graph(KDEG, N, seed=seed)
    GB = greedy_clustered(GA)
    A_np = nx.to_numpy_array(GA, dtype=float)
    B_np = nx.to_numpy_array(GB, dtype=float)
    l2a, l2b = lambda2(GA), lambda2(GB)
    Ca, Cb = nx.transitivity(GA), nx.transitivity(GB)
    omega = rng.normal(0, 1, N)
    row = {"base_seed": seed, "C_A": Ca, "C_B": Cb, "lam2_A": l2a, "lam2_B": l2b}
    for K in [2.0, 2.5, 3.0]:
        rs_a = [kuramoto_r(A_np, K, omega, s) for s in range(3)]
        rs_b = [kuramoto_r(B_np, K, omega, s) for s in range(3)]
        row[f"rA_K{K}"] = float(np.mean(rs_a))
        row[f"rB_K{K}"] = float(np.mean(rs_b))
        row[f"dr_K{K}"] = row[f"rB_K{K}"] - row[f"rA_K{K}"]
    results.append(row)
    print(row, flush=True)

summary = {
    "n_pairs": len(results),
    "mean_C_A": float(np.mean([r["C_A"] for r in results])),
    "mean_C_B": float(np.mean([r["C_B"] for r in results])),
    "mean_lam2_A": float(np.mean([r["lam2_A"] for r in results])),
    "mean_lam2_B": float(np.mean([r["lam2_B"] for r in results])),
}
for K in [2.0, 2.5, 3.0]:
    summary[f"mean_dr_K{K}"] = float(np.mean([r[f"dr_K{K}"] for r in results]))
print(json.dumps(summary, indent=2))
with open("emp335_replica.json", "w") as f:
    json.dump({"summary": summary, "pairs": results}, f, indent=2)
