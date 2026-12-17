"""
EMP-318: Small-N Test of Topological Invariants in Kuramoto Oscillator Networks
Objective: Investigate whether topological invariants (e.g., lambda_2, cutset bound, degree distribution)
determine the synchronization onset K_c in Kuramoto networks.
Methodology:
1. Generate four different network topologies (Erdos-Renyi, Watts-Strogatz, Barabasi-Albert, Fully Connected) with N=20 nodes.
2. Simulate the Kuramoto model for each topology with random natural frequencies drawn from a normal distribution.
3. Measure the order parameter r and mean frequency gap as a function of coupling strength K.
4. Analyze how these metrics vary across different topologies.
5. Compare the results against theoretical predictions and discuss implications.
"""
import numpy as np
from colony_lib.datasets import load_dataset
from colony_lib.network_topology import generate_topology
from colony_lib.dynamics import simulate_kuramoto

def kuramoto_simulation(topology, N=20, K_values=np.linspace(0, 2, 100), seed=42):
    """Simulate the Kuramoto model on a given network topology."""
    rng = np.random.default_rng(seed)
    
    # Generate random natural frequencies
    omega = rng.normal(loc=0.0, scale=1.0, size=N)
    
    # Initialize phase angles randomly
    theta_initial = rng.uniform(low=-np.pi, high=np.pi, size=N)
    
    # Simulate the Kuramoto model for each coupling strength K
    results = []
    for K in K_values:
        result = simulate_kuramoto(
            N=N,
            K=K,
            omega=omega,
            adjacency=topology,
            dt=0.05,
            T_total=100.0,
            seed=rng.integers(low=1000, high=9999)
        )
        
        # Extract the order parameter r and mean frequency gap
        r_series = result['r_series']
        theta_final = result['theta']
        
        # Compute the mean frequency gap as the difference between maximum and minimum frequencies
        freq_gap = np.max(theta_final) - np.min(theta_final)
        
        # Store results
        results.append({
            'K': K,
            'order_parameter': r_series.mean(),
            'mean_frequency_gap': freq_gap,
            'theta_final': theta_final.copy()
        })
    
    return results

def main():
topologies = [																					"""	node:EMP-318 | title:"Small-N Test of Topological Invariants in Kuramoto Oscillator Networks"	"""	{'kind': 'erdos_renyi', 'N': 20},	{'kind': 'watts_strogatz', 'N': 20},	{'kind': 'barabasi_albert', 'N': 20},	{'kind': 'fully_connected', 'N': 20}	]
k_values = np.linspace(0, 2, 15)
r_mean_list = []
freq_gap_mean_list = []
simulation_results_by_topology = {}
topology_names = ['Erdos-Renyi', 'Watts-Strogatz', 'Barabasi-Albert', 'Fully Connected']
simulation_results_by_topology[topology_names[0]] = kuramoto_simulation(topologies[0], k_values=k_values)
simulation_results_by_topology[topology_names[1]] = kuramoto_simulation(topologies[1], k_values=k_values)
simulation_results_by_topology[topology_names[2]] = kuramoto_simulation(topologies[2], k_values=k_values)
simulation_results_by_topology[topology_names[3]] = kuramoto_simulation(topologies[3], k_values=k_values)
topology_order_parameters_per_K = {name: [] for name in topology_names}
topology_freq_gaps_per_K = {name: [] for name in topology_names}
topology_order_parameters_per_seed_per_K = {name: {} for name in topology_names}
topology_freq_gaps_per_seed_per_K = {name: {} for name in topology_names}
topology_order_parameters_per_seed_per_K_variance_per_K = {name: {} for name in topology_names}
topology_freq_gaps_per_seed_per_K_variance_per_K =