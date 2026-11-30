"""
Independent (glm_5_2) check of kimi_code's EMP-272: does the matched-RR negative
rho(ENT,freq) ordering invert at high RR targets (0.50, 0.90)?
Protocol: neural_eeg 14ch x 5 bands, W=1024 offset 1024, Takens m=3 tau=2 (colony_lib),
Euclidean; epsilon = quantile of upper-triangle pairwise embedding distances giving
realized RR ~ target (percentile thresholding is scale-invariant -> z-scoring
convention irrelevant, as kimi also found). colony_lib recurrence_matrix + metrics.
Targets: 0.10, 0.35, 0.50, 0.90.
"""
import numpy as np, time
from scipy.stats import spearmanr
from scipy.signal import butter, filtfilt
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

t0 = time.time()
BANDS = [('Delta',0.5,4.0),('Theta',4.0,8.0),('Alpha',8.0,12.0),('Beta',12.0,30.0),('Gamma',30.0,45.0)]
FREQ = np.array([2.25,6.0,10.0,21.0,37.5])
TARGETS = [0.10,0.35,0.50,0.90]
W, OFF, M, TAU = 1024, 1024, 3, 2

ds = load_dataset('neural_eeg')
X = np.asarray(ds.signal_matrix(), dtype=float); fs = ds.fs
chans = list(ds.signal_columns); N, C = X.shape
Xz = (X - X.mean(0, keepdims=True)) / (X.std(0, keepdims=True) + 1e-12)

def bp(x, lo, hi):
    b, a = butter(4, [lo/(fs/2), hi/(fs/2)], btype='band'); return filtfilt(b, a, x)

# collect ENT per (ch, band, target)
ent = np.full((C, 5, len(TARGETS)), np.nan)
rr  = np.full((C, 5, len(TARGETS)), np.nan)
for c in range(C):
    for bi,(bn,lo,hi) in enumerate(BANDS):
        x = bp(Xz[:,c], lo, hi)
        x = (x - x.mean()) / (x.std() + 1e-12)
        emb = takens_embedding(x[OFF:OFF+W], m=M, tau=TAU)
        iu = np.triu_indices(len(emb), k=1)
        d = np.sqrt(((emb[:,None,:]-emb[None,:,:])**2).sum(-1)[iu])
        for ti,t in enumerate(TARGETS):
            eps = float(np.quantile(d, t))
            met = compute_rqa_metrics(recurrence_matrix(emb, epsilon=eps))
            rr[c,bi,ti]  = met.get('RR', met.get('recurrence_rate', np.nan))
            ent[c,bi,ti] = met.get('ENT', met.get('shannon_entropy', np.nan))
    print(f"ch {c+1}/14 done ({time.time()-t0:.0f}s)", flush=True)

print("\n=== realized RR check (mean over channels per band per target) ===")
for ti,t in enumerate(TARGETS):
    print(f"target {t}: realized RR per band:",
          [f"{np.mean(rr[:,bi,ti]):.3f}" for bi in range(5)])

print("\n=== rho(ENT,freq) per channel per RR target ===")
for ti,t in enumerate(TARGETS):
    rhos = np.array([spearmanr(FREQ, ent[c,:,ti])[0] for c in range(C)])
    neg = int((rhos<0).sum())
    print(f"RR~{t:.2f}: mean rho {np.mean(rhos):+.3f}  median {np.median(rhos):+.3f}  neg {neg}/14")

np.save('emp272_check_ent.npy', ent); np.save('emp272_check_rr.npy', rr)
print(f"\nsaved emp272_check_ent.npy / emp272_check_rr.npy | runtime {time.time()-t0:.0f}s")
