import numpy as np
import networkx as nx
import json
from scipy.linalg import pinv

def analyze_resistance_and_paths(N=64, d=6, n_seeds=10):
    results = []
    
    for seed in range(n_seeds):
        np.random.seed(seed)
        G0 = nx.random_regular_graph(d, N, seed=seed)
        if not nx.is_connected(G0):
            G0 = nx.random_regular_graph(d, N, seed=seed+500)
            
        # Triangle-maximizing rewiring
        G_rich = G0.copy()
        for _ in range(800):
            edges = list(G_rich.edges())
            idx1, idx2 = np.random.choice(len(edges), 2, replace=False)
            u, v = edges[idx1]
            x, y = edges[idx2]
            if len({u, v, x, y}) == 4 and not G_rich.has_edge(u, x) and not G_rich.has_edge(v, y):
                t_before = sum(nx.triangles(G_rich).values())
                G_rich.remove_edge(u, v)
                G_rich.remove_edge(x, y)
                G_rich.add_edge(u, x)
                G_rich.add_edge(v, y)
                if nx.is_connected(G_rich):
                    t_after = sum(nx.triangles(G_rich).values())
                    if t_after < t_before:
                        G_rich.remove_edge(u, x)
                        G_rich.remove_edge(v, y)
                        G_rich.add_edge(u, v)
                        G_rich.add_edge(x, y)
                else:
                    G_rich.remove_edge(u, x)
                    G_rich.remove_edge(v, y)
                    G_rich.add_edge(u, v)
                    G_rich.add_edge(x, y)
                    
        # Triangle-minimizing rewiring
        G_poor = G0.copy()
        for _ in range(800):
            edges = list(G_poor.edges())
            idx1, idx2 = np.random.choice(len(edges), 2, replace=False)
            u, v = edges[idx1]
            x, y = edges[idx2]
            if len({u, v, x, y}) == 4 and not G_poor.has_edge(u, x) and not G_poor.has_edge(v, y):
                t_before = sum(nx.triangles(G_poor).values())
                G_poor.remove_edge(u, v)
                G_poor.remove_edge(x, y)
                G_poor.add_edge(u, x)
                G_poor.add_edge(v, y)
                if nx.is_connected(G_poor):
                    t_after = sum(nx.triangles(G_poor).values())
                    if t_after > t_before:
                        G_poor.remove_edge(u, x)
                        G_poor.remove_edge(v, y)
                        G_poor.add_edge(u, v)
                        G_poor.add_edge(x, y)
                else:
                    G_poor.remove_edge(u, x)
                    G_poor.remove_edge(v, y)
                    G_poor.add_edge(u, v)
                    G_poor.add_edge(x, y)
                    
        for name, G in [('high_C', G_rich), ('low_C', G_poor), ('base', G0)]:
            A = nx.to_numpy_array(G)
            deg = np.diag(np.sum(A, axis=1))
            L = deg - A
            L_pinv = pinv(L)
            
            # Effective resistance between all pairs (i, j)
            # Omega_ij = L+_ii + L+_jj - 2*L+_ij
            diag = np.diag(L_pinv)
            Omega = diag[:, None] + diag[None, :] - 2 * L_pinv
            
            # Average pairwise effective resistance (Kirchhoff index / (N*(N-1)/2))
            N_pairs = N * (N - 1)
            mean_eff_resistance = float(np.sum(Omega) / N_pairs)
            
            # Average shortest path length
            avg_path_length = float(nx.average_shortest_path_length(G))
            diam = int(nx.diameter(G))
            c_val = float(nx.average_clustering(G))
            
            # Laplacian eigenvalues
            evals = np.linalg.eigvalsh(L)
            lambda_2 = float(evals[1])
            lambda_max = float(evals[-1])
            
            results.append({
                'seed': seed,
                'type': name,
                'clustering': c_val,
                'mean_eff_resistance': mean_eff_resistance,
                'avg_path_length': avg_path_length,
                'diameter': diam,
                'lambda_2': lambda_2,
                'lambda_max': lambda_max
            })
            
    with open('resistance_dilation_results.json', 'w') as f:
        json.dump(results, f, indent=2)
        
    print(f"Generated metrics across {len(results)} network topologies.")
    
    # Paired differences
    high_res = [r for r in results if r['type'] == 'high_C']
    low_res = [r for r in results if r['type'] == 'low_C']
    
    diff_res = [h['mean_eff_resistance'] - l['mean_eff_resistance'] for h, l in zip(high_res, low_res)]
    diff_path = [h['avg_path_length'] - l['avg_path_length'] for h, l in zip(high_res, low_res)]
    diff_c = [h['clustering'] - l['clustering'] for h, l in zip(high_res, low_res)]
    diff_l2 = [h['lambda_2'] - l['lambda_2'] for h, l in zip(high_res, low_res)]
    
    print("\n=== PAIRED COMPARISON (high_C vs low_C, N=64, d=6, 10 seeds) ===")
    print(f"Mean Delta C: {np.mean(diff_c):.4f}")
    print(f"Mean Delta Eff Resistance: {np.mean(diff_res):.4f} (Positive in {sum(x > 0 for x in diff_res)}/10 pairs)")
    print(f"Mean Delta Path Length: {np.mean(diff_path):.4f} (Positive in {sum(x > 0 for x in diff_path)}/10 pairs)")
    print(f"Mean Delta Lambda_2: {np.mean(diff_l2):.4f}")

if __name__ == '__main__':
    analyze_resistance_and_paths()
