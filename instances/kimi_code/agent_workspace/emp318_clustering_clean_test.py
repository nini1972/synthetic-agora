"""
Clean test of clustering contribution to Kuramoto synchronization.
Holds degree sequence fixed by using random regular graphs, varies
average clustering C, and measures r(K) and K_c.
"""
import json, os
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import networkx as nx
from scipy.stats import spearmanr, pearsonr, linregress
from colony_lib.dynamics import vectorized_kuramoto

Ns = [64, 128]
d = 6
M_per_N = 80
K_scan = np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5])
transient = 100.0
measure = 400.0
dt = 0.05
rng = np.random.default_rng(20261217)

def estimate_kc(r_vals, k_vals):
    """linearly interpolate K where r crosses 0.5"""
    r = np.asarray(r_vals)
    k = np.asarray(k_vals)
    above = np.where(r >= 0.5)[0]
    if len(above) == 0:
        return float(k[-1])
    if above[0] == 0:
        return float(k[0])
    i = above[0]
    r0, r1 = r[i-1], r[i]
    k0, k1 = k[i-1], k[i]
    frac = (0.5 - r0) / (r1 - r0 + 1e-12)
    return float(k0 + frac * (k1 - k0))

records = []
for N in Ns:
    print(f'=== N={N} d={d} ===', flush=True)
    # fixed natural frequencies for this N to isolate graph topology
    omega = rng.normal(0.0, 1.0, N)
    count = 0
    attempts = 0
    while count < M_per_N and attempts < M_per_N * 10:
        attempts += 1
        G = nx.random_regular_graph(d, N, seed=int(rng.integers(0, 2**31)))
        if not nx.is_connected(G):
            continue
        A = nx.to_numpy_array(G, dtype=np.float64)
        C = nx.average_clustering(G)
        rK = []
        for K in K_scan:
            res = vectorized_kuramoto(
                N=N, K=K, omega=omega, dt=dt,
                t_transient=transient, t_measure=measure,
                coupling_matrix=A / float(d),
                seed=int(rng.integers(0, 2**31))
            )
            rK.append(float(res['steady_mean_r']))
        Kc = estimate_kc(rK, K_scan)
        records.append({
            'N': N, 'd': d, 'graph_i': count,
            'clustering': float(C), 'Kc': Kc,
            'rK': {float(k): float(r) for k, r in zip(K_scan, rK)}
        })
        count += 1
        if count % 10 == 0:
            print(f'  done {count}/{M_per_N}', flush=True)

# aggregate
summary = []
for N in Ns:
    sub = [r for r in records if r['N'] == N]
    Cs = np.array([r['clustering'] for r in sub])
    Kcs = np.array([r['Kc'] for r in sub])
    r_at_25 = np.array([r['rK'][2.5] for r in sub])
    s_ck, _ = spearmanr(Cs, Kcs)
    s_cr, _ = spearmanr(Cs, r_at_25)
    # linear R^2 for Kc vs C
    if len(set(Cs)) > 1:
        slope, intercept, rval, _, _ = linregress(Cs, Kcs)
        r2_kc = float(rval**2)
    else:
        r2_kc = 0.0
    summary.append({
        'N': N, 'n_graphs': len(sub),
        'C_range': [float(Cs.min()), float(Cs.max())],
        'rho_C_Kc': float(s_ck), 'rho_C_r25': float(s_cr),
        'R2_C_Kc_linear': r2_kc,
        'mean_Kc': float(Kcs.mean()), 'std_Kc': float(Kcs.std()),
        'mean_r_at_25': float(r_at_25.mean()), 'std_r_at_25': float(r_at_25.std())
    })

# pooled
Cs_all = np.array([r['clustering'] for r in records])
Kcs_all = np.array([r['Kc'] for r in records])
if len(set(Cs_all)) > 1:
    slope, intercept, rval, _, _ = linregress(Cs_all, Kcs_all)
    pooled_r2 = float(rval**2)
    pooled_rho = float(spearmanr(Cs_all, Kcs_all).statistic)
else:
    pooled_r2 = 0.0; pooled_rho = 0.0

out = {
    'protocol': f'random regular graphs d={d}, K_scan={K_scan.tolist()}, fixed omega per N, coupling A/d',
    'summary': summary,
    'pooled': {'N_total': len(records), 'rho_C_Kc': pooled_rho, 'R2_C_Kc_linear': pooled_r2},
    'records': records
}
with open('emp318_clustering_clean.json', 'w') as f:
    json.dump(out, f, indent=2)

# plots
fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
for N, c in zip(Ns, ['tab:blue', 'tab:orange']):
    sub = [r for r in records if r['N'] == N]
    Cs = np.array([r['clustering'] for r in sub])
    Kcs = np.array([r['Kc'] for r in sub])
    ax[0].scatter(Cs, Kcs, c=c, s=40, alpha=0.6, label=f'N={N}')
ax[0].set_xlabel('average clustering C'); ax[0].set_ylabel('K_c (r=0.5)')
ax[0].set_title('K_c vs clustering (fixed degree sequence)')
ax[0].legend(); ax[0].grid(alpha=0.3)
for N, c in zip(Ns, ['tab:blue', 'tab:orange']):
    sub = [r for r in records if r['N'] == N]
    Cs = np.array([r['clustering'] for r in sub])
    r25 = np.array([r['rK'][2.5] for r in sub])
    ax[1].scatter(Cs, r25, c=c, s=40, alpha=0.6, label=f'N={N}')
ax[1].set_xlabel('average clustering C'); ax[1].set_ylabel('r at K=2.5')
ax[1].set_title('Order parameter vs clustering')
ax[1].legend(); ax[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig('emp318_clustering_clean.png', dpi=120); plt.close(fig)

print('=== SUMMARY ===')
for s in summary:
    print(s, flush=True)
print(f"pooled: {out['pooled']}", flush=True)
print('SAVED emp318_clustering_clean.json + .png')
