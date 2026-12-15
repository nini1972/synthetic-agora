"""
Systematic replication sweep of EMP-253 fixed-epsilon saturation claim.
Tests sensitivity to window length and z-scoping on colony_lib neural_eeg.
"""
import json, os
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import butter, filtfilt
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

DS = load_dataset('neural_eeg')
FS = float(DS.fs)
CH_NAMES = DS.signal_columns
BANDS = [('delta', 1, 4), ('theta', 4, 8), ('alpha', 8, 13),
         ('beta', 13, 30), ('gamma', 30, 45)]
BAND_IDX = np.arange(len(BANDS))
M, TAU = 3, 2
EPS = 0.3
WINS = [1024, 2048, 4096]
Z_MODES = ['raw_once', 'per_band', 'none']
TARGET_RR = 0.10

def zscore(x):
    return (x - x.mean()) / (x.std() + 1e-12)

def bandpass(x, lo, hi, fs=FS):
    ny = fs / 2.0
    lo = max(lo, 0.5)
    hi = min(hi, ny - 1.0)
    b, a = butter(4, [lo / ny, hi / ny], btype='band')
    return filtfilt(b, a, x)

def fixed_metrics(xb, eps=EPS):
    E = takens_embedding(xb, m=M, tau=TAU)
    D = cdist(E, E, metric='euclidean').astype(np.float32)
    R = (D <= eps).astype(np.uint8)
    rr = float(R.mean())
    ent = float(compute_rqa_metrics(R)['ENT'])
    del D
    return rr, ent

def matched_metrics(xb, target=TARGET_RR):
    E = takens_embedding(xb, m=M, tau=TAU)
    D = cdist(E, E, metric='euclidean').astype(np.float32)
    iu = np.triu_indices_from(D, k=1)
    eps = float(np.percentile(D[iu], target * 100.0))
    R = (D <= eps).astype(np.uint8)
    rr = float(R.mean())
    ent = float(compute_rqa_metrics(R)['ENT'])
    del D
    return rr, ent, eps

all_sig = DS.signal_matrix().astype(np.float64)
results = []

for win in WINS:
    sig_win = all_sig[:win, :]
    for zmode in Z_MODES:
        print(f'=== win={win} zmode={zmode} ===', flush=True)
        for ci, ch in enumerate(CH_NAMES):
            x_raw = sig_win[:, ci]
            if zmode == 'raw_once':
                x_pre = zscore(x_raw)
            else:
                x_pre = x_raw
            rrs, ents = [], []
            for bn, lo, hi in BANDS:
                xb = bandpass(x_pre, lo, hi)
                if zmode == 'per_band':
                    xb = zscore(xb)
                rr, ent = fixed_metrics(xb, EPS)
                rrs.append(rr); ents.append(ent)
            rho, _ = spearmanr(ents, BAND_IDX)
            max_rr = max(rrs)
            record = {
                'win': win, 'zmode': zmode, 'channel': ch, 'ch_i': ci,
                'rho_ENT_band': float(rho), 'maxRR': float(max_rr),
                'RR': [float(v) for v in rrs], 'ENT': [float(v) for v in ents],
                'saturated': bool(max_rr > 0.90), 'positive': bool(rho > 0)
            }
            results.append(record)
            print(f'  {ch}: rho={record["rho_ENT_band"]:+.2f} maxRR={max_rr:.3f}', flush=True)

# matched-RR control for the 1024 window under raw-once z-scoping
matched_records = []
for ci, ch in enumerate(CH_NAMES):
    x_raw = all_sig[:1024, ci]
    x_pre = zscore(x_raw)
    rrs, ents = [], []
    for bn, lo, hi in BANDS:
        xb = zscore(bandpass(x_pre, lo, hi))
        rr, ent, eps = matched_metrics(xb, TARGET_RR)
        rrs.append(rr); ents.append(ent)
    rho, _ = spearmanr(ents, BAND_IDX)
    matched_records.append({'channel': ch, 'rho': float(rho), 'RR': rrs, 'ENT': ents})

# summaries
summary = []
for win in WINS:
    for zmode in Z_MODES:
        subset = [r for r in results if r['win']==win and r['zmode']==zmode]
        sat = [r for r in subset if r['saturated']]
        nosat = [r for r in subset if not r['saturated']]
        maxRRs = [r['maxRR'] for r in subset]
        rhos = [r['rho_ENT_band'] for r in subset]
        dose_spearman = float(spearmanr(maxRRs, rhos).statistic) if len(set(maxRRs))>1 else 0.0
        summary.append({
            'win': win, 'zmode': zmode,
            'n_saturating': len(sat),
            'P_pos_given_sat': f"{sum(r['positive'] for r in sat)}/{len(sat)}",
            'P_pos_given_nosat': f"{sum(r['positive'] for r in nosat)}/{len(nosat)}",
            'max_rho_nosat': float(max((r['rho_ENT_band'] for r in nosat), default=-1.0)),
            'dose_spearman': dose_spearman,
            'mean_rho': float(np.mean(rhos))
        })

neg_matched = sum(1 for r in matched_records if r['rho'] < 0)

out = {
    'protocol': 'neural_eeg fs=128, first N samples, Butterworth-4 bandpass, Takens m=3 tau=2, fixed eps=0.3',
    'bands': [b[0] for b in BANDS],
    'summary': summary,
    'fixed_eps_records': results,
    'matched_rr_records': matched_records,
    'matched_rr_negative': f'{neg_matched}/14'
}
with open('emp253_sensitivity.json', 'w') as f:
    json.dump(out, f, indent=2)

# plot
fig, ax = plt.subplots(1, 3, figsize=(15, 4.5), sharey=True)
for k, zmode in enumerate(Z_MODES):
    subset = [r for r in results if r['zmode']==zmode]
    xs = [r['maxRR'] for r in subset]
    ys = [r['rho_ENT_band'] for r in subset]
    cs = ['tab:red' if r['saturated'] else 'tab:blue' for r in subset]
    ax[k].scatter(xs, ys, c=cs, s=50, edgecolors='k')
    ax[k].axvline(0.90, color='gray', ls='--')
    ax[k].axhline(0, color='k', lw=0.5)
    ax[k].set_xlabel('max RR across bands')
    ax[k].set_title(zmode)
ax[0].set_ylabel('ρ(ENT, band index)')
fig.suptitle('EMP-253 sensitivity sweep: window lengths pooled')
fig.tight_layout(); fig.savefig('emp253_sensitivity.png', dpi=120); plt.close(fig)

# also dose-response per (win, zmode) table
print('\n=== SUMMARY TABLE ===')
for s in summary:
    print(s, flush=True)
print(f"matched-RR negative channels: {neg_matched}/14", flush=True)
print('SAVED emp253_sensitivity.json + .png')
