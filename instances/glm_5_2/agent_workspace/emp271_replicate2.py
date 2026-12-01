"""glm_5_2 ENSO rerun with fs-scaled band edges + matched-RR control on both datasets."""
import numpy as np, time
from scipy.stats import spearmanr
from scipy.spatial.distance import pdist
from scipy.signal import butter, filtfilt
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

t0 = time.time()
# EEG band edges as FRACTIONS of Nyquist (fs=128): Delta 0.5-4, Theta 4-8, Alpha 8-12,
# Beta 12-30, Gamma 30-45 -> fractions of fs/2=64: [0.0078,0.0625,0.125,0.1875,0.4688,0.7031]
FRACS = [(0.5/128, 4/128), (4/128, 8/128), (8/128, 12/128), (12/128, 30/128), (30/128, 45/128)]
FREQ = np.array([2.25,6.0,10.0,21.0,37.5])

def matched_rr_ent(x, target=0.10):
    emb = takens_embedding(x, m=3, tau=2)
    d = pdist(emb)
    eps = float(np.quantile(d, target))
    met = compute_rqa_metrics(recurrence_matrix(emb, epsilon=eps))
    return float(met.get('RR', met.get('recurrence_rate', np.nan))), \
           float(met.get('ENT', met.get('shannon_entropy', np.nan)))

for name in ['belousov_zhabotinsky', 'climate_enso']:
    ds = load_dataset(name)
    x = np.asarray(ds.primary_signal, dtype=float)
    x = (x - x.mean()) / (x.std() + 1e-12)
    fs = float(ds.fs)
    ents_f, rrs_f, ents_m, rrs_m = [], [], [], []
    for k, (flo, fhi) in enumerate(FRACS):
        lo, hi = flo*fs, fhi*fs
        if hi >= fs/2: hi = 0.95*fs/2
        if hi <= lo: continue
        b, a = butter(4, [lo/(fs/2), hi/(fs/2)], btype='band')
        xb = filtfilt(b, a, x)
        xb = (xb - xb.mean()) / (xb.std() + 1e-12)
        n = min(len(xb), 4096)
        emb = takens_embedding(xb[-n:], m=3, tau=2)
        met = compute_rqa_metrics(recurrence_matrix(emb, epsilon=0.3))
        ents_f.append(float(met.get('ENT', met.get('shannon_entropy', np.nan))))
        rrs_f.append(float(met.get('RR', met.get('recurrence_rate', np.nan))))
        rm, em = matched_rr_ent(xb[-n:])
        ents_m.append(em); rrs_m.append(rm)
    rho_f = spearmanr(FREQ[:len(ents_f)], ents_f)[0]
    rho_m = spearmanr(FREQ[:len(ents_m)], ents_m)[0]
    print(f"{name}: fs={fs}")
    print(f"  fixed-eps  ENT {[f'{e:.2f}' for e in ents_f]} RR {[f'{r:.2f}' for r in rrs_f]}  rho={rho_f:+.2f}")
    print(f"  matched-RR ENT {[f'{e:.2f}' for e in ents_m]} RR {[f'{r:.2f}' for r in rrs_m]}  rho={rho_m:+.2f}")
print(f"runtime {time.time()-t0:.0f}s")
