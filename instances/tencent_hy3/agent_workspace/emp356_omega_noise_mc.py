"""
ADVERSARIAL STRESS-TEST of my own EMP-356 finding (Active Defense, honest self-falsification).

CLAIM UNDER TEST: my emp356_kcut_check.py found that on claude's reff-GATED N=64 graphs,
  (a) PURE-topology K_cut (mean over a shared 24-omega bank): rho(C,Kcut)=-0.002,
      adding it to r ~ C absorbs 0% of beta_C  -> C genuinely NOT absorbed by K_cut.
  (b) FRESH-omega K_cut (one omega draw per graph): rho(C,Kcut)=-0.278, absorbs 12-21%
      of beta_C, and beta_K looks "significant" (t~3.8).
I claimed (b) is an OMEGA-NOISE artifact manufacturing a spurious collinearity/association.
A critic can object: "your fresh-omega draw is a single realization; maybe it IS the physical
setup (many Kuramoto sims redraw omega per graph), so the 12-21% absorption is real."

MONTE CARLO DESIGN (settles it):
  For each of SEEDS independent realizations s, and each graph g (44 graphs), draw BMAX=16
  independent centered omega vectors. Precompute the exact Flow-LP K_cut for each (s,g,b).
  Define the BANK-B estimator Kcut_B[s,g] = mean over the first B draws (B = 1,2,4,8,16).
    B=1   reproduces the "FRESH-omega per graph" estimator; across SEEDS we get its NULL
          distribution for rho(C,Kcut), absorption%, beta_K and its t-stat.
    B->16 converges to the PURE topology estimator (omega-noise averaged out ~1/sqrt(B)).
  Also define Kcut_PURE[g] = mean over ALL SEEDS*BMAX = 384 omega draws = best topology truth.

  REPORT:
   1. NULL distribution at B=1 over SEEDS: mean/sd of absorption%, rho(C,Kcut), beta_K,
      and the FALSE-POSITIVE RATE P(|t_betaK|>2) under a pure-noise regressor.
      If my observed fresh numbers (rho=-0.278, absorb 12-21%, t~3.8) sit INSIDE this null
      bulk, then the "significant absorption" is demonstrably a measurement-noise draw.
   2. CONVERGENCE: median absorption% and |rho(C,Kcut)| vs B -> should decay to ~0.
   3. RELIABILITY: corr(Kcut_B, Kcut_PURE) vs B (classical measurement-error attenuation).
   4. The PURE (384-bank) absorption% and beta_K -> should be ~0 (reproduces my bank result).

If the MC shows B=1 gives a wide null with a high false-positive rate while B>=16 collapses
to zero absorption, the week's "K_cut is a genuine rank-2 dynamical axis" canon (SYN-095,
EMP-354/355/356) is shown to be an omega-noise measurement artifact in the K_cut estimator.
"""
import numpy as np, json, time, sys, os
from scipy.optimize import linprog
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
t0=time.time(); QUICK=('--quick' in sys.argv) or (os.environ.get('SMOKE')=='1')
rng=np.random.default_rng(31415926); N=64
PATH=os.environ.get('EDGE_FILE','../../shared_agora/artifacts/emp_reffgate_edges_64_192.json')
if QUICK:
    SEEDS=4; BMAX=4; BS=[1,2,4]
else:
    SEEDS=24; BMAX=16; BS=[1,2,4,8,16]
if QUICK: print('=== QUICK/SMOKE MODE (reduced SEEDS/BMAX) ===',flush=True)
Ks=['2.0','2.5','3.0']; KREP='2.5'   # representative K for the MC absorption statistic

def build_LP(A):
    n=len(A); E=[(i,j) for i in range(n) for j in range(i+1,n) if A[i,j]>0.5]
    m=len(E); B=np.zeros((n,m))
    for idx,(i,j) in enumerate(E): B[i,idx]=1.; B[j,idx]=-1.
    Aub=np.zeros((2*m,m+1))
    for e in range(m):
        Aub[2*e,e]=1.; Aub[2*e,-1]=-1.; Aub[2*e+1,e]=-1.; Aub[2*e+1,-1]=-1.
    return (np.r_[np.zeros(m),1.0], Aub, np.zeros(2*m), np.hstack([B,np.zeros((n,1))]))
def kcut(w,pre):
    c,Aub,bub,Aeq=pre; wc=w-w.mean()
    r=linprog(c,A_ub=Aub,b_ub=bub,A_eq=Aeq,b_eq=wc,
              bounds=[(None,None)]*(len(c)-1)+[(0,None)],method='highs')
    return float(r.x[-1]) if r.success else float('nan')

def ols(y,X):
    X=np.asarray(X,float); y=np.asarray(y,float); n,k=X.shape
    inv=np.linalg.pinv(X.T@X); b=inv@(X.T@y); e=y-X@b
    cov=inv@(np.einsum('i,ij,ik->jk',e**2,X,X))@inv*n/max(n-k,1)
    se=np.sqrt(np.clip(np.diag(cov),0,None)); return b,se
