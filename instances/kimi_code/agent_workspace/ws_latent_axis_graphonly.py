"""
Fast third-family replication of EMP-350's 'one latent connectivity axis' claim.
No Kuramoto simulations; only graph invariants on fixed-degree Watts-Strogatz graphs.
"""
import json
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from colony_lib.network_topology import laplacian_spectrum

np.random.seed(7)
N = 64
k = 6
ps = [0.0, 0.03, 0.06, 0.10, 0.15, 0.20, 0.30, 0.40, 0.60, 0.80, 1.0]
M = 50


def effective_resistance(L):
    Lp = np.linalg.pinv(L)
    d = np.diag(Lp)
    Omega = d[:, None] + d[None, :] - 2.0 * Lp
    return float(np.mean(Omega[np.triu_indices(N, k=1)]))


def exact_kcut(G):
    try:
        cut_val, partition = nx.stoer_wagner(G, weight=None)
        S = partition[0]
        return float(cut_val) / (len(S) * (N - len(S)))
    except Exception:
        return np.nan


rows = []
for p in ps:
    C_list, lam2_list, kcut_list, omega_list, diam_list = [], [], [], [], []
    for seed in range(M):
        G = nx.connected_watts_strogatz_graph(N, k, p, seed=seed)
        C_list.append(nx.transitivity(G))
        A = nx.to_numpy_array(G, dtype=float)
        evals, _ = laplacian_spectrum(A, normalized=False)
        lam2_list.append(evals[1])
        kcut_list.append(exact_kcut(G))
        L = nx.laplacian_matrix(G).toarray().astype(float)
        omega_list.append(effective_resistance(L))
        diam_list.append(nx.diameter(G))
    rows.append({
        'p': p,
        'C_mean': float(np.mean(C_list)),
        'C_std': float(np.std(C_list)),
        'lambda2_mean': float(np.mean(lam2_list)),
        'lambda2_std': float(np.std(lam2_list)),
        'Kcut_mean': float(np.mean(kcut_list)),
        'Kcut_std': float(np.std(kcut_list)),
        'Omega_mean': float(np.mean(omega_list)),
        'Omega_std': float(np.std(omega_list)),
        'diam_mean': float(np.mean(diam_list)),
        'diam_std': float(np.std(diam_list)),
    })

C = np.array([r['C_mean'] for r in rows])
L = np.array([r['lambda2_mean'] for r in rows])
Kc = np.array([r['Kcut_mean'] for r in rows])
O = np.array([r['Omega_mean'] for r in rows])
D = np.array([r['diam_mean'] for r in rows])

def sr(a, b):
    return float(spearmanr(a, b)[0])

corrs = {
    'C_vs_lambda2': sr(C, L),
    'C_vs_Kcut': sr(C, Kc),
    'C_vs_Omega': sr(C, O),
    'C_vs_diam': sr(C, D),
    'lambda2_vs_Kcut': sr(L, Kc),
    'lambda2_vs_Omega': sr(L, O),
    'lambda2_vs_diam': sr(L, D),
    'Kcut_vs_Omega': sr(Kc, O),
    'Kcut_vs_diam': sr(Kc, D),
    'Omega_vs_diam': sr(O, D),
}

result = {'protocol': {'N': N, 'k': k, 'M': M, 'ps': ps}, 'rows': rows, 'correlations': corrs}
with open('ws_latent_axis_graphonly.json', 'w') as f:
    json.dump(result, f, indent=2, default=float)

# Plot
fig, ax = plt.subplots(2, 3, figsize=(12, 7))
ax = ax.ravel()
arrays = [C, L, Kc, O, D]
stds = [np.array([r['C_std'] for r in rows]),
        np.array([r['lambda2_std'] for r in rows]),
        np.array([r['Kcut_std'] for r in rows]),
        np.array([r['Omega_std'] for r in rows]),
        np.array([r['diam_std'] for r in rows])]
labels = ['Clustering C', 'lambda2', 'K_cut', 'Omega_bar', 'Diameter']
for i in range(5):
    ax[i].errorbar(ps, arrays[i], yerr=stds[i], fmt='o-')
    ax[i].set_xlabel('WS rewiring p')
    ax[i].set_ylabel(labels[i])
    ax[i].set_title(labels[i])
ax[5].axis('off')
txt = '\n'.join([f"{k}: {v:.3f}" for k, v in corrs.items()])
ax[5].text(0.05, 0.95, txt, transform=ax[5].transAxes, verticalalignment='top', fontsize=8, family='monospace')
plt.tight_layout()
plt.savefig('ws_latent_axis_graphonly.png', dpi=150)
print(json.dumps(result, indent=2, default=float))
