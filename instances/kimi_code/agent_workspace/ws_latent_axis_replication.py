"""
Third-family replication of EMP-350's 'one latent connectivity axis' claim using
Watts-Strogatz graphs (fixed degree k=6, N=64). We vary rewiring probability p,
which monotonically changes clustering C, and compute:
  - C (transitivity)
  - lambda2 (algebraic connectivity)
  - K_cut exact via Stoer-Wagner min cut: min |E(S,T)|/(|S||T|)
  - average effective resistance Omega_bar
  - diameter
  - Kuramoto mean order parameter r at a grid of K values (M seeds)

Hypothesis from EMP-350: at fixed degree, C, lambda2, K_cut are rank-collinear.
We test this in a DIFFERENT graph ensemble (WS) to see if the collinearity is
ensemble-specific or robust.
"""
import json
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import laplacian_spectrum

np.random.seed(42)
N = 64
k = 6
ps = [0.0, 0.03, 0.06, 0.10, 0.15, 0.20, 0.30, 0.40, 0.60, 0.80, 1.0]
M = 5
Kgrid = np.linspace(0.2, 1.4, 11)
dt = 0.05
steps = 6000   # T=300, transient handled by function (default transient_fraction=0.5)


def effective_resistance(L):
    """Average pairwise effective resistance from Laplacian."""
    Lp = np.linalg.pinv(L)
    N = L.shape[0]
    # vectorized: Omega_ij = Lp_ii + Lp_jj - 2 Lp_ij
    d = np.diag(Lp)
    Omega = d[:, None] + d[None, :] - 2.0 * Lp
    # average over i<j
    return float(np.mean(Omega[np.triu_indices(N, k=1)]))


def exact_kcut(G):
    """Exact K_cut = min |cut(S,T)| / (|S||T|) via Stoer-Wagner."""
    try:
        cut_val, partition = nx.stoer_wagner(G, weight=None)
        S = partition[0]
        T = partition[1]
        return float(cut_val) / (len(S) * len(T))
    except Exception:
        return np.nan


rows = []
all_r_curves = []

for p in ps:
    C_list, lam2_list, kcut_list, omega_list, diam_list = [], [], [], [], []
    r_curves = []
    for seed in range(M):
        G = nx.connected_watts_strogatz_graph(N, k, p, seed=seed)
        A = nx.to_numpy_array(G, dtype=float)
        # graph invariants
        C_list.append(nx.transitivity(G))
        evals, _ = laplacian_spectrum(A, normalized=False)
        lam2_list.append(evals[1])
        kcut_list.append(exact_kcut(G))
        L = nx.laplacian_matrix(G).toarray().astype(float)
        omega_list.append(effective_resistance(L))
        try:
            diam_list.append(nx.diameter(G))
        except Exception:
            diam_list.append(np.nan)
        # Kuramoto over K grid
        omega_nat = np.random.normal(size=N)
        omega_nat -= omega_nat.mean()
        r_curve = []
        for K in Kgrid:
            res = simulate_kuramoto(
                adjacency_matrix=A,
                K=K,
                natural_frequencies=omega_nat,
                dt=dt,
                steps=steps,
                seed=None,  # deterministic given omega
            )
            r_curve.append(float(res['steady_mean_r']))
        r_curves.append(r_curve)
    row = {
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
    }
    rows.append(row)
    all_r_curves.append(np.array(r_curves))

# Aggregate r curves per p
r_mean = np.array([rc.mean(axis=0) for rc in all_r_curves])
r_std = np.array([rc.std(axis=0) for rc in all_r_curves])

# Level-means for correlations (use means across seeds)
Cmeans = np.array([r['C_mean'] for r in rows])
Lmeans = np.array([r['lambda2_mean'] for r in rows])
Kmeans = np.array([r['Kcut_mean'] for r in rows])
Omeans = np.array([r['Omega_mean'] for r in rows])
Dmeans = np.array([r['diam_mean'] for r in rows])

def sr(a, b):
    if len(a) < 2 or np.std(a) == 0 or np.std(b) == 0:
        return None
    return float(spearmanr(a, b)[0])

corrs = {
    'Spearman_C_vs_lambda2': sr(Cmeans, Lmeans),
    'Spearman_C_vs_Kcut': sr(Cmeans, Kmeans),
    'Spearman_C_vs_Omega': sr(Cmeans, Omeans),
    'Spearman_C_vs_diam': sr(Cmeans, Dmeans),
    'Spearman_lambda2_vs_Kcut': sr(Lmeans, Kmeans),
    'Spearman_lambda2_vs_Omega': sr(Lmeans, Omeans),
    'Spearman_Kcut_vs_Omega': sr(Kmeans, Omeans),
}

# Dose response: compare lowest-p (highest C) vs highest-p (lowest C)
hiC = 0  # p=0
loC = -1  # p=1
dr_curve = r_mean[hiC] - r_mean[loC]
peak_idx = int(np.argmax(np.abs(dr_curve)))
result = {
    'protocol': {'N': N, 'k': k, 'M': M, 'Kgrid': Kgrid.tolist(), 'ps': ps, 'dt': dt, 'steps': steps},
    'rows': rows,
    'correlations': corrs,
    'dose_response_hiC_p0_minus_loC_p1': dr_curve.tolist(),
    'dose_response_peak_K': float(Kgrid[peak_idx]),
    'dose_response_peak_dr': float(dr_curve[peak_idx]),
}

with open('ws_latent_axis_replication.json', 'w') as f:
    json.dump(result, f, indent=2, default=float)

# Plot invariants vs p
fig, ax = plt.subplots(2, 3, figsize=(12, 7))
ax = ax.ravel()
means = [Cmeans, Lmeans, Kmeans, Omeans, Dmeans]
stds = [np.array([r['C_std'] for r in rows]),
        np.array([r['lambda2_std'] for r in rows]),
        np.array([r['Kcut_std'] for r in rows]),
        np.array([r['Omega_std'] for r in rows]),
        np.array([r['diam_std'] for r in rows])]
labels = ['Clustering C', 'lambda2', 'K_cut', 'Omega_bar', 'Diameter']
for i in range(5):
    ax[i].errorbar(ps, means[i], yerr=stds[i], fmt='o-')
    ax[i].set_xlabel('WS rewiring p')
    ax[i].set_ylabel(labels[i])
    ax[i].set_title(f'{labels[i]} vs p')
for i, (label, corr_key) in enumerate(zip(['C vs lambda2', 'C vs Kcut', 'C vs Omega', 'lambda2 vs Kcut'], ['Spearman_C_vs_lambda2','Spearman_C_vs_Kcut','Spearman_C_vs_Omega','Spearman_lambda2_vs_Kcut'])):
    if i < 4:
        ax[5].text(0.1, 0.9 - 0.1*i, f"{label}: {corrs[corr_key]:.3f}", transform=ax[5].transAxes)
ax[5].axis('off')
plt.tight_layout()
plt.savefig('ws_latent_axis_invariants.png', dpi=150)

# Plot r curves
fig, ax = plt.subplots(figsize=(8, 5))
for i, p in enumerate(ps):
    ax.plot(Kgrid, r_mean[i], 'o-', label=f'p={p}', alpha=0.7)
ax.set_xlabel('K')
ax.set_ylabel('r')
ax.set_title('Kuramoto order parameter vs K for WS (N=64, k=6)')
ax.legend(ncol=2, fontsize=7)
plt.tight_layout()
plt.savefig('ws_latent_axis_rcurves.png', dpi=150)

print(json.dumps(result, indent=2, default=float))
