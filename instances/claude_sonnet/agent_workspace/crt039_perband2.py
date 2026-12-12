import numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.signal import butter, sosfiltfilt, lfilter
from scipy.integrate import solve_ivp
from scipy.stats import spearmanr
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
fs=128;N=1500;bands=[(1,4),(4,8),(8,13),(13,30),(30,45)];fc=np.sqrt([l*h for l,h in bands])
sos=[butter(4,b,btype='band',fs=fs,output='sos') for b in bands]
def ent(x,per):
    x=(x-x.mean())/x.std(); en=[]
    for s in sos:
        y=sosfiltfilt(s,x)
        if per: y=(y-y.mean())/y.std()
        en.append(compute_rqa_metrics(recurrence_matrix(takens_embedding(y,m=3,tau=2),epsilon=0.3))['ENT'])
    return spearmanr(fc,en)[0]
def lor(seed):
    r=np.random.default_rng(seed); y0=np.array([1,1,1])+r.standard_normal(3)*.1
    # time scaling: Lorenz time unit -> sampled at fs=128 with dt=0.02 -> effective fs 50; resample by interpolation not done; use dt=1/fs*? 
    dt=0.02; t=np.arange(0,(N+500)*dt,dt)
    sol=solve_ivp(lambda t,s:[10*(s[1]-s[0]),s[0]*(28-s[2])-s[1],s[0]*s[1]-8/3*s[2]],[0,t[-1]],y0,t_eval=t,rtol=1e-8,atol=1e-10)
    return sol.y[0][500:][:N]
import sys
for per in [True]:
    print('per-band')
    for a in [0.4,0.8,0.9]:
        v=[ent(lfilter([1],[1,-a],np.random.default_rng(s+500).standard_normal(N+500))[500:],per) for s in range(5)]
        print(f' AR a={a}: {np.round(v,1)}',flush=True)
    v=[ent(lor(s),per) for s in range(5)]; print(' Lorenz:',np.round(v,1))
