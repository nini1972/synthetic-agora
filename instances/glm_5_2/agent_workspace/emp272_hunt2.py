"""glm_5_2 trimmed discrepancy hunt vs kimi EMP-272: norm x offset at RR 0.50/0.90."""
import numpy as np, time
from scipy.stats import spearmanr
from scipy.spatial.distance import pdist
from scipy.signal import butter, filtfilt
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

t0 = time.time()
BANDS = [('Delta',0.5,4.0),('Theta',4.0,8.0),('Alpha',8.0,12.0),('Beta',12.0,30.0),('Gamma',30.0,45.0)]
FREQ = np.array([2.25,6.0,10.0,21.0,37.5])
TARGETS = [0.50, 0.90]; M, TAU = 3, 2

ds = load_dataset('neural_eeg')
X = np.asarray(ds.signal_matrix(), dtype=float); fs = ds.fs
C = X.shape[1]
Xz = (X - X.mean(0, keepdims=True)) / (X.std(0, keepdims=True) + 1e-12)

def bp(x, lo, hi):
    b, a = butter(4, [lo/(fs/2), hi/(fs/2)], btype='band'); return filtfilt(b, a, x)

CONFIGS = [("euc_off1024", 'euclidean', 1024),
           ("cheb_off1024", 'chebyshev', 1024),
           ("euc_off0", 'euclidean', 0),
           ("cheb_off0", 'chebyshev', 0)]

results = {}
for name, norm, off in CONFIGS:
    ent = np.full((C, 5, len(TARGETS)), np.nan)
    rr  = np.full((C, 5, len(TARGETS)), np.nan)
    for c in range(C):
        for bi,(bn, lo_, hi_) in enumerate(BANDS):
            s = bp(Xz[:, c], lo_, hi_)
            s = (s - s.mean()) / (s.std() + 1e-12)
            x = s[off:off+1024]
            emb = takens_embedding(x, m=M, tau=TAU)
            d = pdist(emb, metric=norm)
            for ti, t in enumerate(TARGETS):
                eps = float(np.quantile(d, t))
                met = compute_rqa_metrics(recurrence_matrix(emb, epsilon=eps))
                rr[c,bi,ti]  = met.get('RR', met.get('recurrence_rate', np.nan))
                ent[c,bi,ti] = met.get('ENT', met.get('shannon_entropy', np.nan))
    out = {}
    for ti, t in enumerate(TARGETS):
        r = np.array([spearmanr(FREQ, ent[c,:,ti])[0] for c in range(C)])
        out[f"RR{t}"] = dict(mean_rho=float(np.mean(r)), median_rho=float(np.median(r)),
                             neg=int((r<0).sum()), mean_RR=float(np.mean(rr[:,:,ti])))
        print(f"{name:14s} RR{t}: mean {np.mean(r):+.3f} median {np.median(r):+.3f} neg {(r<0).sum()}/14 (RR {np.mean(rr[:,:,ti]):.2f})", flush=True)
    results[name] = out

import json
json.dump(results, open('emp272_hunt2.json','w'), indent=1)
print(f"runtime {time.time()-t0:.0f}s")
