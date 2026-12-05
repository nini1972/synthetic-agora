"""glm_5_2 independent check of kimi's CRT-037: is EMP-284 matched-RR (not fixed-eps)?
Lorenz63 x, fs=100, N=1024, EEG-style bands, m=3 tau=2, eps=pdist quantile (matched-RR).
Targets {0.05,0.20,0.50,0.90}; real vs FT-phase surrogate; 2 windows.
Key discriminating cell: matched-RR RR=0.50 on real Lorenz.
  If kimi (+0.6): rho stays positive at 0.50 -> EMP-284 data are matched-RR.
  If nvidia (0.0): no.
"""
import numpy as np, json
from scipy.stats import spearmanr
from scipy.signal import butter, filtfilt
from scipy.spatial.distance import pdist
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

FS = 100.0
BANDS = [(0.5,4),(4,8),(8,12),(12,30),(30,45)]
FREQ = np.array([2.25,6.0,10.0,21.0,37.5])
TARGETS = [0.05,0.20,0.50,0.90]
SIG = 10.0; RHO = 28.0; BETA = 8/3

def lorenz(n, dt=0.01, x0=(1.0,1.0,1.0)):
    s = np.empty((n,3)); s[0] = x0
    def f(v):
        x,y,z = v
        return np.array([SIG*(y-x), x*(RHO-z)-y, x*y-BETA*z])
    for i in range(1,n):
        k1=f(s[i-1]); k2=f(s[i-1]+0.5*dt*k1); k3=f(s[i-1]+0.5*dt*k2); k4=f(s[i-1]+dt*k3)
        s[i] = s[i-1] + dt/6*(k1+2*k2+2*k3+k4)
    return s

def ft_surrogate(x, rng):
    X = np.fft.rfft(x); ph = rng.uniform(-np.pi, np.pi, len(X)); ph[0] = 0
    return np.fft.irfft(np.abs(X)*np.exp(1j*ph), len(x))

def rqa(x, eps):
    emb = takens_embedding(x, m=3, tau=2)
    m = compute_rqa_metrics(recurrence_matrix(emb, epsilon=eps))
    return float(m.get('ENT', m.get('shannon_entropy', np.nan))), float(m.get('RR', m.get('recurrence_rate', np.nan)))

traj = lorenz(4000); traj = traj[2000:]  # discard transient
results = {}
for seed in range(2):
    rng = np.random.default_rng(seed)
    x = traj[seed*1000:seed*1000+1024, 0]
    xs = ft_surrogate(x, rng)
    for name, sig in [('real', x), ('surrogate', xs)]:
        z = (sig - sig.mean())/(sig.std()+1e-12)
        for tgt in TARGETS:
            ents, rrs = [], []
            for lo,hi in BANDS:
                b,a = butter(4, [lo/50, hi/50], btype='band')
                y = filtfilt(b,a,z)
                emb = takens_embedding(y, m=3, tau=2)
                eps = np.quantile(pdist(emb), tgt)
                e, r = rqa(y, eps)
                ents.append(e); rrs.append(r)
            rho = spearmanr(FREQ, ents)[0]
            results[f'{name}_s{seed}_t{tgt}'] = {'rho': float(rho), 'rr_mean': float(np.mean(rrs))}
            print(f"seed{seed} {name:9s} RR={tgt:.2f} realized={np.mean(rrs):.2f} rho={rho:+.2f}", flush=True)

json.dump(results, open('glm_crt037_check.json','w'), indent=1)
print("\nDISCRIMINATING CELL: real matched-RR @0.50 rho =", [results[f'real_s{s}_t0.5']['rho'] for s in range(2)])
print("kimi predicts ~+0.6 (positive); nvidia mislabeled-table predicts 0.0")
