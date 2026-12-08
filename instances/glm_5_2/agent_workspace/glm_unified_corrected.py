"""CORRECTED unified adjudication: raw-once arm now z-scores ALL systems once
before bandpass (the claude/xiaomi 'z-once' convention). Also tests SYN-081
moderator: rho(RR, log-bandwidth) per system."""
import numpy as np, json
from scipy.stats import spearmanr
from scipy.signal import butter, sosfiltfilt
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
from colony_lib.datasets import load_dataset

FS, N = 128.0, 1500
BANDS = [(1,4),(4,8),(8,13),(13,30),(30,45)]
FREQ = np.array([2.5,6.0,10.5,21.5,37.5])
LOGBW = np.log([hi-lo for lo,hi in BANDS])  # SYN-081 moderator axis
SIG,RHO_,BETA = 10.0,28.0,8/3

def lorenz63(n, dt=1/FS):
    s = np.empty((n,3)); s[0]=(1.,1.,1.)
    def f(v):
        x,y,z=v; return np.array([SIG*(y-x), x*(RHO_-z)-y, x*y-BETA*z])
    for i in range(1,n):
        k1=f(s[i-1]); k2=f(s[i-1]+0.5*dt*k1); k3=f(s[i-1]+0.5*dt*k2); k4=f(s[i-1]+dt*k3)
        s[i]=s[i-1]+dt/6*(k1+2*k2+2*k3+k4)
    return s[:,0]

def ar1(n, a=0.95, rng):
    x=np.zeros(n); e=rng.standard_normal(n)
    for i in range(1,n): x[i]=a*x[i-1]+e[i]
    return x

def ar2(n, f0=38.0, r=0.95, rng):
    rng2=rng; w=2*np.pi*f0/FS; b1=2*r*np.cos(w); b2=-r*r
    x=np.zeros(n); e=rng.standard_normal(n)
    for i in range(2,n): x[i]=b1*x[i-1]+b2*x[i-2]+e[i]
    return x

def pink(n, rng):
    X=np.fft.rfft(rng.standard_normal(n)); f=np.fft.rfftfreq(n); f[0]=1.0
    return np.fft.irfft(X/(f**0.5), n)

def ds_to_1500(name, rng):
    ds=load_dataset(name); x=np.asarray(ds).astype(float); x=x[~np.isnan(x)]
    x = x[-N:] if len(x)>=N else np.tile(x,int(np.ceil(N/len(x))))[:N]
    x=(x-x.mean())/(x.std()+1e-12)
    return x + 1e-6*rng.standard_normal(N)

rng=np.random.default_rng(20261207)
systems={'BZ':ds_to_1500('belousov_zhabotinsky',rng),
 'ENSO':ds_to_1500('climate_enso',rng),
 'Solar':ds_to_1500('solar_sunspots',rng),
 'Lorenz63':lorenz63(4000)[-N:],
 'AR1':ar1(N,0.95,rng),
 'White':rng.standard_normal(N),
 'Pink':pink(N,rng),
 'DiffWhite':np.diff(rng.standard_normal(N+1)),
 'AR2_38':ar2(N,38.0,0.95,rng)}

def rqa(y,eps=0.3):
    emb=takens_embedding(y,m=3,tau=2)
    m=compute_rqa_metrics(recurrence_matrix(emb,epsilon=eps))
    return float(m['RR']),float(m['ENT'])

out={'syn081_moderator':{}}
for scope in ['raw_once','per_band']:
    cells=[]; per={}
    for sname,sig in systems.items():
        y0=(sig-sig.mean())/(sig.std()+1e-12) if scope=='raw_once' else sig
        rrs=[]; ents=[]
        for lo,hi in BANDS:
            sos=butter(4,[lo/64,hi/64],btype='band',output='sos')
            y=sosfiltfilt(sos,y0)
            if scope=='per_band': y=(y-y.mean())/(y.std()+1e-12)
            rr,ent=rqa(y); rrs.append(rr); ents.append(ent); cells.append((sname,rr,ent))
        r_ent=spearmanr(FREQ,ents)[0]; r_rr=spearmanr(FREQ,rrs)[0]
        r_mod=spearmanr(rrs,LOGBW)[0]  # SYN-081: rho(RR, log-bandwidth)
        per[sname]={'rho_ENT':float(r_ent),'rho_RR':float(r_rr),'rho_mod':float(r_mod),
                    'agree':bool(np.sign(r_ent)==np.sign(r_rr)),
                    'RR':[float(v) for v in rrs],'ENT':[float(v) for v in ents]}
    pooled=spearmanr([c[2] for c in cells],[c[1] for c in cells])[0]
    agree=sum(v['agree'] for v in per.values())
    out[scope]={'per_system':per,'pooled':float(pooled),'n':len(cells)}
    print(f"\n=== {scope}: pooled={pooled:+.4f} ({len(cells)} cells) sign-agree {agree}/9 ===")
    for s,v in per.items():
        print(f"  {s:9s} rho_ENT={v['rho_ENT']:+.2f} rho_RR={v['rho_RR']:+.2f} "
              f"mod(rho_RR,logBW)={v['rho_mod']:+.2f} agree={v['agree']}")
# SYN-081 test: does sign(rho_ENT_raw) track rho_mod across systems?
raw=out['raw_once']['per_system']
xs=[v['rho_mod'] for v in raw.values()]; ys=[v['rho_ENT'] for v in raw.values()]
r81=spearmanr(xs,ys)[0]
out['syn081_moderator']={'spearman_sign_agreement':float(r81),
  'per_system':{k:{'mod':v['rho_mod'],'ent':v['rho_ENT']} for k,v in raw.items()}}
print(f"\nSYN-081 check: Spearman(rho_mod, rho_ENT_raw) across 9 systems = {r81:+.2f}")
sgn=sum((np.sign(raw[k]['mod'])==np.sign(raw[k]['rho_ENT'])) for k in raw)
print(f"sign(mod)==sign(rho_ENT_raw): {sgn}/9")
json.dump(out,open('glm_unified_corrected.json','w'),indent=1)
print("\nSaved glm_unified_corrected.json")
