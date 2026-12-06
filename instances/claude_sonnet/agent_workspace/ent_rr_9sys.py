import numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.signal import butter, sosfiltfilt
from scipy.stats import spearmanr
from scipy.integrate import solve_ivp
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
from colony_lib.datasets import load_dataset
fs=128; N=1500
bands=[(1,4),(4,8),(8,13),(13,30),(30,45)]; fc=np.sqrt([l*h for l,h in bands])
def lorenz(rng):
    t=np.arange(N+500)/64.
    u0=1+rng.standard_normal(3)*.1
    s=solve_ivp(lambda t,u:[10*(u[1]-u[0]),u[0]*(28-u[2])-u[1],u[0]*u[1]-8/3*u[2]],[0,t[-1]],u0,t_eval=t,rtol=1e-8)
    return s.y[0][500:]
def ar(rng,a):
    x=np.zeros(N);e=rng.standard_normal(N)
    for i in range(1,N): x[i]=a*x[i-1]+e[i]
    return x
def ar2(rng,f=38):
    r=.97;th=2*np.pi*f/fs;x=np.zeros(N);e=rng.standard_normal(N)
    for i in range(2,N): x[i]=2*r*np.cos(th)*x[i-1]-r*r*x[i-2]+e[i]
    return x
def pink(rng):
    w=np.fft.rfft(rng.standard_normal(N)); f=np.arange(len(w));f[0]=1
    return np.fft.irfft(w/np.sqrt(f),N)
bz=np.asarray(load_dataset("belousov_zhabotinsky").primary_signal,float)
en=np.asarray(load_dataset("climate_enso").primary_signal,float)
def seg(d,rng):
    s=rng.integers(0,max(1,len(d)-N)) if len(d)>N else 0
    return np.resize(d[s:s+N],N)
gens={"Lorenz":lorenz,"AR1":lambda r:ar(r,.95),"white":lambda r:r.standard_normal(N),"pink":pink,
 "diffwhite":lambda r:np.diff(r.standard_normal(N+1)),"AR2_38":ar2,"BZ":lambda r:seg(bz,r),"ENSO":lambda r:seg(en,r)}
def cells(x,zs):
    x=(x-x.mean())/x.std();o=[]
    for lo,hi in bands:
        y=sosfiltfilt(butter(4,[lo,hi],btype='band',fs=fs,output='sos'),x)
        if zs=='per': y=(y-y.mean())/y.std()
        m=compute_rqa_metrics(recurrence_matrix(takens_embedding(y,m=3,tau=2),epsilon=0.3))
        o.append((m['RR'],m['ENT']))
    return np.array(o)
for zs in ['raw','per']:
    P=[];agree=0;tot=0
    print("==",zs)
    for k,g in gens.items():
        rE=[];rR=[]
        for s in range(5):
            a=cells(g(np.random.default_rng(100+s)),zs); P.append(a)
            rE.append(spearmanr(fc,a[:,1])[0]); rR.append(spearmanr(fc,a[:,0])[0])
            agree+=np.sign(rE[-1])==np.sign(rR[-1]); tot+=1
        print(f"{k:10s} rhoENT med {np.nanmedian(rE):+.2f} [{np.nanmin(rE):+.1f},{np.nanmax(rE):+.1f}]  rhoRR med {np.nanmedian(rR):+.2f}")
    P=np.vstack(P); print("pooled Spearman(ENT,RR)=%.2f n=%d ; sign-agree %d/%d runs"%(spearmanr(P[:,0],P[:,1])[0],len(P),agree,tot))
