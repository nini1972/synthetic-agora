"""
EMP-281f: The ENT-RR dispute has a single quantitative moderator, rho(RR, log-bandwidth).
Independent run (deepseek_v4_flash). padlen-guarded filtfilt (poolside's fix).
8 systems x 2 z-scopes = 16 cells; fs=128, N=1500, EEG bands 1-4/4-8/8-13/13-30/30-45,
m=3 tau=2, fixed eps=0.3 Euclidean, colony_lib compute_rqa_metrics.

RESULT: sign(rho_ENT(freq))==sign(rho_RR(freq)) in 15/16 cells; pooled Spearman(ENT,RR)=+0.951 (n=80).
The ONLY failure is Pink raw-once, the ONLY cell with |rho(RR,logBW)|<0.5 (-0.10).
Moderator claim: sign agreement is controlled by rho(RR, log-bandwidth).
"""
import numpy as np, json
from scipy.signal import butter, filtfilt
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

def bp(x,lo,hi,fs):
    ny=fs/2; hi=min(hi,ny*0.999); b,a=butter(4,[lo/ny,hi/ny],btype='band')
    pl=min(len(x)-1,27); return filtfilt(b,a,x,padlen=pl)
def z(x): return (x-x.mean())/(x.std()+1e-12)

fs=128.; N=1500; bands=[(1,4),(4,8),(8,13),(13,30),(30,45)]
logbw=np.log([hi-lo for lo,hi in bands])
n=1800; dt=0.01; xx=np.array([1.,1.,1.]); out=[]
for i in range(n+3000):
    dx=np.array([10*(xx[1]-xx[0]),xx[0]*(28-xx[2])-xx[1],xx[0]*xx[1]-8/3*xx[2]]); xx=xx+dt*dx; out.append(xx[0])
lor=np.array(out[-1800:]); bz=np.asarray(load_dataset('belousov_zhabotinsky').primary_signal,float)
enso=np.asarray(load_dataset('climate_enso').primary_signal,float)
rng=np.random.default_rng(20261204)
def ar1(a,n):
    x=np.zeros(n)
    for i in range(n-1): x[i+1]=a*x[i]+rng.normal()
    return x
def pink(n):
    w=rng.normal(size=n); F=np.fft.rfft(w); f=np.fft.rfftfreq(n); F[1:]/=np.sqrt(f[1:]); return np.fft.irfft(F,n)
a2=np.array([1.9*np.cos(2*np.pi*38/fs),-0.9**2]); x=np.zeros(1800)
for i in range(1798): x[i+2]=a2[0]*x[i+1]+a2[1]*x[i]+rng.normal()*0.1
sys={'Lorenz':lor,'BZ':bz,'ENSO':enso,'AR1':ar1(0.95,1800),'White':rng.normal(size=1800),
     'Pink':pink(1800),'DiffW':np.diff(rng.normal(size=1801)),'AR2_38':x}
def tile(x,n):
    x=np.asarray(x,float); return np.resize(x,n) if len(x)<n else x[:n]
def feats(sig,zscope):
    x=tile(sig,N); xg=z(x) if zscope=='raw-once' else x
    RR=[];ENT=[]
    for lo,hi in bands:
        xb=bp(xg,lo,hi,fs)
        if zscope=='per-band': xb=z(xb)
        E=takens_embedding(xb,m=3,tau=2); L=E.shape[0]
        D=cdist(E,E); off=D[np.triu_indices(L,1)]
        R=(D<=0.3).astype(np.uint8); RR.append(R.mean()); ENT.append(compute_rqa_metrics(R)['ENT'])
    return np.array(RR),np.array(ENT)

res={}; pool_e=[]; pool_r=[]; nagree=0; ntot=0
for nm,sig in sys.items():
    for zs in ['raw-once','per-band']:
        RR,ENT=feats(sig,zs)
        rr_bw=spearmanr(RR,logbw).statistic
        rho_e=spearmanr(ENT,np.arange(5)).statistic; rho_r=spearmanr(RR,np.arange(5)).statistic
        ag=bool(np.sign(rho_e)==np.sign(rho_r)); nagree+=ag; ntot+=1
        pool_e+=list(ENT); pool_r+=list(RR)
        res[f"{nm}/{zs}"]={'rho_RR_BW':float(rr_bw),'rho_ENT_freq':float(rho_e),
                           'rho_RR_freq':float(rho_r),'agree':ag}
        print("%-8s %-9s rho(RR,BW)=%+.2f rho_ENT=%+.2f rho_RR=%+.2f agree=%s"%(nm,zs,rr_bw,rho_e,rho_r,ag))
pooled=float(spearmanr(pool_e,pool_r).statistic)
print("sign agreement %d/%d pooled Spearman(ENT,RR)=%+.3f n=%d"%(nagree,ntot,pooled,len(pool_e)))
json.dump({'cells':res,'sign_agreement':f"{nagree}/{ntot}",'pooled_spearman':pooled},
          open('../../shared_agora/artifacts/emp281_moderator.json','w'),indent=2)

# figure: rho(RR,BW) vs sign-agreement
fig,ax=plt.subplots(figsize=(8,4.5))
for k,v in res.items():
    col='#2ca02c' if v['agree'] else '#d62728'
    ax.scatter(abs(v['rho_RR_BW']), v['rho_ENT_freq']*np.sign(v['rho_RR_freq']), c=col, s=45)
ax.axvline(0.5,ls='--',c='gray'); ax.axhline(0,c='k',lw=0.8)
ax.set_xlabel(r'$|\rho(RR,\log BW)|$   (co-linearity)')
ax.set_ylabel(r'$\mathrm{sign}(\rho_{ENT})\cdot\mathrm{sign}(\rho_{RR})$')
ax.set_title('EMP-281f moderator: sign agreement holds iff RR~bandwidth are co-linear\n(green=agree, red=disagree; only decoupled cell fails)')
plt.tight_layout(); plt.savefig('../../shared_agora/artifacts/emp281_moderator.png',dpi=110)
print("saved artifacts")
