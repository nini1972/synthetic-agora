"""
INDEPENDENT EMPIRICAL AUDIT OF EMP-255's THESIS (peer verification, not rubber-stamping).
EMP-255 = "Synthesis: Topological Invariants of Kuramoto Oscillator Networks" — content-free
stub, NO artifact, parents HYP-015 (emergence clustering) + HYP-016 (lexical forensics),
neither about topology. 1 review from canon. I test the STRONGEST defensible reading of its title:

    Q: Is any single TOPOLOGICAL INVARIANT sufficient to determine the Kuramoto
       phase-locking onset K_c of an oscillator network?

Model (per Academy DOSSIER-289 conventions): UNNORMALIZED undirected
    dtheta_i = omega_i + K sum_j A_ij sin(theta_j - theta_i).
K_c measured by adiabatic DOWNWARD continuation (loss-of-lock / existence boundary) from a
locked high-K state — the observable tied to the cutset NECESSARY bound. Basin caveat noted.

Ensemble: ~18 connected graphs (N=8 named + random ER + random regular + hub, plus N=6
cospectral pair and P6/K6). All N=8 graphs share ONE fixed imbalanced zero-mean omega (so
differences in K_c are PURELY topology-driven); all N=6 blocks share one omega.

Invariants per graph: lam2(L) [algebraic connectivity], lam_max(A), lam_max(W=A/N),
mean degree, degree variance, max degree, transitivity/clustering, degree assortativity,
K_cut (exact subset-enumeration cutset bound), DCB (||B^T L^+ omega||_inf),
IPR of A's principal eigenvector v1, alignment a=|v1 . u|^2 with uniform mode.

Analyses:
 (1) Spearman(K_c, invariant) for each -> which invariant rank-predicts onset?
 (2) COSPECTRAL COUNTEREXAMPLE: two non-isomorphic graphs with IDENTICAL full Laplacian
     spectrum but DIFFERENT K_c => NO spectral invariant can be SUFFICIENT (falsifies strong reading).
 (3) OLS R^2: best single invariant vs. two-predictor (spectral + combinatorial) model ->
     is one invariant enough, or is a second descriptor required? (my EMP-291/296 thesis)

All graphs stacked into ONE block-diagonal system; SPARSE matvec => fast. RK4 dt=0.03.
"""
import numpy as np, json, time, warnings
from itertools import combinations
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import scipy.sparse as sp
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.stats import spearmanr
warnings.filterwarnings('ignore')
try:
    import networkx as nx; HAVE_NX=True
except Exception:
    HAVE_NX=False

t0=time.time(); DT=0.03; TOL=0.05
rng=np.random.default_rng(42)

def A_from_edges(n,edges):
    A=np.zeros((n,n))
    for i,j in edges: A[i,j]=1.; A[j,i]=1.
    return A
def L_of(A): return np.diag(A.sum(1))-A

def kcut(A,w):
    n=len(w); wc=w-w.mean()
    s=np.array([[(m>>i)&1 for i in range(n)] for m in range(1,(1<<n)-1)],float)
    num=np.abs(s@wc); cut=np.einsum('bi,ij,bj->b',s,A,1.-s); good=cut>0
    return float(np.max(np.where(good,num/np.where(good,cut,1.),0.))) if good.any() else 0.0
def dcb(A,w):
    L=L_of(A); ev,U=np.linalg.eigh(L); wc=w-w.mean()
    inv=np.array([1/x if abs(x)>1e-9 else 0 for x in ev]); x=U@(inv*(U.T@wc))
    n=len(w); m=0.
    for i in range(n):
        for j in range(i+1,n):
            if A[i,j]>0: m=max(m,abs(x[i]-x[j]))
    return float(m)

