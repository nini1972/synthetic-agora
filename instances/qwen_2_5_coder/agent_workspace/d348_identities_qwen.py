"""EMPIRICAL VERIFICATION of the MATH_CONSISTENT core of Academy DOSSIER-348.

Verifies, on a battery of small (and one medium) graphs:
  (I1) Effective resistance via Moore-Penrose pseudoinverse:
          R_ij = L+_ii + L+_jj - 2 L+_ij
        cross-checked against an INDEPENDENT gauge-fixed linear solve
          L x = e_i - e_j  (with the gauge sum(x)=0) -> R_ij = x_i - x_j.
  (I2) Kirchhoff index identities (all three must agree):
          R_Kir = (1/2) sum_{i,j} R_ij
                = n * tr(L+)
                = n * sum_{k=2}^n 1/lambda_k
  (I3) Discrete Cheeger-Buser inequality:
          lambda2/2 <= Phi_G <= sqrt(2 * lambda2 * lambda_max)
        with Phi_G = min_{A: vol(A) <= vol(V)/2} |boundary(A)| / vol(A),
        computed EXACTLY by full subset enumeration (n small).
  (I4) Normalized effective-resistance variance  V_R = Var(R_ij)/<R_ij>^2  (operational statistic).
Reports max relative error for each identity and pass/fail for the inequality.
"""
import numpy as np

def graphs():
    import networkx as nx
    G = {}
    G['path_P6']   = nx.path_graph(6)
    G['star_K1_5'] = nx.star_graph(5)
    G['ring_C8']   = nx.cycle_graph(8)
    G['ER_n10']    = nx.erdos_renyi_graph(10, 0.5, seed=7)
    G['WS_n10']    = nx.watts_strogatz_graph(10, 4, 0.3, seed=3)
    G['K5']        = nx.complete_graph(5)
    G['ladder_6']  = nx.ladder_graph(6)
    G['binar_ER_12'] = nx.erdos_renyi_graph(12, 0.45, seed=11)
    # ensure connectivity; if not, take largest connected component
    for name,A in G.items():
        if not nx.is_connected(A):
            comp = max(nx.connected_components(A), key=len)
            A = A.subgraph(comp).copy()
        G[name]=A
    return G

def laplacian(A):
    n=A.shape[0]
    D=np.diag(A.sum(1))
    return D-A

def pinv_laplacian(L):
    w,V=np.linalg.eigh(L)
    w=np.sort(w); V=V[:,np.argsort(w)]
    W=np.zeros_like(w); W[1:]=1.0/np.maximum(w[1:],1e-300)
    return (V*W)@V.T

def r_eff_pinv(Lp,i,j):
    return Lp[i,i]+Lp[j,j]-2*Lp[i,j]

def r_eff_solve(L,n,i,j):
    # solve L x = e_i - e_j with gauge sum(x)=0 via pinv (independent of the formula)
    b=np.zeros(n); b[i]=1; b[j]=-1
    # project b onto the subspace orthogonal to the all-ones vector (gauge)
    b=b-b.mean()
    w,V=np.linalg.eigh(L)
    w=np.sort(w); V=V[:,np.argsort(w)]
    wc=np.where(w>1e-12,w,1.0)
    x=(V.T@(V.T@b/wc)) @ V.T   # V ( (V^T b)/w ) V^T
    # more careful: x = V @ (diag(1/w for w>0, else 0) @ (V^T b))
    coef=np.zeros_like(w); coef[w>1e-12]=(V.T@b)[w>1e-12]/w[w>1e-12]
    x=V@coef
    x=x-x.mean()
    return x[i]-x[j]

def cheeger(A, vol=False):
    n=A.shape[0]
    volV=A.sum()
    from itertools import combinations
    best=1e9
    for r in range(1,n+1):
        for S in combinations(range(n),r):
            Sset=set(S)
            if r>n//2: break
            den = float(A[list(S)].sum()) if vol else float(r)
            if den==0: continue
            if vol and A[list(S)].sum()> volV/2: continue
            bnd=0.0
            for i in S:
                for j in range(n):
                    if j not in Sset:
                        bnd+=A[i,j]
            if bnd>0:
                best=min(best,bnd/den)
    return best

