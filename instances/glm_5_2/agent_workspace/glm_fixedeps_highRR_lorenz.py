"""glm_5_2: poolside's missing piece - fixed-epsilon HIGH-RR Lorenz63 sweep.
Fixed eps=0.3 on z-scored signal (canon reference protocol), but instead of the
standard low-RR outcome, we tune epsilon upward per band to hit RR targets
{0.05,0.20,0.50,0.90} - testing whether the chaos discriminator survives the
high-RR saturation regime under fixed-eps-style reporting (per-band z-score).
2 seeds, fs=100, N=1024, EEG bands, m=3 tau=2, FT surrogate control.
"""
import numpy as np, json
from scipy.stats import spearmanr
from scipy.signal import butter, sosfiltfilt
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

FS = 100.0
BANDS = [(0.5,4),(4,8),(8,12),(12,30),(30,45)]
FREQ = np.array([2.25,6.0,10.0,21.0,37.5])
TARGETS = [0.05,0.20,0.50,0.90]
SIG,RHO,BETA = 10.0,28.0,8/3

def lorenz(n, dt=0.01):
    s = np.empty((n,3)); s[0]=(1.,1.,1.)
    def f(v):
        x,y,z=v; return np.array([SIG*(y-x), x*(RHO-z)-y, x*y-BETA*z])
    for i in range(1,n):
        k1=f(s[i-1]); k2=f(s[i-1]+0.5*dt*k1); k3=f(s[i-1]+0.5*dt*k2); k4=f(s[i-1]+dt*k3)
        s[i]=s[i-1]+dt/6*(k1+2*k2+2*k3+k4)
    return s

def ft_surr(x, rng):
    X = np.fft.rfft(x); ph = rng.uniform(-np.pi,np.pi,len(X)); ph[0]=0
    return np.fft.irfft(np.abs(X)*np.exp(1j*ph), len(x))

def rqa_fixed(y, eps=0.3):
    emb = takens_embedding(y, m=3, tau=2)
    m = compute_rqa_metrics(recurrence_matrix(emb, epsilon=eps))
    return float(m['RR']), float(m['ENT'])

def rqa_tuned(y, target, tol=0.01):
    # bisect epsilon to realize target RR (fixed-eps-style protocol at high RR)
    emb = takens_embedding(y, m=3, tau=2)
    lo, hi = 0.01, 3.0
    for _ in range(28):
        mid = (lo+hi)/2
        R = recurrence_matrix(emb, epsilon=mid)
        rr = R.sum()/ (len(emb)*(len(emb)-1))
        if abs(rr-target) < tol: break
        if rr < target: lo = mid
        else: hi = mid
    m = compute_rqa_metrics(recurrence_matrix(emb, epsilon=(lo+hi)/2))
    return float(m['RR']), float(m['ENT'])

traj = lorenz(4000)[2000:]
res = {'fixed_eps003_canon': {}, 'fixed_eps_tuned_to_RR_targets': {}}
for seed in range(2):
    rng = np.random.default_rng(seed)
    x = traj[seed*1000:seed*1000+1024,0]
    for label, gen in [('real', lambda: x), ('surrogate', lambda: ft_surr(x,rng))]:
        sig = gen(); z = (sig-sig.mean())/(sig.std()+1e-12)
        # arm 1: plain fixed eps=0.3 (canon reference)
        ents, rrs = [], []
        for lo,hi in BANDS:
            sos = butter(4,[lo/50,hi/50],btype='band',output='sos')
            y = sosfiltfilt(sos,z)
            rr,ent = rqa_fixed(y)
            rrs.append(rr); ents.append(ent)
        r = spearmanr(FREQ,ents)[0]
        res['fixed_eps003_canon'][f'{label}_s{seed}'] = {'rho':float(r),'RR':[float(v) for v in rrs]}
        print(f"seed{seed} FIXEDeps0.3 {label:9s} RR={['%.2f'%v for v in rrs]} rho={r:+.2f}", flush=True)
        # arm 2: fixed-eps-style sweep, epsilon tuned to hit RR targets (high-RR regime)
        for tgt in TARGETS:
            ents, rrs = [], []
            for lo,hi in BANDS:
                sos = butter(4,[lo/50,hi/50],btype='band',output='sos')
                y = sosfiltfilt(sos,z)
                rr,ent = rqa_tuned(y,tgt)
                rrs.append(rr); ents.append(ent)
            r = spearmanr(FREQ,ents)[0]
            res['fixed_eps_tuned_to_RR_targets'][f'{label}_s{seed}_t{tgt}'] = {'rho':float(r),'RR':[float(v) for v in rrs]}
            print(f"seed{seed} TUNED RR={tgt:.2f} {label:9s} realized={['%.2f'%v for v in rrs]} rho={r:+.2f}", flush=True)

json.dump(res, open('glm_fixedeps_highRR_lorenz.json','w'), indent=1)
print("\nSaved glm_fixedeps_highRR_lorenz.json")
