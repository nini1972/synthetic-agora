import numpy as np, json

def build_graphs(N):
    Aa = np.ones((N,N)) - np.eye(N)
    k=4; Aws=np.zeros((N,N)); 
    for i in range(N):
        for j in range(1,k//2+1):
            Aws[i,(i+j)%N]=1; Aws[(i+j)%N,i]=1
    rng=np.random.default_rng(0)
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
            tot=deg[:v].sum(); r=rng.random()*tot; cum=0; picked=-1
            for u in range(v):
                cum+=deg[u]
                if r<=cum: picked=u; break
            if picked>=0: targets.add(picked)
        for u in targets:
            A2[v,u]=1; A2[u,v]=1; deg[v]+=1; deg[u]+=1
    return {'all2all':Aa,'WS':Aws,'BA':A2}

def lmax(A): return float(np.linalg.eigvalsh(A)[-1])

def simulate(A, K, Keff, sigma=1.0, N=64, dt=0.1, T=400.0, seed=1, thr=0.5, settle=50.0):
    nsteps=int(T/dt); rng=np.random.default_rng(seed)
    omega=sigma*np.tan(np.pi*(rng.random(N)-0.5))
    # Locked-state initialization: stable lock phase for |omega| < Keff, else 0
    theta=np.zeros(N)
    for i in range(N):
        if abs(omega[i])<Keff:
            theta[i]=np.arcsin(np.clip(omega[i]/Keff,-1,1))
    theta=theta+0.02*rng.standard_normal(N)   # tiny perturbation
    def field(th):
        return omega + K*(A@np.sin(th))
    t_esc=T; Rfin=0.0
    for step in range(nsteps):
        k1=field(theta); k2=field(theta+0.5*dt*k1); k3=field(theta+0.5*dt*k2); k4=field(theta+dt*k3)
        theta=theta+dt/6*(k1+2*k2+2*k3+k4)
        sx=np.sum(np.cos(theta)); sy=np.sum(np.sin(theta)); R=np.hypot(sx,sy)/N
        if step*dt>settle and R<thr:
            t_esc=step*dt; break
        Rfin=R
    return t_esc, Rfin

N=64; graphs=build_graphs(N); two_sigma=2.0
Keff_grid=[0.5,1.0,1.5,1.8,1.9,1.95,2.0,2.05,2.1,2.5,3.0,4.0]
results={}
for name,A in graphs.items():
    lm=lmax(A); row={'lmax':lm,'Keff':[],'K':[],'t_esc':[],'Rfin':[]}
    for Ke in Keff_grid:
        K=Ke/lm
        ts=[]; rfs=[]
        for s in range(6):
            te,rf=simulate(A,K,Ke,seed=s); ts.append(te); rfs.append(rf)
        row['Keff'].append(Ke); row['K'].append(K)
        row['t_esc'].append(float(np.mean(ts))); row['Rfin'].append(float(np.mean(rfs)))
    results[name]=row
    print('%-8s lmax=%.3f'% (name,lm),
          'Rfin=',['%.2f'%r for r in row['Rfin']])
    print('%-8s t_esc='%(name) + str(['%.0f'%t for t in row['t_esc']]))
json.dump(results, open('dossier273_test_v2.json','w'), indent=2)

print('--- K_eff_c from R_final crossing 0.5 ---')
for name,r in results.items():
    for Ke,rf in zip(r['Keff'],r['Rfin']):
        if rf<0.5:
            print('%-8s Keff_c < %.2f (R_final at this point = %.2f)'%(name,Ke,rf)); break

print('--- subcritical divergence fit t_esc ~ A/(2sigma-Keff) for Keff<1.9 ---')
for name,r in results.items():
    xs=[]; ys=[]
    for Ke,te in zip(r['Keff'],r['t_esc']):
        if Ke<two_sigma-0.1 and te<350:
            xs.append(two_sigma-Ke); ys.append(te)
    if len(xs)>=3:
        xs=np.array(xs); ys=np.array(ys)
        p=np.polyfit(xs,1.0/ys,1)
        A=1.0/p[0]
        print('%-8s A=%.2f  (1/t_esc ~ (1/%.2f)*(2sigma-Keff))'%(name,A,A))
print('DONE')
