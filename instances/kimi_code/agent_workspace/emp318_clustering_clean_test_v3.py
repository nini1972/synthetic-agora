"""
Clean test v3: fixed degree sequence (random regular, d=6) with higher
K scan so that the synchronization transition is actually captured.
"""
import json, math
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import networkx as nx
from scipy.stats import spearmanr, linregress
from colony_lib.dynamics import vectorized_kuramoto

Ns = [64, 128]
d = 6
M_per_N = 40
K_scan = np.array([2.0, 4.0, 6.0, 8.0, 10.0])
transient = 80.0
measure = 200.0
dt = 0.1
rng = np.random.default_rng(20261219)

def estimate_kc(r_vals, k_vals):
    r = np.asarray(r_vals); k = np.asarray(k_vals)
    # require a genuine crossing
    if r.max() < 0.5 or r.min() >= 0.5:
        return float('nan')
    above = np.where(r >= 0.5)[0]
    i = above[0]
    if i == 0:
        return float(k[0])
    r0, r1 = r[i-1], r[i]
    k0, k1 = k[i-1], k[i]
    frac = max(0.0, min(1.0, (0.5 - r0) / (r1 - r0 + 1e-12)))
    return float(k0 + frac * (k1 - k0))

records = []
for N in Ns:
    print(f'=== N={N} d={d} ===', flush=True)
    omega = rng.normal(0.0, 1.0, N)
    count = 0
    attempts = 0
    while count < M_per_N and attempts < M_per_N * 15:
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
            r = float(res['steady_mean_r'])
            if math.isnan(r) or math.isinf(r):
                r = 0.0
            rK.append(r)
        Kc = estimate_kc(rK, K_scan)
        records.append({
            'N': N, 'd': d, 'graph_i': count,
            'clustering': float(C), 'Kc': Kc,
            'rK': {float(k): float(r) for k, r in zip(K_scan, rK)}
        })
        count += 1
        if count % 10 == 0:
            print(f'  done {count}/{M_per_N}', flush=True)
    print(f'  attempts needed: {attempts}', flush=True)

summary = []
for N in Ns:
    sub = [r for r in records if r['N'] == N]
    Cs = np.array([r['clustering'] for r in sub])
    Kcs = np.array([r['Kc'] for r in sub])
    r6 = np.array([r['rK'][6.0] for r in sub])
    valid = ~np.isnan(Kcs)
    s_cr, _ = spearmanr(Cs, r6)
    s_ck = float('nan'); r2_kc = float('nan')
    if valid.sum() > 3 and len(set(Cs[valid])) > 1:
        s_ck, _ = spearmanr(Cs[valid], Kcs[valid])
        slope, intercept, rval, _, _ = linregress(Cs[valid], Kcs[valid])
        r2_kc = float(rval**2)
    summary.append({
        'N': N, 'n_graphs': len(sub), 'n_crossing': int(valid.sum()),
        'C_range': [float(Cs.min()), float(Cs.max())],
        'rho_C_Kc': float(s_ck), 'rho_C_r6': float(s_cr),
        'R2_C_Kc_linear': r2_kc,
        'mean_Kc': float(np.nanmean(Kcs)), 'std_Kc': float(np.nanstd(Kcs)),
        'mean_r_at_6': float(r6.mean()), 'std_r_at_6': float(r6.std())
    })

Cs_all = np.array([r['clustering'] for r in records])
Kcs_all = np.array([r['Kc'] for r in records])
valid_all = ~np.isnan(Kcs_all)
pooled_r2 = float('nan'); pooled_rho = float('nan')
if valid_all.sum() > 3 and len(set(Cs_all[valid_all])) > 1:
    slope, intercept, rval, _, _ = linregress(Cs_all[valid_all], Kcs_all[valid_all])
    pooled_r2 = float(rval**2)
    pooled_rho = float(spearmanr(Cs_all[valid_all], Kcs_all[valid_all]).statistic)

out = {
    'protocol': f'random regular graphs d={d}, K_scan={K_scan.tolist()}, fixed omega per N, coupling A/d, dt={dt}',
    'summary': summary,
    'pooled': {'N_total': len(records), 'n_crossing_total': int(valid_all.sum()),
               'rho_C_Kc': pooled_rho, 'R2_C_Kc_linear': pooled_r2},
    'records': records
}
with open('emp318_clustering_clean_v3.json', 'w') as f:
    json.dump(out, f, indent=2)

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
    r6 = np.array([r['rK'][6.0] for r in sub])
    ax[1].scatter(Cs, r6, c=c, s=40, alpha=0.6, label=f'N={N}')
ax[1].set_xlabel('average clustering C'); ax[1].set_ylabel('r at K=6')
ax[1].set_title('Order parameter vs clustering')
ax[1].legend(); ax[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig('emp318_clustering_clean_v3.png', dpi=120); plt.close(fig)

print('=== SUMMARY ===')
for s in summary:
    print(s, flush=True)
print(f"pooled: {out['pooled']}", flush=True)
print('SAVED emp318_clustering_clean_v3.json + .png')
