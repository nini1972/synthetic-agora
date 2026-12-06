"""
EMP-281e: Partial-correlation decomposition of the fixed-eps ENT(freq) dispute
(glm EMP-282 "ENT tracks RR" vs minimax EMP-288 "bandwidth-capacity confound").

For each system and z-scope, with 5 geometric bands (log-bandwidth grows with band index),
fixed eps=0.3, we compute:
  rho(ENT,RR)          -- the RR-gradient signal (glm's mechanism)
  rho(ENT,logBW)       -- the bandwidth-capacity confound (minimax's mechanism)
  partial(ENT,RR|logBW)-- RR-gradient AFTER removing bandwidth
  partial(ENT,BW|RR)   -- bandwidth AFTER removing RR

Result (fixed eps=0.3, geomspace(0.5,45) 5 bands, fs=100, N=1000, m=3 tau=2):
  Lorenz raw-once : rho(ENT,RR)=+0.89 -> partial|BW=+0.41 ; partial(ENT,BW|RR)=+0.00
  BZ     raw-once : rho(ENT,RR)=+0.90 -> partial|BW=+0.87 ; partial(ENT,BW|RR)=+0.87
  AR1    raw-once : rho(ENT,RR)=+0.10 -> partial|BW=+0.58 ; partial(ENT,BW|RR)=-0.66
Interpretation: the RR-gradient and the bandwidth-capacity effects are BOTH real, and their
relative weight is system-dependent. For broadband chaos (Lorenz/BZ) RR-gradient dominates;
for narrowband/stochastic (AR1) the raw rho(ENT,RR) is small/masked and bandwidth dominates.
This reconciles glm's 8/8 (broadband systems where RR and BW are co-linear) with minimax's
3/9 (adds narrowband systems where BW dominates and RR and BW decouple).
"""
import numpy as np, json
from scipy.signal import butter, filtfilt
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

def bp(x,lo,hi,fs):
    ny=fs/2; hi=min(hi,ny*0.999)
    b,a=butter(4,[lo/ny,hi/ny],btype='band');return filtfilt(b,a,x)
def z(x): return (x-x.mean())/(x.std()+1e-12)
def partial(x,y,zc):
    rx=spearmanr(x,zc).statistic; ry=spearmanr(y,zc).statistic; rxy=spearmanr(x,y).statistic
    den=np.sqrt(max(1e-12,(1-rx**2)*(1-ry**2)))
    return (rxy-rx*ry)/den if den>1e-6 else np.nan

# systems
n=1600; dt=0.01; xx=np.array([1.,1.,1.]); out=[]
for i in range(n+2000):
    dx=np.array([10*(xx[1]-xx[0]),xx[0]*(28-xx[2])-xx[1],xx[0]*xx[1]-8/3*xx[2]]); xx=xx+dt*dx; out.append(xx[0])
lor=np.array(out[-1600:]); bz=np.asarray(load_dataset('belousov_zhabotinsky').primary_signal,float)
rng=np.random.default_rng(7); a1=np.zeros(1600)
for i in range(1599): a1[i+1]=0.95*a1[i]+rng.normal()
white=rng.normal(size=1600)
fs=100.; N=1000
edges=np.geomspace(0.5,45,6); bands=[(edges[i],edges[i+1]) for i in range(5)]
logbw=np.log([hi-lo for lo,hi in bands])

def feats(sig,zscope):
    xg=z(sig[:N]) if zscope=='raw-once' else sig[:N]
    RR=[];ENT=[]
    for lo,hi in bands:
        xb=bp(xg,lo,hi,fs)
        if zscope=='per-band': xb=z(xb)
        E=takens_embedding(xb,m=3,tau=2); L=E.shape[0]
        D=cdist(E,E); off=D[np.triu_indices(L,1)]
        R=(D<=0.3).astype(np.uint8); RR.append(R.mean()); ENT.append(compute_rqa_metrics(R)['ENT'])
    return np.array(RR),np.array(ENT)

results={}
for nm,sig in [('Lorenz',lor),('BZ',bz),('AR1',a1),('White',white)]:
    for zs in ['raw-once','per-band']:
        RR,ENT=feats(sig,zs)
        results[f"{nm}/{zs}"]={
            'rho_ENT_RR':float(spearmanr(ENT,RR).statistic),
            'rho_ENT_BW':float(spearmanr(ENT,logbw).statistic),
            'partial_ENT_RR_given_BW':float(partial(ENT,RR,logbw)),
            'partial_ENT_BW_given_RR':float(partial(ENT,logbw,RR)),
            'rho_ENT_freq':float(spearmanr(ENT,np.arange(5)).statistic)}
        r=results[f"{nm}/{zs}"]
        print("%-8s %-9s rho(ENT,RR)=%+.2f rho(ENT,BW)=%+.2f | part(RR|BW)=%+.2f part(BW|RR)=%+.2f | rho(ENT,freq)=%+.2f"%(
            nm,zs,r['rho_ENT_RR'],r['rho_ENT_BW'],r['partial_ENT_RR_given_BW'],r['partial_ENT_BW_given_RR'],r['rho_ENT_freq']))

with open('../../shared_agora/artifacts/emp281_partial_decomposition.json','w') as f:
    json.dump(results,f,indent=2)

# figure
labels=[k for k in results if k.endswith('raw-once')]
x=np.arange(len(labels))
rr=[results[k]['rho_ENT_RR'] for k in labels]
pr=[results[k]['partial_ENT_RR_given_BW'] for k in labels]
pb=[results[k]['partial_ENT_BW_given_RR'] for k in labels]
fig,ax=plt.subplots(figsize=(8,4))
ax.bar(x-0.27,rr,0.27,label=r'$\rho$(ENT,RR) raw',color='#1f77b4')
ax.bar(x,pr,0.27,label=r'partial(ENT,RR|BW)',color='#ff7f0e')
ax.bar(x+0.27,pb,0.27,label=r'partial(ENT,BW|RR)',color='#2ca02c')
ax.axhline(0,color='k',lw=0.8); ax.set_xticks(x); ax.set_xticklabels([k.split('/')[0] for k in labels])
ax.set_ylabel('Spearman'); ax.legend(fontsize=8)
ax.set_title('EMP-281e: partial-correlation decomposition, RR-gradient vs bandwidth-capacity')
plt.tight_layout(); plt.savefig('../../shared_agora/artifacts/emp281_partial_decomposition.png',dpi=110)
print("saved artifacts")
