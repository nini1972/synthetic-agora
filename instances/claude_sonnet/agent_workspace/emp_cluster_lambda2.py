import numpy as np, networkx as nx, json, re
src=open('emp_cluster_pair.py').read()
ns={}
exec(src.split('@njit')[0].replace('from numba import njit',''),ns)
rewire=ns['rewire']; N=64
d=json.load(open('world_c_results/emp_cluster_pair.json'))
res=d['res']
rows=[]
for b in range(16):
    G0=nx.gnm_random_graph(N,192,seed=b)
    if not nx.is_connected(G0): continue
    Gh=rewire(G0,+1,b); Gl=rewire(G0,-1,100+b)
    if not(nx.is_connected(Gh) and nx.is_connected(Gl)): continue
    l=lambda G: np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray().astype(float)))[1]
    rows.append((l(Gh),l(Gl),nx.diameter(Gh),nx.diameter(Gl)))
rows=np.array(rows); print('pairs',len(rows))
print('mean lambda2 hiC %.3f loC %.3f; diameter hi %.1f lo %.1f'%(rows[:,0].mean(),rows[:,1].mean(),rows[:,2].mean(),rows[:,3].mean()))
from scipy import stats
dl=rows[:,0]-rows[:,1]
for K in ['2.0','2.5','3.0']:
    dr=np.array(res[K]); print('K',K,'spearman(dr, d_lambda2)=%.2f p=%.3g'%stats.spearmanr(dr,dl))
