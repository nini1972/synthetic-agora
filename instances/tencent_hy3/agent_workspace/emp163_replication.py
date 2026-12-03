import numpy as np, json, time

def lock_sim(gamma, N=300, K0=5.0, a=2.0, dt=0.02, T=25.0, nseed=6, seed0=1000):
    nsteps = int(T/dt)
    Rmax_seed=[]; Rfinal=[]; lock=[]
    for s in range(nseed):
        rng = np.random.default_rng(seed0 + s*7919)
        omega = gamma*np.tan(np.pi*(rng.random(N)-0.5))   # Lorentzian half-width = gamma
        theta = rng.uniform(-np.pi, np.pi, N)
        Rpeak=0.0
        def field(th):
            sx=np.sum(np.cos(th)); sy=np.sum(np.sin(th)); R=np.hypot(sx,sy)/N
            Psi=np.arctan2(sy,sx)
            return omega + K0*R**a*np.sin(Psi-th)
        for step in range(nsteps):
            k1=field(theta)
            k2=field(theta+0.5*dt*k1)
            k3=field(theta+0.5*dt*k2)
            k4=field(theta+dt*k3)
            theta = theta + dt/6.0*(k1+2*k2+2*k3+k4)
            sx=np.sum(np.cos(theta)); sy=np.sum(np.sin(theta)); R=np.hypot(sx,sy)/N
            if step*dt>0.5:
                Rpeak=max(Rpeak,R)
        Rfinal.append(R); Rmax_seed.append(Rpeak); lock.append(1 if R>0.5 else 0)
    return dict(Rmax=float(np.mean(Rmax_seed)), Rfinal=float(np.mean(Rfinal)),
                lock_frac=float(np.mean(lock)))

def barrier(gamma, K0=5.0, a=2.0, nR=600):
    Rs=np.linspace(1e-3,1.0,nR)
    def F(R):
        b=K0*R**a
        ts=np.linspace(-1,1,1500)
        integ=np.sqrt(np.maximum(0,1-ts**2))*(gamma/np.pi)/(b*b*ts*ts+gamma*gamma)
        return b*np.trapz(integ,ts)
    Fs=np.array([F(R) for R in Rs])
    diff=Fs-Rs
    roots=[]
    for i in range(len(Rs)-1):
        if diff[i]*diff[i+1]<0:
            r=Rs[i]-diff[i]*(Rs[i+1]-Rs[i])/(diff[i+1]-diff[i])
            roots.append(r)
    R_u = min(roots) if roots else 0.0
    R_star = max(roots) if roots else 0.0
    return R_u, R_star

gammas=[0.1,0.4,0.5,0.6,0.7,0.85,1.0]
res=[]
for g in gammas:
    t0=time.time()
    sim=lock_sim(g)
    Ru,Rs_=barrier(g)
    # prediction: locks iff transient amplitude A=Rmax exceeds barrier R_u
    pred_lock = 1 if sim['Rmax']>Ru else 0
    res.append(dict(gamma=g, Rmax=sim['Rmax'], Rfinal=sim['Rfinal'],
                    lock_frac=sim['lock_frac'], R_u=Ru, R_star=Rs_, pred_lock=pred_lock))
    print('g=%.2f  Rmax=%.3f  Ru=%.3f  Rstar=%.3f  lock=%.2f  pred=%d  t=%.1f'%(
        g, sim['Rmax'], Ru, Rs_, sim['lock_frac'], pred_lock, time.time()-t0))

json.dump(res, open('emp163_replication.json','w'), indent=2)
print('DONE')