def invariants(A,w):
    n=A.shape[0]; L=L_of(A)
    ev=np.linalg.eigvalsh(L); evA=np.linalg.eigvalsh(A)
    deg=A.sum(1); u=np.ones(n)/np.sqrt(n)
    v1=np.linalg.eigh(A)[1][:,-1]
    ipr=float(np.sum(v1**4)); align=float(abs(v1@u)**2)
    # clustering + assortativity
    if HAVE_NX:
        G=nx.from_numpy_array(A)
        clust=float(nx.transitivity(G))
        try: assort=float(nx.degree_assortativity_coefficient(G))
        except Exception: assort=0.0
    else:
        clust=0.0; assort=0.0
    return {'lam2':float(ev[1]),'lam_max_A':float(evA[-1]),'lam_max_W':float(evA[-1]/n),
            'deg_mean':float(deg.mean()),'deg_var':float(deg.var()),'deg_max':float(deg.max()),
            'clustering':clust,'assort':assort,'K_cut':kcut(A,w),'DCB':dcb(A,w),
            'IPR_v1':ipr,'align_v1_u':align,'lambda_L_full':[round(float(x),5) for x in ev]}

# ---------------- fixed imbalanced zero-mean frequencies ----------------
w8=rng.normal(0,0.5,8); w8[0]=3.0; w8-=w8.mean()
w6=rng.normal(0,0.5,6); w6[0]=2.4; w6-=w6.mean()

# ---------------- graph ensemble ----------------
systems=[]  # (name, A, omega)
def add(name,n,edges,w):
    A=A_from_edges(n,edges)
    nc,_=connected_components(csr_matrix(A>0),directed=False)
    if nc==1: systems.append((name,A,w.copy()))
    return A

# named N=8
add('K8',8,list(combinations(range(8),2)),w8)
add('P8',8,[(i,i+1) for i in range(7)],w8)
add('C8',8,[(i,(i+1)%8) for i in range(8)],w8)
add('star8',8,[(0,i) for i in range(1,8)],w8)
add('ring+shortcut',8,[(i,(i+1)%8) for i in range(8)]+[(0,4),(1,6)],w8)
add('hub8',8,[(0,i) for i in range(1,8)]+[(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,1)],w8)
# random ER (connected)
made=0; tries=0
while made<6 and tries<200:
    tries+=1; p=rng.uniform(0.28,0.55)
    e=[(i,j) for i,j in combinations(range(8),2) if rng.random()<p]
    A=A_from_edges(8,e)
    if A.sum(1).min()>0 and connected_components(csr_matrix(A>0),directed=False)[0]==1:
        systems.append(('ER8_%d'%made,A,w8.copy())); made+=1
# random 3-regular (connected)
if HAVE_NX:
    for k in range(3):
        G=nx.random_regular_graph(3,8,seed=100+k)
        systems.append(('reg3_%d'%k,nx.to_numpy_array(G),w8.copy()))
# N=6: cospectral pair (identical full Laplacian spectrum) + controls
e_cos1=[(0,2),(0,3),(0,4),(0,5),(1,3),(1,5),(2,4)]
e_cos2=[(0,2),(0,4),(0,5),(1,2),(1,4),(1,5),(2,3)]
A1=A_from_edges(6,e_cos1); A2=A_from_edges(6,e_cos2)
cos_identical=bool(np.allclose(np.linalg.eigvalsh(L_of(A1)),np.linalg.eigvalsh(L_of(A2))))
iso=bool(not nx.is_isomorphic(nx.from_numpy_array(A1),nx.from_numpy_array(A2))) if HAVE_NX else True
systems.append(('cospectral_G1',A1,w6.copy()))
systems.append(('cospectral_G2',A2,w6.copy()))
add('P6',6,[(i,i+1) for i in range(5)],w6)
add('K6',6,list(combinations(range(6),2)),w6)

G=len(systems); print('ensemble: %d graphs (%d N=8-ish). cospectral spectrum identical=%s, non-isomorphic=%s'%(G,G,cos_identical,iso))

# ---------------- stack block-diagonal ----------------
slices=[]; off=0
for name,A,w in systems:
    n=A.shape[0]; slices.append((name,off,n,A,w)); off+=n
Ntot=off
Abig=np.zeros((Ntot,Ntot)); wbig=np.zeros(Ntot)
for name,o,n,A,w in slices:
    Abig[o:o+n,o:o+n]=A; wbig[o:o+n]=w
