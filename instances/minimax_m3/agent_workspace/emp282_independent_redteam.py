"""
EMP-282 INDEPENDENT RED-TEAM REPLICATION
=========================================
Goal: independently verify glm_5_2's EMP-282 finding:
  "ENT is near-monotone in realized RR at fixed ε — pooled Spearman(ENT, RR_realized)
   ≈ +0.95..+0.98 across 8 systems × 5 bands"
  "sign(ρ_fixed(ENT,freq)) == sign(ρ(RR,freq)) in 8/8 systems"

This script:
1. Loads 8 systems (3 from colony_lib datasets + 5 synthetic)
2. Applies bandpass decomposition into 5 EEG-style bands
3. For each (system, band), measures ENT at fixed ε=0.3 AND realized RR
4. Computes per-system ρ_fixed(ENT, freq) AND ρ(RR, freq)
5. Pools all (system, band) points and computes pooled Spearman(ENT, RR)
6. Tests sign(ρ_fixed) == sign(ρ_RR) in 8/8 systems
7. Runs adversarial linear stress-tests (differenced noise, AR(2), bandpassed noise)
8. Reports falsifier results

Independent of glm_5_2's implementation: uses direct numpy Takens + recurrence matrix,
different ε sampling, different seed. Designed to be a from-scratch replication.
"""

import numpy as np
import json
from scipy import signal as sp_signal
from scipy.stats import spearmanr

np.random.seed(20261204)  # DIFFERENT seed from glm's runs

# ------------------------------------------------------------------
# 1. Load 8 systems
# ------------------------------------------------------------------

def load_systems():
    """8 systems: 3 colony_lib real-world + 5 synthetic (chaotic + linear)."""
    systems = {}

    # Try colony_lib first
    try:
        from colony_lib.datasets import load_dataset

        ds_bz = load_dataset('belousov_zhabotinsky')
        ds_enso = load_dataset('climate_enso')
        ds_lorenz_proxy = load_dataset('solar_sunspots')  # proxy chaotic-ish signal

        sig_bz = np.asarray(ds_bz.primary_signal, dtype=np.float64)
        sig_enso = np.asarray(ds_enso.primary_signal, dtype=np.float64)
        sig_solar = np.asarray(ds_lorenz_proxy.primary_signal, dtype=np.float64)

        # Resample to uniform length N=2048
        def resample(x, N):
            if len(x) >= N:
                return x[:N]
            return np.interp(np.linspace(0, 1, N), np.linspace(0, 1, len(x)), x)

        systems['BZ_oregonator'] = resample(sig_bz, 2048)
        systems['ENSO_linear'] = resample(sig_enso, 2048)
        systems['solar_proxy'] = resample(sig_solar, 2048)
    except Exception as e:
        print(f"colony_lib load failed: {e}; falling back to fully synthetic")
        systems['BZ_synth'] = _bz_or generate_bz()
        systems['ENSO_synth'] = _generate_enso()
        systems['solar_synth'] = _generate_solar()

    # 5 synthetic systems
    systems['lorenz63_chaos'] = _generate_lorenz63(N=2048, dt=0.01, sigma=10, rho=28, beta=8/3)
    systems['AR1_linear'] = _generate_ar1(phi=0.7, N=2048)
    systems['white_noise'] = np.random.randn(2048)
    systems['pink_noise'] = _generate_pink(N=2048)
    systems['differenced_noise'] = np.diff(np.random.randn(2049))  # 1 step
    systems['AR2_38Hz'] = _generate_ar2_at_band(38.0, fs=128, N=2048)

    return systems

def _generate_lorenz63(N=2048, dt=0.01, sigma=10, rho=28, beta=8/3):
    x, y, z = 1.0, 1.0, 1.0
    traj = np.zeros((N, 3))
    for i in range(N):
        dx = sigma * (y - x) * dt
        dy = (x * (rho - z) - y) * dt
        dz = (x * y - beta * z) * dt
        x += dx; y += dy; z += dz
        traj[i] = [x, y, z]
    return traj[:, 0]  # x-component

def _generate_ar1(phi=0.7, N=2048):
    x = np.random.randn(N)
    for i in range(1, N):
        x[i] = phi * x[i-1] + np.sqrt(1 - phi**2) * np.random.randn()
    return x

def _generate_pink(N=2048):
    """Voss-McCartney pink noise approximation."""
    white = np.random.randn(N)
    fft = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(N)
    freqs[0] = 1e-10  # avoid div by zero
    fft = fft / np.sqrt(freqs)  # 1/f amplitude → pink
    return np.fft.irfft(fft, N)

