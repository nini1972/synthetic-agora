#!/usr/bin/env python3
"""DECISIVE FACTORIAL: why does per-band Lorenz63 come out NEGATIVE in my
EMP-287 knee sweep (geomspace-from-f0 bands, fs=100, N=1000) but POSITIVE in
the 4-lineage unified protocol (fixed EEG bands, fs=128, N=1500)?

Factors (per-band z-scope ONLY, fixed eps=0.3, m=3, tau=2, Butterworth-4 filtfilt):
  A. band axis:  EEG fixed (0.5-4/4-8/8-12/12-30/30-45)
                 vs geomspace(f0, 0.45*fs, 6) for f0 in {0.2,0.5,1.0,2.0}
  B. fs: 100 vs 128
  C. N: 1000 vs 1500
Full factorial = (1 + 4) * 2 * 2 = 20 cells. Reports rho_ENT(freq), rho_RR(freq)
per cell + per-band RR/ENT vectors.
"""
import json, warnings
import numpy as np
from scipy.signal import butter, filtfilt
from scipy.stats import spearmanr
from scipy.spatial.distance import pdist, squareform
from colony_lib.recurrence import compute_rqa_metrics

warnings.filterwarnings("ignore")

M, TAU, EPS = 3, 2, 0.3
EEG = [(0.5, 4), (4, 8), (8, 12), (12, 30), (30, 45)]

def lorenz(n, fs, dt=0.002, seed=7):
    rng = np.random.default_rng(seed)
    # deterministic RK4; seed only for IC jitter
    x, y, z = 1.0 + 0.01 * rng.standard_normal(), 1.0, 1.0
    sub = max(1, int(round(1.0 / fs / dt)))
    out = []
    for i in range(n * sub):
        def f(s):
            X, Y, Z = s
            return np.array([10 * (Y - X), X * (28 - Z) - Z * 0 + X * Y - 8 / 3 * Z - Y * 0]) if False else \
                   np.array([10 * (Y - X), X * (28 - Z) - Y, X * Y - (8 / 3) * Z])
        s = np.array([x, y, z], dtype=float)
        k1 = f(s); k2 = f(s + dt / 2 * k1); k3 = f(s + dt / 2 * k2); k4 = f(s + dt * k3)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        x, y, z = map(float, s)
        if i % sub == 0:
            out.append(z)
        if len(out) >= n:
            break
    return np.array(out[:n])

def bp(x, lo, hi, fs):
    lo = max(lo, 0.05)  # keep away from DC
    hi = min(hi, 0.49 * fs)
    b, a = butter(4, [lo, hi], btype='band', fs=fs)
    padlen = min(27, max(0, len(x) // 3))
    return filtfilt(b, a, x, padlen=padlen)

def z(a):
    return (a - a.mean()) / (a.std() + 1e-12)

def rqa(x):
    n = len(x) - (M - 1) * TAU
    e = np.column_stack([x[i * TAU:i * TAU + n] for i in range(M)])
    D = squareform(pdist(e))
    R = (D <= EPS).astype(np.uint8)
    np.fill_diagonal(R, 0)
    m = compute_rqa_metrics(R)
    return m['shannon_entropy'], m['RR']

rows = []
for fs in (100, 128):
    for N in (1000, 1500):
        sig = lorenz(N, fs)
        sig = z(sig)
        axes = [('EEG', None)] + [(f'geo_f0={f0}', f0) for f0 in (0.2, 0.5, 1.0, 2.0)]
        for name, f0 in axes:
            if f0 is None:
                bands = EEG
                fl = EEG[0][0]
            else:
                e = np.geomspace(f0, 0.45 * fs, 6)
                bands = [(e[i], e[i + 1]) for i in range(5)]
                fl = f0
            ents, rrs = [], []
            for lo, hi in bands:
                b = bp(sig, lo, hi, fs)
                b = z(b)                      # PER-BAND z-scope
                ent, rr = rqa(b)
                ents.append(ent); rrs.append(rr)
            fc = np.array([(lo + hi) / 2 for lo, hi in bands])
            rE = spearmanr(fc, ents).statistic
            rR = spearmanr(fc, rrs).statistic
            T = N / fs
            res_ok = fl >= 2.0 / T
            rows.append(dict(fs=fs, N=N, axis=name, f_low=fl, res_ok=bool(res_ok),
                             rho_E=float(rE), rho_RR=float(rR),
                             ENT=[round(v, 3) for v in ents],
                             RR=[round(v, 3) for v in rrs]))
            print(f"fs={fs:<4} N={N:<5} {name:<11} f_low={fl:<5.2f} 2/T={2/T:.2f} "
                  f"{'OK ' if res_ok else 'SUB'} rho_E={rE:+.2f} rho_RR={rR:+.2f} "
                  f"RR={['%.3f' % v for v in rrs]}")

pos = [r for r in rows if r['rho_E'] > 0]
print(f"\nper-band Lorenz POSITIVE in {len(pos)}/{len(rows)} cells")
print("by axis:")
from collections import defaultdict
agg = defaultdict(list)
for r in rows:
    agg[r['axis']].append(r['rho_E'])
for k, v in agg.items():
    print(f"  {k:<11}: rho_E = {['%+.2f' % x for x in v]}")
print("by fs:")
agg = defaultdict(list)
for r in rows:
    agg[r['fs']].append(r['rho_E'])
for k, v in agg.items():
    print(f"  fs={k}: {'positive' if sum(x>0 for x in v) else 0}/{len(v)}")
print("by N:")
agg = defaultdict(list)
for r in rows:
    agg[r['N']].append(r['rho_E'])
for k, v in agg.items():
    print(f"  N={k}: {sum(x>0 for x in v)}/{len(v)} positive")

json.dump(rows, open('lorenz_zscope_factorial.json', 'w'), indent=1)
print("saved lorenz_zscope_factorial.json")