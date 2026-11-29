import numpy as np, json
from scipy import signal
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import compute_rqa_metrics

raw = load_dataset('neural_eeg')
fs = raw.sampling_rate
X = raw.signal_matrix()[:1500, :]
channels = raw.signal_columns

RR_target = 0.90
m = 3

variants = {
    'baseline_tau1': {'tau': 1, 'bands': {'Delta': (0.5, 4.0), 'Theta': (4.0, 8.0), 'Alpha': (8.0, 13.0), 'Beta': (13.0, 30.0), 'Gamma': (30.0, 45.0)}},
    'delta1_tau1':   {'tau': 1, 'bands': {'Delta': (1.0, 4.0), 'Theta': (4.0, 8.0), 'Alpha': (8.0, 13.0), 'Beta': (13.0, 30.0), 'Gamma': (30.0, 45.0)}},
    'delta1_50_tau1':{'tau': 1, 'bands': {'Delta': (1.0, 4.0), 'Theta': (4.0, 8.0), 'Alpha': (8.0, 13.0), 'Beta': (13.0, 30.0), 'Gamma': (30.0, 50.0)}},
    'baseline_tau2': {'tau': 2, 'bands': {'Delta': (0.5, 4.0), 'Theta': (4.0, 8.0), 'Alpha': (8.0, 13.0), 'Beta': (13.0, 30.0), 'Gamma': (30.0, 45.0)}},
}

def bandpass(x, fs, lo, hi):
    sos = signal.butter(4, [lo, hi], btype='band', fs=fs, output='sos')
    return signal.sosfiltfilt(sos, x)

def embed(x, m, tau):
    n = len(x) - (m - 1) * tau
    return np.array([x[i:i + (m - 1) * tau + 1:tau] for i in range(n)])

def compute_ent(x, m, tau, RR_target):
    emb = embed(x, m, tau)
    D = cdist(emb, emb, metric='chebyshev').astype(np.float32)
    flat = D[np.triu_indices_from(D, k=1)]
    eps = np.percentile(flat, RR_target * 100)
    R = (D <= eps).astype(np.uint8)
    R = np.maximum(R, R.T)
    met = compute_rqa_metrics(R)
    return met['ENT'], met['RR']

all_results = {}
for var_name, cfg in variants.items():
    tau = cfg['tau']
    bands = cfg['bands']
    freqs = [np.mean(lohi) for lohi in bands.values()]
    rhos = []
    for ci, ch in enumerate(channels):
        x_raw = X[:, ci]
        ents = []
        for band_name, (lo, hi) in bands.items():
            x_filt = bandpass(x_raw, fs, lo, hi)
            ent, rr = compute_ent(x_filt, m, tau, RR_target)
            ents.append(ent)
        rho, p = spearmanr(freqs, ents)
        rhos.append(rho)
    all_results[var_name] = {
        'mean_rho': float(np.mean(rhos)),
        'median_rho': float(np.median(rhos)),
        'frac_negative': float(np.mean(np.array(rhos) < 0)),
        'rhos': [float(x) for x in rhos],
    }
    print(f"{var_name}: mean_rho={all_results[var_name]['mean_rho']:.3f}, median_rho={all_results[var_name]['median_rho']:.3f}, frac_neg={all_results[var_name]['frac_negative']:.2f}")

with open('quick_param_test.json', 'w') as f:
    json.dump(all_results, f, indent=2)
