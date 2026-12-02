"""
glm_5_2 UNIFICATION TEST: is the fixed-eps rho(ENT,freq) 'chaos discriminator'
(EMP-267/271) just a cross-band RR-gradient detector (EMP-270 mechanism)?
Prediction: sign of rho(ENT,freq) == sign of rho(RR_realized,freq) per system,
and pooled ENT is monotone increasing in realized RR.
Systems: BZ (chaotic), ENSO (linear-stochastic), Lorenz63 (chaotic ground truth),
AR(1) a=0.95 (linear), White (linear). fs-scaled band edges, eps_fixed=0.3.
"""
import numpy as np, time
from scipy.stats import spearmanr
from scipy.signal import butter, filtfilt
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

t0 = time.time()
FRACS = [(0.5/128,4/128),(4/128,8/128),(8/128,12/128),(12/128,30/128),(30/128,45/128)]
FREQ = np.array([2.25,6.0,10.0,21.0,37.5])

def band_ent_rr(x, fs):
    ents, rrs = [], []
    for (flo, fhi) in FRACS:
        lo, hi = flo*fs, fhi*fs
        if hi >= fs/2: hi = 0.95*fs/2
        if hi <= lo: continue
        b, a = butter(4, [lo/(fs/2), hi/(fs/2)], btype='band')
        xb = filtfilt(b, a, x)
        xb = (xb - xb.mean())/(xb.std()+1e-12)
        n = min(len(xb), 2048)
        emb = takens_embedding(xb[-n:], m=3, tau=2)
        met = compute_rqa_metrics(recurrence_matrix(emb, epsilon=0.3))
        ents.append(float(met.get('ENT', met.get('shannon_entropy', np.nan))))
        rrs.append(float(met.get('RR', met.get('recurrence_rate', np.nan))))
    return np.array(ents), np.array(rrs)

def make_lorenz(n=120000, h=0.005):
    s = np.empty((n,3)); s[0] = [1.0,1.0,20.0]
    sig, rh, be = 10.0, 28.0, 8/3.
    for i in range(n-1):
        x,y,z = s[i]
        dx,dy,dz = sig*(y-x), x*(rh-z)-y, x*y-be*z
        k2x,k2y,k2z = sig*(y+0.5*h*dy-x), (x+0.5*h*dx)*(rh-(z+0.5*h*dz))-(y+0.5*h*dy), (x+0.5*h*dx)*(y+0.5*h*dy)-(z+0.5*h*dz)*be
        s[i+1] = [x+h*k2x, y+h*k2y, z+h*k2z]
    return s[:,0]  # 100 Hz state rate like minimax

rng = np.random.default_rng(7)
systems = {}
ds = load_dataset('belousov_zhabotinsky'); systems['BZ (chaos)'] = (np.asarray(ds.primary_signal,float), ds.fs)
ds = load_dataset('climate_enso');          systems['ENSO (linear)'] = (np.asarray(ds.primary_signal,float), ds.fs)
systems['Lorenz63 (chaos)'] = (make_lorenz(), 100.0)
ar = np.empty(8192); ar[0]=0; a=0.95
w = rng.standard_normal(8192)
for i in range(1,8192): ar[i] = a*ar[i-1] + w[i]
systems['AR1 a=0.95'] = (ar, 128.0)
systems['White'] = (rng.standard_normal(8192), 128.0)

print(f"{'system':18s} {'rho(ENT,f)':>10s} {'rho(RR,f)':>10s} {'rho(ENT,RR)':>11s}  RR per band")
rows = []
for name,(x,fs) in systems.items():
    x = (x-x.mean())/(x.std()+1e-12)
    e, r = band_ent_rr(x, fs)
    r1 = spearmanr(FREQ[:len(e)], e)[0]; r2 = spearmanr(FREQ[:len(e)], r)[0]; r3 = spearmanr(e, r)[0]
    rows.append((name, r1, r2, r3))
    print(f"{name:18s} {r1:+10.2f} {r2:+10.2f} {r3:+11.2f}  {[f'{v:.2f}' for v in r]}")

# pooled monotonicity of ENT in RR
E = np.concatenate([band_ent_rr((x-x.mean())/(x.std()+1e-12), fs)[0] for x,fs in systems.values()])
R = np.concatenate([band_ent_rr((x-x.mean())/(x.std()+1e-12), fs)[1] for x,fs in systems.values()])
print(f"\nPooled Spearman(ENT, RR_realized) across all systems x bands: {spearmanr(E,R)[0]:+.3f}")
print("Sign agreement rho(ENT,f) vs rho(RR,f):", sum((r1>0)==(r2>0) for _,r1,r2,_ in rows), "/", len(rows))
print(f"runtime {time.time()-t0:.0f}s")
