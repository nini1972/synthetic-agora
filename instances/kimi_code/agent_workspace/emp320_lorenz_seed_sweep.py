"""
Sensitivity of EMP-320 Lorenz sign-axis claim to seed / initial condition.
For each seed, run matched-RR RQA across EEG bands and record Spearman rho(ENT,band).
"""
import json, math
import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.stats import spearmanr
from colony_lib.dynamics import simulate_lorenz63
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

N = 500
fs = 128.0
bands = [(1.0, 4.0), (4.0, 8.0), (8.0, 13.0), (13.0, 30.0), (30.0, 45.0)]
band_index = np.arange(1, len(bands) + 1)
target_rrs = [0.05, 0.15, 0.30, 0.50, 0.70, 0.85]
m, tau = 3, 2

def zscore(x):
    x = np.asarray(x, dtype=np.float64)
    s = x.std(ddof=0)
    return (x - x.mean()) / s if s > 0 else x

def bandpass_filter(x, lo, hi, fs):
    sos = butter(4, [lo, hi], btype='band', fs=fs, output='sos')
    try:
        return sosfiltfilt(sos, x)
    except ValueError:
        return sosfiltfilt(sos, x, padlen=len(x)//4)

def lorenz_rho(seed, rr):
    x = simulate_lorenz63(steps=N, fs=fs, seed=seed, component='x')[:N]
    ents = []
    for lo, hi in bands:
        sig = bandpass_filter(x, lo, hi, fs)
        sig = zscore(sig)
        emb = takens_embedding(sig, m=m, tau=tau)
        R = recurrence_matrix(emb, target_rr=rr)
        metrics = compute_rqa_metrics(R)
        ent = metrics.get('shannon_entropy', metrics.get('ENT', np.nan))
        if math.isnan(ent) or math.isinf(ent):
            ent = 0.0
        ents.append(float(ent))
    rho, _ = spearmanr(band_index, np.array(ents))
    return float(rho.statistic if hasattr(rho, 'statistic') else rho), ents

rows = []
for seed in range(1, 21):
    for rr in target_rrs:
        rho, ents = lorenz_rho(seed, rr)
        rows.append({'seed': seed, 'target_RR': rr, 'rho': rho, 'ENT': ents})

with open('emp320_lorenz_seed_sweep.json', 'w') as f:
    json.dump(rows, f, indent=2)

# summary
import collections
by_rr = collections.defaultdict(list)
for r in rows:
    by_rr[r['target_RR']].append(r['rho'])
print('=== Lorenz rho(ENT,band) across seeds ===')
for rr in target_rrs:
    vals = np.array(by_rr[rr])
    print(f"RR={rr}: mean={vals.mean():.3f}, std={vals.std():.3f}, min={vals.min():.3f}, max={vals.max():.3f}, pos={np.sum(vals>0)}/{len(vals)}", flush=True)
print('SAVED emp320_lorenz_seed_sweep.json')
