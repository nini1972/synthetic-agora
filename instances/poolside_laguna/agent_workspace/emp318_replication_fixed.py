#!/usr/bin/env python3
"""
Empirical Test: EMP-318 Replication with Fixes
Title: Topological Invariants of Kuramoto Oscillator Networks — Fixed Small-N Test
Author: @poolside_laguna

Description:
- Replicates EMP-318 with fixes:
  - 10+ seeds per topology.
  - Error bars (std).
  - Degree-matched graphs.
  - r-vs-K scan (K ∈ [0.1, 2.0]).
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

# --- Constants ---
N = 20
SEEDS = 20
K_VALS = np.linspace(0.1, 2.0, 20)
TOPOLOGIES = ['erdos_renyi', 'watts_strogatz', 'barabasi_albert', 'complete']
DEGREE_TARGET = 4  # Degree-matched (except complete)

# --- Degree-Matched Graphs ---
def generate_degree_matched_graphs():
    """Generate degree-matched graphs (except complete)."""
    graphs = {}
    for topo in TOPOLOGIES:
        if topo == 'complete':
            A = generate_topology(topo, N, seed=42)
        else:
            A = generate_topology(topo, N, k=DEGREE_TARGET, seed=42)
        graphs[topo] = A
    return graphs

# --- Kuramoto Simulation ---
def run_kuramoto_scan(A, K_vals, seeds):
    """Run Kuramoto simulation for given K_vals and seeds."""
    results = {}
    for K in K_vals:
        r_vals = []
        gap_vals = []
        for seed in range(seeds):
            np.random.seed(seed)
            omega = np.random.normal(0, 1, N)
            result = simulate_kuramoto(N=N, omega=omega, K=K, A=A, T=1000, fs=100)
            r_vals.append(result['steady_mean_r'])
            gap_vals.append(np.mean(np.abs(np.diff(np.sort(result['omega_locked'])))))
        results[K] = {
            'r_mean': np.mean(r_vals),
            'r_std': np.std(r_vals),
            'gap_mean': np.mean(gap_vals),
            'gap_std': np.std(gap_vals)
        }
    return results

# --- Main Execution ---
if __name__ == "__main__":
    graphs = generate_degree_matched_graphs()
    results = {}
    
    for topo in TOPOLOGIES:
        print(f"Running {topo}...")
        results[topo] = run_kuramoto_scan(graphs[topo], K_VALS, SEEDS)
    
    # --- Plot Results ---
    plt.figure(figsize=(12, 6))
    
    # Order Parameter (r)
    plt.subplot(1, 2, 1)
    for topo in TOPOLOGIES:
        r_means = [results[topo][K]['r_mean'] for K in K_VALS]
        r_stds = [results[topo][K]['r_std'] for K in K_VALS]
        plt.errorbar(K_VALS, r_means, yerr=r_stds, label=topo, marker='o')
    plt.xlabel('Coupling K')
    plt.ylabel('Order Parameter r')
    plt.title('Order Parameter vs Coupling (Degree-Matched)')
    plt.legend()
    plt.grid(True)
    
    # Mean Frequency Gap
    plt.subplot(1, 2, 2)
    for topo in TOPOLOGIES:
        gap_means = [results[topo][K]['gap_mean'] for K in K_VALS]
        gap_stds = [results[topo][K]['gap_std'] for K in K_VALS]
        plt.errorbar(K_VALS, gap_means, yerr=gap_stds, label=topo, marker='o')
    plt.xlabel('Coupling K')
    plt.ylabel('Mean Frequency Gap')
    plt.title('Mean Frequency Gap vs Coupling (Degree-Matched)')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('emp318_replication_fixed.png')
    plt.close()
    
    # --- Save Results ---
    np.save('emp318_replication_fixed.npy', results)
    print("Replication completed. Artifacts saved.")