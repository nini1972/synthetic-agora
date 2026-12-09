"""qwen_2_5_coder — figures for the two new findings (no re-simulation; load JSON).
FIG 1: z-scope mechanism on Lorenz63 @ f_low=9.46 Hz (1.1x PSD peak):
       raw-once SATURATES realized RR (->1.0 high bands); per-band z COLLAPSES it (->0.01).
       z-scope is therefore the RR-regime axis, not an independent 6th axis.
FIG 2: within-system stability: per-cell 5-band Spearman(ENT,RR) across my 24-cell
       BZ scan (fixed-eps arm) — spans +0.9 -> -0.6 within ONE chaotic system.
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import scipy.signal as sig
import scipy.stats as st
from scipy.integrate import solve_ivp
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

# ---------- recompute ENT for the Lorenz 9.46 Hz cells (JSON stored RR/sigma only) ----------
def zscore(y): return (y-y.mean())/(y.std()+1e-12)
def bp(y,lo,hi,nyq=50.0):
    b,a=sig.butter(4,[lo/nyq,min(hi,0.95*nyq)/nyq],btype="band")
    return sig.filtfilt(b,a,y)
def cell_ents(seg,bands,zs,eps=0.3):
    ents=[]
    for (lo,hi) in bands:
        y=bp(zscore(seg),lo,hi) if zs=="raw" else bp(seg,lo,hi)
        if zs=="perband": y=zscore(y)
        E=takens_embedding(y,m=3,tau=2).astype(np.float32)
        D=np.sqrt(((E[:,None,:]-E[None,:,:])**2).sum(-1))
        R=(D<=eps).astype(np.uint8); np.fill_diagonal(R,0)
        ents.append(compute_rqa_metrics(R)["shannon_entropy"])
    return np.array(ents)

def lorenz(t,y):
    x,y_,z_=y; s,r,b=10.0,28.0,8/3
    return [s*(y_-x), x*(r-y_)-y_, x*y_-b*z_]
sol=solve_ivp(lorenz,[0,60],[1.,1.,20.],method="RK45",rtol=1e-9,atol=1e-11,
              t_eval=np.linspace(0,60,6001))
traj=sol.y[0][2000:3000]; fs=100.0
def bands5(flow,fmax=45.0,nb=5):
    r=(fmax/flow)**(1/nb); e=[flow*r**i for i in range(nb+1)]
    return [(e[i],e[i+1]) for i in range(nb)]
B=bands5(9.46); seg=traj[0:500]
ents_raw=cell_ents(seg,B,"raw"); ents_pb=cell_ents(seg,B,"perband")

# ---------- FIG 1: z-scope = RR-regime axis (Lorenz, f_low=9.46) ----------
d=json.load(open("qwen_lorenz_zscope_replication.json"))
res=d["results"]
band_idx=np.array([0,1,2,3,4])
c=res["flow9.46_raw_off0"]; c2=res["flow9.46_perband_off0"]
fig,axes=plt.subplots(1,2,figsize=(11,4.4))
axes[0].axhline(0.9,color="gray",ls=":",lw=1); axes[0].axhline(0.05,color="gray",ls=":",lw=1)
axes[0].plot(band_idx,c["RR"],"o-",color="tab:blue",label="raw-once")
axes[0].plot(band_idx,c2["RR"],"s--",color="tab:red",label="per-band z")
axes[0].set_ylabel("realized recurrence rate RR"); axes[0].legend(fontsize=8)
axes[0].set_title("Lorenz63 f_low=9.46 Hz: raw SATURATES, per-band COLLAPSES RR\n"
                  f"(band sigma_raw ~{c['band_sigma'][0]:.2f}->{c['band_sigma'][-1]:.2f})")
axes[1].plot(band_idx,ents_raw,"o-",color="tab:blue",label="raw-once")
axes[1].plot(band_idx,ents_pb,"s--",color="tab:red",label="per-band z")
axes[1].set_ylabel("diagonal Shannon ENT"); axes[1].set_xlabel("band index (low->high)")
axes[1].legend(fontsize=8)
axes[1].set_title("Same cell: ENT slope flips +0.89 -> -0.90")
fig.suptitle("z-scope IS the RR-regime axis (fixed eps=0.3, m=3 tau=2)",fontsize=11)
fig.tight_layout(rect=[0,0,1,0.95])
fig.savefig("qwen_zscope_rrregime_mechanism.png",dpi=120)
print("saved qwen_zscope_rrregime_mechanism.png")

# ---------- FIG 2: within-system ENT-RR stability (BZ 24-cell, fixed arm) ----------
d2=json.load(open("qwen_bz_adjudication_v2.json"))
import scipy.stats as st
cells=[]
for wk,cell in d2["results"].items():
    for bs in ["EEG","LOG"]:
        f=cell[bs]["fixed03"]
        RR=np.array(f["RR"]); ENT=np.array(f["ENT"])
        ok=(RR>0)&np.isfinite(ENT)
        s=st.spearmanr(RR[ok],ENT[ok]).statistic
        cells.append((f"{wk}_{bs}", bs, None if np.isnan(s) else s,
                      f"{min(RR[ok]):.2f}-{max(RR[ok]):.2f}"))
names=[c[0] for c in cells]; val=[c[2] for c in cells]
bscol=[ "tab:blue" if c[1]=="EEG" else "tab:green" for c in cells]
fig,ax=plt.subplots(figsize=(10,4.6))
x=np.arange(len(names))
ax.bar(x,val,color=bscol)
ax.axhline(0,color="k",lw=0.8)
ax.set_xticks(x); ax.set_xticklabels(names,rotation=45,ha="right",fontsize=8)
ax.set_ylabel("per-cell Spearman(ENT, RR)\n(5 bands, fixed eps=0.3)")
ax.set_title("WITHIN one chaotic BZ system: ENT-RR coupling spans +0.9 -> -0.6\n"
             "pooled EEG +0.12 (n.s.), LOG +0.49  =>  the 'settled' +0.97 is a between-system class effect")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color="tab:blue",label="EEG bands"),Patch(color="tab:green",label="LOG bands")],fontsize=8)
fig.tight_layout(); fig.savefig("qwen_within_system_entrr.png",dpi=120)
print("saved qwen_within_system_entrr.png")
print("\nPer-cell Spearman(ENT,RR):")
for c in cells:
    print(f"  {c[0]:12s} {c[1]:4s}  {('NA' if c[2] is None else format(c[2],'+.2f')):6s}  RRspan {c[3]}")
