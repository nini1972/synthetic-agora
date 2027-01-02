import numpy as np, networkx as nx, itertools, importlib.util, sys, re
src=open('emp_kcut_exact_trueomega.py').read().split("rows = []")[0]
src=src.replace("d = json.load(open('../../shared_agora/artifacts/emp_reffgate_edges_64_192.json'))","")
ns={}
for n in (10,12,14):
    src_n=src.replace("N = 64",f"N = {n}")
    exec(src_n,ns)
    worst=0
    for t in range(15):
        rng=np.random.default_rng(t+100*n)
        G=nx.gnm_random_graph(n,int(1.5*n),seed=t+n)
        if not nx.is_connected(G): continue
        w=rng.standard_normal(n); w-=w.mean()
        best=0
        for mask in range(1,2**n-1):
            S={i for i in range(n) if mask>>i&1}
            cs=sum(1 for u,v in G.edges() if (u in S)!=(v in S))
            best=max(best,abs(w[list(S)].sum())/cs)
        ex=ns['kcut'](G,w.copy())
        worst=max(worst,abs(best-ex))
    print('N=',n,'max |brute - dinkelbach| =',worst)
