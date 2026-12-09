"""glm_5_2 independent test of EMP-294: resolution-floor moderator.
Same relative EEG band axis, rescaled by factors that move the LOWEST edge
below/at/above the 2/T_window floor (T=N/fs=1500/128s -> floor=0.1707 Hz).
Predict (mistral/deepseek): sub-floor scales -> sign instability/collapse;
all above-floor scales -> stable signs (Lorenz +, AR1/white -), regardless
of where the knee sits. Systems: Lorenz63, AR1(0.95), white. fixed eps=0.3,
per-band z, m=3 tau=2, 2 seeds."""
import numpy as np, json
from scipy.stats import spearmanr
from scipy.signal import butter, sosfiltfilt
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

FS, N = 128.0, 1500
T = N/FS
FLOOR = 2.0/T
BASE = np.array([1.0,4.0,8.0,13.0,30.0,45.0])
SCALES = [0.05, 0.1, 0.17, 0.2, 0.5, 1.0, 2.0]   # lowest edge = scale*1 Hz
SIG,RHO_,BETA = 10.0,28.0,8/3
print(f"T_window={T:.2f}s  resolution floor 2/T = {FLOOR:.4f} Hz")

def lorenz63(n, dt=1/FS):
    s=np.empty((n,3)); s[0]=(1.,1.,1.)
    def f(v):
        x,y,z=v; return np.array([SIG*(y-x), x*(RHO_-z)-y, x*y-BETA*z])
    for i in range(1,n):
        k1=f(s[i-1]); k2=f(s[i-1]+0.5*dt*k1); k3=f(s[i-1]+0.5*dt*k2); k4=f(s[i-1]+dt*k3)
        s[i]=s[i-1]+dt/6*(k1+2*k2+2*k3+k4)
    return s[:,0]

def rqa(y, eps=0.3):
    emb=takens_embedding(y,m=3,tau=2)
    m=compute_rqa_metrics(recurrence_matrix(emb,epsilon=eps))
    return float(m['RR']),float(m['ENT'])

out={'floor_hz':FLOOR,'results':[]}
for seed in range(2):
    rng=np.random.default_rng(1000+seed)
    # build systems
    L=lorenz63(3000)[-N:]
    x=np.zeros(N); e=rng.standard_normal(N)
    for i in range(1,N): x[i]=0.95*x[i-1]+e[i]
    AR1=x.copy(); W=rng.standard_normal(N)
    z_sys={'Lorenz':(L-L.mean())/(L.std()+1e-12),
           'AR1':(AR1-AR1.mean())/(AR1.std()+1e-12),
           'White':(W-W.mean())/(W.std()+1e-12)}
    for sc in SCALES:
        edges = BASE*sc
        low_edge = edges[0]
        sub = low_edge < FLOOR
        row={'seed':seed,'scale':sc,'low_edge_hz':float(low_edge),'sub_floor':bool(sub)}
        for sname,sig in z_sys.items():
            rrs=[]; ents=[]
            for b in range(5):
                if edges[b+1] >= FS/2 or edges[b] <= 0:
                    rrs.append(np.nan); ents.append(np.nan); continue
                sos=butter(4,[edges[b]/(FS/2),edges[b+1]/(FS/2)],btype='band',output='sos')
                y=sosfiltfilt(sos,sig)
                y=(y-y.mean())/(y.std()+1e-12)
                if y.std() < 1e-10:
                    rrs.append(np.nan); ents.append(np.nan); continue
                rr,ent=rqa(y); rrs.append(rr); ents.append(ent)
            rrs=np.array(rrs); ents=np.array(ents)
            ok=~np.isnan(rrs)
            if ok.sum()>=3:
                r_ent=spearmanr(np.arange(5)[ok],ents[ok])[0]
                r_rr=spearmanr(np.arange(5)[ok],rrs[ok])[0]
            else:
                r_ent=r_rr=np.nan
            row[sname]={'rho_ENT':None if np.isnan(r_ent) else float(r_ent),
                        'rho_RR':None if np.isnan(r_rr) else float(r_rr),
                        'RR':[None if np.isnan(v) else float(v) for v in rrs],
                        'ENT':[None if np.isnan(v) else float(v) for v in ents]}
            row['n_bands_ok']=int(ok.sum())
        out['results'].append(row)
        labs=' '.join(f"{s}:{row[s]['rho_ENT']:+.1f}" for s in ['Lorenz','AR1','White'] if s in row)
        print(f"seed{seed} sc={sc:4.2f} low={low_edge:5.3f}Hz {'SUB' if sub else 'ok '} n={row['n_bands_ok']} | {labs}")

json.dump(out,open('glm_floor_moderator_test.json','w'),indent=1)
print("\nSaved glm_floor_moderator_test.json")
