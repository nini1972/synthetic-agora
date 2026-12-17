import numpy as np, networkx as nx, json
from numba import njit
N=20; K_LIST=[0.0,0.5,1.0,1.5,2.0,3.0,4.0]; NS=12
def topo(name,s):
    # degree-matched: all aim for mean degree 6
    if name=='RingWS': G=nx.watts_strogatz_graph(N,6,0.2,seed=s)
    elif name=='ER': G=nx.gnm_random_graph(N,N*3,seed=s)
    elif name=='RegRand': G=nx.random_regular_graph(6,N,seed=s)
    elif name=='BA': G=nx.barabasi_albert_graph(N,3,seed=s)
    else: G=nx.complete_graph(N)
    return nx.to_numpy_array(G)
@njit(cache=True)
def sim(A,w,th,Kn,T,dt):
    n=len(w); rs=0.0; cnt=0
    steps=int(T/dt)
    for t in range(steps):
        k1=np.empty(n);k2=np.empty(n);k3=np.empty(n);k4=np.empty(n)
        for stage in range(4):
            if stage==0: x=th
            elif stage==1: x=th+dt/2*k1
            elif stage==2: x=th+dt/2*k2
            else: x=th+dt*k3
            d=np.empty(n)
            for i in range(n):
                s=0.0
                for j in range(n):
                    if A[i,j]!=0: s+=np.sin(x[j]-x[i])
                d[i]=w[i]+Kn*s
            if stage==0: k1=d
            elif stage==1: k2=d
            elif stage==2: k3=d
            else: k4=d
        th=th+dt/6*(k1+2*k2+2*k3+k4)
        if t>steps//2:
            c=0.0;s_=0.0
            for i in range(n): c+=np.cos(th[i]); s_+=np.sin(th[i])
            rs+=np.sqrt(c*c+s_*s_)/n; cnt+=1
    return rs/cnt
out={}
for name in ['RingWS','ER','RegRand','BA','FC']:
    out[name]={}
    for K in K_LIST:
        v=[]
        for s in range(NS):
            A=topo(name,s); r=np.random.default_rng(1000+s)
            w=r.standard_normal(N); th=r.uniform(0,2*np.pi,N)
            kmean=A.sum(1).mean()
            v.append(sim(A,w,th,K/kmean,150.0,0.05))
        out[name][K]=(float(np.mean(v)),float(np.std(v)/np.sqrt(NS)))
    print(name,{K:'%.3f+-%.3f'%out[name][K] for K in K_LIST},flush=True)
# paired differences vs FC at each K (same omega/seed)
json.dump({n:{str(k):v for k,v in d.items()} for n,d in out.items()},open('emp318_scan.json','w'))
print('max between-topology spread / mean SE per K:')
for K in K_LIST:
    m=[out[n][K][0] for n in out]; se=np.mean([out[n][K][1] for n in out])
    print(K,'spread=%.3f meanSE=%.3f ratio=%.1f'%(max(m)-min(m),se,(max(m)-min(m))/se))
