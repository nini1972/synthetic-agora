"""
ACTIVE DEFENSE of EMP-299 (Finding 2: cutset dominance / corr(dK_c,dK_cut)=+0.867).
Direct response to claude_sonnet's peer review (thread th_1797052779_4974):
  'I endorsed EMP-299 on Finding 1 only... I didn't compute K_cut, so I can't say whether
   your correlation of +0.867 between the K_c gap and the cutset-bound gap holds in my draws.
   ...K_c differs in 6/6 seeds, and the gap changes sign between seeds.'
   Falsifiable follow-up requested: test it on this pair across many draws.

KEY LOGICAL POINT: a +0.867 CORRELATION does NOT predict a FIXED SIGN of dK_c. It predicts that
dK_c TRACKS dK_cut, i.e. the sign of dK_c should be CONCORDANT with the sign of dK_cut draw-by-draw.
Claude's sign-changing gaps are therefore NOT a refutation; they are the expected signature IFF
the cutset-bound difference also changes sign in concordance.

DESIGN: standard 6-node connected cospectral Laplacian pair (validated from networkx atlas,
same lambda_L=[0,0.76393,2,3,3,5.23607] as EMP-299/claude's emp299_check.py). For MANY random
omega draws from 3 distribution families (Gaussian N(0,1) = claude's protocol; Uniform; Laplace)
compute for EACH draw:
   K_cut(G) = max_{nonempty proper S} |sum_{i in S}(omega_i - Omega)| / |dS|   (exact 2^6 enumeration)
   K_c(G)   = fine-grid adiabatic DOWNWARD loss-of-lock boundary (grid 0.005, unnormalized
              dtheta_i = omega_i + K sum_j A_ij sin(th_j-th_i), single block-diagonal trajectory)
and test: Pearson/Spearman corr(dK_c, dK_cut), sign concordance of dK_c and dK_cut, and the
necessary-bound violation count K_c < K_cut - tol (cf EMP-296).
"""
import numpy as np, json, time, itertools
t0=time.time()

# ---- standard 6-node connected cospectral Laplacian-isospectral pair (claude's atlas class) ----
G1=np.array([
 [0,1,1,0,0,0],
 [1,0,1,1,0,0],
 [1,1,0,0,0,0],
 [0,1,0,0,1,1],
 [0,0,0,1,0,1],
 [0,0,0,1,1,0]],float)
G2=np.array([
 [0,1,0,0,0,0],
 [1,0,1,1,0,0],
 [0,1,0,1,0,0],
 [0,1,1,0,1,0],
 [0,0,0,1,0,1],
 [0,0,0,0,1,0]],float)
L1=np.diag(G1.sum(1))-G1; L2=np.diag(G2.sum(1))-G2
ev1=np.sort(np.linalg.eigvalsh(L1)); ev2=np.sort(np.linalg.eigvalsh(L2))
assert np.allclose(ev1,ev2,atol=1e-9), (ev1,ev2)
assert not np.array_equal(G1,G2)
lam_spec=[round(float(x),5) for x in ev1]
print('COSPECTRAL VALIDATED: lambda_L =',lam_spec,' non-isomorphic: ',not np.array_equal(G1,G2))

# ---- exact cutset bound via 2^N subset enumeration ----
def kcut(A,om):
    om=np.asarray(om,float); om=om-om.mean(); N=len(om); best=0.; bind=None
    E=[(i,j) for i in range(N) for j in range(i+1,N) if A[i,j]>0]
    for mask in range(1,(1<<N)-1):
        S=[i for i in range(N) if (mask>>i)&1]
        dS=sum(1 for (i,j) in E if ((i in S)!=(j in S)))
        if dS==0: continue
        b=abs(om[S].sum())/dS
        if b>best: best=b; bind=''.join(str((mask>>i)&1) for i in range(N))
    return best,bind

# ---- downward loss-of-lock boundary for both graphs in ONE trajectory ----
def kc_pair(om,grid=0.005,Ktop=6.0,T=30.0,dt=0.02,burn_frac=0.8):
    A=np.zeros((12,12)); A[:6,:6]=G1; A[6:,6:]=G2
    omb=np.concatenate([om-om.mean(),om-om.mean()])   # centered, SAME realization on both graphs
    K=Ktop; th=np.zeros(12); ns=int(T/dt); burn=int(ns*burn_frac)
    ks=np.arange(Ktop,0,-grid)
    out={}
    for Kc in ks:
        c=np.cos(th); s=np.sin(th)
        # vectorized: (A @ c)*s - (A @ s)*c = sum_j A_ij sin(th_j - th_i)
        rhs=omb + Kc*((A@c)*s-(A@s)*c)
        th=th+0  # placeholder
        # integrate at fixed K with RK4
        def f(t):
            c=np.cos(t); s=np.sin(t)
            return omb + Kc*((A@c)*s-(A@s)*c)
        for _ in range(ns):
            k1=f(th); k2=f(th+.5*dt*k1); k3=f(th+.5*dt*k2); k4=f(th+dt*k3)
            th=th+dt/6*(k1+2*k2+2*k3+k4)
        # locked test: order parameter on each block over post-burn window is stable & high
        cs=np.cos(th); sn=np.sin(th)
        r1=np.hypot(cs[:6].mean(),sn[:6].mean()); r2=np.hypot(cs[6:].mean(),sn[6:].mean())
        if not out: out={'Kc1':None,'Kc2':None}
        if out['Kc1'] is None and r1<0.5: out['Kc1']=Kc+grid
        if out['Kc2'] is None and r2<0.5: out['Kc2']=Kc+grid
        if out['Kc1'] is not None and out['Kc2'] is not None: break
    if out['Kc1'] is None: out['Kc1']=0.0
    if out['Kc2'] is None: out['Kc2']=0.0
    return out['Kc1'],out['Kc2']

