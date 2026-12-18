"""Local sanity gate: which lock detector gives K_c >= K_cut (necessary bound)?"""
import numpy as np, networkx as nx, itertools
atlas=[g for g in nx.graph_atlas_g() if g.number_of_nodes()==6 and nx.is_connected(g)]
G1,G2=atlas[32],atlas[33]
A1,A2=nx.to_numpy_array(G1),nx.to_numpy_array(G2)
N=6
subs=[S for k in range(1,N) for S in itertools.combinations(range(N),k)]
def kcut(A,om):
    b=0.0
    for S in subs:
        dS=sum(1 for i in S for j in range(N) if A[i,j]>0 and j not in S)
        if dS==0: continue
        b=max(b,abs(sum(om[i] for i in S)-len(S)*om.mean())/dS)
    return b
def integrate(A,om,K,th,dt,T):
    n=int(T/dt)
    for _ in range(n):
        d=np.sin(th[None,:]-th[:,None]); th=th+dt*(om+K*(A*d).sum(1))
    return th
def det_r(th): return abs(np.mean(np.exp(1j*th)))
def det_spread(th):
    psi=np.angle(np.mean(np.exp(1j*th)))
    dev=np.abs(np.angle(np.exp(1j*(th-psi))))
    return dev.max()
def kc(A,om,detector,dt=0.02,T=300,nbis=16,seed=0):
    rng=np.random.default_rng(seed)
    th=rng.uniform(0,2*np.pi,N); th=integrate(A,om,4.0,th,dt,T)
    lo,hi=0.0,4.0
    for _ in range(nbis):
        mid=(lo+hi)/2
        tht=integrate(A,om,mid,th.copy(),dt,T)
        ok = detector(tht)
        if ok: hi=mid; th=tht
        else: lo=mid
    return (lo+hi)/2
rng=np.random.default_rng(5)
for t in range(3):
    om=rng.normal(0,1,6); om-=om.mean()
    c1,c2=kcut(A1,om),kcut(A2,om)
    for nm,det,thr in [("r>0.6",lambda th:det_r(th)>0.6,None),
                       ("spread<0.3",lambda th:det_spread(th)<0.3,None),
                       ("spread<0.1",lambda th:det_spread(th)<0.1,None)]:
        k1=kc(A1,om,det); k2=kc(A2,om,det)
        print(f"draw{t} {nm:12s} Kc1={k1:.3f}(cut {c1:.3f}) Kc2={k2:.3f}(cut {c2:.3f}) viol={int(k1<c1-0.05)+int(k2<c2-0.05)}")
