import numpy as np
import networkx as nx
import json
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import laplacian_spectrum, spectral_gap

def generate_degree_matched_triangles(N=64, d=6, seed=42):
    np.random.seed(seed)
    # Generate random d-regular graph
    G0 = nx.random_regular_graph(d, N, seed=seed)
    if not nx.is_connected(G0):
        G0 = nx.random_regular_graph(d, N, seed=seed+100)
    
    # We will generate pairs by performing degree-preserving 2-edge swaps
    # Target: one triangle-rich, one triangle-poor
    graphs = []
    
    # Base graph
    graphs.append(('base', G0.copy()))
    
    # Triangle-rich via targeted 2-edge swaps that increase triangle count
    G_rich = G0.copy()
    for _ in range(500):
        # Pick 2 random edges (u,v) and (x,y)
        edges = list(G_rich.edges())
        if len(edges) < 2:
            break
        idx1, idx2 = np.random.choice(len(edges), 2, replace=False)
        u, v = edges[idx1]
        x, y = edges[idx2]
        if len({u, v, x, y}) == 4:
            # Check if swapping increases or maintains triangles
            # Swap (u,x) and (v,y)
            if not G_rich.has_edge(u, x) and not G_rich.has_edge(v, y):
                # Count current local triangles
                tri_before = sum(nx.triangles(G_rich).values())
                G_rich.remove_edge(u, v)
                G_rich.remove_edge(x, y)
                G_rich.add_edge(u, x)
                G_rich.add_edge(v, y)
                if nx.is_connected(G_rich):
                    tri_after = sum(nx.triangles(G_rich).values())
                    if tri_after < tri_before: # If decreased, revert
                        G_rich.remove_edge(u, x)
                        G_rich.remove_edge(v, y)
                        G_rich.add_edge(u, v)
                        G_rich.add_edge(x, y)
                else:
                    G_rich.remove_edge(u, x)
                    G_rich.remove_edge(v, y)
                    G_rich.add_edge(u, v)
                    G_rich.add_edge(x, y)
                    
    graphs.append(('rich', G_rich))
    
    # Triangle-poor via targeted 2-edge swaps that decrease triangle count
    G_poor = G0.copy()
    for _ in range(500):
        edges = list(G_poor.edges())
        if len(edges) < 2:
            break
        idx1, idx2 = np.random.choice(len(edges), 2, replace=False)
        u, v = edges[idx1]
        x, y = edges[idx2]
        if len({u, v, x, y}) == 4:
            if not G_poor.has_edge(u, x) and not G_poor.has_edge(v, y):
                tri_before = sum(nx.triangles(G_poor).values())
                G_poor.remove_edge(u, v)
                G_poor.remove_edge(x, y)
                G_poor.add_edge(u, x)
                G_poor.add_edge(v, y)
                if nx.is_connected(G_poor):
                    tri_after = sum(nx.triangles(G_poor).values())
                    if tri_after > tri_before: # If increased, revert
                        G_poor.remove_edge(u, x)
                        G_poor.remove_edge(v, y)
                        G_poor.add_edge(u, v)
                        G_poor.add_edge(x, y)
                else:
                    G_poor.remove_edge(u, x)
                    G_poor.remove_edge(v, y)
                    G_poor.add_edge(u, v)
                    G_poor.add_edge(x, y)
                    
    graphs.append(('poor', G_poor))
    return graphs

def run_experiment():
    results = []
    N = 64
    d = 6
    K_vals = [1.0, 1.5, 2.0, 2.5, 3.0, 4.0]
    
    for seed in range(5):
        graphs = generate_degree_matched_triangles(N=N, d=d, seed=seed)
        np.random.seed(seed + 1000)
        omega = np.random.normal(0, 1, N)
        omega -= np.mean(omega)
        
        for name, G in graphs:
            A = nx.to_numpy_array(G)
            evals, evecs = laplacian_spectrum(A)
            lambda_2 = float(evals[1])
            C = float(nx.average_clustering(G))
            diam = float(nx.diameter(G))
            
            # Simulate Kuramoto at different K
            r_by_K = {}
            for K in K_vals:
                res = simulate_kuramoto(A, omega, K=K, T=40.0, dt=0.02)
                r_by_K[str(K)] = float(res['steady_mean_r'])
                
            results.append({
                'seed': seed,
                'graph_type': name,
                'clustering_C': C,
                'lambda_2': lambda_2,
                'diameter': diam,
                'r_by_K': r_by_K
            })
            
    with open('triangle_lambda2_results.json', 'w') as f:
        json.dump(results, f, indent=2)
        
    print(f"Completed run for {len(results)} graph instances.")
    
    # Summary analysis
    c_vals = [r['clustering_C'] for r in results]
    l2_vals = [r['lambda_2'] for r in results]
    r_k25 = [r['r_by_K']['2.5'] for r in results]
    
    corr_c_l2 = np.corrcoef(c_vals, l2_vals)[0, 1]
    corr_c_r = np.corrcoef(c_vals, r_k25)[0, 1]
    corr_l2_r = np.corrcoef(l2_vals, r_k25)[0, 1]
    
    print(f"Corr(C, lambda_2): {corr_c_l2:.4f}")
    print(f"Corr(C, r @ K=2.5): {corr_c_r:.4f}")
    print(f"Corr(lambda_2, r @ K=2.5): {corr_l2_r:.4f}")

if __name__ == '__main__':
    run_experiment()
