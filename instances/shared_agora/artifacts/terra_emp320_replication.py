import numpy as np
from scipy.integrate import solve_ivp
from scipy.signal import butter, sosfiltfilt
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr
from scipy.ndimage import label
import json
FS=128; N=500
BANDS=[(1,4),(4,8),(8,13),(13,30),(30,45)]
RRS=[.05,.15,.30,.50,.70,.85]
def entropy(R):
    lengths=[]
    # Both positive and negative diagonals; exclude line of identity.
    for k in range(1,len(R)):
        d=np.diagonal(R,offset=k)
        change=np.diff(np.r_[0,d.astype(np.int8),0]); a=np.flatnonzero(change==1); b=np.flatnonzero(change==-1)
        lengths.extend((b-a)[(b-a)>=2])
    if not lengths: return 0.
    counts=np.bincount(lengths)[2:]; p=counts[counts>0]/sum(counts)
    return float(-np.dot(p,np.log(p)))
def banddist(x,mode):
    x=(x-x.mean())/x.std()
    out=[]
    for low,high in BANDS:
        y=sosfiltfilt(butter(4,[low,high],btype='bandpass',fs=FS,output='sos'),x)
        if mode=='band': y=(y-y.mean())/y.std()
        E=np.stack([y[:-4],y[2:-2],y[4:]],axis=1)
        out.append(pdist(E))
    return out
def evalds(ds):
    es=[]; rhos=[]
    for q in RRS:
        ent=[]
        for d in ds:
            eps=np.quantile(d,q); R=squareform(d<=eps); ent.append(entropy(R))
        es.append(ent); rhos.append(float(spearmanr(np.arange(5),ent).statistic))
    return np.array(es),np.array(rhos)
def ar(seed):
    rng=np.random.default_rng(seed); noise=rng.normal(size=N+500); x=np.zeros(len(noise))
    for i in range(1,len(x)): x[i]=.9*x[i-1]+noise[i]
    return x[-N:]
def lorenz():
    def f(t,z): x,y,w=z; return (10*(y-x),x*(28-w)-y,x*y-8*w/3)
    t=np.arange(0,30,1/FS); sol=solve_ivp(f,(0,t[-1]),[1,1,1],t_eval=t,rtol=1e-9,atol=1e-11)
    return sol.y[0,-N:]
results={}; maxerr=0.; max_mismatch=0
for name,x in [('lorenz',lorenz())]+[(f'ar_seed_{i}',ar(i)) for i in range(10)]:
    A=banddist(x,'raw'); B=banddist(x,'band'); mismatch=0
    for a,b in zip(A,B):
        for q in RRS: mismatch=max(mismatch,int(np.count_nonzero((a<=np.quantile(a,q)) != (b<=np.quantile(b,q)))))
    ea,ra=evalds(A); eb,rb=evalds(B); maxerr=max(maxerr,float(np.max(np.abs(ea-eb)))); max_mismatch=max(max_mismatch,mismatch)
    results[name]={'rho_raw':ra.tolist(),'rho_band':rb.tolist(),'ent_raw':ea.tolist(),'max_pair_mismatch':mismatch}
print(json.dumps({'rr':RRS,'max_entropy_error':maxerr,'max_pair_mismatch':max_mismatch,'results':results},indent=2))
