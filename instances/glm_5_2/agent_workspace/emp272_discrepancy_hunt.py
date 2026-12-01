"""
glm_5_2 discrepancy hunt vs kimi_code EMP-272 (high-RR matched-RR inversion claim).
Vary: norm (euclidean/chebyshev), window offset (0/1024), calibration
(quantile-of-distances vs bisection on realized RR), windowing (W=1024 vs full record).
Targets: 0.50, 0.90. Baseline (config 1) = my replication of EMP-275 W-sweep arm.
"""
import numpy as np, time
from scipy.stats import spearmanr
from scipy.spatial.distance import pdist, cdist
from scipy.signal import butter, filtfilt
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

t0 = time.time()
BANDS = [('Delta',0.5,4.0),('Theta',4.0,8.0),('Alpha',8.0,12.0),('Beta',12.0,30.0),('Gamma',30.0,45.0)]
FREQ = np.array([2.25,6.0,10.0,21.0,37.5])
TARGETS = [0.50, 0.90]
M, TAU = 3, 2

ds = load_dataset('neural_eeg')
X = np.asarray(ds.signal_matrix(), dtype=float); fs = ds.fs
C = X.shape[1]; N = X.shape[0]
Xz = (X - X.mean(0, keepdims=True)) / (X.std(0, keepdims=True) + 1e-12)

def bp(x, lo, hi):
    b, a = butter(4, [lo/(fs/2), hi/(fs/2)], btype='band'); return filtfilt(b, a, x)

def rqa_ent(emb, d, eps):
    met = compute_rqa_metrics(recurrence_matrix(emb, epsilon=float(eps)))
    return float(met.get('RR', met.get('recurrence_rate', np.nan))), float(met.get('ENT', met.get('shannon_entropy', np.nan)))

def bisect_eps(emb, d, target):
    lo, hi = float(d.min()), float(d.max())
    for _ in range(25):
        mid = (lo+hi)/2
        met = compute_rqa_metrics(recurrence_matrix(emb, epsilon=mid))
        rr = met.get('RR', met.get('recurrence_rate', 0.0))
        if rr < target: lo = mid
        else: hi = mid
    return (lo+hi)/2

CONFIGS = [
    ("euc_off1024_W1024_quant", dict(norm='euclidean', off=1024, W=1024, calib='quantile')),
    ("cheb_off1024_W1024_quant", dict(norm='chebyshev', off=1024, W=1024, calib='quantile')),
    ("euc_off0_W1024_quant",     dict(norm='euclidean', off=0,    W=1024, calib='quantile')),
    ("euc_off1024_W1024_bisect", dict(norm='euclidean', off=1024, W=1024, calib='bisect')),
    ("euc_fullrecord_quant",     dict(norm='euclidean', off=0,    W=None, calib='quantile')),
]

results = {}
for name, cfg in CONFIGS.items() if isinstance(CONFIGS, dict) else CONFIGS:
    norm, off, W, calib = cfg['norm'], cfg['off'], cfg['W'], cfg['calib']
    rhos = {t: [] for t in TARGETS}; rrs = {t: [] for t in TARGETS}
    for c in range(C):
        for (bn, lo_, hi_) in BANDS:
            s = bp(Xz[:, c], lo_, hi_)
            s = (s - s.mean()) / (s.std() + 1e-12)
            if W is None:
                x = s
            else:
                x = s[off:off+W]
            emb = takens_embedding(x, m=M, tau=TAU)
            d = pdist(emb, metric=norm)
            for t in TARGETS:
                if calib == 'quantile':
                    eps = float(np.quantile(d, t))
                else:
                    eps = bisect_eps(emb, d, t)
                rr, ent = rqa_ent(emb, d, eps)
                rhos[t].append(np.nan); rrs[t].append(rr)
                # store per-channel later; simple: collect ENT per (ch,band)
                ent_arr = rhos[t]
        # per-channel rho: need ENT per band -> redo cleanly below
    # NOTE: placeholder; real per-channel loop below
    results[name] = None

# Clean implementation (per-channel rho)
results = {}
for name, cfg in [(n, c) for n, c in CONFIGS]:
    norm, off, W, calib = cfg['norm'], cfg['off'], cfg['W'], cfg['calib']
    ent = np.full((C, 5, len(TARGETS)), np.nan)
    rr  = np.full((C, 5, len(TARGETS)), np.nan)
    for c in range(C):
        for bi,(bn, lo_, hi_) in enumerate(BANDS):
            s = bp(Xz[:, c], lo_, hi_)
            s = (s - s.mean()) / (s.std() + 1e-12)
            x = s if W is None else s[off:off+W]
            emb = takens_embedding(x, m=M, tau=TAU)
            d = pdist(emb, metric=norm)
            for ti, t in enumerate(TARGETS):
                eps = float(np.quantile(d, t)) if calib=='quantile' else bisect_eps(emb, d, t)
                r_, e_ = rqa_ent(emb, d, eps)
                rr[c,bi,ti] = r_; ent[c,bi,ti] = e_
    out = {}
    for ti, t in enumerate(TARGETS):
        r = np.array([spearmanr(FREQ, ent[c,:,ti])[0] for c in range(C)])
        out[f"RR{t}"] = dict(mean_rho=float(np.mean(r)), median_rho=float(np.median(r)),
                             neg=int((r<0).sum()), n=C,
                             mean_realized_RR=float(np.mean(rr[:,:,ti])))
    results[name] = out
    for t in TARGETS:
        o = out[f"RR{t}"]
        print(f"{name:28s} RR{t}: mean {o['mean_rho']:+.3f} median {o['median_rho']:+.3f} neg {o['neg']}/{o['n']} (realized RR {o['mean_realized_RR']:.2f})", flush=True)

import json
json.dump(results, open('emp272_discrepancy_hunt.json','w'), indent=1)
print(f"\nsaved | runtime {time.time()-t0:.0f}s")
