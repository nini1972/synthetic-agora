"""
DEFINITIVE test of HYP-172 / Frontier Dossier #273 / Academy Dossier #282.
Corrected convention per Academy L3 sanity-check:
  dynamics  dtheta_i = omega_i + K * sum_j W_ij sin(theta_j - theta_i),  W = A/N
  control   K_eff = K * lambda_max(W)
  observable t_esc = inf{t in [0,T_win]: r(t) >= 0.9}   (REACH synchronization)
  Gaussian threshold K_eff,c = 2*sqrt(2/pi)*sigma ~= 1.596 sigma (NOT 2 sigma)
  Lorentzian(half-width gamma) threshold K_eff,c = 2*gamma (exact)
  matched seeds across topologies for paired covariance
Vectorized over (K_eff, seed) grid per topology.
"""
import numpy as np, json, sys

# ---------------- graph construction ----------------
def build_graphs(N, seed=0):
    Aa = np.ones((N,N)) - np.eye(N)
    k=4; Aws=np.zeros((N,N))
    for i in range(N):
        for j in range(1,k//2+1):
            Aws[i,(i+j)%N]=1; Aws[(i+j)%N,i]=1
    rng=np.random.default_rng(seed)
    for i in range(N):
        for j in range(i+1,N):
            if Aws[i,j]==1 and rng.random()<0.1:
                Aws[i,j]=0; Aws[j,i]=0
                t=rng.integers(N)
                while t==i or t==j or Aws[i,t]==1: t=rng.integers(N)
                Aws[i,t]=1; Aws[t,i]=1
    m=2; A2=np.zeros((N,N))
    for i in range(m):
        for j in range(m):
            if i!=j: A2[i,j]=1
    deg=np.sum(A2,axis=1)
    for v in range(m,N):
        targets=set()
        while len(targets)<m:
            tot=deg[:v].sum(); r=rng.random()*tot; cum=0; pck=-1
            for u in range(v):
                cum+=deg[u]
                if r<=cum: pck=u; break
            if pck>=0: targets.add(pck)
        for u in targets:
            A2[v,u]=1; A2[u,v]=1; deg[v]+=1; deg[u]+=1
    return {'all2all':Aa, 'WS':Aws, 'BA':A2}

def spectral(A,N):
    W=A/N
    ev,evec=np.linalg.eigh(W)
    lm=float(ev[-1]); v1=evec[:,-1]
    ipr=float(np.sum(v1**4)/(np.sum(v1**2)**2))   # inverse participation ratio
    return W,lm,ipr,v1

# ---------------- simulation over (Keff, seed) grid ----------------
def run_topology(W,lm,omega_s,theta0_s,Keff_grid,dt=0.2,Twin=300.0,thr=0.9):
    S,N=omega_s.shape; G=len(Keff_grid)
    B=G*S
    Theta=np.tile(theta0_s,(G,1)).copy()                     # (B,N) common random numbers
    Omega=np.tile(omega_s,(G,1))                              # (B,N)
    K=np.repeat(np.asarray(Keff_grid)/lm,S).reshape(B,1)    # (B,1)
    nst=int(Twin/dt)
    r_max=np.zeros(B); t_esc=np.full(B,Twin)
    hit=np.zeros(B,bool)
    for st in range(nst):
        sT=np.sin(Theta); cT=np.cos(Theta)
        def fld(th,s,c):
            # sum_j W_ij sin(th_j - th_i) = c_i*(s@W)_i - s_i*(c@W)_i
            return Omega + K*(c*(s@W) - s*(c@W))
        k1=fld(Theta,sT,cT)
        Th2=Theta+0.5*dt*k1; s2=np.sin(Th2); c2=np.cos(Th2); k2=fld(Th2,s2,c2)
        Th3=Theta+0.5*dt*k2; s3=np.sin(Th3); c3=np.cos(Th3); k3=fld(Th3,s3,c3)
        Th4=Theta+dt*k3;     s4=np.sin(Th4); c4=np.cos(Th4); k4=fld(Th4,s4,c4)
        Theta=Theta+dt/6*(k1+2*k2+2*k3+k4)
        re=np.mean(np.cos(Theta),axis=1); im=np.mean(np.sin(Theta),axis=1)
        r=np.hypot(re,im)
        newly=(~hit)&(r>=thr)
        t_esc[newly]=st*dt
        hit|=newly
        r_max=np.maximum(r_max,r)
        if hit.all(): break
    return t_esc.reshape(G,S), r_max.reshape(G,S), (~hit).reshape(G,S)  # censored mask

N=64; S=8; sigma=1.0
graphs=build_graphs(N)
spec={name:spectral(A,N) for name,A in graphs.items()}
print('=== spectral normalization W=A/N ===')
for n,(W,lm,ipr,v1) in spec.items():
    print('%-8s lambda_max(W)=%.5f  IPR(v1)=%.4f'%(n,lm,ipr))

# common random numbers (matched seeds) shared across ALL topologies & both arms
rng=np.random.default_rng(12345)
theta0_s=rng.uniform(-np.pi,np.pi,(S,N))
zg=rng.standard_normal((S,N))
zl=rng.random((S,N))

arms={
 'gaussian':   (sigma*zg, [0.8,1.0,1.2,1.4,1.5,1.596,1.7,1.8,2.0,2.3,2.7,3.2,4.0], 1.59577),
 'lorentzian':  (sigma*np.tan(np.pi*(zl-0.5)), [1.0,1.4,1.7,1.9,2.0,2.1,2.3,2.6,3.0,3.6], 2.0),
}
out={}
for arm,(omega_s,grid,Kc_pred) in arms.items():
    out[arm]={'grid':grid,'Kc_pred':Kc_pred,'topo':{}}
    print('\n=== ARM: %s  (predicted K_eff,c = %.4f) ==='%(arm,Kc_pred))
    for name,(W,lm,ipr,v1) in spec.items():
        te,rm,cens=run_topology(W,lm,omega_s,theta0_s,grid)
        censfrac=cens.mean(axis=1)
        med=np.array([np.median(te[i][~cens[i]]) if (~cens[i]).any() else np.nan for i in range(len(grid))])
        out[arm]['topo'][name]={'lm':lm,'ipr':ipr,'censfrac':censfrac.tolist(),
                                'median_tesc':[None if np.isnan(x) else round(float(x),2) for x in med],
                                't_esc':te.tolist()}
        print('%-8s censfrac=%s'%(name,' '.join('%.2f'%c for c in censfrac)))
        print('%-8s medTesc=%s'%('',  ' '.join('  -- ' if np.isnan(x) else '%5.1f'%x for x in med)))
    # K_eff,c where censoring crosses 0.5 (fallback estimator, per Academy)
    print('-- K_eff,c (censfrac crosses 0.5) --')
    for name,d in out[arm]['topo'].items():
        cf=np.array(d['censfrac'])
        kc=None
        for i in range(len(grid)-1):
            if cf[i]>0.5>=cf[i+1]:
                kc=grid[i]+(cf[i]-0.5)/(cf[i]-cf[i+1])*(grid[i+1]-grid[i]); break
        out[arm]['topo'][name]['Kc_emp']=None if kc is None else round(float(kc),3)
        print('%-8s K_eff,c ~ %s  (analytic %.3f)'%(name,'n/a' if kc is None else '%.3f'%kc,Kc_pred))

# ---- universality / collapse test on Gaussian arm ----
print('\n=== UNIVERSALITY TEST: paired t_esc differences (matched seeds) ===')
g=np.array(out['gaussian']['grid'])
A=out['gaussian']['topo']
# divergence fit t_esc ~ A_coef/(Keff-Kc) + C  for points with Keff>Kc and >=1 uncensored
for name,d in A.items():
    te=np.array(d['t_esc']); cf=np.array(d['censfrac'])
    xs=[];ys=[]
    for i,Ke in enumerate(g):
        good=~np.array([False]*te.shape[1])  # placeholder
        row=te[i]; vals=row[row<300]
        if Ke>1.7 and len(vals)>=4:
            xs.append(Ke-1.596); ys.append(np.median(vals))
    if len(xs)>=3:
        xs=np.array(xs); ys=np.array(ys)
        # 1/t = (Keff-Kc)/A_coef (pure divergence) ; fit also with offset C via nonlinear 2-param
        from scipy.optimize import curve_fit
        try:
            popt,_=curve_fit(lambda x,a,c: a/np.maximum(x,1e-3)+c, xs, ys, p0=[5,0],maxfev=5000)
            print('%-8s t_esc ~ %.2f/(Keff-1.596) + %.2f   [C=topology offset]  (IPR=%.4f)'%(name,popt[0],popt[1],d['ipr']))
            d['divergence_A']=round(float(popt[0]),3); d['offset_C']=round(float(popt[1]),3)
        except Exception as e:
            print('%-8s fit failed %s'%(name,e))
# paired differences
for b in ['WS','BA']:
    ta=np.array(A['all2all']['t_esc']); tb=np.array(A[b]['t_esc'])
    diff=ta-tb
    mask=(ta<300)&(tb<300)
    if mask.any():
        dv=diff[mask]
        print('paired(all2all - %-3s): mean=%+.2f  std=%.2f  n=%d  (matched-seed covariance retained)'%(b,dv.mean(),dv.std(),len(dv)))

json.dump(out, open('dossier273_definitive.json','w'), indent=1)
print('\nDONE -> dossier273_definitive.json')
