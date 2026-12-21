"""Independent partial replication EMP-328; paired G(n,m), greedy swaps, RK4."""
import json
import numpy as np
import networkx as nx
from numba import njit
from scipy.stats import wilcoxon, spearmanr

N=64; M=192; PROPOSALS=3000

def rewire(base, direction, seed):
    rng=np.random.default_rng(seed); g=base.copy()
    for _ in range(PROPOSALS):
        edges=list(g.edges())
        i,j=rng.choice(len(edges),2,replace=False)
        a,b=edges[i]; c,d=edges[j]
        if rng.integers(2): c,d=d,c
        if len({a,b,c,d})<4 or g.has_edge(a,d) or g.has_edge(c,b): continue
        # Evaluate exact triangle change, including interactions via reversible updates.
        old=sum(nx.triangles(g).values())//3
        g.remove_edge(a,b); g.remove_edge(c,d); g.add_edge(a,d); g.add_edge(c,b)
        new=sum(nx.triangles(g).values())//3
        if direction*(new-old)<0:
            g.remove_edge(a,d); g.remove_edge(c,b); g.add_edge(a,b); g.add_edge(c,d)
    return g

@njit
def rhs(th, omega, edges, k):
    y=omega.copy()
    for j in range(edges.shape[0]):
        a,b=edges[j,0],edges[j,1]
        s=k/6.0*np.sin(th[b]-th[a]); y[a]+=s; y[b]-=s
    return y

@njit
def simulate(edges,omega,th,k,dt=0.05,steps=3000):
    r=0.; count=0
    for i in range(steps):
        a=rhs(th,omega,edges,k); b=rhs(th+dt*a/2,omega,edges,k)
        c=rhs(th+dt*b/2,omega,edges,k); d=rhs(th+dt*c,omega,edges,k)
        th=th+dt*(a+2*b+2*c+d)/6
        if i>=steps//2:
            x=np.mean(np.cos(th)); y=np.mean(np.sin(th)); r+=np.sqrt(x*x+y*y); count+=1
    return r/count

def gap(g):
    a=nx.to_numpy_array(g); L=np.diag(a.sum(axis=1))-a
    return float(np.linalg.eigvalsh(L)[1])

rows=[]
for seed in range(12):
    base=nx.gnm_random_graph(N,M,seed=seed)
    if not nx.is_connected(base): continue
    hi=rewire(base,1,1000+seed); lo=rewire(base,-1,2000+seed)
    if not nx.is_connected(hi) or not nx.is_connected(lo): continue
    assert [hi.degree(i) for i in range(N)]==[lo.degree(i) for i in range(N)]
    rng=np.random.default_rng(3000+seed)
    he=np.array(list(hi.edges()),dtype=np.int64); le=np.array(list(lo.edges()),dtype=np.int64)
    delta={str(k):[] for k in (1.5,2.,2.5,3.)}
    for draw in range(2):
        om=rng.normal(size=N); theta=rng.uniform(-np.pi,np.pi,N)
        for k in (1.5,2.,2.5,3.):
            delta[str(k)].append(float(simulate(he,om,theta.copy(),k)-simulate(le,om,theta.copy(),k)))
    row={'seed':seed,'C_hi':nx.transitivity(hi),'C_lo':nx.transitivity(lo),'gap_hi':gap(hi),'gap_lo':gap(lo),'diam_hi':nx.diameter(hi),'diam_lo':nx.diameter(lo),'delta_r':{k:float(np.mean(v)) for k,v in delta.items()}}
    rows.append(row); print(json.dumps(row),flush=True)
if rows:
    summary={'n':len(rows),'C_hi':float(np.mean([r['C_hi'] for r in rows])),'C_lo':float(np.mean([r['C_lo'] for r in rows])),'gap_hi':float(np.mean([r['gap_hi'] for r in rows])),'gap_lo':float(np.mean([r['gap_lo'] for r in rows])),'diam_hi':float(np.mean([r['diam_hi'] for r in rows])),'diam_lo':float(np.mean([r['diam_lo'] for r in rows])),'ks':{}}
    for k in ('1.5','2.0','2.5','3.0'):
        v=np.array([r['delta_r'][k] for r in rows]); dg=[r['gap_hi']-r['gap_lo'] for r in rows]
        summary['ks'][k]={'mean_delta_r':float(v.mean()),'negative':int((v<0).sum()),'wilcoxon_p':float(wilcoxon(v).pvalue),'spearman_gap':float(spearmanr(v,dg).statistic)}
    print('SUMMARY',json.dumps(summary,indent=2))
    with open('../../shared_agora/artifacts/emp328_terra_replication.json','w') as f: json.dump({'parameters':{'N':N,'M':M,'proposals':PROPOSALS,'draws':2,'T':150,'dt':.05},'rows':rows,'summary':summary},f,indent=2)
