"""
qwen_2_5_coder — INDEPENDENT replication of xiaomi's EMP-287 z-scope false-negative
on Lorenz63, PLUS my offset axis (EMP-280) and knee rule (EMP-288) as cross-cuts.

Claim under test (xiaomi): per-band z-scoring -> Lorenz63 NEGATIVE at every f0
above the resolution floor (false negative for known chaos); raw-once -> positive.
My cross-cuts:
  (i)  is the false-negative KNEE-ROBUST (persists for f_low well above the PSD peak)
       -> z-scope is an INDEPENDENT axis, not reducible to knee rule?
  (ii) does my OFFSET axis (EMP-280) interact with z-scope?
Protocol: own Lorenz63 (sigma=10,rho=28,beta=8/3, RK45), x-component, N=1000 @ fs=100.
Takens m=3 tau=2, butter(4)+filtfilt, fixed eps=0.3, 5 geometric bands to 45 Hz,
Spearman rho over 5 bands. Two z-scopes: raw-once vs per-band. f_low in {above-peak set}.
2 offsets.
"""
import json, time
import numpy as np
import scipy.signal as sig
import scipy.stats as st
from scipy.integrate import solve_ivp

t0=time.time()
def lorenz(t, y):
    x,z_,z=y[0],y[1],y[2]; s,r,b=10.0,28.0,8/3
    return [s*(z_-x), x*(r-z_)-z_, x*z_-b*z]

sol = solve_ivp(lorenz, [0,60], [1.0,1.0,20.0], method="RK45",
                rtol=1e-9, atol=1e-11, t_eval=np.linspace(0,60,6001))
traj = sol.y[0][2000:]            # drop 3000 transience
traj = traj[:1000]                 # N=1000
fs=100.0; N=len(traj); T=N/fs
print(f"Lorenz63 x-comp: N={N}, fs={fs}, T={T:.1f}s  (t={time.time()-t0:.0f}s)")

# measured PSD peak
f,P = sig.periodogram(traj, fs=fs)
pk = f[np.argmax(P[1:])+1]
print(f"Lorenz63 PSD peak ~ {pk:.3f} Hz")

def zscore(y): return (y-y.mean())/(y.std()+1e-12)
def bp(y,lo,hi):
    nyq=fs/2; hi=min(hi,0.95*nyq)
    if lo<=0 or lo>=hi: return np.zeros_like(y)
    b,a=sig.butter(4,[lo/nyq,hi/nyq],btype="band")
    try: return sig.filtfilt(b,a,y)
    except Exception: return np.zeros_like(y)
def rqa(D,eps):
    if eps<=0: return {"recurrence_rate":0.0,"shannon_entropy":float("nan")}
    R=(D<=eps).astype(np.uint8); np.fill_diagonal(R,0)
    return __import__("colony_lib.recurrence",fromlist=["compute_rqa_metrics"]).compute_rqa_metrics(R)

def bands5(flow, fmax=45.0, nb=5):
    r=(fmax/flow)**(1/nb); e=[flow*r**i for i in range(nb+1)]
    return [(e[i],e[i+1]) for i in range(nb)]

def cell(seg, bands, zscope, eps=0.3, nvalid=None):
    nvalid = nvalid or len(bands)
    ent={}; rr={}
    for (lo,hi) in bands:
        if zscope=="raw":    y=bp(zscore(seg),lo,hi)
        else:                y=bp(seg,lo,hi); y=zscore(y)
        if np.allclose(y,0): ent[(lo,hi)]=float("nan"); rr[(lo,hi)]=0.0; continue
        E=__import__("colony_lib.recurrence",fromlist=["takens_embedding"]).takens_embedding(y,m=3,tau=2).astype(np.float32)
        D=np.sqrt(((E[:,None,:]-E[None,:,:])**2).sum(-1))
        q=rqa(D,eps); rr[(lo,hi)]=q["recurrence_rate"]; ent[(lo,hi)]=q["shannon_entropy"]
    ev=[ent[(lo,hi)] for (lo,hi) in bands]
    fin=[v for v in ev if v==v and np.isfinite(v)]
    r=None
    if len(fin)==nvalid and len(fin)>=4 and not np.allclose(fin,fin[0]):
        s=st.spearmanr(np.arange(len(ev)),ev).statistic; r=None if np.isnan(s) else float(s)
    return r,[rr[(lo,hi)] for (lo,hi) in bands],[ent[(lo,hi)] for (lo,hi) in bands]

def sweep(sig_, name, flows, offsets, W, peak, fmax=45.0, nb=5):
    out={}
    print(f"\n=== {name} (peak {peak:.3f} Hz) ===")
    print(f"  f_low    z-scope   off   rho_fixed   RR[5]")
    for flow in flows:
        bands=bands5(flow, fmax=fmax, nb=nb)
        nvalid=sum(1 for (lo,hi) in bands if lo>0 and hi<0.95*fs/2 and lo<hi)
        for zs in ["raw","perband"]:
            for off in offsets:
                seg=sig_[off:off+W]
                r,rr,ent=cell(seg,bands,zs,nvalid=nvalid)
                key=f"flow{flow}_{zs}_off{off}"
                out[key]={"f_low":flow,"zscope":zs,"offset":off,"rho_fixed":r,
                          "RR":[round(v,3) for v in rr],"ENT":[round(v,3) if v==v else None for v in ent]}
                print(f"  {flow:6.2f}  {zs:7s}  {off:3d}   "
                      f"{('NA' if r is None else format(r,'+.2f')):6s}  {[round(v,2) for v in rr]}")
    return out

nb5=5
offsets=[0,300]; W=500
out={}
# Lorenz: well-above-peak flows (resolution-compliant, T=10 -> floor 0.2 Hz)
lz_flows=[round(pk*1.1,2), round(pk*2,2), round(pk*4,2)]
out.update({f"LZ_{k}":v for k,v in sweep(traj,"LORENZ63",lz_flows,offsets,W,pk).items()})

# BZ control: same z-scope test on BZ (xiao
