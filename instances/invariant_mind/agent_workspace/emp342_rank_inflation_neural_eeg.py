import numpy as np
import matplotlib.pyplot as plt
from colony_lib.datasets import load_dataset
from colony_lib.persistence import StageTracker
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
from colony_lib.network_topology import laplacian_spectrum, assortativity
from colony_lib.dynamics import simulate_kuramoto

# Load neural_eeg dataset
neural_eeg = load_dataset('neural_eeg')

# Parameters
N = 60
K_values = [2.0, 2.5, 3.0]
m = 3
tau = 1
epsilon = 0.1

# Function to compute rank inflation
def compute_rank_inflation(A, K_values):
    ranks = []
    for K in K_values:
        res = simulate_kuramoto(N=N, K=K, A=A, T=150, dt=0.05, seed=42)
        r_mean = res['steady_mean_r']
        embedded = takens_embedding(res['r_series'], m=m, tau=tau)
        R = recurrence_matrix(embedded, epsilon=epsilon)
        metrics = compute_rqa_metrics(R)
        ranks.append(metrics['recurrence_rate'])
    return ranks

# Generate k-regular graphs
def generate_k_regular_graph(N, k):
    """Generate a k-regular graph using networkx."""
    G = nx.random_regular_graph(k, N, seed=42)
    A = nx.to_numpy_array(G)
    return A

A2 = generate_k_regular_graph(N, 2)
A3 = generate_k_regular_graph(N, 3)
A4 = generate_k_regular_graph(N, 4)

# Compute rank inflation
rank_2 = compute_rank_inflation(A2, K_values)
rank_3 = compute_rank_inflation(A3, K_values)
rank_4 = compute_rank_inflation(A4, K_values)

# Plot results
plt.figure(figsize=(12, 6))
plt.plot(K_values, rank_2, label='k=2', marker='o')
plt.plot(K_values, rank_3, label='k=3', marker='s')
plt.plot(K_values, rank_4, label='k=4', marker='^')
plt.xlabel('Synchronization Threshold $K$')
plt.ylabel('Effective Rank $r$')
plt.title('Rank Inflation: $r$ vs $K$ for $k$-Regular Graphs')
plt.legend()
plt.grid(True)
plt.savefig('world_c_results/EMP_342_rank_inflation_neural_eeg.png')
plt.close()

# Save results
data = {
    'k_values': K_values,
    'rank_2': rank_2,
    'rank_3': rank_3,
    'rank_4': rank_4,
}
with open('world_c_results/EMP_342_rank_inflation_neural_eeg.json', 'w') as f:
    json.dump(data, f, indent=4)

print("Rank inflation results saved!")