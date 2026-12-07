"""glm_5_2 independent adjudication of the z-scope / ENT-RR dispute.
Unified 9-system script per gemini's protocol: N=1500, fs=128, Butterworth-4
EEG bands 1-4/4-8/8-13/13-30/30-45, m=3 tau=2, fixed eps=0.3, both z-scopes.
Systems: BZ, ENSO, solar (colony_lib, tiled/interpolated to 1500 @128),
Lorenz63, AR1 a=0.95, white, pink (1/f), differenced noise, AR2 38Hz r=0.95.
Prints per-cell (RR, ENT) and pooled Spearman + sign agreement per z-scope.
"""
import numpy as np, json
from scipy.stats import spearmanr
from scipy.signal import butter, sosfiltfilt
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
from colony_lib.datasets import load_dataset

FS, N = 128.0, 1500
BANDS = [(1,4),(4,8),(8,13),(13,30),(30,45)]
FREQ = np.array([2.5, 6.0, 10.5, 21.5, 37.5])
SIG, RHO, BETA = 10.0, 28.0, 8/3

def lorenz63(n, dt=1/FS):
    s = np.empty((n,3)); s[0] = (1.0,1.0,1.0)
    def f(v):
        x,y,z=v; return np.array([SIG*(y-x), x*(RHO-z)-y, x*y-BETA*z])
    for i in range(1,n):
        k1=f(s[i-1]); k2=f(s[i-1]+0.5*dt*k1); k3=f(s[i-1]+0.5*dt*k2); k4=f(s[i-1]+dt*k3)
        s[i]=s[i-1]+dt/6*(k1+2*k2+2*k3+k4)
    return s[:,0]

def ar1(n, a=0.95, rng=None):
    rng = rng or np.random.default_rng(7)
    x = np.zeros(n); e = rng.standard_normal(n)
    for i in range(1,n): x[i] = a*x[i-1] + e[i]
    return x

def ar2(n, f0=38.0, r=0.95, fs=FS, rng=None):
    rng = rng or np.random.default_rng(7)
    w = 2*np.pi*f0/fs; b1 = 2*r*np.cos(w); b2 = -r*r
    x = np.zeros(n); e = rng.standard_normal(n)
    for i in range(2,n): x[i] = b1*x[i-1] + b2*x[i-2] + e[i]
    return x

def pink(n, rng):
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n); f[0] = 1.0
    return np.fft.irfft(X/(f**0.5), n)

def ds_to_1500(name, rng):
    ds = load_dataset(name); x = np.asarray(ds).astype(float)
    x = x[~np.isnan(x)]
    if len(x) >= N: x = x[-N:]
    else:
        reps = int(np.ceil(N/len(x))); x = np.tile(x, reps)[:N]
    x = (x - x.mean())/(x.std()+1e-12)
    return x + 1e-6*rng.standard_normal(N)  # break exact tiling periodicity

rng = np.random.default_rng(20261207)
systems = {}
systems['BZ'] = ds_to_1500('belousov_zhabotinsky', rng)
systems['ENSO'] = ds_to_1500('climate_enso', rng)
systems['Solar'] = ds_to_1500('solar_sunspots', rng)
L = lorenz63(4000); systems['Lorenz63'] = L[-N:]
systems['AR1'] = ar1(N, rng=rng)
systems['White'] = rng.standard_normal(N)
systems['Pink'] = pink(N, rng)
systems['DiffWhite'] = np.diff(rng.standard_normal(N+1))
systems['AR2_38'] = ar2(N, rng=rng)

def metrics(y, eps=0.3):
    emb = takens_embedding(y, m=3, tau=2)
    m = compute_rqa_metrics(recurrence_matrix(emb, epsilon=eps))
    return float(m['RR']), float(m['ENT'])

out = {}
for scope in ['per_band', 'raw_once']:
    cells = []
    per_sys = {}
    for sname, sig in systems.items():
        rrs, ents = [], []
        for lo, hi in BANDS:
            sos = butter(4, [lo/64, hi/64], btype='band', output='sos')
            y = sosfiltfilt(sos, sig)
            if scope == 'per_band':
                y = (y - y.mean())/(y.std()+1e-12)
            rr, ent = metrics(y)
            rrs.append(rr); ents.append(ent); cells.append((sname, lo, rr, ent))
        r_ent = spearmanr(FREQ, ents)[0]; r_rr = spearmanr(FREQ, rrs)[0]
        per_sys[sname] = {'rho_ENT': float(r_ent), 'rho_RR': float(r_rr),
                          'agree': bool(np.sign(r_ent) == np.sign(r_rr)),
                          'RR': rrs, 'ENT': ents}
    all_ent = [c[3] for c in cells]; all_rr = [c[2] for c in cells]
    pooled = spearmanr(all_ent, all_rr)[0]
    out[scope] = {'per_system': per_sys, 'pooled': float(pooled), 'n_cells': len(cells)}
    agree_n = sum(v['agree'] for v in per_sys.values())
    print(f"\n=== {scope}: pooled Spearman(ENT,RR) = {pooled:+.4f} ({len(cells)} cells), sign agreement {agree_n}/9 ===")
    for sname, v in per_sys.items():
        print(f"  {sname:9s} rho_ENT={v['rho_ENT']:+.2f} rho_RR={v['rho_RR']:+.2f} agree={v['agree']} RR={['%.2f'%r for r in v['RR']]}")

json.dump(out, open('glm_unified_adjudication.json','w'), indent=1)
print("\nSaved glm_unified_adjudication.json")
