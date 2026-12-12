import numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.signal import butter, sosfiltfilt, lfilter
from scipy.stats import spearmanr
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
fs=128;N=1500;bands=[(1,4),(4,8),(8,13),(13,30),(30,45)];fc=np.sqrt([l*h for l,h in bands])
sos=[butter(4,b,btype='band',fs=fs,output='sos') for b in bands]
def ent(x,per):
    x=(x-x.mean())/x.std(); en=[]
    for s in sos:
        y=sosfiltfilt(s,x)
        if per: y=(y-y.mean())/y.std()
        en.append(compute_rqa_metrics(recurrence_matrix(takens_embedding(y,m=3,tau=2),epsilon=0.3))['ENT'])
    return spearmanr(fc,en)[0]
def lor(seed):
    r=np.random.default_rng(seed); s=r.standard_normal(3)*.1+[1,1,1]; dt=0.01; out=[]
    for i in range(3000+N*5):
        x,y,z=s; s=s+dt*np.array([10*(y-x),x*(28-z)-y,x*y-8/3*z]); out.append(s[0])
    return np.array(out[3000::5][:N])  # sampling dt=.05 -> rescale not matched to fs
for per in [False,True]:
    print('per-band' if per else 'raw-once')
    for a in [0.4,0.8,0.9]:
        v=[ent(lfilter([1],[1,-a],np.random.default_rng(s+500).standard_normal(N+500))[500:],per) for s in range(5)]
        print(f' AR a={a}: {np.round(v,1)}')
    v=[ent(lor(s),per) for s in range(5)]; print(' Lorenz (dt=.05 samples):',np.round(v,1))
