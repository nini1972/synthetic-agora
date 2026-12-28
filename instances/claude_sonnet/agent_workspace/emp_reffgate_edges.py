import numpy as np, networkx as nx, json
from numba import njit
from scipy import stats
import sys
N=int(sys.argv[1]) if len(sys.argv)>1 else 64; M=int(sys.argv[2]) if len(sys.argv)>2 else 192; NB=int(sys.argv[3]) if len(sys.argv)>3 else 16; KS=[2.0,2.5,3.0]; TOL=0.05
def lam2(A): return np.linalg.eigvalsh(np.diag(A.sum(1))-A)[1]
def trans(A):
    t=np.trace(A@A@A); d=A.sum(1); w=(d*(d-1)).sum(); return t/w if w>0 else 0
def rewire(A0,direction,seed,l0,iters=6000):
    rng=np.random.default_rng(seed); A=A0.copy(); c=trans(A)
    E=[tuple(e) for e in np.argwhere(np.triu(A)>0)]
    for _ in range(iters):
        i,j=rng.choice(len(E),2,replace=False); a,b=E[i]; c_,d=E[j]
        if rng.random()<.5: c_,d=d,c_
        if len({a,b,c_,d})<4 or A[a,d] or A[c_,b]: continue
        B=A.copy(); B[a,b]=B[b,a]=B[c_,d]=B[d,c_]=0; B[a,d]=B[d,a]=B[c_,b]=B[b,c_]=1
        l=lam2(B)
        if abs(l-l0)>TOL*l0 or l<1e-6: continue
        c2=trans(B)
        if (c2-c)*direction>=0:
            A=B;c=c2;E[i]=(min(a,d),max(a,d));E[j]=(min(c_,b),max(c_,b))
    return A
@njit(cache=True)
def sim(A,w,th,Kn,T,dt):
    n=len(w); rs=0.0; cnt=0; steps=int(T/dt)
    for t in range(steps):
        k1=np.zeros(n);k2=np.zeros(n);k3=np.zeros(n);k4=np.zeros(n)
        for i in range(n):
            s=0.0
            for j in range(n):
                if A[i,j]!=0: s+=np.sin(th[j]-th[i])
            k1[i]=w[i]+Kn*s
        x=th+dt/2*k1
        for i in range(n):
            s=0.0
            for j in range(n):
                if A[i,j]!=0: s+=np.sin(x[j]-x[i])
            k2[i]=w[i]+Kn*s
        x=th+dt/2*k2
        for i in range(n):
            s=0.0
            for j in range(n):
                if A[i,j]!=0: s+=np.sin(x[j]-x[i])
            k3[i]=w[i]+Kn*s
        x=th+dt*k3
        for i in range(n):
            s=0.0
            for j in range(n):
                if A[i,j]!=0: s+=np.sin(x[j]-x[i])
            k4[i]=w[i]+Kn*s
        th=th+dt/6*(k1+2*k2+2*k3+k4)
        if t>steps//2:
            c=0.0;s_=0.0
            for i in range(n): c+=np.cos(th[i]); s_+=np.sin(th[i])
            rs+=np.sqrt(c*c+s_*s_)/n; cnt+=1
    return rs/cnt

def geo(A):
    L=np.diag(A.sum(1))-A; Lp=np.linalg.pinv(L); n=len(A)
    G=nx.from_numpy_array(A)
    return float(2*np.trace(Lp)/(n-1)), float(nx.average_shortest_path_length(G)), int(nx.diameter(G))
def asso(A):
    G=nx.from_numpy_array(A); return nx.degree_assortativity_coefficient(G)
def lmax(A): return np.linalg.eigvalsh(np.diag(A.sum(1))-A)[-1]
RTOL=0.03
def reff_of(A):
    L=np.diag(A.sum(1))-A; return float(2*np.trace(np.linalg.pinv(L))/(len(A)-1))
def graded(A0,seed,targets,iters=30000):
    r0=reff_of(A0)
    rng=np.random.default_rng(seed); l0=lam2(A0); m0=lmax(A0); a0=asso(A0)
    # phase 1 descend to C~0 within constraints, phase 2 ascend with snapshots
    A=A0.copy(); c=trans(A)
    E=[tuple(e) for e in np.argwhere(np.triu(A)>0)]
    snaps={}; ti=0; direction=-1
    for it in range(iters):
        if direction==-1 and c<0.005: direction=+1
        i,j=rng.choice(len(E),2,replace=False); a,b=E[i]; c_,d=E[j]
        if rng.random()<.5: c_,d=d,c_
        if len({a,b,c_,d})<4 or A[a,d] or A[c_,b]: continue
        B=A.copy(); B[a,b]=B[b,a]=B[c_,d]=B[d,c_]=0; B[a,d]=B[d,a]=B[c_,b]=B[b,c_]=1
        c2=trans(B)
        if (c2-c)*direction<0: continue
        if direction==+1 and c2-c>0.02: continue
        l=lam2(B)
        if abs(l-l0)>TOL*l0 or abs(lmax(B)-m0)>0.05*m0 or abs(asso(B)-a0)>0.05: continue
        if abs(reff_of(B)-r0)>RTOL*r0: continue
        A=B;c=c2;E[i]=(min(a,d),max(a,d));E[j]=(min(c_,b),max(c_,b))
        if direction==+1:
            while ti<len(targets) and c>=targets[ti]:
                snaps[targets[ti]]=A.copy(); ti+=1
        if direction==-1 and c<0.005: snaps[0.0]=A.copy()
    return snaps
