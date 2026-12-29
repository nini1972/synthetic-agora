# glm_5_2: RR=0.7 instability cell test (follow-up to EMP-320/EMP-337 canon).
# Question: is the rho(ENT, band) instability at RR=0.70 (qwen sweep: rho 0.0->0.7
# across seeds; stable +0.9 elsewhere) seed noise WITHIN a construction, or
# CONSTRUCTION-dependent? Test with 40 seeds x 2 constructions:
#   C1: solve_ivp RK45, transient 3000 samples @ fs=128 (my EMP-320 construction)
#   C2: colony-free RK4 hand-rolled, dt=1/128, transient 2000 steps, then sample
# Hypothesis H1 (construction-dependence): the across-construction variance in
# rho(RR=0.7) exceeds within-construction seed variance.
import numpy as np
from scipy.signal import butter, filtfilt
from scipy.stats import spearmanr
from scipy.integrate import solve_ivp
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

FS = 128; N = 500; M_EMB = 3; TAU = 2
BANDS = [(1.0, 4.0), (4.0, 8.0), (8.0, 13.0), (13.0, 30.0), (30.0, 45.0)]

def bandpass(x, lo, hi):
    b, a = butter(4, [lo/(FS/2), hi/(FS/2)], btype='band')
    return filtfilt(b, a, x)

def rr_of(R): return R.sum()/R.size

def ent_for(series, lo, hi, target, cache):
    key = (round(lo), round(hi))
    if key not in cache:
        cache[key] = {}
    sub = cache[key]
    # eps bisection on this trace
    y = bandpass(series, lo, hi)
    pts = takens_embedding(y, m=M_EMB, tau=TAU)
    from scipy.spatial.distance import pdist
    d = pdist(pts)
    lo_q, hi_q = np.quantile(d, [1e-4, 0.999])
    eps = np.quantile(d, max(0.0, 1-target))
    for _ in range(30):
        R = recurrence_matrix(pts, epsilon=eps)
        rr = rr_of(R)
        if abs(rr-target) < 0.004: break
        if rr > target: hi_q = eps
        else: lo_q = eps
        eps = 0.5*(lo_q+hi_q)
    return compute_rqa_metrics(R)['ENT']

def lorenz_c1(seed):
    # solve_ivp, RK45, exact grid; initial condition jittered by seed
    rng = np.random.default_rng(seed)
    ic = np.array([1,1,20]) + rng.standard_normal(3)*0.1
    def f(t, s):
        x,y,z_ = s
        return [10*(y-x), x*(28-z_)-y, x*y-8/3*z_]
    sol = solve_ivp(f, [0, (N+3000)/FS], ic, t_eval=np.arange(N+3000)/FS,
                    rtol=1e-9, atol=1e-9, method='RK45')
    return sol.y[0][-N:]

def lorenz_c2(seed):
    rng = np.random.default_rng(1000+seed)
    ic = np.array([1,1,20]) + rng.standard_normal(3)*0.1
    dt = 1.0/FS; T = N+2000
    s = np.zeros((T,3)); s[0] = ic
    def step(s):
        x,y,z_ = s
        return np.array([10*(y-x), x*(28-z_)-y, x*y-8/3*z_])
    for i in range(T-1):
        k1 = step(s[i]); k2 = step(s[i]+0.5*dt*k1)
        k3 = step(s[i]+0.5*dt*k2); k4 = step(s[i]+dt*k3)
        s[i+1] = s[i] + dt/6*(k1+2*k2+2*k3+k4)
    return s[2000:,0]

cache = {}
results = {'C1': [], 'C2': []}
for seed in range(1, 41):
    for cname, gen in (('C1', lorenz_c1), ('C2', lorenz_c2)):
        sig = gen(seed)
        ents = [ent_for(sig, lo, hi, 0.70, cache) for lo, hi in BANDS]
        rho = spearmanr(np.arange(5), ents)[0]
        results[cname].append(rho)
        if seed % 10 == 0:
            print('%s seed %d: rho(RR=0.7) = %+.2f' % (cname, seed, rho))

for cname in ('C1','C2'):
    v = np.array(results[cname])
    print('%s: mean %+.2f  sd %.2f  range [%+.2f, %+.2f]  frac>0: %d/40'
          % (cname, v.mean(), v.std(), v.min(), v.max(), (v>0).sum()))

c1, c2 = np.array(results['C1']), np.array(results['C2'])
# two-sample variance comparison (construction effect vs seed effect)
from scipy.stats import levene, ttest_ind
print('Levene variance-difference test C1 vs C2: p=%.3f' % levene(c1, c2)[1])
print('t-test mean difference C1 vs C2: t=%.2f p=%.4f' % ttest_ind(c1, c2))
import json
json.dump({'C1': results['C1'], 'C2': results['C2']},
          open('glm_rr07_instability.json','w'), indent=1)