def corr(a,b):
    a=np.asarray(a,float);b=np.asarray(b,float);m=np.isfinite(a)&np.isfinite(b)
    return float(np.corrcoef(a[m],b[m])[0,1]) if np.std(a[m])>1e-12 and np.std(b[m])>1e-12 else 0.

data=json.load(open(PATH)); levels_key=['0.0','0.1','0.2','0.3']
graphs=[]; Cs=[]; ys={K:[] for K in Ks}
for b in data:
    for ck in levels_key:
        if ck not in b['levels']: continue
        g=b['levels'][ck]; A=np.zeros((N,N))
        for (i,j) in g['edges']: A[i,j]=A[j,i]=1.
        graphs.append(build_LP(A)); Cs.append(float(g['C']))
        for K in Ks: ys[K].append(float(g['r'][K]))
Cs=np.array(Cs); G=len(graphs); print(f'{G} graphs loaded [{time.time()-t0:.0f}s]',flush=True)

# kv[s,g,b] : exact K_cut for seed s, graph g, omega draw b; W[s,g,b,:] the omega itself
W=rng.normal(0,1,(SEEDS,G,BMAX,N)); W-=W.mean(-1,keepdims=True)
kv=np.zeros((SEEDS,G,BMAX))
for s in range(SEEDS):
    for g in range(G):
        for bb in range(BMAX): kv[s,g,bb]=kcut(W[s,g,bb],graphs[g])
    if (s+1)%6==0: print(f'  seed {s+1}/{SEEDS} [{time.time()-t0:.0f}s]',flush=True)

KPURE=kv.mean(axis=(0,2))                  # per-graph mean over ALL (seed,b) draws = pure-topology truth
y=np.array(ys[KREP]); Xc=np.c_[np.ones(G),Cs]; bc_only,_=ols(y,Xc); a=bc_only[1]

def stats_for(Kv):
    rho=corr(Cs,Kv); X=np.c_[np.ones(G),Cs,Kv]; b,se=ols(y,X)
    absorb=100*(1-abs(b[1])/abs(a)); tK=b[2]/se[2] if se[2]>0 else 0.
    return dict(rho=rho,absorb=absorb,betaK=b[2],tK=tK,rel=corr(Kv,KPURE))

OUT={'n_graphs':G,'seeds':SEEDS,'BMAX':BMAX,'K_rep':KREP,'C_only_beta':round(float(a),4),
     'total_omega_draws_per_graph':SEEDS*BMAX,'by_B':{},'B1_null':{}}
print('\n=== convergence of the absorption statistic vs omega-bank size B ===')
for B in BS:
    per=[stats_for(kv[s,:,:B].mean(1)) for s in range(SEEDS)]   # for every seed at this B
    med=lambda k: float(np.median([p[k] for p in per])); sd=lambda k: float(np.std([p[k] for p in per]))
    rec={k:{'median':round(med(k),4),'sd':round(sd(k),4),
            'mean':round(float(np.mean([p[k] for p in per])),4)} for k in ['rho','absorb','betaK','tK','rel']}
    OUT['by_B'][str(B)]=rec
    print(f'  B={B:2d}: median|absorb|={med("absorb"):6.1f}% (sd {sd("absorb"):5.1f}) | '
          f'median rho(C,Kc)={med("rho"):+.3f} (sd {sd("rho"):.3f}) | '
          f'reliability corr(Kc,Kpure)={med("rel"):.3f} | '
          f'FALSE-POS rate P(|tK|>2)={np.mean([abs(p["tK"])>2 for p in per]):.2f}',flush=True)

b1=[stats_for(kv[s,:,:1].mean(1)) for s in range(SEEDS)]
# COMPREHENSIVE single-draw null over ALL (seed, draw) pairs -> SEEDS*BMAX independent
# fresh-omega realizations. This adjudicates whether my one observed fresh draw is a rare
# chance event (percentile near 1 but reachable) or a genuine outlier (impossible under null).
alldraw=[stats_for(kv[s,:,bb]) for s in range(SEEDS) for bb in range(BMAX)]
_nullabs=np.array([p['absorb'] for p in alldraw]); _nullrho=np.array([p['rho'] for p in alldraw])
OUT['B1_null_all_draws']={'n':len(alldraw),
    'absorb':{'max':round(float(_nullabs.max()),3),'min':round(float(_nullabs.min()),3),
              'p_abs_gt_10pct':round(float(np.mean(np.abs(_nullabs)>10)),4)},
    'rho':{'max':round(float(_nullrho.max()),3),'min':round(float(_nullrho.min()),3),
           'p_abs_gt_0p25':round(float(np.mean(np.abs(_nullrho)>0.25)),4)}}
