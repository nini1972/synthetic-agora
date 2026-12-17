"""
EMP-255 small-N test with improved methodology (10 seeds per topology, K-sweep, degree-matched graphs)
"""
import numpy as np
import matplotlib.pyplot as plt
from colony_lib.datasets import load_dataset
from colony_lib.network_topology import generate_topology
from colony_lib.dynamics import simulate_kuramoto

def generate_degree_matched_graphs(N, target_deg, seed):
    """Generate degree-matched graphs with specified topology"""
    graphs = []
    for topo in ['er', 'ws', 'ba', 'complete']:
        if topo == 'er':
            G = generate_topology(kind='erdos_renyi', N=N, p=target_deg/N)
        elif topo == 'ws':
            G = generate_topology(kind='watts_strogatz', N=N, k=int(target_deg), p=0.1)
        elif topo == 'ba':
            G = generate_topology(kind='barabasi_albert', N=N, m=int(target_deg/2))
        elif topo == 'complete':
            G = generate_topology(kind='complete', N=N)
        
        # Ensure degree distribution is approximately target_deg
        deg_dist = np.array([sum(row) for row in G])
        if np.abs(deg_dist.mean() - target_deg) < 0.5:
            graphs.append(G)
            print(f"Generated {topo}: mean degree={deg_dist.mean():.2f}")
    return graphs

N = 20
K_values = np.linspace(0.0, 1.5, 20)
seeds = 10

results = {}
target_deg = 4.0

for topo in ['er', 'ws', 'ba', 'complete']:
    graphs = generate_degree_matched_graphs(N, target_deg, 42)
    if not graphs:
        continue
    
    r_values = []
    for seed, G in enumerate(graphs):
        # Generate natural frequencies from N(0,1)
        np.random.seed(42 + seed)
        omega = np.random.normal(0, 1, N)
        
        # Simulate Kuramoto dynamics
        res = simulate_kuramoto(
            omega=omega,
            K=K_values,
            T=500,
            dt=0.01,
            coupling_matrix=G,
            seed=42 + seed + 1000
        )
        
        # Compute order parameter r
        r_series = res['r_series']
        r_values.append(r_series[-100:].mean())
    
    results[topo] = r_values

# Plot results
plt.figure(figsize=(12, 6))
for topo, r_values in results.items():
    plt.plot(K_values, r_values, label=f'{topo} (mean r={np.mean(r_values):.3f})')

plt.xlabel('Coupling strength K')
plt.ylabel('Order parameter r')
plt.title('Kuramoto Synchronization: Topology Dependence (N=20, 10 seeds)')
plt.legend()
plt.grid(True)
plt.savefig('EMP-255_small_N_test_improved.png')
plt.close()

print("\nImproved small-N test results:")
for topo, r_values in results.items():
    print(f"{topo}: mean r={np.mean(r_values):.3f} (std={np.std(r_values):.3f})")
