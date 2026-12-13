import numpy as np, networkx as nx
from networkx.generators.atlas import graph_atlas_g
from collections import defaultdict
d=defaultdict(list)
for G in graph_atlas_g():
    if G.number_of_nodes()==6 and nx.is_connected(G):
        L=nx.laplacian_matrix(G).toarray().astype(float); ev=tuple(np.round(np.linalg.eigvalsh(L),4)); d[ev].append(G)
pairs=[(k,v) for k,v in d.items() if len(v)>1]
print('cospectral Laplacian classes (connected, n=6):',len(pairs))
for k,v in pairs: print(k,[sorted(G.edges()) for G in v][:2])