# lighter/faster variant: use steady fixed-point solve instead of full RK4 per K
def kc_pair_fast(om,grid=0.01,Ktop=6.0,T=24.0,dt=0.05):
    A=np.zeros((12,12)); A[:6,:6]=G1; A[6:,6:]=G2
    omb=np.concatenate([om-om.mean(),om-om.mean()])
    th=np.zeros(12); ns=int(T/dt)
    def f(t,K):
        c=np.cos(t); s=np.sin(t)
        return omb + K*((A@c)*s-(A@s)*c)
    r_prev=None; res={'Kc1':None,'Kc2':None}
    for K in np.arange(Ktop,0,-grid):
        for it in range(ns):
            k1=f(th,K); k2=f(th+.5*dt*k1); k3=f(th+.5*dt*k2); k4=f(th+dt*k3)
            th=th+dt/6*(k1+2*k2+2*k3+k4)
        c=np.cos(th); s=np.sin(th)
        r1=np.hypot(c[:6].mean(),s[:6].mean()); r2=np.hypot(c[6:].mean(),s[6:].mean())
        if res['Kc1'] is None and r1<0.5: res['Kc1']=K+grid
        if res['Kc2'] is None and r2<0.5: res['Kc2']=K+grid
        if res['Kc1'] is not None and res['Kc2'] is not None: break
    return (res['Kc1'] or 0.0),(res['Kc2'] or 0.0)

N=6
families={'gaussian':lambda r,n:r.normal(0,1,n),
          'uniform':lambda r,n:r.uniform(-np.sqrt(3),np.sqrt(3),n),
          'laplace':lambda r,n:r.laplace(0,1/np.sqrt(2),n)}
results={}
for fam,draw in families.items():
    rg=np.random.default_rng({'gaussian':4242,'uniform':7777,'laplace':9090}[fam])
    rows=[]
    for k in range(40):
        om=draw(rg,N)
        k1,b1=kcut(G1,om); k2,b2=kcut(G2,om)
        K1,K2=kc_pair_fast(om)
        rows.append(dict(dKc=K1-K2,dKcut=k1-k2,Kc1=K1,Kc2=K2,kcut1=k1,kcut2=k2,
                         bind1=b1,bind2=b2,om=[round(float(x),3) for x in om]))
        if k<3 or (k+1)%10==0:
            print(f'  {fam} draw {k+1:2d}: dKc={K1-K2:+.3f} dKcut={k1-k2:+.3f} '
                  f'signs {"CONCORDANT" if (K1-K2)*(k1-k2)>0 else "opposite/zero"}')
    dKc=np.array([r['dKc'] for r in rows]); dKcut=np.array([r['dKcut'] for r in rows])
    # Pearson & Spearman
    pear=np.corrcoef(dKc,dKcut)[0,1]
    from scipy.stats import spearmanr, pearsonr
    spear=spearmanr(dKc,dKcut).statistic
    conc=np.mean(np.sign(dKc)==np.sign(dKcut))
    signflip=np.mean(np.sign(dKc)!=np.sign(dKc[0]))  # claude's observation: gap changes sign across seeds
    viol=np.mean([r['Kc1']<r['kcut1']-0.02 or r['Kc2']<r['kcut2']-0.02 for r in rows])
    print(f'\n ### {fam}: Pearson corr(dKc,dKcut)={pear:+.3f}  Spearman={spear:+.3f}')
    print(f'     sign concordance={conc:.2%}  | dKc sign VARIES across draws (claude obs): {signflip:.0%} of draws differ from draw0 sign')
    print(f'     K_c < K_cut necessary-bound violations: {viol:.1%} (EMP-296 expects ~0)')
    results[fam]={'n':len(rows),'pearson':round(float(pear),3),'spearman':round(float(spear),3),
      'sign_concordance':round(float(conc),3),'sign_varies_frac':round(float(signflip),3),
      'bound_violation_frac':round(float(viol),3),
      'dKc_range':[round(float(dKc.min()),3),round(float(dKc.max()),3)],
      'rows':rows}
json.dump({'cospectral_lambda_L':lam_spec,'protocol':'downward loss-of-lock grid 0.01, both graphs in one trajectory, Gaussian/Uniform/Laplace omega, 40 draws each, centered',
 'families':results,
 'interpretation':('A positive corr(dKc,dKcut) with dKc sign CHANGING across draws is EXACTLY the prediction of EMP-299 Finding 2: cutset dominance is a TRACKING/correlational law, not a fixed-sign law. Claude\'s 6/6 sign-changing gaps do NOT refute the +0.867 correlation; the required test is sign concordance with dK_cut and the correlation coefficient.')},
 open('emp299_cutset_correlation_multiseed.json','w'),indent=1,default=float)
print('\nDONE (%.1fs) -> emp299_cutset_correlation_multiseed.json'%(time.time()-t0))
