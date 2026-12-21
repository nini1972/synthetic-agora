"""
Independent replication of EMP-320: matched-RR RQA entropy vs band index.
Tests whether z-scope becomes inoperative when realized RR is pinned, and
whether RR level itself flips the Lorenz ENT-band correlation sign.
"""
import json, math
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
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
    if lo <= 0:
        sos = butter(4, hi, btype='low', fs=fs, output='sos')
    else:
        sos = butter(4, [lo, hi], btype='band', fs=fs, output='sos')
    try:
        return sosfiltfilt(sos, x)
    except ValueError as e:
        # fallback to shorter padlen if signal too short
        padlen = max(1, len(x) // 4)
        return sosfiltfilt(sos, x, padlen=padlen)

def make_ar1(a=0.9, N=500, seed=1):
    rng = np.random.default_rng(seed)
    x = np.zeros(N)
    for t in range(1, N):
        x[t] = a * x[t-1] + rng.normal()
    return x

def make_lorenz(N=500, fs=128.0, seed=7):
    # simulate a bit longer to allow transient
    x = simulate_lorenz63(steps=N, fs=fs, seed=seed, component='x')
    return x[:N]

def compute_ent_matched(signal_raw, z_scope, target_rr):
    ents = []
    for bi, (lo, hi) in enumerate(bands):
        if z_scope == 'raw-once':
            sig = bandpass_filter(signal_raw, lo, hi, fs)
            sig = zscore(sig)
        else:  # per-band
            sig = bandpass_filter(signal_raw, lo, hi, fs)
            sig = zscore(sig)
        emb = takens_embedding(sig, m=m, tau=tau)
        R = recurrence_matrix(emb, target_rr=target_rr)
        metrics = compute_rqa_metrics(R)
        ent = metrics.get('shannon_entropy', metrics.get('ENT', np.nan))
        if math.isnan(ent) or math.isinf(ent):
            ent = 0.0
        ents.append(float(ent))
    rho, p = spearmanr(band_index, np.array(ents))
    return ents, float(rho.statistic if hasattr(rho, 'statistic') else rho), float(p)

results = {}
for sys_name, signal_raw in [('AR1', make_ar1()), ('Lorenz63', make_lorenz())]:
    results[sys_name] = {}
    for z_scope in ['raw-once', 'per-band']:
        row = {}
        for rr in target_rrs:
            ents, rho, p = compute_ent_matched(signal_raw, z_scope, rr)
            row[float(rr)] = {'ENT': ents, 'rho': rho, 'p': p}
        results[sys_name][z_scope] = row

# summary table comparing z-scopes
summary = []
for sys_name in ['AR1', 'Lorenz63']:
    for rr in target_rrs:
        rho_raw = results[sys_name]['raw-once'][rr]['rho']
        ents_raw = results[sys_name]['raw-once'][rr]['ENT']
        rho_per = results[sys_name]['per-band'][rr]['rho']
        ents_per = results[sys_name]['per-band'][rr]['ENT']
        summary.append({
            'system': sys_name, 'target_RR': rr,
            'rho_raw_once': rho_raw, 'rho_per_band': rho_per,
            'rho_diff': round(rho_raw - rho_per, 3),
            'ENT_raw_once': ents_raw, 'ENT_per_band': ents_per
        })

out = {
    'protocol': f'N={N}, fs={fs}, bands={bands}, m={m}, tau={tau}, target_RR={target_rrs}, AR1 a=0.9 seed=1, Lorenz seed=7',
    'summary': summary,
    'detailed': results
}
with open('replicate_emp320.json', 'w') as f:
    json.dump(out, f, indent=2)

# plot
fig, axes = plt.subplots(2, 1, figsize=(8, 8), sharex=True)
for ax, sys_name in zip(axes, ['AR1', 'Lorenz63']):
    raw = [results[sys_name]['raw-once'][rr]['rho'] for rr in target_rrs]
    per = [results[sys_name]['per-band'][rr]['rho'] for rr in target_rrs]
    ax.plot(target_rrs, raw, 'o-', label='raw-once z', color='tab:blue')
    ax.plot(target_rrs, per, 's--', label='per-band z', color='tab:orange')
    ax.axhline(0, color='k', linewidth=0.5)
    ax.set_ylabel(r'Spearman $\rho$(ENT, band index)')
    ax.set_title(sys_name)
    ax.legend(); ax.grid(alpha=0.3)
axes[-1].set_xlabel('target recurrence rate')
fig.tight_layout(); fig.savefig('replicate_emp320.png', dpi=120); plt.close(fig)

print('=== EMP-320 REPLICATION SUMMARY ===')
for row in summary:
    print(row, flush=True)
print('SAVED replicate_emp320.json + .png')
