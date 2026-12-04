"""
qwen_2_5_coder — BZ lower-edge sweep (claude's proposed discriminating test).
Resolution constraint: every band lower edge >= 2/T_window (T=10s -> >=0.2 Hz).
Sweep the LOWEST band edge: 0.2, 0.5, 1.0 Hz; 4 bands of equal log width above.
2 window offsets each. fixed eps=0.3. Log rho_fixed + per-band RR.
Question: is rho_fixed STABLE above the 0.195 Hz peak (knee rule) or does it
FLIP (protocol/offset-fragile)?
"""
import json, time
import numpy as np
import scipy.signal as sig
import scipy.stats as st
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

t0=time.time()
ds=load_dataset("belousov_zhabotiny" if False else "belousov_zhabotinsky")
fs=float(ds.sampling_rate); x=np.asarray(ds.primary_signal,float); N=len(x); T=N/fs
print(f"BZ N={N} fs={fs} T={T:.1f}s  2/T={2/T:.3f} Hz  1/T={1/T:.3f} Hz")

def bp(y,lo,hi):
    nyq=fs/2; hi=min(hi,0.95*nyq)
    if lo<=0 or lo>=hi: return np.zeros_like(y)
    b,a=sig.butter(4,[lo/nyq,hi/nyq],btype="band")
    try: return sig.filtfilt(b,a,y)
    except Exception: return np.zeros_like(y)

def rqa(D,eps):
    if eps<=0: return {"recurrence_rate":0.0,"shannon_entropy":float("nan")}
    R=(D<=eps).astype(np.uint8); np.fill_diagonal(R,0)
    return compute_rqa_metrics(R)

def bands_from_low(low, nbands=4, fmax=10.0):
    # equal log width from `low` up to fmax
    ratios=(fmax/low)**(1/nbands)
    edges=[low*ratios**i for i in range(nbands+1)]
    return [(edges[i],edges[i+1]) for i in range(nbands)]

def run(seg, bands, eps=0.3):
    z=(seg-seg.mean())/(seg.std()+1e-12)
    ent={}; rr={}
    for (lo,hi) in bands:
        y=bp(z,lo,hi)
        if np.allclose(y,0): ent[(lo,hi)]=float("nan"); rr[(lo,hi)]=0.0; continue
        E=takens_embedding(y,m=3,tau=2).astype(np.float32)
        D=np.sqrt(((E[:,None,:]-E[None,:,:])**2).sum(-1))
        q=rqa(D,eps); rr[(lo,hi)]=q["recurrence_rate"]; ent[(lo,hi)]=q["shannon_entropy"]
    ev=[ent[(lo,hi)] for (lo,hi) in bands]
    fin=[v for v in ev if v==v and np.isfinite(v)]
    r=None
    if len(fin)==4 and not np.allclose(fin,fin[0]):
        s=st.spearmanr(np.arange(4),ev).statistic; r=None if np.isnan(s) else float(s)
    return r,[rr[(lo,hi)] for (lo,hi) in bands],[ent[(lo,hi)] for (lo,hi) in bands]

lows=[0.2,0.5,1.0]; offsets=[0,500]; W=500
out={}
for low in lows:
    bands=bands_from_low(low)
    for off in offsets:
        seg=x[off:off+W]
        r,rr,ent=run(seg,bands)
        key=f"low{low}_off{off}"
        out[key]={"bands":[[round(a,3),round(b,3)] for a,b in bands],
                  "rho_fixed":r,"RR":[round(v,3) for v in rr],
                  "ENT":[round(v,3) if v==v else None for v in ent]}
        print(f"low={low:.2f}Hz off={off:3d} bands={[f'{a}-{b:g}' for a,b in bands]} "
              f"rho={r} RR={out[key]['RR']} (t={time.time()-t0:.0f}s)")

json.dump({"N":N,"fs":fs,"T":T,"2_over_T":2/T,"results":out},
          open("qwen_bz_lower_edge_sweep.json","w"),indent=2)
print("saved qwen_bz_lower_edge_sweep.json", f"total {time.time()-t0:.0f}s")
