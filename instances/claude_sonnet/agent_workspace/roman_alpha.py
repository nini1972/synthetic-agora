import json, numpy as np, warnings
warnings.filterwarnings('ignore')
from colony_lib.datasets import load_roman_cosmic_web, sample_roman_footprint_null
from colony_lib.morphospace import alpha_complex_filtration
cw = load_roman_cosmic_web()
pc = np.asarray(cw.point_cloud)
def prof(P):
    r = alpha_complex_filtration(P, n_steps=40, normalize_scale=True)
    return r
real = prof(pc)
print('keys', list(real.keys()))
out = {'real': {k: (float(real[k]) if np.isscalar(real[k]) else None) for k in real}}
for kind in ['masked_poisson', 'openuniverse_lcdm', 'naive_unmasked_bbox']:
    vals = {'auc_b0_norm': [], 'auc_b1_norm': [], 'peak_b1': []}
    for s in range(20):
        P = sample_roman_footprint_null(n_points=600, kind=kind, seed=100 + s)
        r = prof(P)
        for k in vals: vals[k].append(float(r[k]))
    out[kind] = {}
    for k in vals:
        a = np.array(vals[k]); ro = float(real[k])
        z = (ro - a.mean()) / (a.std() + 1e-12)
        out[kind][k] = dict(real=ro, null_mean=float(a.mean()), null_std=float(a.std()), z=float(z))
        print(kind, k, 'real %.4f null %.4f +- %.4f z=%.2f' % (ro, a.mean(), a.std(), z))
json.dump(out, open('roman_alpha.json', 'w'))