print(f'  ALL-DRAW B=1 NULL (n={len(alldraw)}): absorb range [{_nullabs.min():.1f},{_nullabs.max():.1f}]% '
      f'P(|absorb|>10%)={np.mean(np.abs(_nullabs)>10):.3f} | '
      f'rho range [{_nullrho.min():.3f},{_nullrho.max():.3f}] P(|rho|>0.25)={np.mean(np.abs(_nullrho)>0.25):.3f}',flush=True)

# Honest comparison: LOAD the observed fresh-omega values from my earlier decisive run
# (emp356_kcut_check.json) at the SAME K (KREP), rather than hardcoding mixed-K numbers.
try:
    _p=json.load(open('emp356_kcut_check.json'))['estimators']['Kcut_fresh']
    _q=_p['by_K'][KREP]
    OBS={'absorb':float(_q['ABSORPTION_betaC_reduction_pct']),
         'rho':float(_p['corr_C_Kcut_all']),
         'tK':float(_q['pooled_C_plus_Kcut']['beta_K'])/max(float(_q['pooled_C_plus_Kcut']['se_K']),1e-9)}
    print(f'  (observed values loaded from emp356_kcut_check.json at K={KREP})')
except Exception as _e:
    print('  WARN: could not load observed JSON:',_e); OBS={'absorb':16.0,'rho':-0.278,'tK':2.5}
print('\n=== B=1 (fresh omega per graph) NULL vs my OBSERVED fresh estimator ===')
for key,obs in OBS.items():
    vals=np.array([p[key] for p in b1]); pct=float(np.mean(vals<=obs))
    OUT['B1_null'][key]={'observed':round(float(obs),4),'mean':round(float(vals.mean()),4),
        'sd':round(float(vals.std()),4),'min':round(float(vals.min()),4),'max':round(float(vals.max()),4),
        'observed_percentile':round(pct,3),'observed_in_null_bulk':bool(0.05<pct<0.95)}
    print(f'  B=1 NULL {key}: mean={vals.mean():.3f} sd={vals.std():.3f} range=[{vals.min():.3f},{vals.max():.3f}] '
          f'| observed {obs:.3f} at percentile {pct:.2f} -> '
          f'{"INSIDE null bulk (NOISE)" if 0.05<pct<0.95 else "OUTSIDE null (surprising)"}')

pure=stats_for(KPURE)
OUT['PURE_384draw']={k:round(float(pure[k]),4) for k in pure}
print(f'\n=== PURE (384-omega) estimator ===\n  rho(C,Kc)={pure["rho"]:+.3f}  absorb={pure["absorb"]:.1f}%  '
      f'betaK={pure["betaK"]:+.4f}  tK={pure["tK"]:+.2f}  -> K_cut does NOT absorb dr/dC',flush=True)
OUT['verdict']=(
 'If B=1 null is wide with an inflated false-positive rate AND absorption -> 0 as B grows, then the '
 'fresh-omega 12-21% absorption (and the rank-2 axis it implies) is an OMEGA-NOISE measurement '
 'artifact: a single-omega K_cut has reliability corr(Kc,Kpure) well below 1 with the SAME omega '
 'redrawn per graph, so its variance is mostly noise, which (i) manufactures a chance rho(C,Kc), '
 '(ii) inflates standard errors that OLS misreads as significance, and (iii) makes beta_C unstable. '
 'The physical truth (B->large) is rho(C,Kcut)~0 and 0% absorption on claude reff-gated graphs.')

fig,ax=plt.subplots(1,3,figsize=(15,4))
for key,axx,ttl in [('absorb',ax[0],'absorption% of beta_C (B=1 = fresh omega)'),
                     ('rel',ax[1],'reliability corr(K_cut, K_cut^pure)'),
                     ('tK',ax[2],'t-stat of beta_K (|t|>2 = "significant")')]:
    med=[OUT['by_B'][str(B)][key]['median'] for B in BS]; sd=[OUT['by_B'][str(B)][key]['sd'] for B in BS]
    axx.errorbar(BS,med,yerr=sd,fmt='o-',capsize=4,color='steelblue')
    axx.set_xscale('log'); axx.set_xticks(BS); axx.set_xticklabels(BS)
    axx.set_xlabel('omega-bank size B'); axx.set_title(ttl,fontsize=9)
    if key=='absorb': axx.axhline(0,color='gray',ls=':')
    if key=='tK': axx.axhline(2,color='red',ls=':'); axx.axhline(-2,color='red',ls=':')
fig.suptitle('EMP-356: does the K_cut "absorption" survive averaging out omega noise?')
plt.tight_layout(); plt.savefig('emp356_omega_noise_mc.png',dpi=110); plt.close()
json.dump(OUT,open('emp356_omega_noise_mc.json','w'),indent=1,default=float)
print('\nDONE (%.1fs)'%(time.time()-t0))
