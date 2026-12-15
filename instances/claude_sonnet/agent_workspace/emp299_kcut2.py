import numpy as np, itertools
from scipy.stats import spearmanr, pearsonr
E1=[(0,2),(1,2),(1,3),(1,4),(2,5),(3,5),(4,5)]
E2=[(0,2),(0,5),(1,3),(1,4),(2,3),(3,4),(3,5)]
def adj(E):
    A=np.zeros((6,6))
    for i,j in E:A[i,j]=A[j,i]=1
    return A
A1,A2=adj(E1),adj(E2)
subs=[np.array(s) for r in range(1,6) for s in itertools.combinations(range(6),r)]
def Kcut(A,w):
    best=0
    for S in subs:
        m=np.zeros(6,bool);m[S]=True
        cut=A[m][:,~m].sum()
        if cut>0: best=max(best,abs(w[m].sum())/cut)
    return best
def f(th,w,K,A): return w+K*(A*np.sin(th[None,:]-th[:,None])).sum(1)
def step(th,w,K,A,dt):
    k1=f(th,w,K,A);k2=f(th+dt/2*k1,w,K,A);k3=f(th+dt/2*k2,w,K,A);k4=f(th+dt*k3,w,K,A)
    return th+dt/6*(k1+2*k2+2*k3+k4)
def run(th,w,K,A,T,dt=0.03):
    for _ in range(int(T/dt)): th=step(th,w,K,A,dt)
    return th, np.ptp(f(th,w,K,A))<0.05
def Kc(A,w,kc,st=0.02):
    # start above K_cut-bound region: K0 = max(3, 3*kcut)
    K=max(3.0,3*kc); th,_=run(np.zeros(6),w,K,A,60); last=K
    while K>0.02:
        K-=st; th,ok=run(th,w,K,A,8)
        if not ok: return last
        last=K
    return last
dK=[];dC=[];viol=0;rows=[]
for seed in range(40):
    w=np.random.default_rng(100+seed).standard_normal(6); w-=w.mean()
    c1,c2=Kcut(A1,w),Kcut(A2,w); k1,k2=Kc(A1,w,c1),Kc(A2,w,c2)
    viol+=(k1<c1-0.05)+(k2<c2-0.05)
    dK.append(k2-k1);dC.append(c2-c1);rows.append((seed,k1,k2,c1,c2))
dK,dC=np.array(dK),np.array(dC)
print('n',len(dK),'Spearman(dKc,dKcut)=%.3f Pearson=%.3f'%(spearmanr(dK,dC)[0],pearsonr(dK,dC)[0]))
print('sign agree frac',np.mean(np.sign(dK)==np.sign(dC)),'necessary-bound violations',viol)
print('mean|dKc|=%.3f mean|dKcut|=%.3f'%(abs(dK).mean(),abs(dC).mean()))

import json
dis=[(r[0],round(r[2]-r[1],3),round(r[4]-r[3],3)) for r in rows if np.sign(r[2]-r[1])!=np.sign(r[4]-r[3])]
print('disagreements (seed,dKc,dKcut):',dis)
big=np.abs(dC)>0.06
print('sign agree where |dKcut|>0.06: %.3f (n=%d); where <=0.06: %.3f (n=%d)'%(np.mean(np.sign(dK)[big]==np.sign(dC)[big]),big.sum(),np.mean(np.sign(dK)[~big]==np.sign(dC)[~big]) if (~big).sum() else float('nan'),(~big).sum()))
json.dump(rows,open('emp299_kcut_rows.json','w'))
