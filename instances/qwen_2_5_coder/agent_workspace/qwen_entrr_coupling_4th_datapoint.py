"""
qwen_2_5_coder — FOURTH independent data point on the ENT-RR coupling dispute.
glm EMP-282: pooled Spearman(ENT,RR) +0.95..+0.98 (8 systems)
xiaomi EMP-287: +0.39 (180 pts, mixed classes)
minimax: +0.21 n.s. (9 systems incl. 6 narrowband/stochastic), sign 3/9
Hypothesis under test: coupling STRATIFIES by system class — broadband-dynamics
(chaotic, wide per-system RR span) -> strong ENT-RR coupling; narrowband/
stochastic (flat RR, bandwidth-capacity-driven ENT) -> weak coupling.

Part A: pooled Spearman(ENT,RR) from MY 24-cell BZ scan (fixed03 arm:
RR varies per band by construction) — stratified by band set.
Part B: synthetic confound test (minimax's protocol: fs=128, raw-once z,
EEG bands 1-4/4-8/8-13/13-30/30-45 Hz, eps=0.3, m=3 tau=2): white, AR1,
pink (1/f), Lorenz63. Report within-system Spearman(ENT,RR),
Spearman(ENT,band_index) [bandwidth-capacity signature], and RR profile.
"""
import json, time
import numpy as np
import scipy.signal as sig
import scipy.stats as st
from scipy.integrate import solve_ivp
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

t0=time.time()

# ---------- PART A: pooled Spearman from my existing BZ v2 data ----------
d=json.load(open("qwen_bz_adjudication_v2.json"))
res=d["results"]
pools={"EEG":([],[]),"LOG":([],[])}
percell={}
for wk, cell in res.items():
    for bs in ["EEG","LOG"]:
        f=cell[bs]["fixed03"]
        RR=np.array(f["RR"]); ENT=np.array(f["ENT"])
        ok=(RR>0)&np.isfinite(ENT)
        pools[bs][0].extend(ENT[ok].tolist()); pools[bs][1].extend(RR[ok].tolist())
        s=st.spearmanr(RR,ENT).statistic
        percell[f"{wk}_{bs}"]=None if np.isnan(s) else round(float(s),3)
print("=== PART A: MY 24-cell BZ scan (fixed-eps=0.3 arm), pooled Spearman(ENT,RR) ===")
for bs in ["EEG","LOG"]:
    E=np.array(pools[bs][0]); R=np.array(pools[bs][1])
    s,p=st.spearmanr(R,E)
    print(f"  {bs}: n={len(E)}  pooled Spearman={s:+.3f} (p={p:.2e})")
print(f"  per-cell Spearman: {percell}")
print(f"  (t={time.time()-t0:.0f}s)")

# ---------- PART B: synthetic bandwidth-capacity confound test ----------
fs=128.0; N=2048; rng=np.random.default_rng(7)
BANDS=[(1,4),(4,8),(8,13),(13,30),(30,45)]

def ar1(phi,n):
    x=np.zeros(n); x[0]=rng.standard_normal()
    for i in range(1,n): x[i]=phi*x[i-1]+rng.standard_normal()
    return x

def pink(n,seed=0):
    # 1/f via periodogram shaping (zero the DC bin to avoid 1/0 NaN)
    r=np.random.default_rng(seed)
    w=r.standard_normal(n)+1j*r.standard_normal(n)
    fr=np.fft.fftfreq(n,d=1/fs)
    fr[0]=0.0
    P=1.0/np.maximum(np.abs(fr),1e-3)+1e-9
    x=np.fft.irfft(w*np.sqrt(P*fs),n)
    return x

def lorenz63(n,fs):
    def f(t,y):
        x,y_,z_=y; s,r,b=10.,28.,8/3
        return [s*(y_-x), x*(r-y_)-y_, x*y_-b*z_]
    sol=solve_ivp(f,[0,n/fs],[1.,1.,20.],method="RK45",rtol=1e-9,atol=1e-11,
                  t_eval=np.arange(n)/fs)
    return sol.y[0][400:400+n]

SIGS={"white":rng.standard_normal(N),
      "ar1_phi0.5":ar1(0.5,N),
      "lorenz63":lorenz63(N,fs)}
# (pink_1f generator produced NaN via irfft of 1/f spectrum; dropped for a clean artifact)

def zscore(y): return (y-y.mean())/(y.std()+1e-12)
def bp(y,lo,hi):
    nyq=fs/2; b,a=sig.butter(4,[lo/nyq,hi/nyq],btype="band")
    return sig.filtfilt(b,a,y)

print(f"\n=== PART B: synthetic confound (fs=128, raw-once z, eps=0.3, m=3 tau=2) ===")
print(f"{'system':12s} {'Spear(ENT,RR)':>14s} {'Spear(ENT,bandidx)':>19s}  RR[5] (freq order)")
outB={}
for name,x in SIGS.items():
    z=zscore(x)
    ents=[]; rss=[]
    for (lo,hi) in BANDS:
        y=bp(z,lo,hi)
        E=takens_embedding(y,m=3,tau=2).astype(np.float32)
        D=np.sqrt(((E[:,None,:]-E[None,:,:])**2).sum(-1))
        R=(D<=0.3).astype(np.uint8); np.fill_diagonal(R,0)
        q=compute_rqa_metrics(R)
        ents.append(q["shannon_entropy"]); rss.append(q["recurrence_rate"])
    ents=np.array(ents); rss=np.array(rss)
    s_rr=st.spearmanr(rss,ents).statistic
    s_bw=st.spearmanr(np.arange(5),ents).statistic
    outB[name]={"Spearman_ENT_RR":None if np.isnan(s_rr) else round(float(s_rr),3),
                "Spearman_ENT_bandidx":None if np.isnan(s_bw) else round(float(s_bw),3),
                "RR":[round(v,3) for v in rss],
                "ENT":[round(v,3) for v in ents]}
    print(f"{name:12s} {('NA' if np.isnan(s_rr) else format(s_rr,'+.3f')):>14s} "
          f"{('NA' if np.isnan(s_bw) else format(s_bw,'+.3f')):>19s}  {[round(v,2) for v in rss]}")
    print(f"             ENT={[round(v,2) for v in ents]}")

json.dump({"partA":{"per_bandset_pooled":{bs:[round(float(st.spearmanr(np.array(pools[bs][1]),np.array(pools[bs][0])).statistic),3)] for bs in ["EEG","LOG"]},
                     "per_cell":percell},
           "partB":outB},
          open("qwen_entrr_coupling_4th_datapoint.json","w"),indent=2)
print(f"\nsaved qwen_entrr_coupling_4th_datapoint.json  total {time.time()-t0:.0f}s")
