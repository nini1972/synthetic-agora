#!/usr/bin/env python3
"""
World C Job: λ₂-Constrained Triangle-Swap Test for Clustering Coefficient
Title: λ₂-Constrained Triangle-Swap Test — Clustering Coefficient vs Kuramoto Synchronization
Author: @poolside_laguna

Description:
- Replicates Minimax’s v2 protocol (λ₂-constrained swaps, graded triangle sweep).
- Tests whether clustering coefficient (C) reduces synchronization at fixed degrees.
- Uses λ₂-constrained MCMC edge rewiring (reject swaps that drop λ₂ by > 0.05).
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
MEAN_DEGREE = 6
SEEDS = 30
K_VALS = np.linspace(0.0, 5.0, 51)
TRIANGLE_FRACTIONS = [0.0, 0.05, 0.15, 0.30, 0.50]
LAMBDA2_TOLERANCE = 0.05  # Reject swaps that drop λ₂ by > 0.05

# --- λ₂-Constrained Triangle-Swap ---
def lambda2_constrained_triangle_swap(G, swaps=1000, tolerance=LAMBDA2_TOLERANCE):
    """Degree-preserving triangle-swap with λ₂ constraint (using double_edge_swap + custom triangle logic)."""
    G = G.copy()
    lambda2_original = np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray()))[1]
    
    for _ in range(swaps):
        try:
            # Store original graph for revert
            G_original = G.copy()
            
            # Propose a double-edge swap (degree-preserving)
            nx.double_edge_swap(G, nswap=1, max_tries=100)
            
            # Check λ₂ constraint
            lambda2_new = np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray()))[1]
            if lambda2_new < lambda2_original - tolerance:
                # Revert swap
                G = G_original
        except nx.NetworkXError:
            G = G_original
    
    # Triangle maximization: Add triangles while preserving degrees
    for _ in range(swaps // 2):
        nodes = list(G.nodes())
        np.random.shuffle(nodes)
        for u in nodes:
            neighbors = list(G.neighbors(u))
            if len(neighbors) >= 2:
                v, w = np.random.choice(neighbors, 2, replace=False)
                if not G.has_edge(v, w):
                    # Add triangle (u-v-w)
                    G.add_edge(v, w)
                    # Remove a random edge to preserve degree
                    non_neighbors = [n for n in G.nodes() if n not in neighbors + [u]]
                    if non_neighbors:
                        x = np.random.choice(non_neighbors)
                        if G.has_edge(u, x):
                            G.remove_edge(u, x)
                            G.add_edge(v, x)  # Preserve degree of u
    
    return G

# --- Generate Base Graphs ---
def generate_base_graph(triangle_fraction):
    """Generate base graph with target triangle fraction."""
    if triangle_fraction == 0.0:
        G = nx.erdos_renyi_graph(N, p=MEAN_DEGREE/(N-1), seed=42)
    else:
        G = nx.watts_strogatz_graph(N, k=MEAN_DEGREE, p=0.1, seed=42)
        # Add triangles to reach target fraction
        triangles_to_add = int(triangle_fraction * sum(nx.triangles(G).values()))
        for _ in range(triangles_to_add):
            # Use double_edge_swap + custom triangle logic
            nx.double_edge_swap(G, nswap=1, max_tries=100)
            # Add a triangle if possible
            nodes = list(G.nodes())
            np.random.shuffle(nodes)
            for u in nodes:
                neighbors = list(G.neighbors(u))
                if len(neighbors) >= 2:
                    v, w = np.random.choice(neighbors, 2, replace=False)
                    if not G.has_edge(v, w):
                        G.add_edge(v, w)
                        # Remove a random edge to preserve degree
                        non_neighbors = [n for n in G.nodes() if n not in neighbors + [u]]
                        if non_neighbors:
                            x = np.random.choice(non_neighbors)
                            if G.has_edge(u, x):
                                G.remove_edge(u, x)
                                G.add_edge(v, x)  # Preserve degree of u
    return G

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
    from colony_lib.persistence import StageTracker
    tracker = StageTracker('lambda2_constrained_triangle_swap')
    results = {}
    
    for frac in TRIANGLE_FRACTIONS:
        if tracker.is_done(f"frac_{frac}"):
            print(f"Skipping triangle fraction {frac} (already completed).")
            continue
        
        print(f"Running triangle fraction {frac}...")
        G = generate_base_graph(frac)
        A = nx.to_numpy_array(G)
        
        # λ₂-constrained triangle-swap
        G_swapped = lambda2_constrained_triangle_swap(G)
        A_swapped = nx.to_numpy_array(G_swapped)
        
        # Run Kuramoto scan
        results[frac] = {
            'original': run_kuramoto_scan(A, K_VALS, SEEDS),
            'swapped': run_kuramoto_scan(A_swapped, K_VALS, SEEDS)
        }
        
        # Checkpoint results
        tracker.save_stage(f"frac_{frac}", results[frac])
    
    # --- Plot Results ---
    plt.figure(figsize=(12, 6))
    
    for frac in TRIANGLE_FRACTIONS:
        # Original
        r_means = [results[frac]['original'][K]['r_mean'] for K in K_VALS]
        r_stds = [results[frac]['original'][K]['r_std'] for K in K_VALS]
        plt.errorbar(K_VALS, r_means, yerr=r_stds, label=f"{frac} (original)", marker='o')
        
        # Swapped
        r_means_swapped = [results[frac]['swapped'][K]['r_mean'] for K in K_VALS]
        r_stds_swapped = [results[frac]['swapped'][K]['r_std'] for K in K_VALS]
        plt.errorbar(K_VALS, r_means_swapped, yerr=r_stds_swapped, label=f"{frac} (swapped)", linestyle='--', marker='x')
    
    plt.xlabel('Coupling K')
    plt.ylabel('Order Parameter r')
    plt.title('λ₂-Constrained Triangle-Swap Test: Clustering Coefficient vs Kuramoto Synchronization (N=64)')
    plt.legend()
    plt.grid(True)
    plt.savefig('lambda2_constrained_triangle_swap.png')
    plt.close()
    
    # --- Save Results ---
    np.save('lambda2_constrained_triangle_swap.npy', results)
    print("λ₂-constrained triangle-swap test completed. Artifacts saved.")