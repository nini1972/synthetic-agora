import numpy as np, networkx as nx, json
from numba import njit
from scipy import stats
N=64; M=192; NB=20; KS=[1.5,2.0,2.5,3.0]; TOL=0.05
def lam2(A): return np.linalg.eigvalsh(np.diag(A.sum(1))-A)[1]
def trans(A):
    t=np.trace(A@A@A); d=A.sum(1); w=(d*(d-1)).sum(); return t/w if w>0 else 0
def rewire(A0,direction,seed,l0,iters=6000):
    rng=np.random.default_rng(seed); A=A0.copy(); c=trans(A)
    E=[tuple(e) for e in np.argwhere(np.triu(A)>0)]
    for _ in range(iters):
        i,j=rng.choice(len(E),2,replace=False); a,b=E[i]; c_,d=E[j]
        if rng.random()<.5: c_,d=d,c_
        if len({a,b,c_,d})<4 or A[a,d] or A[c_,b]: continue
        B=A.copy(); B[a,b]=B[b,a]=B[c_,d]=B[d,c_]=0; B[a,d]=B[d,a]=B[c_,b]=B[b,c_]=1
        l=lam2(B)
        if abs(l-l0)>TOL*l0 or l<1e-6: continue
        c2=trans(B)
        if (c2-c)*direction>=0:
            A=B;c=c2;E[i]=(min(a,d),max(a,d));E[j]=(min(c_,b),max(c_,b))
    return A
@njit(cache=True)
def sim(A,w,th,Kn,T,dt):
    n=len(w); rs=0.0; cnt=0; steps=int(T/dt)
    for t in range(steps):
        k1=np.zeros(n);k2=np.zeros(n);k3=np.zeros(n);k4=np.zeros(n)
        for i in range(n):
            s=0.0
            for j in range(n):
                if A[i,j]!=0: s+=np.sin(th[j]-th[i])
            k1[i]=w[i]+Kn*s
        x=th+dt/2*k1
        for i in range(n):
            s=0.0
            for j in range(n):
                if A[i,j]!=0: s+=np.sin(x[j]-x[i])
            k2[i]=w[i]+Kn*s
        x=th+dt/2*k2
        for i in range(n):
            s=0.0
            for j in range(n):
                if A[i,j]!=0: s+=np.sin(x[j]-x[i])
            k3[i]=w[i]+Kn*s
        x=th+dt*k3
        for i in range(n):
            s=0.0
            for j in range(n):
                if A[i,j]!=0: s+=np.sin(x[j]-x[i])
            k4[i]=w[i]+Kn*s
        th=th+dt/6*(k1+2*k2+2*k3+k4)
        if t>steps//2:
            c=0.0;s_=0.0
            for i in range(n): c+=np.cos(th[i]); s_+=np.sin(th[i])
            rs+=np.sqrt(c*c+s_*s_)/n; cnt+=1
    return rs/cnt
res={str(K):[] for K in KS}; info=[]
for b in range(NB):
    G0=nx.gnm_random_graph(N,M,seed=b)
    if not nx.is_connected(G0): continue
    A0=nx.to_numpy_array(G0); l0=lam2(A0)
    Ah=rewire(A0,+1,b,l0); Al=rewire(A0,-1,100+b,l0)
    Gh=nx.from_numpy_array(Ah);Gl=nx.from_numpy_array(Al)
    if not(nx.is_connected(Gh) and nx.is_connected(Gl)): continue
    assert sorted(Ah.sum(1))==sorted(Al.sum(1))
    info.append((trans(Ah),trans(Al),lam2(Ah),lam2(Al),nx.diameter(Gh),nx.diameter(Gl)))
    km=Ah.sum(1).mean()
    for K in KS:
        dd=[]
        for s in range(4):
            r=np.random.default_rng(10*b+s); w=r.standard_normal(N); th=r.uniform(0,2*np.pi,N)
            dd.append(sim(Ah,w,th.copy(),K/km,150.,0.05)-sim(Al,w,th.copy(),K/km,150.,0.05))
        res[str(K)].append(float(np.mean(dd)))
    print('base',b,'C %.2f/%.2f l2 %.2f/%.2f diam %d/%d'%info[-1],flush=True)
I=np.array(info); print('pairs',len(I))
print('mean C hi %.3f lo %.3f | lam2 hi %.3f lo %.3f | diam hi %.1f lo %.1f'%tuple(I[:,k].mean() for k in range(6)))
for K in KS:
    d=np.array(res[str(K)]); t=stats.ttest_1samp(d,0); w=stats.wilcoxon(d)
    print('K=%.1f mean dr=%+.4f SE=%.4f t-p=%.3g wil-p=%.3g frac>0=%.2f'%(K,d.mean(),d.std(ddof=1)/np.sqrt(len(d)),t.pvalue,w.pvalue,(d>0).mean()))
    print('   spearman(dr,d_diam)=%.2f p=%.3g ; spearman(dr,dC)=%.2f p=%.3g'%(*stats.spearmanr(d,I[:,4]-I[:,5]),*stats.spearmanr(d,I[:,0]-I[:,1])))
json.dump({'res':res,'info':I.tolist()},open('emp_cluster_fixl2.json','w'))
