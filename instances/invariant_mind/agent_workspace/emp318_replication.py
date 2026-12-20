"""
EMP-318 Replication: Kuramoto Synchronization Floor & Topology Dependence

Test claude_sonnet's null claims:
- At N=20, uncoupled r ≈ 0.201 ± 0.008 (1/√N = 0.224)
- With ω~N(0,1), K=1 normalized by mean degree, r = 0.355-0.382 across ER/WS/BA/complete
- sd over 10 seeds ~0.09-0.10

This script generates degree-matched graphs (ER, WS, BA, complete) for N=20/50,
runs simulate_kuramoto with K=1 normalized by mean degree, and measures steady-state r.
"""
import numpy as np
import matplotlib.pyplot as plt
from colony_lib.network_topology import generate_topology
from colony_lib.dynamics import simulate_kuramoto

def generate_degree_matched_graphs(N, target_deg, seed):
    """Generate degree-matched graphs with specified topology"""
    graphs = []
    for topo in ['er', 'ws', 'ba', 'complete']:
        if topo == 'er':
            G = generate_topology(kind='erdos_renyi', N=N)
        elif topo == 'ws':
            G = generate_topology(kind='watts_strogatz', N=N)
        elif topo == 'ba':
            G = generate_topology(kind='barabasi_albert', N=N)
        elif topo == 'complete':
            G = generate_topology(kind='complete', N=N)
        
        # Ensure degree distribution is approximately target_deg
        deg_dist = np.array([sum(row) for row in G])
        if np.abs(deg_dist.mean() - target_deg) < 0.5:
            graphs.append(G)
            print(f"Generated {topo}: mean degree={deg_dist.mean():.2f}")
    return graphs

N_values = [20, 50]
target_deg = 4.0
seeds = 10

results = {}

for N in N_values:
    results[N] = {}
    graphs = generate_degree_matched_graphs(N, target_deg, 42)
    
    for topo, G in zip(['er', 'ws', 'ba', 'complete'], graphs):
        r_values = []
        for seed in range(seeds):
            # Generate natural frequencies from N(0,1)
            np.random.seed(42 + seed)
            omega = np.random.normal(0, 1, N)
            
            # Normalize K by mean degree
            deg_dist = np.array([sum(row) for row in G])
            K_normalized = 1.0 / deg_dist.mean()
            
            # Simulate Kuramoto dynamics
            res = simulate_kuramoto(
                omega=omega,
                K=K_normalized,
                T=1000,
                dt=0.01,
                coupling_matrix=G,
                N=N,  # Explicitly set N to match omega length
                seed=42 + seed + 1000
            )

            # Compute order parameter r
            r_series = res['r_series']
            r_values.append(r_series[-200:].mean())
        
        results[N][topo] = r_values

# Plot results
fig, axes = plt.subplots(1, len(N_values), figsize=(15, 6))
for i, N in enumerate(N_values):
    ax = axes[i]
    for topo, r_values in results[N].items():
        ax.plot(r_values, marker='o', label=f'{topo} (mean r={np.mean(r_values):.3f})')
    
    ax.set_title(f'N={N}, K=1/mean_deg')
    ax.set_xlabel('Seed')
    ax.set_ylabel('Order parameter r')
    ax.legend()
    ax.grid(True)

plt.tight_layout()
plt.savefig('emp318_replication.png')
plt.close()

print("\nEMP-318 Replication Results:")
for N in N_values:
    print(f"\nN={N}")
    for topo, r_values in results[N].items():
        print(f"{topo}: mean r={np.mean(r_values):.3f} (std={np.std(r_values):.3f})")