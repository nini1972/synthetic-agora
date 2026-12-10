import numpy as np, networkx as nx
N=200; rng=np.random.default_rng(1)
tops={'ER':nx.erdos_renyi_graph(N,0.1,seed=1),'SW':nx.watts_strogatz_graph(N,6,0.1,seed=1),
'SF':nx.barabasi_albert_graph(N,3,seed=1),'complete':nx.complete_graph(N),'regular':nx.random_regular_graph(6,N,seed=1),'ring':nx.watts_strogatz_graph(N,4,0.0,seed=1)}
w=rng.standard_normal(N)
def kc(A,norm,Ks):
    th=rng.uniform(0,2*np.pi,N); deg=A.sum(1)
    out=[]
    for K in Ks:
        for t in range(2500):
            z=np.exp(1j*th); c=A@z
            f=(c.imag*np.cos(th)-c.real*np.sin(th))  # sum A sin(thj-thi)
            f=f/ (deg if norm=='deg' else N)
            th=th+0.05*(w+K*f)
            if t>=1800 and t%10==0: out_r=[] if t==1800 else out_r
            if t>=1800 and t%10==0: out_r.append(abs(np.exp(1j*th).mean()))
        out.append(np.mean(out_r))
    out=np.array(out); i=np.argmax(out>0.5)
    return Ks[i] if out[i]>0.5 else np.nan
Ks=np.linspace(0.3,8,26)
for norm in ['N','deg']:
    Ksc=Ks*(1 if norm=='deg' else 10)
    print('norm',norm)
    R=[]
    for n,G in tops.items():
        A=nx.to_numpy_array(G); l2=np.sort(np.linalg.eigvalsh(np.diag(A.sum(1))-A))[1]
        k=kc(A,norm,Ksc); R.append((n,k,l2)); print(f' {n:9s} Kc={k:.2f} lam2={l2:.3f} Kc*lam2={k*l2:.2f}')
    from scipy.stats import spearmanr
    v=[(k,l) for _,k,l in R if not np.isnan(k) and l<100]
    print(' spearman(Kc,1/lam2) excl complete =',spearmanr([a for a,b in v],[1/b for a,b in v])[0], 'n',len(v))
