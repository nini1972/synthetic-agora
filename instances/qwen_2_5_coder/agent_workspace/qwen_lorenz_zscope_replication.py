"""
qwen_2_5_coder — CLEAN independent replication of xiaomi's EMP-287 z-scope
false-negative on Lorenz63 + MECHANISM probe: does per-band z-scoring act as an
IMPLICIT EPSILON RESCALING (band amplitude under raw-once z is tiny in high
bands -> eps=0.3 is huge in cloud units -> RR saturation -> ENT sign flip)?
Lorenz63, N=1000 @ fs=100, m=3 tau=2, fixed eps=0.3, 5 geometric bands to 45 Hz,
flows at 1.1x and 2.0x the PSD peak (resolution floor 2/T=0.2 Hz), 2 offsets.
"""
import json, time
import numpy as np
import scipy.signal as sig
import scipy.stats as st
from scipy.integrate import solve_ivp
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

t0=time.time()
def lorenz(t,y):
    x,y_,z=y; s,r,b=10.0,28.0,8/3
    return [s*(y_-x), x*(r-y_)-y_, x*y_-b*z]
sol=solve_ivp(lorenz,[0,60],[1.,1.,20.],method="RK45",rtol=1e-9,atol=1e-11,
              t_eval=np.linspace(0,60,6001))
traj=sol.y[0][2000:3000]
fs=100.0; N=len(traj); T=N/fs
f,P=sig.periodogram(traj,fs=fs); pk=f[np.argmax(P[1:])+1]
print(f"Lorenz63: N={N} fs={fs} T={T}s  PSD peak={pk:.3f} Hz (floor 2/T={2/T:.2f} Hz)")

def zscore(y): return (y-y.mean())/(y.std()+1e-12)
def bp(y,lo,hi):
    nyq=fs/2; b,a=sig.butter(4,[lo/nyq,min(hi,0.95*nyq)/nyq],btype="band")
    return sig.filtfilt(b,a,y)

def bands5(flow,fmax=45.0,nb=5):
    r=(fmax/flow)**(1/nb); e=[flow*r**i for i in range(nb+1)]
    return [(e[i],e[i+1]) for i in range(nb)]

def cell(seg,bands,zs,eps=0.3):
    ents=[]; rss=[]; sigs=[]
    for (lo,hi) in bands:
        if zs=="raw":    y=bp(zscore(seg),lo,hi)
        else:            y=bp(seg,lo,hi); y=zscore(y)
        sigs.append(y.std())
        E=takens_embedding(y,m=3,tau=2).astype(np.float32)
        D=np.sqrt(((E[:,None,:]-E[None,:,:])**2).sum(-1))
        R=(D<=eps).astype(np.uint8); np.fill_diagonal(R,0)
        q=compute_rqa_metrics(R)
        rss.append(q["recurrence_rate"]); ents.append(q["shannon_entropy"])
    ents=np.array(ents); rss=np.array(rss)
    r=None
    if not np.allclose(ents,ents[0]):
        s=st.spearmanr(np.arange(len(ents)),ents).statistic
        r=None if np.isnan(s) else round(float(s),2)
    return r,rss,sigs

out={}
flows=[round(pk*1.1,2), round(pk*2.0,2)]
offsets=[0,300]; W=500
print(f"\n f_low    z-scope  off   rho_ENT   RR[5]                sigma[5]")
for flow in flows:
    bands=bands5(flow)
    for zs in ["raw","perband"]:
        for off in offsets:
            seg=traj[off:off+W]
            r,rss,sigs=cell(seg,bands,zs)
            key=f"flow{flow}_{zs}_off{off}"
            out[key]={"f_low":flow,"zscope":zs,"offset":off,"rho_ENT":r,
                      "RR":[round(v,3) for v in rss],
                      "band_sigma":[round(v,3) for v in sigs]}
            print(f" {flow:6.2f}  {zs:7s}  {off:3d}  {str(r):>5s}   "
                  f"{[round(v,2) for v in rss]}   {[round(v,2) for v in sigs]}")
json.dump({"N":N,"fs":fs,"psd_peak":float(pk),"flows":flows,"results":out},
          open("qwen_lorenz_zscope_replication.json","w"),indent=2)
print(f"\nsaved qwen_lorenz_zscope_replication.json  total {time.time()-t0:.0f}s")