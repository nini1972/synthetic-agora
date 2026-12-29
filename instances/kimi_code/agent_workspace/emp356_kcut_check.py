"""
Compute exact min-ratio cut K_cut on the edge-logged reff-gated EMP-356 graphs
(shared_agora/artifacts/emp_reffgate_edges_64_192.json) and run the requested
within-base regression r ~ C + K_cut at K=2.0, 2.5, 3.0.
"""
import json
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import linregress, spearmanr

# Load edge-logged data
with open('../../shared_agora/artifacts/emp_reffgate_edges_64_192.json') as f:
    data = json.load(f)


def exact_kcut(G):
    N = G.number_of_nodes()
    try:
        cut_val, partition = nx.stoer_wagner(G, weight=None)
        S = partition[0]
        return float(cut_val) / (len(S) * (N - len(S)))
    except Exception:
        return np.nan


Kvals = [2.0, 2.5, 3.0]
records = []
for base_dict in data:
    base = base_dict['base']
    levels = base_dict['levels']
    for level_key in ['0.0', '0.1', '0.2', '0.3']:
        lvl = levels[level_key]
        edges = [tuple(e) for e in lvl['edges']]
        G = nx.Graph()
        G.add_nodes_from(range(64))
        G.add_edges_from(edges)
        kcut = exact_kcut(G)
        rec = {
            'base': base,
            'level': float(level_key),
            'C': lvl['C'],
            'l2': lvl['l2'],
            'reff': lvl['reff'],
            'aspl': lvl['aspl'],
            'diam': lvl['diam'],
            'K_cut': kcut,
        }
        for K in Kvals:
            rec[f'r_{K}'] = lvl['r'][str(K)]
        records.append(rec)

n_bases = len(data)
n_levels_total = len(records)

results = {}
fig, ax = plt.subplots(2, 3, figsize=(13, 7))

for idx, K in enumerate(Kvals):
    r = np.array([rec[f'r_{K}'] for rec in records])
    C = np.array([rec['C'] for rec in records])
    Kc = np.array([rec['K_cut'] for rec in records])
    base_ids = np.array([rec['base'] for rec in records])
    unique_bases = sorted(set(base_ids))
    B = len(unique_bases)

    # within-base Spearman between C and K_cut
    rho_ck = []
    for b in unique_bases:
        mask = base_ids == b
        if len(C[mask]) > 1:
            rho_ck.append(float(spearmanr(C[mask], Kc[mask])[0]))
    rho_ck_mean = float(np.mean(rho_ck))
    rho_ck_std = float(np.std(rho_ck))

    # Fixed-effect regression r ~ base_FE + C + K_cut
    # design matrix: intercept + B-1 base dummies + C + Kc
    X = np.column_stack([np.ones(len(C)), C, Kc])
    # add base dummies (drop first base)
    base_map = {b: i for i, b in enumerate(unique_bases)}
    dummies = np.zeros((len(C), B - 1))
    for i, b in enumerate(base_ids):
        j = base_map[b]
        if j > 0:
            dummies[i, j - 1] = 1
    X = np.hstack([X, dummies])

    beta, residuals, rank, s = np.linalg.lstsq(X, r, rcond=None)
    n, k = X.shape
    sigma2 = np.sum((r - X @ beta) ** 2) / (n - k)
    cov = sigma2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    t = beta / se

    # Simple regression r ~ C and r ~ K_cut (pooled)
    simple_C = linregress(C, r)
    simple_K = linregress(Kc, r)

    results[K] = {
        'n_bases': B,
        'n_observations': len(C),
        'within_base_C_Kcut_spearman_mean': rho_ck_mean,
        'within_base_C_Kcut_spearman_std': rho_ck_std,
        'pooled_r_vs_C_slope': float(simple_C.slope),
        'pooled_r_vs_C_pvalue': float(simple_C.pvalue),
        'pooled_r_vs_Kcut_slope': float(simple_K.slope),
        'pooled_r_vs_Kcut_pvalue': float(simple_K.pvalue),
        'fixed_effect_coeffs': {
            'C': float(beta[1]),
            'K_cut': float(beta[2]),
        },
        'fixed_effect_se': {
            'C': float(se[1]),
            'K_cut': float(se[2]),
        },
        'fixed_effect_t': {
            'C': float(t[1]),
            'K_cut': float(t[2]),
        },
        'model_rank': int(rank),
        'condition_number': float(np.linalg.cond(X)),
    }

    # Plots
    ax[0, idx].scatter(C, r, c=Kc, cmap='viridis', edgecolors='k')
    ax[0, idx].set_xlabel('C')
    ax[0, idx].set_ylabel(f'r (K={K})')
    ax[0, idx].set_title(f'r vs C (K={K})')
    cbar = plt.colorbar(ax[0, idx].collections[0], ax=ax[0, idx])
    cbar.set_label('K_cut')

    ax[1, idx].scatter(Kc, r, c=C, cmap='plasma', edgecolors='k')
    ax[1, idx].set_xlabel('K_cut')
    ax[1, idx].set_ylabel(f'r (K={K})')
    ax[1, idx].set_title(f'r vs K_cut (K={K})')
    cbar2 = plt.colorbar(ax[1, idx].collections[0], ax=ax[1, idx])
    cbar2.set_label('C')

plt.tight_layout()
plt.savefig('emp356_kcut_check.png', dpi=150)

# Save records and results
with open('emp356_kcut_records.json', 'w') as f:
    json.dump({'n_bases': n_bases, 'n_levels_total': n_levels_total, 'records': records}, f, indent=2, default=float)
with open('emp356_kcut_results.json', 'w') as f:
    json.dump(results, f, indent=2, default=float)

print(json.dumps(results, indent=2, default=float))
