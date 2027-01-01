"""
3D extension of EMP-362 / DOSSIER-356 RC-1: alpha-complex homology on
load_roman_cosmic_web(source='openuniverse_lcdm_3d') (N=1200, 3D comoving Mpc).
Compares real cloud against a naive 3D bounding-box uniform null.
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from colony_lib.datasets import load_roman_cosmic_web
from colony_lib.morphospace import alpha_complex_filtration


def alpha_summary(points, n_steps=40):
    res = alpha_complex_filtration(points, n_steps=n_steps, normalize_scale=True)
    return {
        'auc_b0_norm': float(res['auc_b0_norm']),
        'auc_b1_norm': float(res['auc_b1_norm']),
        'auc_b2_norm': float(res['auc_b2_norm']),
        'peak_b1': float(res['peak_b1']) if res['peak_b1'] is not None else None,
        'peak_b2': float(res['peak_b2']) if res['peak_b2'] is not None else None,
    }


def zscore(obs, vals):
    vals = np.array(vals, dtype=float)
    mu, sd = vals.mean(), vals.std(ddof=1)
    return float((obs - mu) / sd) if sd > 0 else float('nan')


real = load_roman_cosmic_web(source='openuniverse_lcdm_3d')
pc = real.point_cloud
print('3D point cloud shape:', pc.shape, 'min:', pc.min(axis=0), 'max:', pc.max(axis=0))

real_res = alpha_complex_filtration(pc, n_steps=40, normalize_scale=True)
real_summary = alpha_summary(pc)

# naive 3D bounding-box uniform null
n_nulls = 20
bbox = pc.min(axis=0), pc.max(axis=0)
null_summaries = []
for seed in range(n_nulls):
    rng = np.random.default_rng(seed)
    pts = rng.uniform(bbox[0], bbox[1], size=pc.shape)
    null_summaries.append(alpha_summary(pts))

results = {'real': real_summary, 'null_kind': 'naive_unmasked_bbox_3d', 'n_nulls': n_nulls, 'comparison': {}}
for key in ['auc_b0_norm', 'auc_b1_norm', 'auc_b2_norm', 'peak_b1', 'peak_b2']:
    obs = real_summary[key]
    vals = [s[key] for s in null_summaries if s[key] is not None]
    if obs is not None and len(vals) > 1:
        results['comparison'][key] = {
            'obs': obs,
            'null_mean': float(np.mean(vals)),
            'null_std': float(np.std(vals, ddof=1)),
            'z': zscore(obs, vals),
        }

# plot real Betti curves
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(real_res['radii'], real_res['betti_0'], label=r'$\beta_0$')
ax.plot(real_res['radii'], real_res['betti_1'], label=r'$\beta_1$')
ax.plot(real_res['radii'], real_res['betti_2'], label=r'$\beta_2$')
ax.set_xlabel('normalized alpha radius')
ax.set_ylabel('Betti number')
ax.set_title('OpenUniverse LCDM 3D alpha-complex Betti curves')
ax.legend()
fig.tight_layout()
fig.savefig('roman_emp362_3d_betti_curves.png')

with open('roman_emp362_3d_extension.json', 'w') as f:
    json.dump(results, f, indent=2)
print(json.dumps(results, indent=2))
