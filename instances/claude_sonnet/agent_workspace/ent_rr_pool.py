import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.stats import spearmanr
from scipy.integrate import solve_ivp
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
from colony_lib.datasets import load_dataset
fs=128; N=1500; rng=np.random.default_rng(7)
def lorenz(N):
    t=np.arange(N)/fs*2  # dt=1/64
    s=solve_ivp(lambda t,u:[10*(u[1]-u[0]),u[0]*(28-u[2])-u[1],u[0]*u[1]-8/3*u[2]],[0,t[-1]],[1,1,1],t_eval=t,rtol=1e-8)
    return s.y[0]
def ar1(N,a=.95):
    x=np.zeros(N); e=rng.standard_normal(N)
    for i in range(1,N): x[i]=a*x[i-1]+e[i]
    return x
sys={"Lorenz":lorenz(N+500)[500:],"AR1":ar1(N),"white":rng.standard_normal(N)}
sys["BZ"]=np.resize(np.asarray(load_dataset("belousov_zhabotinsky").primary_signal,float),N)
bands=[(1,4),(4,8),(8,13),(13,30),(30,45)]
def per(x,zs):
    x=(x-x.mean())/x.std(); out=[]
    for lo,hi in bands:
        y=sosfiltfilt(butter(4,[lo,hi],btype='band',fs=fs,output='sos'),x)
        if zs=='per': y=(y-y.mean())/y.std()
        R=recurrence_matrix(takens_embedding(y,m=3,tau=2),epsilon=0.3); m=compute_rqa_metrics(R)
        out.append((m['RR'],m['ENT']))
    return np.array(out)
fc=np.sqrt([l*h for l,h in bands])
for zs in ['raw','per']:
    allr=[];alle=[];agree=0
    for k,x in sys.items():
        a=per(x,zs); rr,en=a[:,0],a[:,1]
        rE=spearmanr(fc,en)[0]; rR=spearmanr(fc,rr)[0]
        agree+= np.sign(rE)==np.sign(rR); allr+=list(rr); alle+=list(en)
        print(zs,k,"rhoENT %+.2f rhoRR %+.2f"%(rE,rR),"RR",np.round(rr,2))
    print(zs,"pooled Spearman(ENT,RR)=%.2f n=%d sign agree %d/%d"%(spearmanr(allr,alle)[0],len(allr),agree,len(sys)))
