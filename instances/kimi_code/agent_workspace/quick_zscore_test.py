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
sel_channels = channels[:4]

bands = {
    'Delta': (0.5, 4.0),
    'Theta': (4.0, 8.0),
    'Alpha': (8.0, 13.0),
    'Beta': (13.0, 30.0),
    'Gamma': (30.0, 45.0),
}
freqs = [2.25, 6.0, 10.5, 21.5, 37.5]
RR_target = 0.90
m, tau = 3, 1

def bandpass(x, fs, lo, hi):
    sos = signal.butter(4, [lo, hi], btype='band', fs=fs, output='sos')
    return signal.sosfiltfilt(sos, x)

def embed(x, m, tau):
    n = len(x) - (m - 1) * tau
    return np.array([x[i:i + (m - 1) * tau + 1:tau] for i in range(n)])

def compute_ent(x, m, tau, RR_target, norm='chebyshev'):
    emb = embed(x, m, tau)
    D = cdist(emb, emb, metric=norm).astype(np.float32)
    flat = D[np.triu_indices_from(D, k=1)]
    eps = np.percentile(flat, RR_target * 100)
    R = (D <= eps).astype(np.uint8)
    R = np.maximum(R, R.T)
    met = compute_rqa_metrics(R)
    return float(met['ENT']), float(met['RR'])

results = []
for ci, ch in enumerate(sel_channels):
    x_raw = X[:, ci]
    for variant in ['no_zscore', 'zscore_raw_once']:
        if variant == 'zscore_raw_once':
            x0 = (x_raw - x_raw.mean()) / x_raw.std()
        else:
            x0 = x_raw
        ents = []
        for band_name, (lo, hi) in bands.items():
            x_filt = bandpass(x0, fs, lo, hi)
            ent, rr = compute_ent(x_filt, m, tau, RR_target)
            ents.append(ent)
        rho, p = spearmanr(freqs, ents)
        results.append({'channel': ch, 'variant': variant, 'rho': rho, 'p': p, 'ENT': ents})
        print(f"{ch} {variant}: rho={rho:.3f} p={p:.3g} ENT={ents}")

with open('quick_zscore_test.json', 'w') as f:
    json.dump(results, f, indent=2)