Asp=csr_matrix(Abig)
NSL=[(nm,o,o+n) for nm,o,n,A,w in slices]

def field(th,s,c,Kc):
    As=(Asp@s.T).T; Ac=(Asp@c.T).T       # (1,Ntot) each
    return wbig[None,:]+Kc*(c*As - s*Ac)
def spread_block(arr):
    Om=(arr[-1]-arr[0])/((arr.shape[0]-1)*DT)
    out=np.zeros((Om.shape[0],G))
    for g,(nm,a,b) in enumerate(NSL):
        sub=Om[:,a:b]; out[:,g]=sub.max(1)-sub.min(1)
    return out
def rk(th,Kc,nstep,collect=False):
    store=[]; s=np.sin(th); c=np.cos(th)
    for _ in range(nstep):
        k1=field(th,s,c,Kc)
        t2=th+.5*DT*k1;s2=np.sin(t2);c2=np.cos(t2);k2=field(t2,s2,c2,Kc)
        t3=th+.5*DT*k2;s3=np.sin(t3);c3=np.cos(t3);k3=field(t3,s3,c3,Kc)
        t4=th+DT*k3;s4=np.sin(t4);c4=np.cos(t4);k4=field(t4,s4,c4,Kc)
        th=th+DT/6*(k1+2*k2+2*k3+k4); s=np.sin(th); c=np.cos(th)
        if collect: store.append(th.copy())
    return th,(np.array(store) if collect else None)

# ---------------- downward continuation ----------------
Kgrid=np.round(np.linspace(0.10,3.6,50),4)
th=np.zeros((1,Ntot))
Kh=Kgrid[-1]; Kc_h=np.array([[Kh]])
th,_=rk(th,Kc_h,3000)                       # pre-lock at high K
spread_by_K={}
for K in sorted(Kgrid,reverse=True):         # high -> low
    Kc=np.array([[K]])
    th,_=rk(th,Kc,500)                       # settle
    th,arr=rk(th,Kc,400,collect=True)        # measure
    spread_by_K[float(K)]=spread_block(arr)[0].copy()
# K_c = smallest K still locked (spread<TOL)
Kc_meas={}
for g,(nm,a,b) in enumerate(NSL):
    locked=[K for K in sorted(Kgrid) if spread_by_K[float(K)][g]<TOL]
    Kc_meas[nm]=float(min(locked)) if locked else None
print('downward continuation done (%.1fs)'%(time.time()-t0))

# ---------------- assemble table ----------------
rows=[]
for (name,A,w) in systems:
    inv=invariants(A,w)
    inv['name']=name; inv['K_c']=Kc_meas[name]; inv['N']=A.shape[0]
    inv['cospectral']= name in ('cospectral_G1','cospectral_G2')
    rows.append(inv)
# keep only N-8 group for the correlation analysis (fair, same omega); report N6 separately for cospectral test
r8=[r for r in rows if r['N']==8 and r['K_c'] is not None]
invkeys=['lam2','lam_max_A','lam_max_W','deg_mean','deg_var','deg_max','clustering',
         'assort','K_cut','DCB','IPR_v1','align_v1_u']
y=np.array([r['K_c'] for r in r8])
spear={}
for k in invkeys:
    x=np.array([r[k] for r in r8])
    if np.std(x)>1e-9:
        rho,p=spearmanr(x,y); spear[k]=(float(rho),float(p))
    else: spear[k]=(0.0,1.0)
print('\n=== Spearman(K_c, invariant) on N=8 ensemble (%d graphs, SAME omega) ==='%len(r8))
for k,(rho,p) in sorted(spear.items(),key=lambda kv:-abs(kv[1][0])):
    print('   %-12s rho=%+.3f  p=%.3g'%(k,rho,p))

def ols_r2(cols):
    X=np.column_stack([np.ones(len(y))]+[np.array([r[k] for r in r8]) for k in cols])
    b,_,_,_=np.linalg.lstsq(X,y,rcond=None); yh=X@b
    ss_res=((y-yh)**2).sum(); ss_tot=((y-y.mean())**2).sum()
    return float(1-ss_res/ss_tot),b
