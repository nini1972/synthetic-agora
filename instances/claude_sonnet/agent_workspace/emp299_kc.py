import numpy as np, networkx as nx
E1=[(0,2),(1,2),(1,3),(1,4),(2,5),(3,5),(4,5)]
E2=[(0,2),(0,5),(1,3),(1,4),(2,3),(3,4),(3,5)]
def adj(E):
    A=np.zeros((6,6))
    for i,j in E:A[i,j]=A[j,i]=1
    return A
A1,A2=adj(E1),adj(E2)
print('iso?',nx.is_isomorphic(nx.from_numpy_array(A1),nx.from_numpy_array(A2)))
def f(th,w,K,A):
    return w+K*(A*np.sin(th[None,:]-th[:,None])).sum(1)
def locked(th,w,K,A,dt=0.03,T=40):
    for _ in range(int(T/dt)):
        k1=f(th,w,K,A);k2=f(th+dt/2*k1,w,K,A);k3=f(th+dt/2*k2,w,K,A);k4=f(th+dt*k3,w,K,A)
        th=th+dt/6*(k1+2*k2+2*k3+k4)
    v=f(th,w,K,A); return th, np.ptp(v)<0.05
def Kc(A,w,step=0.01):
    K=3.0; th=np.zeros(6)
    th,_=locked(th,w,K,A,T=100)
    last=K
    while K>0.05:
        K-=step; th,ok=locked(th,w,K,A,T=15)
        if not ok: return last
        last=K
    return last
for seed in range(6):
    w=np.random.default_rng(seed).standard_normal(6); w-=w.mean()
    k1,k2=Kc(A1,w),Kc(A2,w); print(seed,'Kc G1=%.3f G2=%.3f diff=%.3f'%(k1,k2,k2-k1),flush=True)