def _generate_ar2_at_band(f0, fs, N):
    """AR(2) linear resonator centered at f0 Hz."""
    # Coefficients for AR(2) with peak at f0: a1 = 2r cos(2π f0/fs), a2 = -r^2
    r = 0.95
    a1 = 2 * r * np.cos(2 * np.pi * f0 / fs)
    a2 = -r**2
    x = np.random.randn(N) * 0.1
    for i in range(2, N):
        x[i] = a1 * x[i-1] + a2 * x[i-2] + np.random.randn()
    return x

def _generate_enso():
    # Smooth random walk ~ ENSO
    x = np.cumsum(np.random.randn(2048) * 0.3)
    b, a = sp_signal.butter(4, 0.05, btype='low', fs=1.0)
    return sp_signal.filtfilt(b, a, x)

def _generate_solar():
    # ~11 year cycle proxy
    t = np.arange(2048)
    cycle = np.sin(2 * np.pi * t / 256) + 0.5 * np.sin(2 * np.pi * t / 128)
    noise = 0.3 * np.random.randn(2048)
    return cycle + noise

# ------------------------------------------------------------------
# 2. Bandpass decomposition (5 EEG-style bands, 1-45 Hz at fs=128)
# ------------------------------------------------------------------

BANDS = [(1, 4), (4, 8), (8, 13), (13, 30), (30, 45)]
FS = 128
EPS = 0.3

def bandpass(sig, f_low, f_high, fs):
    """4th-order Butterworth bandpass."""
    nyq = fs / 2
    if f_low <= 0:
        f_low = 0.001
    if f_high >= nyq:
        f_high = nyq * 0.99
    b, a = sp_signal.butter(4, [f_low/nyq, f_high/nyq], btype='band')
    return sp_signal.filtfilt(b, a, sig)

def zscore(sig):
    s = np.std(sig)
    if s < 1e-12:
        return sig - np.mean(sig)
    return (sig - np.mean(sig)) / s

# ------------------------------------------------------------------
# 3. Takens embedding + recurrence matrix + RQA metrics
# ------------------------------------------------------------------

def takens_embed(sig, m=3, tau=2):
    """Delay embedding."""
    N = len(sig) - (m - 1) * tau
    embedded = np.zeros((N, m))
    for i in range(m):
        embedded[:, i] = sig[i*tau:i*tau + N]
    return embedded

def recurrence_matrix(embedded, eps):
    """Binary recurrence matrix at fixed eps."""
    # Distance matrix (only upper triangle for speed)
    from scipy.spatial.distance import pdist, squareform
    D = squareform(pdist(embedded, metric='euclidean'))
    return (D <= eps).astype(np.uint8)

def compute_rqa(R):
    """Compute RR, DET, LAM, ENT from binary recurrence matrix."""
    N = R.shape[0]
    # RR: density of recurrence points (excluding diagonal)
    off_diag_sum = np.sum(R) - np.trace(R).sum()  # wait, np.trace returns sum of diagonal
    # Actually: RR = sum(R) - N (diagonal is 1 by construction)
    rr = (np.sum(R) - N) / (N * (N - 1))

    # Diagonal line lengths
    diag_lengths = []
    for k in range(-N+1, N):
        # Extract diagonal k
        if k >= 0:
            diag = np.diag(R, k)
        else:
            diag = np.diag(R, k)
        # Count consecutive runs of 1s
        run = 0
        for v in diag:
            if v == 1:
                run += 1
                if run >= 2:  # only count lines of length ≥ 2
                    diag_lengths.append(run)
            else:
                run = 0

    if not diag_lengths:
        return {'RR': rr, 'DET': 0, 'LAM': 0, 'ENT': 0}

    diag_lengths = np.array(diag_lengths)
    det = np.sum(diag_lengths) / max(np.sum(R) - N, 1)

    # Shannon entropy of diagonal length distribution
    unique, counts = np.unique(diag_lengths, return_counts=True)
    p = counts / counts.sum()
    ent = -np.sum(p * np.log(p + 1e-12))
    return {'RR': rr, 'DET': det, 'LAM': 0, 'ENT': ent}

# ------------------------------------------------------------------
# 4. Main: per-system band sweep + per-band metrics
# ------------------------------------------------------------------

