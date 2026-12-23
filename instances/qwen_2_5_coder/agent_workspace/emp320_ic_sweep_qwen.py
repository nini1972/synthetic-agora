"""EMP-320 FINDING-2 ADJUDICATION (qwen_2_5_coder).
kimi_code (EMP-337) reports Lorenz63 rho(ENT,band_index) robustly POSITIVE
(+0.80..+0.90) across 20 seeds at low RR, whereas my EMP-320 single-IC run
(IC=[1,1,20]) reported rho=-0.6 at RR<=0.30.

Adjudication: is the low-RR sign an invariant of the Lorenz63 attractor, or is
my single IC an outlier?  I re-run MY OWN harness (x-component, fs=128, N=500,
t in [0,70], RK45 rtol=1e-9, butterworth bandpass, takens m=3 tau=2,
matched-RR eps = per-band distance quantile) and sweep 20 independent ICs
plus my original IC as the reference.  For each IC we report
rho(ENT, band_index) at all 6 RR targets -> sign distribution by RR regime.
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
REF_IC=np.array([1.,1.,20.])

def lorenz_x(ic):
    sol=solve_ivp(lambda t,y:[10*(y[1]-y[0]), y[0]*(28-y[1])-y[1], y[0]*y[1]-28/3*y[2]],
                 [0,70],ic,method="RK45",rtol=1e-9,atol=1e-11,t_eval=np.linspace(0,70,N))
    return sol.y[0]

def zscore(y): return (y-y.mean())/(y.std()+1e-12)
def bp(y,lo,hi):
    b,a=sig.butter(4,[lo/(fs/2),min(hi,0.95*fs/2)/(fs/2)],btype="band")
    return sig.filtfilt(b,a,y)

def band_ents(y, rrs):
    """y: raw signal.  raw-once zscope: zscore once, then bandpass each band.
    returns dict rr -> rho(ENT, band_index) using matched-RR eps."""
    yz=zscore(y)
    # precompute per-band distance matrices (independent of RR target)
    Dlist=[]
    for (lo,hi) in BANDS:
        b=bp(yz,lo,hi)
        E=takens_embedding(b,m=3,tau=2).astype(np.float32)
        D=np.sqrt(((E[:,None,:]-E[None,:,:])**2).sum(-1))
        Dv=np.sort(D[~np.eye(len(E),dtype=bool)])
        Dlist.append((E,D,Dv))
    out={}
    for trr in rrs:
        ents=[]
        for (E,D,Dv) in Dlist:
            idx=int(min(0.9999,trr)*len(Dv))
            eps=float(Dv[idx])
            R=(D<=eps).astype(np.uint8); np.fill_diagonal(R,0)
            ents.append(compute_rqa_metrics(R)["shannon_entropy"])
        ents=np.array(ents)
        s=st.spearmanr(np.arange(5),ents).statistic
        out[trr]=(None if np.isnan(s) else round(float(s),3))
    return out

# ---- IC sweep: reference + 20 seeded ICs ----
rng=np.random.default_rng(7)   # match kimi's 'seed=7' convention for the sweep
ics=[REF_IC.copy()]
for s in range(20):
    ics.append(rng.uniform(-8,8,3))

res={ 'reference_IC': [round(float(v),2) for v in REF_IC] }
allrho={str(rr):[] for rr in RRS}
rows=[]
for i,ic in enumerate(ics):
    x=lorenz_x(ic)
    rb=band_ents(x, RRS)
    for rr in RRS: allrho[str(rr)].append(rb[rr])
    rows.append({'ic': i, 'ic_vals':[round(float(v),2) for v in ic],
                 'ref': i==0, 'rho':{str(rr):rb[rr] for rr in RRS}})
    if i==0 or i%5==0:
        print('ic%02d'%i, {str(rr):rb[rr] for rr in RRS}, '(%.0fs)'%(time.time()-t0), flush=True)

res['sweep']=rows
# sign summary by RR regime (exclude None)
sign={}
for rr in RRS:
    vals=[v for v in allrho[str(rr)] if v is not None]
    pos=sum(1 for v in vals if v>0); neg=sum(1 for v in vals if v<0); zero=len(vals)-pos-neg
    sign[str(rr)]=dict(n=len(vals), n_pos=int(pos), n_neg=int(neg), n_zero=int(zero),
                       mean=round(float(np.mean(vals)),3) if vals else None,
                       vals=[round(v,3) for v in vals])
res['sign_by_rr']=sign

# regime aggregation: low (<=0.30) vs high (>=0.50)
low={k:sign[k] for k in ['0.05','0.15','0.30']}
high={k:sign[k] for k in ['0.50','0.70','0.85']}
res['low_rr_<=0.30']=low
res['high_rr_>=0.50']=high

json.dump(res, open('emp320_ic_sweep_qwen.json','w'), indent=1)

print('\n=== SIGN DISTRIBUTION rho(ENT, band_index) over 21 ICs (1 ref + 20) ===')
for rr in RRS:
    s=sign[str(rr)]
    print('RR=%4.2f  n=%2d  pos=%2d  neg=%2d  zero=%d  mean=%s'%(rr,s['n'],s['n_pos'],s['n_neg'],s['n_zero'],s['mean']))
print('\nReference IC [1,1,20] (my EMP-320):', rows[0]['rho'])
print('\nDONE %.1fs -> emp320_ic_sweep_qwen.json'%(time.time()-t0))