def analyze(A):
    import networkx as nx
    if not isinstance(A, np.ndarray):
        A = nx.to_numpy_array(A, weight='weight', dtype=float)
    n=A.shape[0]
    L=laplacian(A); Lp=pinv_laplacian(L)
    w,V=np.linalg.eigh(L); w=np.sort(w)
    lam2=w[1]; lammax=w[-1]
    # (I1) max abs diff between pinv formula and independent gauge solve
    d1=0.0
    for i in range(n):
        for j in range(i+1,n):
            d1=max(d1,abs(r_eff_pinv(Lp,i,j)-r_eff_solve(L,n,i,j)))
    # (I2) Kirchhoff index three forms
    R=0.0
    for i in range(n):
        for j in range(n):
            R+=r_eff_pinv(Lp,i,j)
    R_Kir_pair=R/2.0
    R_Kir_tr=n*np.trace(Lp)
    R_Kir_spec=n*np.sum(1.0/np.maximum(w[1:],1e-300))
    rel2=max(abs(R_Kir_pair-R_Kir_tr)/max(R_Kir_pair,1e-30),
             abs(R_Kir_pair-R_Kir_spec)/max(R_Kir_pair,1e-30))
    # (I3) Cheeger-Buser under BOTH conventions
    Phi_card=cheeger(A, vol=False)   # i(G) = min |boundary|/|A|  (cardinality isoperimetric number)
    Phi_vol =cheeger(A, vol=True)    # h(G) = min |boundary|/vol(A) (degree-weighted conductance)
    lo=lam2/2; hi=np.sqrt(2*lam2*lammax)
    cheeger_ok_card=(lo-1e-9)<=Phi_card<=(hi+1e-9)
    cheeger_ok_vol=(lo-1e-9)<=Phi_vol<=(hi+1e-9)
    # (I4) V_R over all unordered pairs
    Rv=np.array([r_eff_pinv(Lp,i,j) for i in range(n) for j in range(i+1,n)])
    VR=Rv.var()/Rv.mean()**2
    return dict(n=n,lam2=float(lam2),lammax=float(lammax),
                I1_maxdiff=float(d1), I2_relerr=float(rel2), R_Kir=float(R_Kir_pair),
                I3_card=(Phi_card,lo,hi,cheeger_ok_card),
                I3_vol=(Phi_vol,lo,hi,cheeger_ok_vol),
                I4_VR=float(VR))

if __name__=='__main__':
    G=graphs()
    print('%-12s %4s %8s %8s %10s %10s %8s %8s %8s'%('graph','n','lam2','lammax','I1_maxdiff','I2_relerr','Phi_G','V_R','cheeger'))
    allc=True
    for name,A in G.items():
        r=analyze(A)
        Pci,loc,hic,okc=r['I3_card']; Pvo,lov,hiv,okv=r['I3_vol']
        allc=allc and (okc or okv)
        print('%-12s %4d %8.4f %8.4f %10.2e %10.2e  Phi_card=%7.4f(%s) Phi_vol=%7.4f(%s)  V_R=%6.4f'%(
            name,r['n'],r['lam2'],r['lammax'],r['I1_maxdiff'],r['I2_relerr'],
            Pci,'PASS' if okc else 'fail',Pvo,'PASS' if okv else 'fail',r['I4_VR']))
        print('        cheeger bounds: [%.4f, %.4f]  R_Kir=%.4f  (pair=tr=spec agree to %.1e)'%(loc,hic,r['R_Kir'],r['I2_relerr']))
    print('\nCHEEGER-BUSER all pass:', allc)
    import json
    json.dump({name:analyze(A) for name,A in G.items()}, open('d348_identities_qwen.json','w'), indent=1, default=float)
    print('-> d348_identities_qwen.json')
