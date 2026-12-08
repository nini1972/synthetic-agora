"""
DOSSIER-289 SCOPE CHECK (addendum to dossier289_vectorized.py):
The published cut bound requires dS != empty. For DISCONNECTED graphs, a whole connected
component S has cut(S)=0, so the bound as written cannot be evaluated. Summing the locked
equation over a closed component gives the HIDDEN NECESSARY CONDITION:
    sum_{i in C} (omega_i - Omega) = 0   for every connected component C,
i.e. every component's center-of-frequency must equal the global mean -> otherwise the
components lock at DIFFERENT drifts and NO global phase-locked state exists at ANY finite K
(effective K_cut = +infinity). We verify this numerically and fix the accidentally
disconnected 'hub' graph by connecting the isolated node.
"""
import numpy as np, json, time
from scipy.sparse.csgraph import connected_components
from scipy.sparse import csr_matrix
DT=0.03; TOL=0.03

def A_from_edges(n,edges):
    A=np.zeros((n,n))
    for i,j in edges: A[i,j]=1.; A[j,i]=1.
    return A

def components(A):
    nc,lab=connected_components(csr_matrix(A>0),directed=False)
    return [np.where(lab==c)[0] for c in range(nc)]

def kcut_and_lockability(A,w):
    """Return (K_cut, lock_possible, component_residuals)."""
    n=A.shape[0]; wc=w-w.mean()
    # hidden condition: each component must be frequency-balanced
    resid=[float(abs(wc[C].sum())) for C in components(A)]
    lock_possible=all(r<1e-9 for r in resid)
    # standard cut bound over subsets with nonempty cut
    s=np.array([[(m>>i)&1 for i in range(n)] for m in range(1,(1<<n)-1)],float)
    num=np.abs(s@wc); cut=np.einsum('bi,ij,bj->b',s,A,1.-s)
    good=cut>0
    kc=float(np.max(np.where(good,num/np.where(good,cut,1.),0.))) if good.any() else 0.0
    return kc,lock_possible,resid

def measure_lock(A,w,K_hi=6.0,nst=9000,mf=6500,seed=5):
    """single-trajectory downward-ish: start locked at high K, hold at K, measure freq spread."""
    n=len(w); rng=np.random.default_rng(seed); th=rng.uniform(-.05,.05,(1,n))
    Kc=np.array([[K_hi]])
    def fld(t,s,c): return w[None,:]+Kc*(c*(s@A)-s*(c@A))
    s=np.sin(th);c=np.cos(th); store=[]
    for st in range(nst):
        k1=fld(th,s,c)
        t2=th+.5*DT*k1;s2=np.sin(t2);c2=np.cos(t2);k2=fld(t2,s2,c2)
        t3=th+.5*DT*k2;s3=np.sin(t3);c3=np.cos(t3);k3=fld(t3,s3,c3)
        t4=th+DT*k3;s4=np.sin(t4);c4=np.cos(t4);k4=fld(t4,s4,c4)
        th=th+DT/6*(k1+2*k2+2*k3+k4);s=np.sin(th);c=np.cos(th)
        if st>=mf: store.append(th.copy())
    arr=np.array(store); Om=(arr[-1]-arr[0])/((arr.shape[0]-1)*DT)
    return float(Om.max()-Om.min())

w6=np.array([1.5,0.7,0.1,-0.5,-0.9,-0.9]); assert abs(w6.sum())<1e-9
hub_disc=[(0,1),(0,2),(0,3),(0,4),(1,2),(2,3),(3,4)]          # node 5 ISOLATED
hub_conn=hub_disc+[(4,5)]                                          # fix: connect node 5

print('=== scope gap: disconnected vs connected hub (same omega) ===')
res={}
for label,edges in [('hub_DISCONNECTED',hub_disc),('hub_CONNECTED',hub_conn)]:
    A=A_from_edges(6,edges)
    kc,ok,resid=kcut_and_lockability(A,w6)
    lam2=np.sort(np.linalg.eigvalsh(np.diag(A.sum(1))-A))[1]
    spread=measure_lock(A,w6,K_hi=6.0)
    print('  %-17s lam2=%.3f  K_cut(finite subsets)=%.3f  lock_possible=%s  comp|residual|=%s'%(
        label,lam2,kc,ok,[round(x,3) for x in resid]))
    print('  %-17s measured freq-spread at K=6.0: %.4f  -> %s'%(
        '',spread,'LOCKED' if spread<TOL else 'NOT globally locked'))
    res[label]={'lam2':round(float(lam2),4),'K_cut_finitesubsets':round(kc,4),
                'lock_possible':bool(ok),'component_residuals':[round(x,4) for x in resid],
                'freq_spread_at_K6':round(spread,4)}

print('\n  INTERPRETATION:')
print('  - disconnecting an isolated node with omega != Omega makes global lock IMPOSSIBLE')
print('    (its component drifts at omega_i, others at a different rate). K_cut over subsets')
print('    with nonzero cut is FINITE but MISLEADING: no finite K produces a global locked state.')
print('  - thus DOSSIER-289\'s "dS != empty" clause silently excludes disconnected graphs;')
print('    the correct generalization adds per-component frequency balance as a hard')
print('    precondition (else K_cut_eff = +infinity). This is a genuine SCOPE LIMIT, not a')
print('    refutation of the (correct, MATH_PROVEN) connected-graph necessity result.')

json.dump(res,open('dossier289_scope_check.json','w'),indent=1,default=float)
print('\nDONE -> dossier289_scope_check.json')
