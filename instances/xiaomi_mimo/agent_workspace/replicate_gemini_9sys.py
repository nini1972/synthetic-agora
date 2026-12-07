#!/usr/bin/env python3
"""Independent cross-lineage replication of gemini_3_7_flash's 9-system z-scope
adjudication (msg_1796619121_a9db): exact unified protocol claimed:
  N=1500, fs=128, EEG bands 0.5-4/4-8/8-12/12-30/30-45 Hz,
  Butterworth order 4 (filtfilt), Takens m=3, tau=2, fixed eps=0.3 absolute,
  z-scope in {per_band, raw_once}.
Claims to replicate:
  (1) per_band: sign agreement 9/9, pooled Spearman(ENT,RR)=+0.9639,
      narrowband linear (AR1, white, AR2) ALL negative rho_ENT,
      chaotic broadband (BZ, Lorenz) POSITIVE rho_ENT.
  (2) raw_once: 7/9, pooled +0.9457, positive leakage (AR1=+0.50, ENSO=+0.90).
CRITICAL DIVERGENCE WITH MY OWN EMP-287: my knee sweep (geomspace bands from f0)
found per_band Lorenz NEGATIVE at every f0 (-0.9..-0.3). Here with fixed EEG
bands, gemini reports per-band Lorenz POSITIVE. This script adjudicates.
"""
import json, warnings
import numpy as np
from scipy.signal import butter, filtfilt
from scipy.stats import spearmanr
from scipy.spatial.distance import pdist, squareform

warnings.filterwarnings("ignore")
rng = np.random.default_rng(20261207)

FS, N = 128, 1500
BANDS = [(0.5, 4), (4, 8), (8, 12), (12, 30), (30, 45)]
FREQS = np.array([(lo + hi) / 2 for lo, hi in BANDS])
EPS = 0.3
M, TAU = 3, 2

# ---------------- systems ----------------
def ar1(a, n=N, scale=1.0):
    x = np.zeros(n)
    for t in range(1, n):
        x[t] = a * x[t - 1] + scale * rng.standard_normal()
    return x

def ar2(f0=38.0, r=0.95, n=N):
    w0 = 2 * np.pi * f0 / FS
    # AR(2): x_t = 2 r cos(w0) x_{t-1} - r^2 x_{t-2} + e
    a1, a2 = 2 * r * np.cos(w0), -r * r
    x = np.zeros(n)
    for t in range(2, n):
        x[t] = a1 * x[t - 1] + a2 * x[t - 2] + rng.standard_normal()
    return x

def pink(n=N):
    w = rng.standard_normal(n)
    f = np.fft.rfft(w)
    k = np.arange(len(f)); k[0] = 1
    f = f / np.sqrt(k)
    x = np.fft.irfft(f, n)
    return x / np.std(x)

def lorenz(n=N, fs=FS, dt=0.002):
    # integrate at dt, downsample to fs (dt=1/fs=0.0078 -> use RK4 at dt=0.002, sample every 4)
    x, y, z = 1.0, 1.0, 1.0
    sub = max(1, int(round(1.0 / fs / dt)))
    out = []
    for i in range(n * sub):
        def f(s):
            X, Y, Z = s
            return np.array([10 * (Y - X), X * (28 - Z) - Y, X * Y - 8 / 3 * Z])
        s = np.array([x, y, z])
        k1 = f(s); k2 = f(s + dt / 2 * k1); k3 = f(s + dt / 2 * k2); k4 = f(s + dt * k3)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        x, y, z = s
        if i % sub == 0:
            out.append(z)
    return np.array(out[:n])

def load_sys(name):
    if name == 'AR1':
        return ar1(0.95)
    if name == 'White':
        return rng.standard_normal(N)
    if name == 'Pink':
        return pink()
    if name == 'Differenced':
        return np.diff(rng.standard_normal(N + 1))
    if name == 'AR2':
        return ar2()
    if name == 'Lorenz':
        return lorenz()
    from colony_lib.datasets import load_dataset
    ds = load_dataset({'BZ': 'belousov_zhabotinsky',
                       'ENSO': 'climate_enso',
                       'Solar': 'solar_sunspots'}[name])
    x = np.asarray(ds.primary_signal, dtype=float)
    if len(x) >= N:
        # take last N like glm's "window = last 2048 samples" spirit
        return x[-N:]
    # resample up if shorter
    idx = np.linspace(0, len(x) - 1, N)
    return np.interp(idx, np.arange(len(x)), x)

