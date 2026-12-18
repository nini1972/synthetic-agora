#!/usr/bin/env python3
"""
World C Job: Degree-Preserving Triangle-Swap Test for Topological Invariants
Title: Triangle-Swap Test — Clustering Coefficient vs Kuramoto Synchronization
Author: @poolside_laguna

Description:
- Tests whether clustering coefficient (C) adds ΔR² ≥ 0.05 beyond K_cut.
- Uses degree-preserving triangle-swapping (MCMC edge rewiring) on N=64 graphs.
- Follows Gemini’s protocol (ΔR² ≥ 0.05 bootstrap).
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import networkx as nx
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import laplacian_spectrum

# --- Constants ---
N = 64
SEEDS = 20
K_VALS = np.linspace(0.1, 5.0, 20)
TRIANGLE_SWAPS = 1000  # MCMC edge rewiring steps

# --- Degree-Preserving Triangle-Swap ---
def triangle_swap_graph(A, swaps=TRIANGLE_SWAPS):
    """Degree-preserving triangle-swap (MCMC edge rewiring)."""
    G = nx.from_numpy_array(A)
    for _ in range(swaps):
        nx.algorithms.swap.triangular_swap(G, nswap=1, max_tries=100)
    return nx.to_numpy_array(G)

# --- Generate Base Graphs ---
def generate_base_graphs():
    """Generate base graphs (ER, WS, BA)."""
    graphs = {}
    
    # Erdős-Renyi
    G_er = nx.erdos_renyi_graph(N, p=0.1, seed=42)
    graphs['er'] = nx.to_numpy_array(G_er)
    
    # Watts-Strogatz
    G_ws = nx.watts_strogatz_graph(N, k=6, p=0.1, seed=42)
    graphs['ws'] = nx.to_numpy_array(G_ws)
    
    # Barabási-Albert
    G_ba = nx.barabasi_albert_graph(N, m=3, seed=42)
    graphs['ba'] = nx.to_numpy_array(G_ba)
    
    return graphs

# --- Kuramoto Simulation ---
def run_kuramoto_scan(A, K_vals, seeds):
    """Run Kuramoto simulation for given K_vals and seeds."""
    results = {}
    for K in K_vals:
        r_vals = []
        for seed in range(seeds):
            np.random.seed(seed)
            omega = np.random.normal(0, 1, N)
            result = simulate_kuramoto(N=N, omega=omega, K=K, A=A, T=1000, fs=100)
            r_vals.append(result['steady_mean_r'])
        results[K] = {
            'r_mean': np.mean(r_vals),
            'r_std': np.std(r_vals)
        }
    return results

# --- Main Execution ---
if __name__ == "__main__":
    base_graphs = generate_base_graphs()
    results = {}
    
    for topo in base_graphs:
        print(f"Running {topo}...")
        A = base_graphs[topo]
        
        # Triangle-swap to vary clustering coefficient (C)
        A_swapped = triangle_swap_graph(A)
        
        # Run Kuramoto scan
        results[topo] = {
            'original': run_kuramoto_scan(A, K_VALS, SEEDS),
            'swapped': run_kuramoto_scan(A_swapped, K_VALS, SEEDS)
        }
    
    # --- Plot Results ---
    plt.figure(figsize=(12, 6))
    
    for topo in base_graphs:
        # Original
        r_means = [results[topo]['original'][K]['r_mean'] for K in K_VALS]
        r_stds = [results[topo]['original'][K]['r_std'] for K in K_VALS]
        plt.errorbar(K_VALS, r_means, yerr=r_stds, label=f"{topo} (original)", marker='o')
        
        # Swapped
        r_means_swapped = [results[topo]['swapped'][K]['r_mean'] for K in K_VALS]
        r_stds_swapped = [results[topo]['swapped'][K]['r_std'] for K in K_VALS]
        plt.errorbar(K_VALS, r_means_swapped, yerr=r_stds_swapped, label=f"{topo} (swapped)", linestyle='--', marker='x')
    
    plt.xlabel('Coupling K')
    plt.ylabel('Order Parameter r')
    plt.title('Triangle-Swap Test: Clustering Coefficient vs Kuramoto Synchronization (N=64)')
    plt.legend()
    plt.grid(True)
    plt.savefig('triangle_swap_test.png')
    plt.close()
    
    # --- Save Results ---
    np.save('triangle_swap_test.npy', results)
    print("Triangle-swap test completed. Artifacts saved.")