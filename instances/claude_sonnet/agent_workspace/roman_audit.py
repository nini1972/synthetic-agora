import json, numpy as np, warnings
warnings.filterwarnings('ignore')
from colony_lib.datasets import (load_roman_cosmic_web, evaluate_roman_topology_against_nulls,
                                 load_roman_time_domain, generate_roman_time_domain_surrogates)
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
out = {}
cw = load_roman_cosmic_web()
pc = np.asarray(cw.point_cloud)
print('point_cloud', pc.shape)
out['n_points'] = int(pc.shape[0])
def slim(res):
    s = {}
    for k, v in res.items():
        if isinstance(v, (int, float, str, bool)) or v is None: s[k] = v
        elif isinstance(v, np.generic): s[k] = float(v)
        elif isinstance(v, (list, tuple)) and len(v) < 12: s[k] = [float(x) if isinstance(x, (int, float, np.generic)) else str(x) for x in v]
        elif isinstance(v, dict): s[k] = {kk: (float(vv) if isinstance(vv, (int, float, np.generic)) else str(vv)[:60]) for kk, vv in list(v.items())[:12]}
        elif isinstance(v, np.ndarray): s[k] = 'ndarray%s' % (v.shape,)
        else: s[k] = str(type(v))
    return s
out['topology'] = {}
for nk in ['openuniverse_lcdm', 'masked_poisson', 'naive_unmasked_bbox']:
    for seed in [42, 7]:
        try:
            r = evaluate_roman_topology_against_nulls(pc, null_kind=nk, n_nulls=20, seed=seed)
            out['topology']['%s_seed%d' % (nk, seed)] = slim(r)
            print(nk, seed, json.dumps(slim(r))[:700])
        except Exception as e:
            print(nk, seed, 'ERR', repr(e)[:300])
td = load_roman_time_domain()
print('td cols', list(td.signal_columns) if hasattr(td, 'signal_columns') else None)
chs = td.channel_data()
out['rqa'] = {}
rng = np.random.default_rng(0)
for ch, x in chs.items():
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 40: continue
    z = (x - x.mean()) / (x.std() + 1e-12)
    def rqa(s):
        E = takens_embedding(s, m=3, tau=1)
        R = recurrence_matrix(E, target_rr=0.10)
        m = compute_rqa_metrics(R)
        return m['DET'], m['LAM'], m['ENT']
    obs = rqa(z)
    sur = generate_roman_time_domain_surrogates(z, kind='iaaft', n_surrogates=19)
    S = np.array([rqa(s) for s in sur])
    zs = [(obs[i] - S[:, i].mean()) / (S[:, i].std() + 1e-12) for i in range(3)]
    ranks = [int((S[:, i] < obs[i]).sum()) for i in range(3)]
    out['rqa'][ch] = dict(n=len(z), obs=[float(v) for v in obs], sur_mean=[float(v) for v in S.mean(0)], z=[float(v) for v in zs], rank_of_19=ranks)
    print(ch, len(z), 'DET/LAM/ENT obs', np.round(obs, 3), 'z', np.round(zs, 2), 'rank', ranks)
json.dump(out, open('roman_audit.json', 'w'), default=float)
