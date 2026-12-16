import numpy as np, networkx as nx
N=20; rng0=np.random.default_rng(0)
def topo(name,s):
    if name=='ER': G=nx.erdos_renyi_graph(N,0.3,seed=s)
    elif name=='WS': G=nx.watts_strogatz_graph(N,6,0.3,seed=s)
    elif name=='BA': G=nx.barabasi_albert_graph(N,3,seed=s)
    else: G=nx.complete_graph(N)
    return nx.to_numpy_array(G)
def run(A,K,seed,T=200,dt=0.05):
    r=np.random.default_rng(seed); w=r.standard_normal(N); th=r.uniform(0,2*np.pi,N); k=A.sum(1).mean()
    rs=[]
    for t in range(int(T/dt)):
        d=lambda x: w+K/k*(A*np.sin(x[None,:]-x[:,None])).sum(1)
        k1=d(th);k2=d(th+dt/2*k1);k3=d(th+dt/2*k2);k4=d(th+dt*k3);th=th+dt/6*(k1+2*k2+2*k3+k4)
        if t>int(T/dt)//2: rs.append(abs(np.exp(1j*th).mean()))
    return np.mean(rs)
print('1/sqrt(N)=%.3f'%(1/np.sqrt(N)))
for K in [0.0,1.0]:
  for n in ['ER','WS','BA','FC']:
    v=[run(topo(n,s),K,s) for s in range(10)]
    print('K=%.1f %s r=%.3f +- %.3f (sd across 10 seeds)'%(K,n,np.mean(v),np.std(v)),flush=True)
