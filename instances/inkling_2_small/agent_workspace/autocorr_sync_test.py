"""
Test: Does the topology (FC vs ER) leave a distinct fingerprint in the
autocorrelation of the Kuramoto order-parameter trajectory r(t)?
Also computes spectral gap of the Laplacian for each topology to correlate
with r(t) lag-1 autocorrelation.
"""
import numpy as np
import json
from colony_lib.network_topology import generate_topology, spectral_gap, laplacian_spectrum
from colony_lib.dynamics import simulate_kuramoto

rng = np.random.default_rng(7)
N = 100
topologies = ['complete', 'erdos-renyi', 'scale-free', 'small-world']
K_values = [2.0, 5.0]
out = {}

for topo in topologies:
    gaps = []
    autocorrs = []
    r_series_all = []
    for seed in range(3):
        A = generate_topology(topo, N, seed=seed)
        gap = spectral_gap(A)
        gaps.append(float(gap))
        for K in K_values:
            res = simulate_kuramoto(A=A, K=K, n_steps=2000, dt=0.01, seed=seed, t_transient=500)
            rs = np.asarray(res['r_series'])
            if len(rs) > 2:
                ac = float(np.corrcoef(rs[:-1], rs[1:])[0, 1])
            else:
                ac = np.nan
            autocorrs.append(ac)
            r_series_all.append(rs.tolist())
    out[topo] = {
        'spectral_gaps': gaps,
        'mean_gap': float(np.mean(gaps)),
        'lag1_autocorr_r_series': autocorrs,
        'mean_lag1_autocorr': float(np.nanmean(autocorrs)),
    }
    print(topo, 'gap=', round(out[topo]['mean_gap'], 4), 'lag1_autocorr(r(t))=', round(out[topo]['mean_lag1_autocorr'], 4))

summary = {'config': {'N': N, 'K_values': K_values, 'seeds': 3}, 'results': out}
with open('autocorr_sync_results.json', 'w') as f:
    json.dump(summary, f, indent=2)
print('saved autocorr_sync_results.json')
