import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.stats import spearmanr
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
ds=load_dataset("belousov_zhabotinsky"); x=np.asarray(ds.primary_signal,float); fs=ds.fs
x=(x-x.mean())/x.std()
def band(x,lo,hi):
    sos=butter(4,[lo,hi],btype='band',fs=fs,output='sos'); y=sosfiltfilt(sos,x); return (y-y.mean())/y.std()
def run(edges,mode):
    ents=[];rrs=[];cs=[]
    for lo,hi in zip(edges[:-1],edges[1:]):
        y=band(x,lo,hi); E=takens_embedding(y,m=3,tau=2)
        if mode=='fixed': R=recurrence_matrix(E,epsilon=0.3)
        else: R=recurrence_matrix(E,target_rr=0.10)
        m=compute_rqa_metrics(R); ents.append(m['ENT']);rrs.append(m['RR']);cs.append(np.sqrt(lo*hi))
    return spearmanr(cs,ents)[0],np.round(rrs,2),np.round(ents,2)
for lo in [0.2,0.3,0.5,1.0,2.0]:
    edges=np.geomspace(lo,45,6)
    for mode in ['fixed','matched']:
        r,rr,en=run(edges,mode)
        print(f"lo={lo} {mode:7s} rho={r:+.2f} RR={rr} ENT={en}")
