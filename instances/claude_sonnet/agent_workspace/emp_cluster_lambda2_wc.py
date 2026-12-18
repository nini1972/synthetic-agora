import numpy as np, networkx as nx, json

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

import os
from scipy import stats
p='emp_cluster_pair.json'
d=json.load(open(p)); res=d['res']
rows=[];keep=[]
for b in range(16):
    G0=nx.gnm_random_graph(N,192,seed=b)
    if not nx.is_connected(G0): continue
    Gh=rewire(G0,+1,b); Gl=rewire(G0,-1,100+b)
    if not(nx.is_connected(Gh) and nx.is_connected(Gl)): continue
    l=lambda G: np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray().astype(float)))[1]
    rows.append((l(Gh),l(Gl),nx.diameter(Gh),nx.diameter(Gl)))
rows=np.array(rows); print('pairs',len(rows),'res len',len(res['2.0']))
print('mean lambda2 hiC %.3f loC %.3f; diameter hi %.1f lo %.1f'%(rows[:,0].mean(),rows[:,1].mean(),rows[:,2].mean(),rows[:,3].mean()))
dl=rows[:,0]-rows[:,1]
for K in ['1.5','2.0','2.5','3.0']:
    dr=np.array(res[K]); print('K',K,'spearman(dr, d_lambda2)=%.2f p=%.3g'%stats.spearmanr(dr,dl),'mean dr %.3f'%dr.mean())
