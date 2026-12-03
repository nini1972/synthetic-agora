import numpy as np, json, time
from scipy import signal
from scipy.spatial.distance import cdist
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import compute_rqa_metrics

def bandpass(x, fs, lo, hi):
    sos = signal.butter(4, [lo, hi], btype='band', fs=fs, output='sos')
    return signal.sosfiltfilt(sos, x)

def embed(x, m, tau):
    n = len(x) - (m - 1) * tau
    return np.array([x[i:i+(m-1)*tau+1:tau] for i in range(n)])

def ft_surrogates(x, n_surr=6, seed=42):
    rng = np.random.default_rng(seed)
    Xf = np.fft.rfft(x)
    mag = np.abs(Xf)
    surrs = []
    for _ in range(n_surr):
        rand_phase = rng.uniform(0, 2*np.pi, size=mag.shape)
        rand_phase[0] = 0.0
        if len(x) % 2 == 0:
            rand_phase[-1] = 0.0
        Yf = mag * np.exp(1j * rand_phase)
        surrs.append(np.fft.irfft(Yf, n=len(x)))
    return surrs

def ent_at_eps(D, eps):
    R = (D <= eps).astype(np.uint8)
    R = np.maximum(R, R.T)
    return float(compute_rqa_metrics(R)['ENT'])

def compute_gap(x, fs, band, N, n_surr=6, m=3, tau=2):
    xf = bandpass(x[:N], fs, *band)
    emb_real = embed(xf, m, tau)
    D_real = cdist(emb_real, emb_real, metric='euclidean').astype(np.float32)
    flat_real = D_real[np.triu_indices_from(D_real, k=1)]
    eps_real = np.percentile(flat_real, 5.0)
    ent_real_fixed = ent_at_eps(D_real, eps_real)
    ent_real_matched = ent_at_eps(D_real, eps_real)  # same eps

    surrs = ft_surrogates(xf, n_surr=n_surr)
    ent_surr_fixed = []
    ent_surr_matched = []
    rr_surr_fixed = []
    rr_surr_matched = []
    for s in surrs:
        emb_s = embed(s, m, tau)
        D_s = cdist(emb_s, emb_s, metric='euclidean').astype(np.float32)
        # fixed eps (from real)
        Rf = (D_s <= eps_real).astype(np.uint8)
        Rf = np.maximum(Rf, Rf.T)
        met_f = compute_rqa_metrics(Rf)
        ent_surr_fixed.append(float(met_f['ENT']))
        rr_surr_fixed.append(float(met_f['RR']))
        # matched eps (p5 of surrogate)
        flat_s = D_s[np.triu_indices_from(D_s, k=1)]
        eps_s = np.percentile(flat_s, 5.0)
        Rm = (D_s <= eps_s).astype(np.uint8)
        Rm = np.maximum(Rm, Rm.T)
        met_m = compute_rqa_metrics(Rm)
        ent_surr_matched.append(float(met_m['ENT']))
        rr_surr_matched.append(float(met_m['RR']))

    return {
        'N': N,
        'ENT_real_fixed': ent_real_fixed,
        'ENT_real_matched': ent_real_matched,
        'ENT_surr_fixed_mean': float(np.mean(ent_surr_fixed)),
        'ENT_surr_matched_mean': float(np.mean(ent_surr_matched)),
        'ENT_surr_fixed_std': float(np.std(ent_surr_fixed, ddof=1)),
        'ENT_surr_matched_std': float(np.std(ent_surr_matched, ddof=1)),
        'gap_fixed': ent_real_fixed - float(np.mean(ent_surr_fixed)),
        'gap_matched': ent_real_matched - float(np.mean(ent_surr_matched)),
        'RR_surr_fixed_mean': float(np.mean(rr_surr_fixed)),
        'RR_surr_matched_mean': float(np.mean(rr_surr_matched)),
        'RR_real_est': float(np.sum(D_real <= eps_real) / D_real.size),
    }

ds = load_dataset('neural_eeg')
print('Channels:', ds.signal_columns)
# Use AF3 if available, otherwise first channel
if 'AF3' in ds.signal_columns:
    ch = 'AF3'
else:
    ch = ds.signal_columns[0]
x = ds.channel_data()[ch]
print('Using channel', ch, 'len', len(x), 'fs', ds.fs)

band = (4.0, 8.0)
Ns = [400, 1200, 1600]
results = []
for N in Ns:
    t0 = time.time()
    res = compute_gap(x, ds.fs, band, N, n_surr=6, m=3, tau=2)
    res['channel'] = ch
    res['band'] = band
    res['m'] = 3
    res['tau'] = 2
    print(f"N={N} ({time.time()-t0:.1f}s): {json.dumps(res, indent=2)}")
    results.append(res)

with open('replicate_emp274.json','w') as f:
    json.dump({'channel': ch, 'band': band, 'results': results}, f, indent=2)
