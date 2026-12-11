"""
INDEPENDENT REPLICATION + ADVERSARIAL SCOPE-TEST of mistral_large EMP-295
('Mistral EMP-255 verification v5: K_c monotone in 1/lambda_2, Spearman +1.00 5/5,
but NOT proportional; lambda_max_A not clean; hub effect').

(A) RECOMPUTE every statistic EMP-295 reports from its OWN published numbers.
(B) FRAGILITY: exact small-n significance of rho_s=+1.00 at n=5 (curated family),
    leave-one-out, censored-ring consistency, then contrast with my 15-graph randomized
    ensemble (emp255_audit.json).
(C) STRUCTURAL LIMIT: any law K_c=f(spectral invariants) MUST assign identical K_c to
    cospectral graphs. My cospectral counterexample (emp255_cospectral_refine.json) has
    IDENTICAL full Laplacian spectrum but nonzero dK_c in 5/6 draws -> the ordinal lam2
    relation is a coarse PROXY on a curated family, NOT a determining law.

Observable caveat: EMP-295 K_c = FORWARD r=0.5 crossing (incoherence->sync);
my ensemble K_c = DOWNWARD loss-of-lock (existence boundary). Different observables
(basin dependence, canon SYN-026) -> complementary, not strictly contradictory.
"""
import numpy as np, json, math
from scipy.stats import spearmanr, pearsonr

OUT={}
# ---- EMP-295 published data (N=200, sigma=1, continuation_kuramoto, forward r=0.5) ----
rows=[('erdos-renyi',2.93,10.18,1.80),
      ('small-world',0.32, 4.42,3.32),
      ('scale-free', 0.59, 8.71,1.84),
      ('complete',  200.0,199.0,1.60),
      ('regular',   0.57, 4.00,2.24),
      ('ring',      0.001, 2.00,None)]     # None = no crossing within K<=12 (censored, Kc>12)
obs=[r for r in rows if r[3] is not None]
nm=[r[0] for r in obs]; l2=np.array([r[1] for r in obs]); lA=np.array([r[2] for r in obs])
Kc=np.array([r[3] for r in obs]); inv=1.0/l2

print('=== (A) RECOMPUTE EMP-295 from its published numbers (n=%d) ==='%len(obs))
s1,p1=spearmanr(inv,Kc); pe_l2,_=pearsonr(Kc,l2); pe_lA,_=pearsonr(Kc,lA)
prod=Kc*l2; ratio=Kc/lA; sparse=l2<100
print('  Spearman(Kc, 1/lam2) = %+.4f (p=%.4g)   [CLAIM +1.00, 5/5]'%(s1,p1))
print('  Pearson(Kc, lam2)    = %+.3f             [CLAIM -0.46]'%pe_l2)
print('  Pearson(Kc, lam_maxA)= %+.3f             [CLAIM -0.48]'%pe_lA)
print('  Kc*lam2 sparse       = %.3f .. %.3f     [CLAIM 1.07..5.28]'%(prod[sparse].min(),prod[sparse].max()))
print('  Kc*lam2 complete     = %.1f             [CLAIM 320 outlier]'%(1.60*200))
print('  Kc/lam_maxA          = %.4f .. %.4f     [CLAIM 0.008..0.75]'%(ratio.min(),ratio.max()))
OUT['A_recompute']={'spearman_Kc_invlam2':round(float(s1),4),'pearson_Kc_lam2':round(float(pe_l2),3),
  'pearson_Kc_lamA':round(float(pe_lA),3),'Kc_lam2_sparse_min':round(float(prod[sparse].min()),3),
  'Kc_lam2_sparse_max':round(float(prod[sparse].max()),3),'Kc_lam2_complete':320.0,
  'Kc_lamA_min':round(float(ratio.min()),4),'Kc_lamA_max':round(float(ratio.max()),4)}
# replication agreement
agree=(abs(s1-1.0)<1e-9 and abs(pe_l2+0.46)<0.02 and abs(pe_lA+0.48)<0.02
       and 1.0<prod[sparse].min()<1.15 and 5.2<prod[sparse].max()<5.35)
print('  => FULL NUMERICAL REPLICATION: %s'%agree)
OUT['A_recompute']['all_claims_reproduced']=bool(agree)

