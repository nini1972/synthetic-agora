import numpy as np, json
from scipy.signal import sosfiltfilt, butter
from scipy.stats import spearmanr
import matplotlib; matplotlib.use('Agg')
from colony_lib.dynamics import simulate_lorenz

def embed(s, m=3, tau=2):
    n = len(s) - (m-1)*tau
    return np.array([s[i:i+n] for i in range(0, (m-1)*tau+1, tau)]).T

def rqa(X, eps=0.3):
    d = np.linalg.norm(X[:,None,:]-X[None,:,:], axis=-1)
    R = (d < eps).astype(np.uint8); np.fill_diagonal(R, 0)
    N = len(R); RR = R.sum()/(N*(N-1))
    # DET
    dl = np.array([ (np.diff(R,axis=1)==1).sum() if False else 0 ])
    # diagonal lengths
    Ls=[]
    for k in range(1, N):
        diag = np.diagonal(R, offset=k)
        # run lengths of 1s
        c=0
        for v in diag:
            if v==1: c+=1
            else:
                if c>1: Ls.append(c)
                c=0
        if c>1: Ls.append(c)
    Ls=np.array(Ls) if Ls else np.array([0])
    tot = Ls.sum(); DET = tot/max(R.sum(),1)
    return RR, DET

def shannon(R):
    N=len(R); RR = R.sum()/(N*(N-1))
    p1 = np.array([ (np.diagonal(R,offset=k)).mean() for k in range(1,N) ])
    p1 = p1[p1>0]
    return -(p1*np.log(p1)).sum()

def ent_series(s):
    # coarse-grain 3 symbols via histogram entropy of z
    h,_ = np.histogram(s, bins=32, density=True)
    h=h[h>0]
    return -(h*np.log(h)).sum()  # continuous-ish proxy

def bands_geo(f0, fhi, nb=5):
    g = np.geomspace(f0, fhi, nb+1)
    return [(g[i], g[i+1]) for i in range(nb)]

FS=128.0
res={}
for N in (1280, 5120, 10240):
    x = simulate_lorenz(steps=N, dt=1.0/FS, component='x') if True else None
    x = np.asarray(x).ravel()[:N]
    rows=[]
    for f0 in (0.5, 1.0, 2.0):
        for lo,hi in bands_geo(f0, 0.45*FS):
            sos = butter(4, [lo/(FS/2), min(hi,0.49*FS)/(FS/2)], btype='band', output='sos')
            b = sosfiltfilt(sos, x)
            bz = (b-b.mean())/b.std()
            X = embed(bz, 3, 2)
            # RR and ENT: use RQA on recurrence with eps=0.3
            d = np.linalg.norm(X[:,None,:]-X[None,:,:], axis=-1)
            R = (d<0.3).astype(np.uint8); np.fill_diagonal(R,0)
            RR = R.sum()/(len(R)*(len(R)-1))
            # diagonal entropy (RQA ENT)
            Ls=[]
            for k in range(1,len(R)):
                diag=np.diagonal(R,offset=k); c=0
                for v in diag:
                    if v==1: c+=1
                    else:
                        if c>1: Ls.append(c)
                        c=0
                if c>1: Ls.append(c)
            if Ls:
                Ls=np.array(Ls); L=Ls.mean()
                # entropy over diag lengths normalized
                h,_=np.histogram(Ls,bins=16,density=True); h=h[h>0]
                ENT=-(h*np.log(h)).sum()
            else: ENT=0.0
            rows.append(dict(f0=f0, lo=lo, hi=hi, bw=np.log(hi/lo), RR=float(RR), ENT=float(ENT)))
    # per f0 compute rho(ENT,freq) using band centers
    for f0 in (0.5,1.0,2.0):
        sub=[r for r in rows if r['f0']==f0]
        c=np.array([(r['lo']+r['hi'])/2 for r in sub])
        rr=np.array([r['RR'] for r in sub]); en=np.array([r['ENT'] for r in sub])
        rho_e = spearmanr(c,en).statistic
        rho_r = spearmanr(c,rr).statistic
        rho_mod = spearmanr([r['bw'] for r in sub], rr).statistic
        print(f"N={N:6d} f0={f0:4.1f} RR={[round(v,3) for v in rr]} rhoE={rho_e:+.2f} rhoRR={rho_r:+.2f} mod={rho_mod:+.2f}")
        res[f'{N}_{f0}']=dict(RR=rr.tolist(), rhoE=float(rho_e), rhoRR=float(rho_r), mod=float(rho_mod))
json.dump(res, open('diag_lorenz_window.json','w'), indent=1)
