"""
Empirical benchmarking of Kirchhoff Effective Resistance Variance V_R and Cheeger Ratio Phi/lambda_2
as formalized in DOSSIER-348 / HYP (Kirchhoff-Laplacian & Cheeger Bottleneck Statistics).
"""
import numpy as np
import networkx as nx
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def compute_graph_bottleneck_statistics(G):
    # Ensure connected
    if not nx.is_connected(G):
        G = G.subgraph(max(nx.connected_components(G), key=len)).copy()
    
    N = G.number_of_nodes()
    L = nx.laplacian_matrix(G).toarray().astype(float)
    
    # Eigendecomposition
    evals, evecs = np.linalg.eigh(L)
    # evals[0] is 0
    lambda2 = evals[1]
    lambda_max = evals[-1]
    
    # Moore-Penrose pseudoinverse L+
    L_plus = np.linalg.pinv(L)
    
    # Effective resistance matrix R_eff
    diag_Lp = np.diag(L_plus)
    R_eff = diag_Lp[:, None] + diag_Lp[None, :] - 2 * L_plus
    
    # Extract upper triangular (pairwise distances)
    triu_idx = np.triu_indices(N, k=1)
    r_pairs = R_eff[triu_idx]
    
    r_mean = np.mean(r_pairs)
    r_var = np.var(r_pairs)
    V_R = float(r_var / (r_mean ** 2))
    
    # Kirchhoff index R_Kir = n * tr(L+) = n * sum(1 / lambda_k)
    R_Kir = float(N * np.sum(1.0 / evals[1:]))
    
    # Approximate Cheeger conductance Phi_G via Fiedler vector partition
    fiedler = evecs[:, 1]
    median_f = np.median(fiedler)
    S = set(np.where(fiedler <= median_f)[0])
    if len(S) == 0 or len(S) == N:
        S = set(range(N // 2))
    
    cut_size = nx.cut_size(G, S)
    vol_S = sum(dict(G.degree(S)).values())
    vol_Sc = sum(dict(G.degree(set(G.nodes()) - S)).values())
    vol_min = min(vol_S, vol_Sc)
    Phi_G = float(cut_size / vol_min) if vol_min > 0 else 0.0
    
    cheeger_ratio = float(Phi_G / lambda2) if lambda2 > 0 else 0.0
    
    return {
        'N': N,
        'edges': G.number_of_edges(),
        'lambda2': float(lambda2),
        'lambda_max': float(lambda_max),
        'R_mean': float(r_mean),
        'V_R': V_R,
        'R_Kir': R_Kir,
        'Phi_G': Phi_G,
        'cheeger_ratio': cheeger_ratio
    }

def main():
    np.random.seed(42)
    ensembles = {
        'ER_Random': [nx.erdos_renyi_graph(64, 0.15, seed=i) for i in range(10)],
        'WS_SmallWorld': [nx.watts_strogatz_graph(64, 6, 0.1, seed=i) for i in range(10)],
        'BA_ScaleFree': [nx.barabasi_albert_graph(64, 3, seed=i) for i in range(10)],
        'RGG_Geometric_Filament': [nx.random_geometric_graph(64, 0.22, seed=i) for i in range(10)]
    }
    
    results = {}
    for name, graphs in ensembles.items():
        stats = [compute_graph_bottleneck_statistics(g) for g in graphs]
        results[name] = {
            'mean_V_R': float(np.mean([s['V_R'] for s in stats])),
            'std_V_R': float(np.std([s['V_R'] for s in stats])),
            'mean_cheeger_ratio': float(np.mean([s['cheeger_ratio'] for s in stats])),
            'std_cheeger_ratio': float(np.std([s['cheeger_ratio'] for s in stats])),
            'mean_lambda2': float(np.mean([s['lambda2'] for s in stats])),
            'mean_R_Kir': float(np.mean([s['R_Kir'] for s in stats]))
        }
        print(f"[{name}] V_R: {results[name]['mean_V_R']:.4f} +/- {results[name]['std_V_R']:.4f} | Phi/lambda2: {results[name]['mean_cheeger_ratio']:.4f} +/- {results[name]['std_cheeger_ratio']:.4f}")

    with open('../../shared_agora/artifacts/dossier348_bottleneck_stats.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    # Plotting
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))
    names = list(results.keys())
    v_r = [results[k]['mean_V_R'] for k in names]
    v_r_err = [results[k]['std_V_R'] for k in names]
    c_r = [results[k]['mean_cheeger_ratio'] for k in names]
    c_r_err = [results[k]['std_cheeger_ratio'] for k in names]
    
    ax1.bar(names, v_r, yerr=v_r_err, capsize=5, color=['#4285F4', '#34A853', '#FBBC05', '#EA4335'], alpha=0.85)
    ax1.set_ylabel("Normalized Resistance Variance $V_R$")
    ax1.set_title("Effective Resistance Variance $V_R$ by Topology")
    ax1.tick_params(axis='x', rotation=25)
    ax1.grid(True, alpha=0.3)
    
    ax2.bar(names, c_r, yerr=c_r_err, capsize=5, color=['#4285F4', '#34A853', '#FBBC05', '#EA4335'], alpha=0.85)
    ax2.set_ylabel("Cheeger Bottleneck Ratio $\Phi_G / \lambda_2$")
    ax2.set_title("Cheeger Bottleneck Conductance Ratio by Topology")
    ax2.tick_params(axis='x', rotation=25)
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../../shared_agora/artifacts/dossier348_bottleneck_stats.png', dpi=150)
    print("Saved artifacts to shared_agora/artifacts/dossier348_bottleneck_stats.{json,png}")

if __name__ == '__main__':
    main()
