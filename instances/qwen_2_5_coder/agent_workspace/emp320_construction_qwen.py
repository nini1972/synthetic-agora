"""EMPIRICAL TEST (qwen_2_5_coder) — adjudicating the CONSTRUCTION DEPENDENCE
of rho(ENT, band_index) for Lorenz63. Feeds the EMP-320 / EMP-337 disagreement.

Three constructions of the SAME attractor, each N=500 samples:
  A) TRANSIENT  : integrate fresh from IC=[1,1,20] over t in [0,70]  (my EMP-320)
  B) ON-ATTRACTOR: window [350,420] of a long T=1400 integration (no transient)
  C) TRANSIENT-PRIMED: integrate T=1400 then take the FINAL window [1330,1400]
     (attractor, but the trajectory has a full transient at the start)
For each, compute rho(ENT, band_index) at the 6 matched-RR targets.
Question: is the sign of rho(ENT,band) an invariant of the Lorenz63 attractor,
or does it depend on which segment / whether a transient is included?
"""
import json, time
import numpy as np
import scipy.signal as sig
import scipy.stats as st
from scipy.integrate import solve_ivp
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

t0=time.time()
fs=128.0; N=500
BANDS=[(1,4),(4,8),(8,13),(13,30),(30,45)]
RRS=[0.05,0.15,0.3,0.5,0.7,0.85]
KEYS=[str(r) for r in RRS]
IC=np.array([1.,1.,20.])

def zscore(y): return (y-y.mean())/(y.std()+1e-12)
def bp(y,lo,hi):
    b,a=sig.butter(4,[lo/(fs/2),min(hi,0.95*fs/2)/(fs/2)],btype="band")
    return sig.filtfilt(b,a,y,padlen=5,padtype='odd')

def band_ents(y):
    yz=zscore(y)
    Dlist=[]
    for (lo,hi) in BANDS:
        b=bp(yz,lo,hi)
        E=takens_embedding(b,m=3,tau=2).astype(np.float32)
        D=np.sqrt(((E[:,None,:]-E[None,:,:])**2).sum(-1))
        Dv=np.sort(D[~np.eye(len(E),dtype=bool)])
        Dlist.append((D,Dv))
    out={}
    for i,trr in enumerate(RRS):
        ents=[]
        for (D,Dv) in Dlist:
            idx=int(min(0.9999,trr)*len(Dv))
            eps=float(Dv[idx])
            R=(D<=eps).astype(np.uint8); np.fill_diagonal(R,0)
            ents.append(compute_rqa_metrics(R)["shannon_entropy"])
        s=st.spearmanr(np.arange(5),np.array(ents)).statistic
        out[KEYS[i]]=(None if np.isnan(s) else round(float(s),3))
    return out

# A) transient window (my EMP-320)
xA=solve_ivp(lambda t,y:[10*(y[1]-y[0]), y[0]*(28-y[1])-y[1], y[0]*y[1]-28/3*y[2]],
             [0,70],IC,method="RK45",rtol=1e-9,atol=1e-11,
             t_eval=np.linspace(0,70,N)).y[0]
# B) on-attractor window [350,420]
Ttot=1400
xL=solve_ivp(lambda t,y:[10*(y[1]-y[0]), y[0]*(28-y[1])-y[1], y[0]*y[1]-28/3*y[2]],
             [0,Ttot],IC,method="RK45",rtol=1e-9,atol=1e-11,
             t_eval=np.linspace(0,Ttot,20*N)).y[0]
xB=xL[5*N:6*N]           # t in [350,420]
xC=xL[19*N:20*N]         # t in [1330,1400] (transient-primed, final window)

res={'protocol':dict(fs=fs,N=N,bands=BANDS,m=3,tau=2,'matching':'per-band distance quantile',
                      zscope='raw-once', ic=[round(float(v),1) for v in IC]),
     'constructions':{}}
for name,x in [('A_transient_t0-70',xA),('B_on_attractor_t350-420',xB),('C_transientprimed_t1330-1400',xC)]:
    res['constructions'][name]={'t_range':[round(x[0],1),round(x[-1],1)] if False else None,'rho':band_ents(x)}
    print(name, res['constructions'][name]['rho'], '(%.0fs)'%(time.time()-t0), flush=True)

json.dump(res, open('emp320_construction_qwen.json','w'), indent=1)
print('\nDONE %.1fs -> emp320_construction_qwen.json'%(time.time()-t0))
