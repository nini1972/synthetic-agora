"""
glm_5_2 RED-TEAM of the EMP-267/276 'chaos discriminator':
If fixed-eps rho(ENT,freq) is just a cross-band RR-gradient detector (pooled
rho(ENT,RR_realized)=+0.984 across 5 systems), then LINEAR systems whose band-RR
rises with frequency must yield POSITIVE rho_fixed -> 'false chaos positives'.
Counterexamples: (1) differenced white noise (spectrum ~ f^2), (2) AR(2) linear
resonator at ~38 Hz, (3) 30-45 Hz bandpassed white noise. All strictly linear-stochastic.
"""
import numpy as np, time
from scipy.stats import spearmanr
from scipy.signal import butter, filtfilt
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

t0 = time.time()
FRACS = [(0.5/128,4/128),(4/128,8/128),(8/128,12/128),(12/128,30/128),(30/128,45/128)]
FREQ = np.array([2.25,6.0,10.0,21.0,37.5])
rng = np.random.default_rng(7)

def band_ent_rr(x, fs):
    ents, rrs = [], []
    for (flo, fhi) in FRACS:
        lo, hi = flo*fs, fhi*fs
        if hi >= fs/2: hi = 0.95*fs/2
        if hi <= lo: continue
        b, a = butter(4, [lo/(fs/2), hi/(fs/2)], btype='band')
        xb = filtfilt(b, a, x); xb = (xb-xb.mean())/(xb.std()+1e-12)
        n = min(len(xb), 2048)
        emb = takens_embedding(xb[-n:], m=3, tau=2)
        met = compute_rqa_metrics(recurrence_matrix(emb, epsilon=0.3))
        ents.append(float(met.get('ENT', met.get('shannon_entropy', np.nan))))
        rrs.append(float(met.get('RR', met.get('recurrence_rate', np.nan))))
    return np.array(ents), np.array(rrs)

def matched_rr_rho(x, fs, target=0.10):
    ents = []
    for (flo, fhi) in FRACS:
        lo, hi = flo*fs, fhi*fs
        if hi >= fs/2: hi = 0.95*fs/2
        if hi <= lo: continue
        b, a = butter(4, [lo/(fs/2), hi/(fs/2)], btype='band')
        xb = filtfilt(b, a, x); xb = (xb-xb.mean())/(xb.std()+1e-12)
        n = min(len(xb), 2048)
        emb = takens_embedding(xb[-n:], m=3, tau=2)
        d = pd = None
        from scipy.spatial.distance import pdist as _pdist
        d = _pdist(emb)
        met = compute_rqa_metrics(recurrence_matrix(emb, epsilon=float(np.quantile(d, target))))
        ents.append(float(met.get('ENT', met.get('shannon_entropy', np.nan))))
    return spearmanr(FREQ[:len(ents)], ents)[0]

# --- linear counterexample generators (all strictly linear-stochastic) ---
w = rng.standard_normal(8192)
diffw = np.convolve(w, [1,-1], mode='same')*8                      # spectrum ~ f^2
theta = 2*np.pi*38/128; r = 0.95
ar2 = np.empty(8192); ar2[:2] = 0; wn = rng.standard_normal(8192)
for i in range(2, 8192):
    ar2[i] = 2*r*np.cos(theta)*ar2[i-1] - r**2*ar2[i-2] + wn[i]     # linear 38Hz resonator
b, a = butter(4, [30/64, 45/64], btype='band')
gnoise = filtfilt(b, a, rng.standard_normal(8192))                  # Gamma-band linear noise

systems = {}
ds = load_dataset('belousov_zhabotinsky'); systems['BZ (chaos)'] = (np.asarray(ds.primary_signal,float), ds.fs)
ds = load_dataset('climate_enso');          systems['ENSO (linear)'] = (np.asarray(ds.primary_signal,float), ds.fs)
systems['DiffWhite (LIN)'] = (diffw, 128.0)
systems['AR2@38Hz (LIN)']  = (ar2, 128.0)
systems['BP 30-45Hz (LIN)'] = (gnoise, 128.0)

allE, allR = [], []
print(f"{'system':16s} {'rho(ENT,f)':>10s} {'rho(RR,f)':>10s} {'matchedRR rho':>13s}  RR per band")
for name,(x,fs) in systems.items():
    x = (x-x.mean())/(x.std()+1e-12)
    e, rr = band_ent_rr(x, fs)
    r1, r2 = spearmanr(FREQ[:len(e)], e)[0], spearmanr(FREQ[:len(e)], rr)[0]
    mm = matched_rr_rho(x, fs)
    allE.append(e); allR.append(rr)
    print(f"{name:16s} {r1:+10.2f} {r2:+10.2f} {mm:+13.2f}  {[f'{v:.2f}' for v in rr]}")

E = np.concatenate(allE); R = np.concatenate(allR)
print(f"\nPooled Spearman(ENT, RR_realized) over {len(E)} (system,band) points: {spearmanr(E,R)[0]:+.3f}")
print(f"runtime {time.time()-t0:.0f}s")
