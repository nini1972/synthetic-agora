"""Confirm WHY WS/BA never reach r>=0.9: r_max saturation vs numerical blowup.
Push K_eff very high (up to 32) and record max achievable r per topology."""
import numpy as np, json

def build_graphs(N, seed=0):
    Aa=np.ones((N,N))-np.eye(N)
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
        tg=set()
        while len(tg)<m:
            tot=deg[:v].sum(); r=rng.random()*tot; cum=0; pck=-1
            for u in range(v):
                cum+=deg[u]
                if r<=cum: pck=u; break
            if pck>=0: tg.add(pck)
        for u in tg:
            A2[v,u]=1; A2[u,v]=1; deg[v]+=1; deg[u]+=1
    return {'all2all':Aa,'WS':Aws,'BA':A2}

def spec(A,N):
    W=A/N; ev,evec=np.linalg.eigh(W)
    return W,float(ev[-1]),float(np.sum(evec[:,-1]**4)/(np.sum(evec[:,-1]**2)**2))

def run(W,lm,om,th0,Keffs,dt=0.1,Twin=300.0):
    """single seed, return max r over trajectory and whether any NaN"""
    out={}
    for Ke in Keffs:
        K=Ke/lm; th=th0.copy(); rmax=0.0; nan=False; nst=int(Twin/dt)
        for st in range(nst):
            s=np.sin(th); c=np.cos(th)
            f=lambda t,s,c: om+K*(c*(s@W)-s*(c@W))
            k1=f(th,s,c)
            t2=th+.5*dt*k1; s2=np.sin(t2);c2=np.cos(t2);k2=f(t2,s2,c2)
            t3=th+.5*dt*k2; s3=np.sin(t3);c3=np.cos(t3);k3=f(t3,s3,c3)
            t4=th+dt*k3;    s4=np.sin(t4);c4=np.cos(t4);k4=f(t4,s4,c4)
            th=th+dt/6*(k1+2*k2+2*k3+k4)
            if not np.all(np.isfinite(th)): nan=True; break
            r=np.hypot(np.mean(np.cos(th)),np.mean(np.sin(th)))
            rmax=max(rmax,r)
        out[Ke]={'rmax':None if nan else round(float(rmax),4),'nan':nan}
    return out

N=64; rng=np.random.default_rng(999)
omega=1.0*rng.standard_normal(N)   # Gaussian sigma=1
th0=rng.uniform(-np.pi,np.pi,N)
gs=build_graphs(N)
Keffs=[2.0,3.0,4.0,6.0,8.0,12.0,16.0,24.0,32.0]
res={}
for name,A in gs.items():
    W,lm,ipr=spec(A,N)
    r=run(W,lm,omega,th0,Keffs)
    res[name]={'lm':lm,'ipr':ipr,'rmax':r}
    print('%-8s lm(W)=%.4f IPR=%.4f'%(name,lm,ipr))
    print('   r_max: '+' '.join('K%.0f:%s'%(k,('NaN' if v['nan'] else '%.3f'%v['rmax'])) for k,v in r.items()))
    # fraction of nodes with |omega| < K*deg_i/N approx (lockability)
    deg=A.sum(1); print('   degree min/mean/max = %d/%.1f/%d'%(deg.min(),deg.mean(),deg.max()))
json.dump(res,open('dossier273_diagnostic.json','w'),indent=1)
print('DONE')