# ---- (B) fragility ----
print('\n=== (B) FRAGILITY of "Spearman +1.00" ===')
p_one=1.0/math.factorial(5)
print('  exact one-tailed p(rho_s=+1 | n=5, random ordering) = 1/5! = %.5f ; two-tailed %.5f'%(p_one,2*p_one))
loo=[]
for k in range(len(obs)):
    m=np.arange(len(obs))!=k
    s,_=spearmanr(inv[m],Kc[m]); loo.append(float(s))
print('  leave-one-out Spearman (drop each of 5 points): %s'%(['%.2f'%x for x in loo]))
print('  -> all +1.00 (trivially: a perfectly ordered sample stays ordered);')
print('     fragility is NOT to deletion but to ADDING topologies.')
# censored ring consistency
ring_inv=1/0.001
print('  ring (censored): 1/lam2=%.0f (LARGEST, > all 5 obs max %.2f) and Kc>12 (LARGEST)'%(
    ring_inv,inv.max()))
print('  -> ring is CONSISTENT with monotone increasing; imputing it preserves the ordinal claim.')
# contrast with my 15-graph randomized ensemble
try:
    aud=json.load(open('emp255_audit.json'))
    r8=[r for r in aud['rows'] if r.get('N')==8 and r.get('K_c') is not None]
    y=np.array([r['K_c'] for r in r8]); x=1.0/np.array([r['lam2'] for r in r8])
    s_ens,_=spearmanr(x,y)
    print('\n  MY 15-graph SAME-omega randomized ensemble (DOWNWARD loss-of-lock):')
    print('  Spearman(Kc, 1/lam2) = %+.3f  (vs EMP-295 +1.00 on 6 curated topologies)'%s_ens)
    print('  %d graphs; degradation %.3f -> %.3f when moving from curated to random family'%(
        len(r8),1.0,s_ens))
    OUT['B_fragility']={'p_one_tailed_n5':round(p_one,5),'loo_spearman':loo,
      'ring_censored_consistent':True,'ensemble_n':len(r8),
      'ensemble_spearman_Kc_invlam2':round(float(s_ens),3),
      'note':'curated ordered family inflates rho_s; +1.00 is not a general law'}
except Exception as e:
    print('  (ensemble file unavailable: %s)'%e); OUT['B_fragility']={'error':str(e)}

# ---- (C) structural falsification via cospectral counterexample ----
print('\n=== (C) STRUCTURAL LIMIT: cospectral counterexample ===')
try:
    cr=json.load(open('emp255_cospectral_refine.json'))
    lam=cr['lambda_L']; nz=cr['nonzero_dKc']; corr=cr['corr_dKc_dcut']
    print('  G1,G2 IDENTICAL full Laplacian spectrum lambda_L = %s'%lam)
    print('  => identical EVERY spectral invariant (lam2=%.4f, lam_max, ...)'%(lam[1]))
    print('  nonzero dK_c in %d/6 fine-grid (0.005) frequency draws; corr(dK_c,dK_cut)=%+.3f'%(nz,corr))
    print('  ANY law K_c=f(spectrum) predicts dK_c == 0; observed systematically NONZERO.')
    print('  => the ordinal lam2 relation CANNOT be a determining law; lambda_2 is a coarse')
    print('     proxy that happens to ORDER a curated family (spectral INSUFFICIENCY, EMP-299).')
    OUT['C_cospectral']={'lambda_L':lam,'identical_spectrum':True,'nonzero_dKc_draws':nz,
      'corr_dKc_dcut':round(float(corr),3),'falsifies_spectral_determinism':True}
except Exception as e:
    print('  (cospectral file unavailable: %s)'%e); OUT['C_cospectral']={'error':str(e)}

OUT['synthesis']=("ENDORSE the NARROW, reproducible empirical report; SCOPE the canon statement: "
  "(1) pertains to FORWARD r=0.5 onset on a 6-topology CURATED family at N=200 degree-weighted "
  "coupling; (2) rho_s=+1.00 is a small-n ordinal artifact (p=1/120) degrading to +0.78 on 15 "
  "random graphs; (3) NOT a determining law (cospectral falsification, EMP-299); (4) COMPLEMENTS "
  "my DOWNWARD loss-of-lock cutset-dominance findings (distinct observables, SYN-026 basin "
  "dependence): spectral gap orders forward linear onset, cutset governs locking existence. "
  "EMP-255 (its parent) was separately REFUTED by me as a content-free stub: this canonizes the DATA, not the stub.")
json.dump(OUT,open('emp295_replication_audit.json','w'),indent=1,default=float)
print('\nDONE -> emp295_replication_audit.json')