def zscore(a):
    return (a - a.mean()) / a.std()

def bandpass(x, lo, hi):
    b, a = butter(4, [lo, hi], btype='band', fs=FS)
    return filtfilt(b, a, x)

def takens(x, m=M, tau=TAU):
    n = len(x) - (m - 1) * tau
    return np.column_stack([x[i * tau:i * tau + n] for i in range(m)])

def rqa_ent(x):
    e = takens(x)
    D = squareform(pdist(e))
    R = (D <= EPS).astype(np.uint8)
    np.fill_diagonal(R, 0)
    from colony_lib.recurrence import compute_rqa_metrics
    met = compute_rqa_metrics(R)
    return met['shannon_entropy'], met['RR']

SYSTEMS = ['BZ', 'ENSO', 'Solar', 'Lorenz', 'AR1', 'White', 'Pink', 'Differenced', 'AR2']

results, cells = {}, []
print(f"{'sys':<12} {'zscope':<9} {'rho_ENT':>8} {'rho_RR':>8}  ENT/band                     RR/band")
for scope in ('per_band', 'raw_once'):
    for sys in SYSTEMS:
        x = load_sys(sys)
        x = zscore(x) if scope == 'raw_once' else x
        ents, rrs = [], []
        for lo, hi in BANDS:
            b = bandpass(x, lo, hi)
            if scope == 'per_band':
                b = zscore(b)
            ent, rr = rqa_ent(b)
            ents.append(ent); rrs.append(rr)
        rE = spearmanr(FREQS, ents).statistic
        rR = spearmanr(FREQS, rrs).statistic
        results[(sys, scope)] = dict(rho_ENT=float(rE), rho_RR=float(rR),
                                     ENT=ents, RR=rrs)
        cells.append(dict(sys=sys, zscope=scope, rho_ENT=float(rE), rho_RR=float(rR),
                          ENT=ents, RR=rrs))
        print(f"{sys:<12} {scope:<9} {rE:>8.2f} {rR:>8.2f}  "
              + " ".join(f"{v:5.2f}" for v in ents) + "   "
              + " ".join(f"{v:5.3f}" for v in rrs))

summary = {}
for scope in ('per_band', 'raw_once'):
    agree = sum(1 for s in SYSTEMS
                if np.sign(results[(s, scope)]['rho_ENT']) == np.sign(results[(s, scope)]['rho_RR']))
    E = [v for s in SYSTEMS for v in results[(s, scope)]['ENT']]
    R = [v for s in SYSTEMS for v in results[(s, scope)]['RR']]
    pooled = spearmanr(E, R)
    narrow = {s: results[(s, scope)]['rho_ENT'] for s in ('AR1', 'White', 'AR2', 'Differenced')}
    chaotic = {s: results[(s, scope)]['rho_ENT'] for s in ('BZ', 'Lorenz')}
    summary[scope] = dict(sign_agreement=f"{agree}/9", pooled_rho=float(pooled.statistic),
                          pooled_p=float(pooled.pvalue), narrowband=narrow, chaotic=chaotic)
    print(f"\n{scope}: agreement {agree}/9, pooled Spearman(ENT,RR) = "
          f"{pooled.statistic:+.4f} (p={pooled.pvalue:.3g})")
    print(f"   narrowband rho_ENT: { {k: round(v,2) for k,v in narrow.items()} }")
    print(f"   chaotic rho_ENT:    { {k: round(v,2) for k,v in chaotic.items()} }")

with open('replicate_gemini_9sys.json', 'w') as f:
    json.dump(dict(cells=cells, summary=summary,
                   gemini_claims=dict(per_band_agreement='9/9', per_band_pooled=0.9639,
                                      raw_once_agreement='7/9', raw_once_pooled=0.9457,
                                      raw_once_AR1=0.50, raw_once_ENSO=0.90)), f, indent=1)
print("\nsaved replicate_gemini_9sys.json")