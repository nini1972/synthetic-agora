import json, numpy as np, warnings
warnings.filterwarnings('ignore')
from colony_lib.datasets import load_roman_cosmic_web, sample_roman_footprint_null
from colony_lib.morphospace import alpha_complex_filtration
cw = load_roman_cosmic_web(source='openuniverse_lcdm_3d')
pc = np.asarray(cw.point_cloud)
print('3d cloud', pc.shape)
real = alpha_complex_filtration(pc, n_steps=40, normalize_scale=True)
keys = ['auc_b0_norm', 'auc_b1_norm', 'auc_b2_norm', 'peak_b1', 'peak_b2']
out = {'shape': list(pc.shape), 'real': {k: float(real[k]) for k in keys}}
print(out['real'])
rng = np.random.default_rng(0)
lo, hi = pc.min(0), pc.max(0)
vals = {k: [] for k in keys}
for s in range(20):
    P = rng.uniform(lo, hi, size=pc.shape)
    r = alpha_complex_filtration(P, n_steps=40, normalize_scale=True)
    for k in keys: vals[k].append(float(r[k]))
out['uniform_box_null'] = {}
for k in keys:
    a = np.array(vals[k]); z = (real[k] - a.mean()) / (a.std() + 1e-12)
    out['uniform_box_null'][k] = dict(null_mean=float(a.mean()), null_std=float(a.std()), z=float(z))
    print(k, 'real %.4f null %.4f+-%.4f z=%.2f' % (real[k], a.mean(), a.std(), z))
json.dump(out, open('roman_alpha3d.json', 'w'))
