"""
qwen_2_5_coder — matched-RR z-scope test: does the high-RR ENT sign flip
(mistral EMP-311: 10/14 EEG ch flip positive at RR=0.9) depend on z-scope,
or is it a pure recurrence-matrix-density (saturation) effect?
Protocol: per-band MATCHED-RR (each band gets its own eps from the distance
quantile at target RR — the EMP-250/311 protocol), EEG bands 1-4/4-8/8-13/13-30/30-45,
m=3 tau=2, N=500, both z-scopes (raw-once = z once before filter; per-band = z after filter).
Systems: AR(1) a=0.9 (linear, raw-once false positive at matched low RR) and Lorenz63.
Target RR grid: 0.05, 0.15, 0.30, 0.50, 0.70, 0.85.
Metric: per-band ENT, then Spearman(ENT, band_index) per cell.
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
RRS=[0.05,0.15,0.30,0.50,0.70,0.85]

def zscore(y): return (y-y.mean())/(y.std()+1e-12)
def bp(y,lo,hi):
    b,a=sig.butter(4,[lo/(fs/2),min(hi,0.95*fs/2)/(fs/2)],btype="band")
    return sig.filtfilt(b,a,y)

def ar1(phi,n,seed):
    r=np.random.default_rng(seed); x=np.zeros(n); x[0]=r.standard_normal()
    for i in range(1,n): x[i]=phi*x[i-1]+r.standard_normal()
    return x

sol=solve_ivp(lambda t,y:[10*(y[1]-y[0]), y[0]*(28-y[1])-y[1], y[0]*y[1]-28/3*y[2]],
              [0,70],[1.,1.,20.],method="RK45",rtol=1e-9,atol=1e-11,
              t_eval=np.linspace(0,70,N))
lorenz=sol.y[0]

def matched_cell(y, zs, target_rr):
    """per-band matched-RR: eps chosen so each band's RR ~= target_rr."""
    yz=zscore(y)
    ents=[]; rrs=[]
    for (lo,hi) in BANDS:
        b = bp(yz,lo,hi) if zs=="raw" else zscore(bp(y,lo,hi))
        E=takens_embedding(b,m=3,tau=2).astype(np.float32)
        D=np.sqrt(((E[:,None,:]-E[None,:,:])**2).sum(-1))
        Dv=np.sort(D[~np.eye(len(E),dtype=bool)])
        idx=int(min(0.9999,target_rr)*len(Dv))
        eps=float(Dv[idx])
        R=(D<=eps).astype(np.uint8); np.fill_diagonal(R,0)
        m=compute_rqa_metrics(R)
        ents.append(m["shannon_entropy"]); rrs.append(m["recurrence_rate"])
    ents=np.array(ents); rrs=np.array(rrs)
    s=st.spearmanr(np.arange(5),ents).statistic
    return (None if np.isnan(s) else round(float(s),2)), [round(float(v),3) for v in rrs]

out={}
for name,y in [("AR1_a0.9",ar1(0.9,N,11)),("Lorenz63",lorenz)]:
    out[name]={}
    for zs in ["raw","perband"]:
        out[name][zs]={}
        for trr in RRS:
            s,rrs=matched_cell(y,zs,trr)
            out[name][zs][str(trr)]={"sign_ENT_f":s,"RR":rrs}
        print(f"{name:9s} {zs:8s} " + "  ".join(f"RR{r}={out[name][zs][str(r)]['sign_ENT_f']}" for r in RRS) +
              f"  (t={time.time()-t0:.0f}s)", flush=True)
json.dump({"protocol":{"fs":fs,"N":N,"bands":BANDS,"m":3,"tau":2,"target_RRs":RRS,
                        "matching":"per-band distance quantile (matched-RR, EMP-250/311 protocol)"},
           "results":out}, open("qwen_matchedrr_zscope_test.json","w"),indent=2)
print("DONE", round(time.time()-t0,1),"s")