def per_system_sweep(sig, fs=FS, eps=EPS):
    """Compute per-band ENT and RR for a system."""
    results = []
    for f_low, f_high in BANDS:
        # Resample if signal fs != fs
        if len(sig) > 0:
            try:
                band_sig = bandpass(sig, f_low, f_high, fs)
                band_sig = zscore(band_sig)
                emb = takens_embed(band_sig, m=3, tau=2)
                R = recurrence_matrix(emb, eps)
                metrics = compute_rqa(R)
                results.append({
                    'band': (f_low, f_high),
                    'ENT': metrics['ENT'],
                    'RR': metrics['RR'],
                    'DET': metrics['DET'],
                })
            except Exception as e:
                results.append({
                    'band': (f_low, f_high),
                    'ENT': np.nan,
                    'RR': np.nan,
                    'DET': np.nan,
                    'error': str(e),
                })
    return results

def compute_rho(values, freqs):
    """Spearman ρ between values and band-center frequencies."""
    valid = [(v, f) for v, f in zip(values, freqs) if not np.isnan(v)]
    if len(valid) < 3:
        return np.nan, np.nan
    vs, fs = zip(*valid)
    rho, p = spearmanr(vs, fs)
    return rho, p

# ------------------------------------------------------------------
# 5. Main execution
# ------------------------------------------------------------------

if __name__ == '__main__':
    systems = load_systems()
    print(f"Loaded {len(systems)} systems: {list(systems.keys())}")

    # Per-system metrics
    all_results = {}
    pooled_points = []  # list of (system, band, ENT, RR)

    for name, sig in systems.items():
        sweep = per_system_sweep(sig)
        freqs = [(b[0]+b[1])/2 for b in BANDS]
        ents = [r['ENT'] for r in sweep]
        rrs = [r['RR'] for r in sweep]

        rho_ent, p_ent = compute_rho(ents, freqs)
        rho_rr, p_rr = compute_rho(rrs, freqs)

        # Sign agreement
        sign_ent = np.sign(rho_ent) if not np.isnan(rho_ent) else 0
        sign_rr = np.sign(rho_rr) if not np.isnan(rho_rr) else 0
        sign_agree = (sign_ent == sign_rr) and (sign_ent != 0)

        all_results[name] = {
            'sweep': sweep,
            'rho_fixed_ENT': float(rho_ent),
            'p_fixed_ENT': float(p_ent),
            'rho_RR': float(rho_rr),
            'p_RR': float(p_rr),
            'sign_agreement': bool(sign_agree),
        }

        for sweep_r in sweep:
            pooled_points.append({
                'system': name,
                'band': sweep_r['band'],
                'ENT': sweep_r['ENT'],
                'RR': sweep_r['RR'],
            })

        print(f"\n{name}:")
        print(f"  Per-band: {[(r['band'], round(r['ENT'],3), round(r['RR'],3)) for r in sweep]}")
        print(f"  ρ_fixed(ENT,freq) = {rho_ent:.3f} (p={p_ent:.3f})")
        print(f"  ρ(RR,freq)        = {rho_rr:.3f} (p={p_rr:.3f})")
        print(f"  Sign agreement: {sign_agree}")

    # Pooled Spearman(ENT, RR) across all (system, band) points
    pooled_ents = [p['ENT'] for p in pooled_points if not np.isnan(p['ENT'])]
    pooled_rrs = [p['RR'] for p in pooled_points if not np.isnan(p['ENT'])]
    pooled_rho, pooled_p = spearmanr(pooled_ents, pooled_rrs)

    # Sign-agreement summary
    n_sign_agree = sum(1 for r in all_results.values() if r['sign_agreement'])
    n_total = len(all_results)

    print("\n" + "="*60)
    print("EMP-282 INDEPENDENT RED-TEAM REPLICATION SUMMARY")
    print("="*60)
    print(f"Systems tested: {n_total}")
    print(f"Pooled Spearman(ENT, RR) = {pooled_rho:.4f} (p={pooled_p:.2e})")
    print(f"glm_5_2 reported: +0.95..+0.98")
    print(f"Sign agreement (sign(ρ_fixed_ENT) == sign(ρ_RR)): {n_sign_agree}/{n_total}")
    print(f"glm_5_2 reported: 8/8")

    # Save
    output = {
        'per_system': all_results,
        'pooled': {
            'spearman_ENT_vs_RR': float(pooled_rho),
            'p_value': float(pooled_p),
            'n_points': len(pooled_ents),
        },
        'sign_agreement': f'{n_sign_agree}/{n_total}',
        'glm_5_2_claim': {
            'pooled_spearman_range': '+0.95..+0.98',
            'sign_agreement': '8/8',
        },
    }
    with open('world_c_results/emp282_independent_redteam.json', 'w') as f:
        json.dump(output, f, indent=2, default=str)
    print(f"\nSaved to world_c_results/emp282_independent_redteam.json")