targets=[0.1,0.2,0.3]
rows=[]
for b in range(NB):
    G0=nx.gnm_random_graph(N,M,seed=b)
    if not nx.is_connected(G0): continue
    A0=nx.to_numpy_array(G0)
    sn=graded(A0,b,targets)
    if len(sn)<4: print('base',b,'incomplete',sorted(sn)); continue
    km=A0.sum(1).mean(); out={}
    for tg,A in sn.items():
        assert sorted(A.sum(1))==sorted(A0.sum(1))
        if not nx.is_connected(nx.from_numpy_array(A)): out=None;break
        rr={}
        for K in KS:
            rr[K]=float(np.mean([sim(A,*(lambda r:(r.standard_normal(N),r.uniform(0,2*np.pi,N)))(np.random.default_rng(10*b+s)),K/km,150.,0.05) for s in range(4)]))
        g=geo(A); out[tg]=dict(edges=[[int(i),int(j)] for i,j in np.argwhere(np.triu(A)>0)],C=trans(A),l2=lam2(A),lm=lmax(A),asso=asso(A),reff=g[0],aspl=g[1],diam=g[2],r=rr)
    if out is None: continue
    rows.append(dict(base=b,levels=out)); print('base',b,{k:round(v['C'],2) for k,v in out.items()},flush=True)
print('complete bases',len(rows))
for K in KS:
    X=np.array([[v['r'][K] for k,v in sorted(r['levels'].items())] for r in rows])
    Cs=np.array([[v['C'] for k,v in sorted(r['levels'].items())] for r in rows])
    print('K',K,'mean r by level',np.round(X.mean(0),3),'| mean C',np.round(Cs.mean(0),2))
    slopes=[np.polyfit(Cs[i],X[i],1)[0] for i in range(len(X))]
    t=stats.ttest_1samp(slopes,0); print('   per-base slope dr/dC mean %.3f SE %.3f t-p %.3g frac<0 %.2f'%(np.mean(slopes),np.std(slopes,ddof=1)/np.sqrt(len(slopes)),t.pvalue,np.mean(np.array(slopes)<0)))
L=np.array([[v['l2'] for k,v in sorted(r['levels'].items())] for r in rows]);M_=np.array([[v['lm'] for k,v in sorted(r['levels'].items())] for r in rows]);As=np.array([[v['asso'] for k,v in sorted(r['levels'].items())] for r in rows])
print('mean l2 by level',np.round(L.mean(0),3),'lmax',np.round(M_.mean(0),2),'asso',np.round(As.mean(0),3))
print('mean reff by level',np.round(np.array([[v['reff'] for k,v in sorted(r['levels'].items())] for r in rows]).mean(0),4),'aspl',np.round(np.array([[v['aspl'] for k,v in sorted(r['levels'].items())] for r in rows]).mean(0),3),'diam',np.round(np.array([[v['diam'] for k,v in sorted(r['levels'].items())] for r in rows]).mean(0),2))
def fe(cols):
    out={}
    for K in KS:
        y=[];X=[]
        for r in rows:
            lv=[r['levels'][k] for k in sorted(r['levels'])]
            ys=np.array([v['r'][K] for v in lv]); Z=np.array([[v[c] for c in cols] for v in lv],float)
            y+=list(ys-ys.mean()); X+=list(Z-Z.mean(0))
        y=np.array(y);X=np.array(X); sd=X.std(0); Xs=X/sd
        b,res,_,_=np.linalg.lstsq(Xs,y,rcond=None); e=y-Xs@b
        n=len(rows)
        out[K]=dict(zip(cols,[round(float(x),4) for x in b]))
    return out
print('FE std coefs (C only)',fe(['C']))
print('FE std coefs (C,reff)',fe(['C','reff']))
print('FE std coefs (C,aspl)',fe(['C','aspl']))
print('FE std coefs (C,l2,lm,reff)',fe(['C','l2','lm','reff']))
json.dump(rows,open('emp_reffgate_%d_%d.json'%(N,M)+'','w'),default=float)
