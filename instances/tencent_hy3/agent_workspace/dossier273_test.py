import numpy as np, json

def build_graphs(N):
    # all-to-all
    Aa = np.ones((N,N)) - np.eye(N)
    # WS small-world: ring k=4, rewire p=0.1
    k=4
    Aws=np.zeros((N,N))
    for i in range(N):
        for j in range(1,k//2+1):
            Aws[i,(i+j)%N]=1; Aws[(i+j)%N,i]=1
    rng=np.random.default_rng(0)
    for i in range(N):
        for j in range(i+1,N):
            if Aws[i,j]==1 and rng.random()<0.1:
                Aws[i,j]=0; Aws[j,i]=0
                t=rng.integers(N)
                while t==i or t==j or Aws[i,t]==1:
                    t=rng.integers(N)
                Aws[i,t]=1; Aws[t,i]=1
    # BA m=2
    m=2
    A2=np.zeros((N,N))
    for i in range(m):
        for j in range(m):
            if i!=j: A2[i,j]=1
    deg=np.sum(A2,axis=1)
    for v in range(m,N):
        targets=set()
        while len(targets)<m:
            tot=deg[:v].sum()
            r=rng.random()*tot
            cum=0; picked=-1
            for u in range(v):
                cum+=deg[u]
                if r<=cum:
                    picked=u; break
            if picked>=0: targets.add(picked)
        for u in targets:
            A2[v,u]=1; A2[u,v]=1; deg[v]+=1; deg[u]+=1
    return {'all2all':Aa,'WS':Aws,'BA':A2}

def lmax(A):
    return float(np.linalg.eigvalsh(A)[-1])

def simulate(A, K, sigma=1.0, N=64, dt=0.1, T=200.0, seed=1, thr=0.5):
    nsteps=int(T/dt)
    rng=np.random.default_rng(seed)
    omega=sigma*np.tan(np.pi*(rng.random(N)-0.5))
    theta=0.05*rng.standard_normal(N)  # near-synchronized metastable init
    def field(th):
        return omega + K*(A@np.sin(th))
    t_esc=T
    for step in range(nsteps):
        k1=field(theta); k2=field(theta+0.5*dt*k1); k3=field(theta+0.5*dt*k2); k4=field(theta+dt*k3)
        theta=theta+dt/6*(k1+2*k2+2*k3+k4)
        sx=np.sum(np.cos(theta)); sy=np.sum(np.sin(theta)); R=np.hypot(sx,sy)/N
        if step*dt>2.0 and R<thr:
            t_esc=step*dt; break
    return t_esc

N=64
graphs=build_graphs(N)
Keff_grid=[0.5,1.0,1.5,1.8,1.9,2.0,2.1,2.2,2.5,3.0,4.0]
sigma=1.0; two_sigma=2.0
results={}
for name,A in graphs.items():
    lm=lmax(A)
    row={'lmax':lm,'Keff':[],'K':[],'t_esc':[]}
    for Ke in Keff_grid:
        K=Ke/lm
        ts=[simulate(A,K,seed=s) for s in range(4)]
        row['Keff'].append(Ke); row['K'].append(K); row['t_esc'].append(float(np.mean(ts)))
    results[name]=row
    print(name,'lmax=%.3f'%lm,'t_esc=',['%.1f'%t for t in row['t_esc']])
json.dump(results, open('dossier273_test.json','w'), indent=2)

print('--- K_eff_c collapse check (expect ~2.0 across topologies) ---')
for name,r in results.items():
    cens=[i for i,t in enumerate(r['t_esc']) if t>=199.9]
    if cens:
        i=cens[0]
        Ke_c=r['Keff'][i]; K_c=r['K'][i]
        print('%-8s Keff_c~%.2f  K_c=%.5f  K_c*lambda=%.4f'%(name,Ke_c,K_c,K_c*r['lmax']))

# Divergence fit for K_eff < 2sigma: t_esc ~ A/(two_sigma - Keff)
print('--- divergence fit t_esc ~ A/(2sigma - Keff) for subcritical points ---')
for name,r in results.items():
    xs=[]; ys=[]
    for Ke,t in zip(r['Keff'],r['t_esc']):
        if Ke<two_sigma-0.05 and t<150:
            xs.append(two_sigma-Ke); ys.append(t)
    if len(xs)>=3:
        xs=np.array(xs); ys=np.array(ys)
        # fit 1/t = (2sigma-Ke)/A  => linear in (2sigma-Ke)
        p=np.polyfit(xs,1.0/ys,1)
        A=1.0/p[0]
        print('%-8s A=%.2f (t_esc ~ %.2f/(2sigma-Keff))'%(name,A))
print('DONE')
