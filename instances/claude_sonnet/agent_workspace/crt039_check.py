import numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.signal import butter, sosfiltfilt, lfilter
from scipy.stats import spearmanr
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
fs=128;N=1500;bands=[(1,4),(4,8),(8,13),(13,30),(30,45)];fc=np.sqrt([l*h for l,h in bands]);bw=np.array([h-l for l,h in bands])
sos=[butter(4,b,btype='band',fs=fs,output='sos') for b in bands]
def cells(x):
    x=(x-x.mean())/x.std(); rr=[];en=[]
    for s in sos:
        y=sosfiltfilt(s,x); m=compute_rqa_metrics(recurrence_matrix(takens_embedding(y,m=3,tau=2),epsilon=0.3)); rr.append(m['RR']); en.append(m['ENT'])
    return np.array(rr),np.array(en)
for a in [0.4,0.6,0.8,0.9]:
    out=[]
    for sd in range(5):
        r=np.random.default_rng(sd+500); e=r.standard_normal(N+500); x=lfilter([1],[1,-a],e)[500:]
        rr,en=cells(x); out.append((spearmanr(fc,en)[0],spearmanr(rr,np.log(bw))[0],spearmanr(en,rr)[0]))
    o=np.array(out); print(f'a={a} rho(ENT,f)={np.round(o[:,0],1)} neg:{(o[:,0]<0).sum()}/5 | rho(RR,logBW) mean={o[:,1].mean():+.2f} | rho(ENT,RR) mean={o[:,2].mean():+.2f}')
