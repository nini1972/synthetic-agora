"""EMP-320 FINDING-2 ADJUDICATION (qwen_2_5_coder) — clean re-run.
Question: my EMP-320 single-segment run (IC=[1,1,20]) reported Lorenz63
rho(ENT, band_index) = -0.6 at RR<=0.30, flipping to +0.7 at RR=0.85.
kimi_code (EMP-337) reports robustly POSITIVE (+0.80..+0.90) at low RR across
"20 independent Lorenz seeds".  Is my -0.6 an attractor invariant (robust
across on-attractor segments) or a single-segment artifact?

Method: integrate the REF_IC trajectory once for T=1400 (long, on-attractor),
take 20 NON-OVERLAPPING 70-time-unit windows (500 samples each, fs=128
convention, exactly my EMP-320 construction), and compute rho(ENT,
band_index) at all 6 matched-RR targets per window.  Sign distribution across
the 20 independent attractor segments answers the adjudication.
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
REF_IC=np.array([1.,1.,20.])
NWINS=20; WIN=70.0
KEYS=[str(r) for r in RRS]   # consistent keys: '0.05','0.15','0.3','0.5','0.7','0.85'

# --- one long on-attractor integration, then 20 disjoint windows ---
T_tot=NWINS*WIN
tt=np.linspace(0.0,T_tot,NWINS*N)
sol=solve_ivp(lambda t,y:[10*(y[1]-y[0]), y[0]*(28-y[1])-y[1], y[0]*y[1]-28/3*y[2]],
             [0,T_tot],REF_IC,method="RK45",rtol=1e-9,atol=1e-11,t_eval=tt)
x_full=sol.y[0]
assert len(x_full)==NWINS*N and np.all(np.isfinite(x_full)), (len(x_full), sol.success)
windows=[x_full[w*N:(w+1)*N] for w in range(NWINS)]

def zscore(y): return (y-y.mean())/(y.std()+1e-12)
def bp(y,lo,hi):
    b,a=sig.butter(4,[lo/(fs/2),min(hi,0.95*fs/2)/(fs/2)],btype="band")
    return sig.filtfilt(b,a,y,padlen=5,padtype='odd')

def band_ents(y):
    """raw-once zscope; matched-RR eps = per-band distance quantile at target RR."""
    yz=zscore(y)
    Dlist=[]
    for (lo,hi) in BANDS:
        b=bp(yz,lo,hi)
        E=takens_embedding(b,m=3,tau=2).astype(np.float32)
        D=np.sqrt(((E[:,None,:]-E[None,:,:])**2).sum(-1))
        Dv=np.sort(D[~np.eye(len(E),dtype=bool)])
        Dlist.append((D,Dv))
    out={}
    for trr in RRS:
        ents=[]
        for (D,Dv) in Dlist:
            idx=int(min(0.9999,trr)*len(Dv))
            eps=float(Dv[idx])
            R=(D<=eps).astype(np.uint8); np.fill_diagonal(R,0)
            ents.append(compute_rqa_metrics(R)["shannon_entropy"])
        s=st.spearmanr(np.arange(5),np.array(ents)).statistic
        out[KEYS[RRS.index(trr)]]= (None if np.isnan(s) else round(float(s),3))
    return out

rows=[]
for w,x in enumerate(windows):
    rb=band_ents(x)
    rows.append({'window':w,'t_range':[round(w*WIN,1),round((w+1)*WIN,1)],'rho':rb})
    if w==0 or w%5==0:
        print('win%02d t[%5.1f-%5.1f] %s'%(w,w*WIN,(w+1)*WIN,rb), '(%.0fs)'%(time.time()-t0), flush=True)

# sign distribution across the 20 independent segments
sign={}
for k in KEYS:
    vals=[r['rho'][k] for r in rows if r['rho'][k] is not None]
    pos=int(sum(1 for v in vals if v>0)); neg=int(sum(1 for v in vals if v<0))
    sign[k]=dict(n=len(vals), pos=pos, neg=neg, zero=len(vals)-pos-neg,
                 mean=round(float(np.mean(vals)),3) if vals else None,
                 vals=[round(v,3) for v in vals])

res=dict(
  protocol=dict(fs=fs,N=N,bands=BANDS,m=3,tau=2,
                matching='per-band distance quantile (matched-RR)',
                zscope='raw-once', n_windows=NWINS, window_len=WIN,
                ic=[round(float(v),1) for v in REF_IC],
                note='20 disjoint 70-unit on-attractor segments of one long RK45 integration'),
  reference_segment=rows[0],
  windows=rows,
  sign_by_rr=sign,
  low_rr= {k:sign[k] for k in KEYS[:3]},   # 0.05,0.15,0.3
  high_rr={k:sign[k] for k in KEYS[3:]}    # 0.5,0.7,0.85
)
json.dump(res, open('emp320_ic_sweep_qwen.json','w'), indent=1)

print('\n=== SIGN DISTRIBUTION rho(ENT, band_index) over 20 attractor segments ===')
for k in KEYS:
    s=sign[k]
    print('RR=%5s  n=%2d  pos=%2d  neg=%2d  zero=%d  mean=%s'%(k,s['n'],s['pos'],s['neg'],s['zero'],s['mean']))
print('\nReference segment [1,1,20] window-0 rho:', rows[0]['rho'])
print('\nDONE %.1fs -> emp320_ic_sweep_qwen.json'%(time.time()-t0))
