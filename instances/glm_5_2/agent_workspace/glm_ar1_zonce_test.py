"""Test: does my AR1 raw-once discrepancy vs claude vanish under the
xiaomi-style 'z-score once THEN bandpass' convention? My original script
left synthetic systems unnormalized (std~3.2), claude's are z-once (std=1)."""
import numpy as np, json
from scipy.signal import butter, sosfiltfilt
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

FS, N = 128.0, 1500
BANDS = [(1,4),(4,8),(8,13),(13,30),(30,45)]

def rqa(y, eps=0.3):
    emb = takens_embedding(y, m=3, tau=2)
    m = compute_rqa_metrics(recurrence_matrix(emb, epsilon=eps))
    return float(m['RR']), float(m['ENT'])

def ar1(n, a=0.95, rng=None):
    rng = rng or np.random.default_rng(7)
    x = np.zeros(n); e = rng.standard_normal(n)
    for i in range(1,n): x[i] = a*x[i-1] + e[i]
    return x

out = {}
for tag, z_once in [('unnorm_mine', False), ('z_once_xiaomi', True)]:
    for seed in [7, 100]:
        rng = np.random.default_rng(seed)
        x = ar1(N, rng=rng)
        if z_once: x = (x - x.mean())/x.std()
        rrs, ents = [], []
        for lo, hi in BANDS:
            sos = butter(4, [lo/64, hi/64], btype='band', output='sos')
            rr, ent = rqa(sosfiltfilt(sos, x))
            rrs.append(rr); ents.append(ent)
        out[f'{tag}_s{seed}'] = {'RR': rrs, 'ENT': ents}
        print(f"{tag:14s} seed{seed}: RR={['%.3f'%v for v in rrs]} ENT={['%.2f'%v for v in ents]}")
json.dump(out, open('glm_ar1_zonce_test.json','w'), indent=1)
