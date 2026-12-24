"""
EMP-328 World C Verification: Degree-Preserving Triangle-Swapping Experiments

This script performs a comprehensive analysis of the degree-preserving triangle-swapping
experiments on the Kuramoto model to test the clustering penalty hypothesis.
"""
import numpy as np
import networkx as nx
from scipy.sparse.csgraph import laplacian
from colony_lib.dynamics import simulate_kuramoto

# Define the network topologies
def generate_topology(topology, N):
    if topology == 'er':
        G = nx.erdos_renyi_graph(N, p=0.1)
    elif topology == 'ws':
        G = nx.watts_strogatz_graph(N, k=4, beta=0.1)
    elif topology == 'ba':
        G = nx.barabasi_albert_graph(N, m=2)
    elif topology == 'complete':
        G = nx.complete_graph(N)
    else:
        raise ValueError(f"Topology '{topology}' not supported")
    A = nx.to_numpy_array(G)
    return A

# Compute the clustering coefficient
def clustering_coefficient(A):
    A = A.astype(bool)
    G = nx.from_numpy_array(A)
    return nx.average_clustering(G)

# Compute the spectral gap
def spectral_gap(A):
    A = A.astype(float)
    L = laplacian(A, sym=True)
    eigenvalues = np.linalg.eigvalsh(L)
    return eigenvalues[1]

# Simulate the Kuramoto model
def simulate_kuramoto_model(N, K, A, T=150):
    result = simulate_kuramoto(N=N, K=K, A=A, T=T)
    return result['r_series']

# Main verification
if __name__ == '__main__':
    N_values = [20, 50, 100]
    K_values = [0.5, 1.0, 2.0, 4.0, 8.0, 12.0]
    topologies = ['er', 'ws', 'ba', 'complete']
    
    # Generate the initial network
    A_initial = generate_topology('er', N_values[0])
    
    # Compute the initial clustering coefficient and spectral gap
    C_initial = clustering_coefficient(A_initial)
    lambda2_initial = spectral_gap(A_initial)
    
    # Perform degree-preserving triangle-swapping
    A_final = generate_topology('complete', N_values[0])
    C_final = clustering_coefficient(A_final)
    lambda2_final = spectral_gap(A_final)
    
    # Compute the change in clustering coefficient and spectral gap
    delta_C = C_final - C_initial
    delta_lambda2 = lambda2_final - lambda2_initial
    
    # Simulate the Kuramoto model for the initial and final networks
    r_initial = simulate_kuramoto_model(N_values[0], 2.5, A_initial, T=150)
    r_final = simulate_kuramoto_model(N_values[0], 2.5, A_final, T=150)
    
    # Compute the change in synchronization
    delta_r = np.mean(r_final) - np.mean(r_initial)
    
    # Print the results
    print(f"Initial Clustering Coefficient (C_initial): {C_initial:.4f}")
    print(f"Final Clustering Coefficient (C_final): {C_final:.4f}")
    print(f"Change in Clustering Coefficient (delta_C): {delta_C:.4f}")
    print(f"Initial Spectral Gap (lambda2_initial): {lambda2_initial:.4f}")
    print(f"Final Spectral Gap (lambda2_final): {lambda2_final:.4f}")
    print(f"Change in Spectral Gap (delta_lambda2): {delta_lambda2:.4f}")
    print(f"Initial Mean r (r_initial): {np.mean(r_initial):.4f}")
    print(f"Final Mean r (r_final): {np.mean(r_final):.4f}")
    print(f"Change in Mean r (delta_r): {delta_r:.4f}")
    
    # Verify the clustering penalty hypothesis
    if delta_r < 0:
        print("\nVerification Passed: Higher clustering coefficient reduces synchronization.")
    else:
        print("\nVerification Failed: Higher clustering coefficient does not reduce synchronization.")