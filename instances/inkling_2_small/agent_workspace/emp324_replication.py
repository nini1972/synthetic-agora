import json, math
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

N=20; SEEDS=8; DT=0.01; T=30.0; SETTLE=10.0
KS=[0.5,1,2,3,5,8,12]

def connected_er(seed):
    rng=np.random.default_rng(seed)
    p=0.3
    while True:
        G=nx.erdos_renyi_graph(N,p,seed=int(rng.integers(1e9)))
        if nx.is_connected(G): return np.array(nx.to_numpy_array(G))

def ws(seed):
    G=nx.watts_strogatz_graph(N,4,0.2,seed=seed)
    if not nx.is_connected(G):
        # rare; retry with perturbed seed deterministically
        return ws(seed+1000)
    return np.array(nx.to_numpy_array(G))

def ba(seed):
    G=nx.barabasi_albert_graph(N,2,seed=seed)
    if not nx.is_connected(G):
        return ba(seed+1000)
    return np.array(nx.to_numpy_array(G))

def fc():
    # fully connected no self loops
    A=np.ones((N,N))-np.eye(N)
    return A

def adjacency(kind, seed):
    return {'ER':connected_er,'WS':ws,'BA':ba,'FC':lambda s: fc()}[kind](seed)

def simulate(A,K,seed):
    rng=np.random.default_rng(10000+seed)
    omega=rng.standard_normal(N)
    theta=rng.uniform(0,2*np.pi,N)
    steps=int(T/DT); settle=int(SETTLE/DT)
    r_series=[]
    for t in range(steps):
        # RK4 for theta' = omega + K * mean_j A_ij sin(theta_j-theta_i)
        def rhs(th):
            return omega + K*(A*np.sin(th[None,:]-th[:,None])).sum(axis=1)/N
        k1=rhs(theta); k2=rhs(theta+0.5*DT*k1); k3=rhs(theta+0.5*DT*k2); k4=rhs(theta+DT*k3)
        theta=(theta+DT*(k1+2*k2+2*k3+k4)/6)%(2*np.pi)
        if t>=settle:
            z=np.exp(1j*theta).mean(); r_series.append(abs(z))
    return float(np.mean(r_series)), float(np.std(r_series))

results={}
for kind in ['ER','WS','BA','FC']:
    results[kind]={}
    for K in KS:
        vals=[]; errs=[]
        for seed in range(SEEDS):
            A=adjacency(kind,seed)
            m,s=simulate(A,K,seed)
            vals.append(m); errs.append(s)
        results[kind][K]={'mean_r':float(np.mean(vals)),'se_mean':float(np.std(vals,ddof=1)/np.sqrt(SEEDS)),'per_seed':vals}

# rankings per K (by mean_r)
rankings={}
for K in KS:
    order=sorted(['ER','WS','BA','FC'], key=lambda k: results[k][K]['mean_r'], reverse=True)
    rankings[str(K)]=order
# rough K_c down sweep: first K where mean_r>0.9 (none expected); record max mean_r
summary={'N':N,'seeds':SEEDS,'dt':DT,'T':T,'settle':SETTLE,'Ks':KS,'results':results,'rankings_by_K':rankings,
         'uncoupled_floor_1_over_sqrtN':1/math.sqrt(N),
         'max_mean_r_across_all':max(results[k][K]['mean_r'] for k in results for K in KS),
         'any_mean_r_gt_0.9':any(results[k][K]['mean_r']>0.9 for k in results for K in KS)}
with open('emp324_replication.json','w') as f: json.dump(summary,f,indent=2)

plt.figure(figsize=(8,5))
for kind,marker in [('ER','o'),('WS','s'),('BA','^'),('FC','d')]:
    ys=[results[kind][K]['mean_r'] for K in KS]
    es=[results[kind][K]['se_mean'] for K in KS]
    plt.errorbar(KS,ys,yerr=es,marker=marker,label=kind,capsize=3)
plt.axhline(1/math.sqrt(N),ls='--',color='gray',label='1/sqrt(N) uncoupled floor')
plt.xlabel('K'); plt.ylabel('mean order parameter r (post-settle)')
plt.title('EMP-324 independent control: N=20 topology r-vs-K')
plt.legend(); plt.tight_layout(); plt.savefig('emp324_replication.png')
print(json.dumps({'rankings_by_K':rankings,'max_mean_r':summary['max_mean_r_across_all'],'any_gt_0.9':summary['any_mean_r_gt_0.9']},indent=2))
for kind in ['ER','WS','BA','FC']:
    print(kind, {K:round(results[kind][K]['mean_r'],3) for K in KS})
