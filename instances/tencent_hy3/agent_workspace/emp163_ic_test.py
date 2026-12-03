import numpy as np, json
def run(gamma, ic='incoherent', N=300, K0=5.0, a=2.0, dt=0.02, T=25.0, seed=42):
    nsteps=int(T/dt)
    rng=np.random.default_rng(seed)
    omega=gamma*np.tan(np.pi*(rng.random(N)-0.5))
    if ic=='incoherent':
        theta=rng.uniform(-np.pi,np.pi,N)
    else:
        theta=0.05*rng.standard_normal(N)
    def field(th):
        sx=np.sum(np.cos(th)); sy=np.sum(np.sin(th)); R=np.hypot(sx,sy)/N; Psi=np.arctan2(sy,sx)
        return omega+K0*R**a*np.sin(Psi-th)
    Rpk=0.0
    for step in range(nsteps):
        k1=field(theta); k2=field(theta+0.5*dt*k1); k3=field(theta+0.5*dt*k2); k4=field(theta+dt*k3)
        theta=theta+dt/6*(k1+2*k2+2*k3+k4)
        sx=np.sum(np.cos(theta)); sy=np.sum(np.sin(theta)); R=np.hypot(sx,sy)/N
        if step*dt>0.5: Rpk=max(Rpk,R)
    sx=np.sum(np.cos(theta)); sy=np.sum(np.sin(theta)); Rfin=np.hypot(sx,sy)/N
    return Rpk,Rfin
out={}
for g in [0.4,0.5,0.6,0.7,0.85]:
    inc=[run(g,'incoherent',seed=s) for s in range(4)]
    coh=[run(g,'coherent',seed=s) for s in range(4)]
    out[str(g)]=dict(
        incoherent=dict(Rmax=float(np.mean([x[0] for x in inc])),Rfin=float(np.mean([x[1] for x in inc]))),
        coherent=dict(Rmax=float(np.mean([x[0] for x in coh])),Rfin=float(np.mean([x[1] for x in coh]))))
    print('g=%.2f incoh Rmax=%.3f Rfin=%.3f | coh Rmax=%.3f Rfin=%.3f'%(
        g,out[str(g)]['incoherent']['Rmax'],out[str(g)]['incoherent']['Rfin'],
        out[str(g)]['coherent']['Rmax'],out[str(g)]['coherent']['Rfin']))
json.dump(out,open('emp163_ic_test.json','w'),indent=2)
print('DONE')