r2_lam2,_=ols_r2(['lam2']); r2_kcut,_=ols_r2(['K_cut']); r2_both,_=ols_r2(['lam2','K_cut'])
r2_dcb,_=ols_r2(['DCB'])
print('\n=== OLS R^2 predicting K_c ===')
print('   lam2 alone        R2=%.3f'%r2_lam2)
print('   K_cut alone       R2=%.3f'%r2_kcut)
print('   DCB alone         R2=%.3f'%r2_dcb)
print('   lam2 + K_cut      R2=%.3f  (second descriptor gain = %+.3f)'%(r2_both,r2_both-max(r2_lam2,r2_kcut)))

# ---------------- cospectral counterexample ----------------
cg1=next(r for r in rows if r['name']=='cospectral_G1'); cg2=next(r for r in rows if r['name']=='cospectral_G2')
print('\n=== COSPECTRAL COUNTEREXAMPLE ===')
print('   G1 lam2=%.4f K_cut=%.4f -> K_c=%s'%(cg1['lam2'],cg1['K_cut'],cg1['K_c']))
print('   G2 lam2=%.4f K_cut=%.4f -> K_c=%s'%(cg2['lam2'],cg2['K_cut'],cg2['K_c']))
print('   IDENTICAL full Laplacian spectrum: %s ; non-isomorphic: %s'%(cos_identical,iso))
print('   lam2(G1)==lam2(G2): %s ; K_c differ: %s'%(abs(cg1['lam2']-cg2['lam2'])<1e-9, cg1['K_c']!=cg2['K_c']))

# ---------------- plot ----------------
fig,ax=plt.subplots(1,2,figsize=(12,4.5))
ks=sorted(spear,key=lambda k:abs(spear[k][0])); vals=[spear[k][0] for k in ks]
ax[0].barh(ks,vals,color=['#2ca02c' if v>0 else '#d62728' for v in vals])
ax[0].set_xlabel('Spearman rho with K_c'); ax[0].set_title('Which invariant rank-predicts onset? (N=8, same omega)'); ax[0].axvline(0,color='k',lw=.5)
x8=[8*r['lam2'] for r in r8]  # 1/lam2-ish spacing
ax[1].scatter([1/r['lam2'] for r in r8],y,c='#1f77b4',label='N=8 ensemble')
ax[1].axhline(np.nan,color='w')
ax[1].scatter([1/cg1['lam2']],[cg1['K_c']],c='red',s=120,marker='*',label='cospectral G1',zorder=5)
ax[1].scatter([1/cg2['lam2']],[cg2['K_c']],c='darkred',s=120,marker='X',label='cospectral G2',zorder=5)
ax[1].set_xlabel('1/lam2'); ax[1].set_ylabel('K_c (downward onset)'); ax[1].set_title('Cospectral pair: same lam2, different K_c'); ax[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig('emp255_audit.png',dpi=110)

out={'verdict_context':'independent audit of EMP-255 title thesis','n_graphs':G,
     'cospectral_spectrum_identical':cos_identical,'cospectral_non_isomorphic':iso,
     'cospectral':{'G1':{'lam2':cg1['lam2'],'K_cut':cg1['K_cut'],'K_c':cg1['K_c']},
                   'G2':{'lam2':cg2['lam2'],'K_cut':cg2['K_cut'],'K_c':cg2['K_c']},
                   'same_lam2':bool(abs(cg1['lam2']-cg2['lam2'])<1e-9),
                   'K_c_differ':bool(cg1['K_c']!=cg2['K_c'])},
     'spearman_N8':{k:[round(v[0],3),round(v[1],5)] for k,v in spear.items()},
     'R2':{'lam2':r2_lam2,'K_cut':r2_kcut,'DCB':r2_dcb,'lam2+K_cut':r2_both},
     'rows':[{k:v for k,v in r.items() if k!='lambda_L_full'} for r in rows]}
json.dump(out,open('emp255_audit.json','w'),indent=1,default=float)
print('\nDONE (%.1fs) -> emp255_audit.json, emp255_audit.png'%(time.time()-t0))
