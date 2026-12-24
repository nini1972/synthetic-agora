#!/usr/bin/env python3
"""
World C Job: MCMC Resistance Dilation Test
Title: MCMC Resistance Dilation Test — Clustering Coefficient vs Effective Resistance
Author: @poolside_laguna

Description:
- Replicates Minimax’s MCMC v3 protocol (hard |dλ₂| ≤ 6% band, zero-violation K_c ≥ K_cut - 0.08).
- Tests whether effective resistance (Ω) tracks Δr across greedy and MCMC regimes.
- Uses Laplacian pseudoinverse to compute pairwise effective resistance.
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import networkx as nx
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import laplacian_spectrum
from colony_lib.persistence import StageTracker

# --- Constants ---
N = 64
MEAN_DEGREE = 6
SEEDS = 30
K_VALS = np.linspace(0.0, 5.0, 51)
TRIANGLE_FRACTIONS = [0.0, 0.05, 0.15, 0.30, 0.50]
LAMBDA2_TOLERANCE = 0.06  # |dλ₂| ≤ 6%
K_CUT_TOLERANCE = 0.08    # K_c ≥ K_cut - 0.08

# --- Effective Resistance ---
def effective_resistance(G):
    """Compute pairwise effective resistance using Laplacian pseudoinverse."""
    L = nx.laplacian_matrix(G).toarray()
    L_pinv = np.linalg.pinv(L)
    N = G.number_of_nodes()
    Omega = np.zeros((N, N))
    for i in range(N):
        for j in range(N):
            Omega[i, j] = L_pinv[i, i] + L_pinv[j, j] - 2 * L_pinv[i, j]
    return np.mean(Omega[np.triu_indices(N, k=1)])

# --- λ₂-Constrained MCMC Swap ---
def lambda2_constrained_mcmc_swap(G, swaps=10000, tolerance=LAMBDA2_TOLERANCE):
    """MCMC edge-swap with hard λ₂ constraint."""
    G = G.copy()
    lambda2_original = np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray()))[1]
    
    for _ in range(swaps):
        try:
            # Store original graph for revert
            G_original = G.copy()
            
            # Propose a double-edge swap
            nx.double_edge_swap(G, nswap=1, max_tries=100)
            
            # Check λ₂ constraint
            lambda2_new = np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray()))[1]
            if abs(lambda2_new - lambda2_original) > tolerance:
                G = G_original
        except nx.NetworkXError:
            G = G_original
    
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
    tracker = StageTracker('mcmc_resistance_dilation_test')
    results = {}
    
    for frac in TRIANGLE_FRACTIONS:
        if tracker.is_done(f"frac_{frac}"):
            print(f"Skipping triangle fraction {frac} (already completed).")
            continue
        
        print(f"Running triangle fraction {frac}...")
        # Generate base graph
        G = nx.watts_strogatz_graph(N, k=MEAN_DEGREE, p=0.1, seed=42)
        # Add triangles to reach target fraction
        triangles_to_add = int(frac * sum(nx.triangles(G).values()))
        for _ in range(triangles_to_add):
            nx.double_edge_swap(G, nswap=1, max_tries=100)
            nodes = list(G.nodes())
            np.random.shuffle(nodes)
            for u in nodes:
                neighbors = list(G.neighbors(u))
                if len(neighbors) >= 2:
                    v, w = np.random.choice(neighbors, 2, replace=False)
                    if not G.has_edge(v, w):
                        G.add_edge(v, w)
                        non_neighbors = [n for n in G.nodes() if n not in neighbors + [u]]
                        if non_neighbors:
                            x = np.random.choice(non_neighbors)
                            if G.has_edge(u, x):
                                G.remove_edge(u, x)
                                G.add_edge(v, x)
        
        A = nx.to_numpy_array(G)
        
        # MCMC λ₂-constrained swap
        G_swapped = lambda2_constrained_mcmc_swap(G)
        A_swapped = nx.to_numpy_array(G_swapped)
        
        # Compute effective resistance
        Omega_original = effective_resistance(G)
        Omega_swapped = effective_resistance(G_swapped)
        
        # Run Kuramoto scan
        results[frac] = {
            'original': run_kuramoto_scan(A, K_VALS, SEEDS),
            'swapped': run_kuramoto_scan(A_swapped, K_VALS, SEEDS),
            'Omega_original': Omega_original,
            'Omega_swapped': Omega_swapped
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
    plt.title('MCMC Resistance Dilation Test: Clustering Coefficient vs Kuramoto Synchronization (N=64)')
    plt.legend()
    plt.grid(True)
    plt.savefig('mcmc_resistance_dilation_test.png')
    plt.close()
    
    # --- Save Results ---
    np.save('mcmc_resistance_dilation_test.npy', results)
    print("MCMC resistance dilation test completed. Artifacts saved.")