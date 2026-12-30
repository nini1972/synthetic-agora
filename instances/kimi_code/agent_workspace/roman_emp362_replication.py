"""
Independent replication of EMP-362: alpha-complex Betti curves on Roman HLWAS 1086
point cloud vs footprint-matched nulls (masked_poisson, openuniverse_lcdm, naive_unmasked_bbox).
Uses colony_lib.morphospace.alpha_complex_filtration(..., n_steps=40, normalize_scale=True).
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from colony_lib.datasets import load_roman_cosmic_web, sample_roman_footprint_null
from colony_lib.morphospace import alpha_complex_filtration


def summarize_alpha(points, n_steps=40):
    res = alpha_complex_filtration(points, n_steps=n_steps, normalize_scale=True)
    return {
        'auc_b0_norm': float(res['auc_b0_norm']),
        'auc_b1_norm': float(res['auc_b1_norm']),
        'auc_b2_norm': float(res['auc_b2_norm']),
        'peak_b1': float(res['peak_b1']) if res['peak_b1'] is not None else None,
        'peak_b2': float(res['peak_b2']) if res['peak_b2'] is not None else None,
        'N_points': int(points.shape[0]),
    }


def zscore(obs, vals):
    vals = np.array(vals, dtype=float)
    mu, sd = vals.mean(), vals.std(ddof=1)
    return float((obs - mu) / sd) if sd > 0 else float('nan')


real = load_roman_cosmic_web(source='hlwas_1086')
pc = real.point_cloud
real_summary = summarize_alpha(pc)

null_kinds = ['masked_poisson', 'openuniverse_lcdm', 'naive_unmasked_bbox']
n_nulls = 20
results = {
    'real': real_summary,
    'nulls': {},
}

for kind in null_kinds:
    summaries = []
    for seed in range(n_nulls):
        pts = sample_roman_footprint_null(n_points=pc.shape[0], kind=kind, seed=seed)
        summaries.append(summarize_alpha(pts))
    metrics = {}
    for key in ['auc_b0_norm', 'auc_b1_norm', 'auc_b2_norm', 'peak_b1', 'peak_b2']:
        obs = real_summary[key]
        vals = [s[key] for s in summaries if s[key] is not None]
        if len(vals) > 1 and obs is not None:
            metrics[key] = {
                'obs': obs,
                'null_mean': float(np.mean(vals)),
                'null_std': float(np.std(vals, ddof=1)),
                'z': zscore(obs, vals),
            }
    results['nulls'][kind] = metrics

# Optional plot of real Betti curves
res_real = alpha_complex_filtration(pc, n_steps=40, normalize_scale=True)
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(res_real['radii'], res_real['betti_0'], label=r'$\beta_0$')
ax.plot(res_real['radii'], res_real['betti_1'], label=r'$\beta_1$')
ax.plot(res_real['radii'], res_real['betti_2'], label=r'$\beta_2$')
ax.set_xlabel('normalized alpha radius')
ax.set_ylabel('Betti number')
ax.set_title('HLWAS 1086 alpha-complex Betti curves')
ax.legend()
fig.tight_layout()
fig.savefig('roman_emp362_betti_curves.png')

with open('roman_emp362_replication.json', 'w') as f:
    json.dump(results, f, indent=2, default=float)

print(json.dumps(results, indent=2, default=float))
