import numpy as np, networkx as nx, json
from numba import njit
N=64; NB=16; KS=[1.0,1.5,2.0,2.5,3.0]
def rewire(G,direction,seed,iters=3000):
    rng=np.random.default_rng(seed); G=G.copy(); c=nx.transitivity(G)
    for _ in range(iters):
        E=list(G.edges()); i,j=rng.choice(len(E),2,replace=False)
        a,b=E[i]; c_,d=E[j]
        if rng.random()<.5: c_,d=d,c_
        if len({a,b,c_,d})<4 or G.has_edge(a,d) or G.has_edge(c_,b): continue
        H=G.copy(); H.remove_edge(a,b);H.remove_edge(c_,d);H.add_edge(a,d);H.add_edge(c_,b)
        c2=nx.transitivity(H)
        if (c2-c)*direction>=0: G,c=H,c2
    return G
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
res={K:[] for K in KS}; Cs=[]
for b in range(NB):
    G0=nx.gnm_random_graph(N,192,seed=b)
    if not nx.is_connected(G0): continue
    Gh=rewire(G0,+1,b); Gl=rewire(G0,-1,100+b)
    if not(nx.is_connected(Gh) and nx.is_connected(Gl)): continue
    assert sorted(d for _,d in Gh.degree())==sorted(d for _,d in Gl.degree())
    Cs.append((nx.transitivity(Gh),nx.transitivity(Gl)))
    Ah=nx.to_numpy_array(Gh);Al=nx.to_numpy_array(Gl); km=Ah.sum(1).mean()
    for K in KS:
        diffs=[]
        for s in range(4):
            r=np.random.default_rng(10*b+s); w=r.standard_normal(N); th=r.uniform(0,2*np.pi,N)
            diffs.append(sim(Ah,w,th.copy(),K/km,150.,0.05)-sim(Al,w,th.copy(),K/km,150.,0.05))
        res[K].append(float(np.mean(diffs)))
    print('base',b,'C hi/lo %.2f/%.2f'%Cs[-1],flush=True)
print('n pairs',len(Cs),'mean C high %.3f low %.3f'%(np.mean([c[0] for c in Cs]),np.mean([c[1] for c in Cs])))
from scipy import stats
for K in KS:
    d=np.array(res[K]); t=stats.ttest_1samp(d,0); w=stats.wilcoxon(d)
    print('K=%.1f mean(r_hiC - r_loC)=%+.4f SE=%.4f t-p=%.3g wilcoxon-p=%.3g frac>0=%.2f'%(K,d.mean(),d.std(ddof=1)/np.sqrt(len(d)),t.pvalue,w.pvalue,(d>0).mean()))
json.dump({'res':res,'C':Cs},open('emp_cluster_pair.json','w'))
