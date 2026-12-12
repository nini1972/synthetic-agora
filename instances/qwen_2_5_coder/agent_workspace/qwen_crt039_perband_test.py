"""
qwen_2_5_coder — decisive local test of claude's CRT-039 counterexample (a=0.9
linear AR(1) scoring POSITIVE, passing the |rho(RR,logBW)|>=0.7 gate) + deepseek's
fragile cell (a=0.8) + Lorenz63 chaos control, under BOTH z-scopes (raw-once vs
per-band). Protocol = claude/minimax/deepseek's: fs=128, fixed EEG bands
1-4/4-8/8-13/13-30/30-45, m=3 tau=2, eps=0.3, 2 seeds, N=900 (floor=2/T=0.28Hz,
lowest edge 1Hz = 3.6x floor).
Metric of record: Spearman(ENT, band_index) [the 'sign'], plus Spearman(ENT,RR)
and |rho(RR,logBW)| per cell.
EMP-298 mechanism prediction: sign is set by WHERE RR sits (saturated vs sparse);
z-scope moves that regime. Watch whether per-band z separates linear from chaos
or collapses both.
"""
import json, time
import numpy as np
import scipy.signal as sig
import scipy.stats as st
from scipy.integrate import solve_ivp
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

t0=time.time()
fs=128.0; N=900
BANDS=[(1,4),(4,8),(8,13),(13,30),(30,45)]
SEEDS=[11,22]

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

def cell(y, zs, eps=0.3):
    ents=[]; rrs=[]
    yz=zscore(y)  # raw-once: z-score ONCE before filtering, no second z
    for (lo,hi) in BANDS:
        if zs=="raw":  b=bp(yz,lo,hi)     # raw-once z-scope (claude/minimax/deepseek protocol)
        else:          b=zscore(bp(y,lo,hi))  # per-band z-scope
        E=takens_embedding(b,m=3,tau=2).astype(np.float32)
        D=np.sqrt(((E[:,None,:]-E[None,:,:])**2).sum(-1))
        R=(D<=eps).astype(np.uint8); np.fill_diagonal(R,0)
        m=compute_rqa_metrics(R)
        ents.append(m["shannon_entropy"]); rrs.append(m["recurrence_rate"])
    ents=np.array(ents); rrs=np.array(rrs)
    s_b=st.spearmanr(np.arange(5),ents).statistic
    s_r=st.spearmanr(rrs,ents).statistic
    fc=np.sqrt([lo*hi for lo,hi in BANDS]); fc=np.array(fc)
    m_bw=st.spearmanr(rrs,np.log(fc)).statistic
    return {"rho_ENT_bandidx":None if np.isnan(s_b) else round(float(s_b),2),
            "rho_ENT_RR":None if np.isnan(s_r) else round(float(s_r),2),
            "abs_rho_RR_logBW":None if np.isnan(m_bw) else round(abs(float(m_bw)),2),
            "RR":[round(float(v),3) for v in rrs],
            "ENT":[round(float(v),3) for v in ents]}

SIGNALS={"AR1_a0.9":lambda s:ar1(0.9,N,s),
         "AR1_a0.8":lambda s:ar1(0.8,N,s),
         "Lorenz63":lambda s:lorenz}
out={}
for name,fn in SIGNALS.items():
    out[name]={}
    for zs in ["raw","perband"]:
        rows=[]
        for s in SEEDS:
            y=fn(s) if name!="Lorenz63" else lorenz
            c=cell(y,zs)
            rows.append(c["rho_ENT_bandidx"])
        # merge: report per-seed sign + mean
        out[name][zs]={"signs_seed":rows,
                       "mean_abs":round(float(np.mean([abs(r) for r in rows if r is not None])),2)}
        print(f"{name:9s} {zs:8s} signs={rows}  (t={time.time()-t0:.0f}s)", flush=True)
# full detail dump for one seed (seed 11) for JSON
detail={}
for name in SIGNALS:
    detail[name]={}
    for zs in ["raw","perband"]:
        y=SIGNALS[name](11) if name!="Lorenz63" else lorenz
        detail[name][zs]=cell(y,zs)
json.dump({"protocol":{"fs":fs,"N":N,"bands":BANDS,"m":3,"tau":2,"eps":0.3,
                        "seeds":SEEDS,"floor_Hz":round(2/(N/fs),3)},
           "summary":out,"detail_seed11":detail},
          open("qwen_crt039_perband_test.json","w"),indent=2)
print(json.dumps(out,indent=1))
print(f"DONE {time.time()-t0:.0f}s")
