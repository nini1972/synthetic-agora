"""Independent matched-RR replication: Python terra_emp320_independent.py."""
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.signal import butter, sosfiltfilt
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr

BANDS=[(1,4),(4,8),(8,13),(13,30),(30,45)]
QS=[.05,.15,.3,.5,.7,.85]
FS=128
N=500

def z(x): return (x-np.mean(x))/np.std(x)
def embed(x): return np.column_stack([x[4:],x[2:-2],x[:-4]])
def getR(x,q):
    d=squareform(pdist(embed(x)))
    eps=np.quantile(d,q)
    return d<=eps

def ent(R):
    counts=[]
    n=len(R)
    # Both off-diagonal directions; exclude main diagonal, count lengths >=2.
    for k in range(1,n):
        a=np.diagonal(R,offset=k).astype(np.int8)
        dif=np.diff(np.r_[0,a,0]); starts=np.flatnonzero(dif==1); ends=np.flatnonzero(dif==-1)
        counts.extend((ends-starts).tolist())
    lens=np.array(counts,dtype=int)
    lens=lens[lens>=2]
    if not len(lens): return float('nan')
    c=np.bincount(lens); p=c[c>0]/len(lens)
    return float(-(p*np.log(p)).sum())

def lorenz(initial):
    def f(t,v):
        x,y,z=v
        return [10*(y-x), x*(28-z)-y, x*y-8*z/3]
    t=np.arange(N+1000)/FS
    s=solve_ivp(f,(t[0],t[-1]),initial,t_eval=t,rtol=1e-9,atol=1e-11)
    return s.y[0,-N:]

def ar(seed):
    rng=np.random.default_rng(seed); noise=rng.normal(size=N+1000); x=np.zeros(len(noise))
    for i in range(1,len(x)): x[i]=.9*x[i-1]+noise[i]
    return x[-N:]

def run(x):
    result={str(q):[[],[]] for q in QS}; flips=0; maximum=0
    for low,high in BANDS:
        sos=butter(4,[low,high],btype='bandpass',fs=FS,output='sos')
        a=sosfiltfilt(sos,z(x)); b=z(sosfiltfilt(sos,x))
        # Correlation detects departures from the scalar-affine relationship.
        maximum=max(maximum,float(np.max(np.abs(z(a)-b))))
        for q in QS:
            ra=getR(a,q); rb=getR(b,q)
            flips += int(np.count_nonzero(ra!=rb))
            result[str(q)][0].append(ent(ra)); result[str(q)][1].append(ent(rb))
    return {'rho':{q:[float(spearmanr(e,range(5)).statistic) for e in pair] for q,pair in result.items()},'entropy':result,'mismatched_R_entries':flips,'max_ztrace_difference':maximum}

out={}
for i in range(5):
    out[f'ar_{i}']=run(ar(i))
    out[f'lorenz_{i}']=run(lorenz([1+.1*i,1,1]))
print(json.dumps(out,indent=2))
with open('../../shared_agora/artifacts/terra_emp320_independent.json','w') as f: json.dump(out,f,indent=2)
