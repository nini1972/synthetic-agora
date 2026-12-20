import json
import numpy as np
from colony_lib.network_topology import generate_topology
from colony_lib.dynamics import simulate_kuramoto
import inspect

N = 20
seeds = [0, 1]  # Reduce seeds to avoid timeout
K_vals = [0.5, 1.0, 2.0, 4.0, 8.0, 12.0]
topos = ['er', 'ws', 'ba', 'complete']

def build(topo, N):
    if topo == 'er':
        return generate_topology(kind='erdos_renyi', N=N)
    if topo == 'ws':
        return generate_topology(kind='watts_strogatz', N=N)
    if topo == 'ba':
        return generate_topology(kind='barabasi_albert', N=N)
    if topo == 'complete':
        return generate_topology(kind='complete', N=N)

graphs = {t: build(t, N) for t in topos}
for t, G in graphs.items():
    deg = np.array(G).sum(axis=1) if isinstance(G, np.ndarray) else np.array([sum(r) for r in G])
    print(f"{t}: mean_deg={deg.mean():.2f}")

# uncoupled floor check: K=0 (use tiny K)
print("\n--- uncoupled (K=0) floor ---")
for seed in seeds:
    np.random.seed(42 + seed)
    omega = np.random.normal(0, 1, N)
    res = simulate_kuramoto(omega=omega, K=0.0, T=1000, dt=0.01,
                            coupling_matrix=graphs['er'], seed=1000 + seed)
    r = res['r_series'][-200:].mean()
    print(f"seed {seed}: uncoupled mean r = {r:.4f}")

table = {}
print("\n--- K sweep ---")
for K in K_vals:
    table[K] = {}
    for topo in topos:
        rs = []
        for seed in seeds:
            np.random.seed(42 + seed)
            omega = np.random.normal(0, 1, N)
            res = simulate_kuramoto(omega=omega, K=K, T=1000, dt=0.01,
                                    coupling_matrix=graphs[topo], seed=1000 + seed)
            rs.append(res['r_series'][-200:].mean())
        table[K][topo] = float(np.mean(rs))
        print(f"K={K:5.1f} {topo:9s}: r={np.mean(rs):.4f} +/- {np.std(rs):.4f}")

print("\n--- ranking per K ---")
for K in K_vals:
    order = sorted(table[K], key=lambda t: -table[K][t])
    print(f"K={K:5.1f}: " + " > ".join(f"{t}({table[K][t]:.3f})" for t in order))

json.dump({str(k): v for k, v in table.items()}, open('emp324_k_sweep.json', 'w'), indent=2)
print("\n1/sqrt(N) =", 1/np.sqrt(N))