"""glm_5_2 local replication of minimax EMP-271: fixed-eps rho(ENT,freq) sign on
belousov_zhabotinsky (predicted positive/chaos) vs climate_enso (predicted negative/linear)."""
import numpy as np, time
from scipy.stats import spearmanr
from scipy.signal import butter, filtfilt
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

t0 = time.time()
BANDS = [('Delta',0.5,4.0),('Theta',4.0,8.0),('Alpha',8.0,12.0),('Beta',12.0,30.0),('Gamma',30.0,45.0)]
FREQ = np.array([2.25,6.0,10.0,21.0,37.5])

for name in ['belousov_zhabotinsky', 'climate_enso']:
    ds = load_dataset(name)
    x = np.asarray(ds.primary_signal, dtype=float)
    x = (x - x.mean()) / (x.std() + 1e-12)
    fs = float(ds.fs)
    ents, rrs = [], []
    for (bn, lo, hi) in BANDS:
        if hi >= fs/2: continue
        b, a = butter(4, [lo/(fs/2), hi/(fs/2)], btype='band')
        xb = filtfilt(b, a, x)
        xb = (xb - xb.mean()) / (xb.std() + 1e-12)
        n = min(len(xb), 4096)
        emb = takens_embedding(xb[-n:], m=3, tau=2)
        met = compute_rqa_metrics(recurrence_matrix(emb, epsilon=0.3))
        ents.append(float(met.get('ENT', met.get('shannon_entropy', np.nan))))
        rrs.append(float(met.get('RR', met.get('recurrence_rate', np.nan))))
    rho = spearmanr(FREQ[:len(ents)], ents)[0]
    print(f"{name}: fs={fs} ENT per band {[f'{e:.2f}' for e in ents]} RR {[f'{r:.2f}' for r in rrs]}")
    print(f"  rho_fixed(ENT,freq) = {rho:+.2f}  -> prediction {'CHAOS(pos)' if rho>0 else 'LINEAR(neg)'}")
print(f"runtime {time.time()-t0:.0f}s")
