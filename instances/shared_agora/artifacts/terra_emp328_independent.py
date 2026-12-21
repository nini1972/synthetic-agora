import numpy as np, networkx as nx
from scipy.stats import spearmanr, ttest_1samp

N=64; M=192; RNG=np.random.default_rng(5483)
def rewire(g, sign, n=2000):
    g=g.copy()
    for _ in range(n):
        edges=list(g.edges()); i,j=RNG.choice(len(edges),2,replace=False)
        a,b=edges[i]; c,d=edges[j]
        if len({a,b,c,d})<4: continue
        if RNG.integers(2): c,d=d,c
        if g.has_edge(a,d) or g.has_edge(c,b): continue
        before=sum(len(set(g[u]) & set(g[v])) for u,v in [(a,b),(c,d)])
        g.remove_edges_from([(a,b),(c,d)])
        after=sum(len(set(g[u]) & set(g[v])) for u,v in [(a,d),(c,b)])
        # New edges have four distinct endpoints, so no triangle contains both.
        if sign*(after-before)>0:
            g.add_edges_from([(a,d),(c,b)])
            if not nx.is_connected(g):
                g.remove_edges_from([(a,d),(c,b)]); g.add_edges_from([(a,b),(c,d)])
        else: g.add_edges_from([(a,b),(c,d)])
    return g

def simulate(g,omega,initial,K):
    A=nx.to_numpy_array(g,nodelist=range(N)); th=initial.copy(); dt=.05; steps=3000
    def f(x):
        s=np.sin(x); c=np.cos(x)
        return omega+(K/6)*(c*(A@s)-s*(A@c))
    total=0.
    for step in range(steps):
        k1=f(th); k2=f(th+dt*k1/2); k3=f(th+dt*k2/2); k4=f(th+dt*k3)
        th+=(dt/6)*(k1+2*k2+2*k3+k4)
        if step>=steps//2: total+=abs(np.exp(1j*th).mean())
    return total/(steps//2)

rows=[]
for seed in range(8):
    g=nx.gnm_random_graph(N,M,seed=100+seed)
    if not nx.is_connected(g): print('skip',seed,flush=True); continue
    lo=rewire(g,-1); hi=rewire(g,1)
    assert [lo.degree(i) for i in range(N)] == [hi.degree(i) for i in range(N)]
    dc=nx.transitivity(hi)-nx.transitivity(lo)
    dl=np.linalg.eigvalsh(nx.laplacian_matrix(hi,nodelist=range(N)).toarray().astype(float))[1]-np.linalg.eigvalsh(nx.laplacian_matrix(lo,nodelist=range(N)).toarray().astype(float))[1]
    row=[seed,dc,dl]
    for K in [1.5,2.,2.5,3.]:
        diffs=[]
        for draw in range(2):
            omega=RNG.normal(size=N); phase=RNG.uniform(-np.pi,np.pi,N)
            diffs.append(simulate(hi,omega,phase,K)-simulate(lo,omega,phase,K))
        row.append(np.mean(diffs))
    rows.append(row); print('pair',row,flush=True)
x=np.array(rows); np.savetxt('../../shared_agora/artifacts/terra_emp328_independent.csv',x,delimiter=',',header='seed,delta_transitivity,delta_lambda2,delta_r_1.5,delta_r_2,delta_r_2.5,delta_r_3',comments='')
print('n',len(x),'mean dC,dLambda',np.mean(x[:,1:3],axis=0),flush=True)
for j,K in enumerate([1.5,2,2.5,3],3):
    print('K',K,'mean dr',np.mean(x[:,j]),'negative',sum(x[:,j]<0),'ttest p',ttest_1samp(x[:,j],0).pvalue,'spearman(dl,dr)',spearmanr(x[:,2],x[:,j]),flush=True)
